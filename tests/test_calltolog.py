import json
import pathlib

import numpy as np
import pytest

from calltolog.effort import effort, lev
from calltolog.normalize import normalize
from calltolog.rules import extract
from calltolog.score import same, score, wer, wilson
from calltolog.validate import snap, validate, load_places

ROOT = pathlib.Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("spoken,expected", [
    ("Control, one four two two, route twenty-eight.", "control, 1422, route 28."),
    ("bus eighteen oh seven on the one seventeen", "bus 1807 on the 117"),
    ("fourteen twenty-two on the S L three", "1422 on the sl3"),
    ("1-4-2-2, Route 28", "1422, route 28"),
    ("down about half an hour", "down about 30 minutes"),
    ("forty, correction, forty-one", "40, correction, 41"),
])
def test_normalize(spoken, expected):
    assert normalize(spoken) == expected


def test_rules_basic_call():
    e = extract("Control, one four two two on the twenty-eight. Passenger fell at Harbor Street and Mill Street. Requesting EMS.")
    assert e["vehicle"] == "1422" and e["route"] == "28" and e["ems"] == "yes" and e["injuries"] == "yes"
    assert e["event_type"] == "passenger_injury"


def test_rules_route_correction_and_refused_ems():
    e = extract("Control, two one one five on the forty, correction, forty-one. Lady slipped, she's refusing EMS.")
    assert e["route"] == "41" and e["ems"] == "no"


def test_score_location_ignores_suffix_and_order():
    assert same("location", "Marlowe Road and Tansy Boulevard", "tansy blvd and marlowe")
    assert not same("location", "Marlowe Road", "Marlow Lane")
    assert same("location", None, None) and not same("location", None, "Elm Street")


def test_invented_values_counted():
    gold = {"A": {"event_type": "no_event", "route": None, "vehicle": None, "location": None,
                  "injuries": "no", "police": "no", "ems": "no", "delay_min": None}}
    pred = {"A": dict(gold["A"], route="28", location="Elm Street")}
    assert score(gold, pred)["invented"] == 2


def test_wer():
    assert wer("one four two two route twenty eight", "1422 route 28") == (0, 3)
    assert wer("a b c", "a x c")[0] == 1


def test_wilson_bounds():
    lo, hi = wilson(30, 60)
    assert 0.37 < lo < 0.38 and 0.62 < hi < 0.63


def test_snap_uses_street_type():
    places = load_places()
    assert snap("Crestmore Station", places)[0] == "Crestmoor Station"
    name, unc = snap("Tandy Boulevard", places)
    assert unc  # look-alike with a different street type is never silently accepted


def test_validate_flags_bad_bus_number():
    e = validate({"vehicle": "4090", "location": None})
    assert e["vehicle"] is None and "vehicle" in e["uncertain"]


def test_effort():
    assert lev("kitten", "sitting") == 3
    gold = {"A": {"event_type": "collision", "route": "28", "vehicle": "1422", "location": "Elm Street",
                  "injuries": "no", "police": "no", "ems": "no", "delay_min": None}}
    by_hand, fix = effort(gold, {"A": dict(gold["A"])})
    assert fix == 1 and by_hand == 9 + 2 + 4 + 10 + 6   # accept = one keystroke


def test_radio_degrade_shape():
    from calltolog.radio import degrade
    rng = np.random.default_rng(0)
    x = np.sin(np.linspace(0, 2000, 22050)).astype(np.float32)
    y, sr = degrade(x, 22050, rng, 10)
    assert sr == 8000 and np.abs(y).max() <= 0.91 and len(y) > 6000


def test_blind_set_shape():
    rows = [json.loads(l) for l in open(ROOT / "data" / "calls_blind.jsonl")]
    assert len(rows) == 60 and all(set(r["gold"]) >= {"event_type", "injuries", "delay_min"} for r in rows)
