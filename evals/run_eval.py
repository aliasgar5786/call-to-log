"""Score every saved run and write evals/RESULTS.md.  python evals/run_eval.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from calltolog.effort import effort  # noqa: E402
from calltolog.rules import extract  # noqa: E402
from calltolog.score import FIELDS, same, score, wer, wilson  # noqa: E402
from calltolog.validate import validate  # noqa: E402

D = ROOT / "data"; P = ROOT / "evals" / "preds"
LABEL = {"goldtext": "reference text (no speech step)", "clean_small": "clean audio, Whisper small",
         "radio_small": "radio audio, Whisper small", "radio_small_prompt": "radio audio, Whisper small + domain hint",
         "radio_small_places": "radio audio, Whisper small + place-name hint",
         "radio_medium_places": "radio audio, Whisper medium + place-name hint"}


def calls(name):
    return {r["id"]: r for r in (json.loads(l) for l in open(D / f"calls_{name}.jsonl"))}


def tx(name):
    p = D / "transcripts" / f"{name}.jsonl"
    return {r["id"]: r["text"] for r in (json.loads(l) for l in open(p))} if p.exists() and p.stat().st_size else None


def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({k / n:.0%}, CI {lo:.0%} to {hi:.0%})"


def frac(t):
    return f"{t[0]}/{t[1]}"


def flagged_share(gold, pred):
    errs = flag = 0
    for i in gold:
        u = set(pred[i].get("uncertain") or [])
        for f in FIELDS:
            if not same(f, gold[i][f], pred[i].get(f)):
                errs += 1; flag += f in u
    return errs, flag


def section(setname, runs, gold, out):
    out += [f"| Extractor, input | All 8 fields right | Event type | Route | Bus | Location | Injury recall | EMS recall | Police recall | Values invented | Field errors flagged uncertain | Keystrokes vs typing by hand |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, pred in runs:
        r = score(gold, pred); n = r["n"]
        hand, fix = effort(gold, pred)
        e, fl = flagged_share(gold, pred) if any("uncertain" in v for v in pred.values()) else (None, None)
        out.append(f"| {name} | {pct(r['all_fields'], n)} | {r['event_type']}/{n} | {r['route']}/{n} | {r['vehicle']}/{n} | "
                   f"{r['location']}/{n} | {frac(r['injuries_recall'])} | {frac(r['ems_recall'])} | {frac(r['police_recall'])} | "
                   f"{r['invented']} | {'n/a' if e is None else f'{fl}/{e}'} | {fix / hand:.0%} |")
    out.append("")


def main():
    summary = open(ROOT / "evals" / "README.md").read().split("## Results in plain English", 1)[1].split("Detailed tables", 1)[0]
    out = ["# Call-to-Log results", "", "## Results in plain English" + summary.rstrip(), "", "---", ""]
    for setname, title in [("blind", "Blind holdout: 60 calls written by a separate session, 33 deliberately hard"),
                           ("dev", "Dev set: 240 template-generated calls (the rules baseline was written against these)")]:
        C = calls(setname); gold = {k: v["gold"] for k, v in C.items()}
        out += [f"## {title}", ""]
        # WER
        w = []
        for kind in ["clean_small", "radio_small", "radio_small_prompt", "radio_small_places", "radio_medium_places"]:
            T = tx(f"{setname}_{kind}")
            if T:
                e = n = 0
                for k in T:
                    a, b = wer(C[k]["text"], T[k]); e += a; n += b
                w.append(f"{LABEL[kind]}: {e / n:.1%}")
        out += ["Word error rate (Whisper small, CPU): " + "; ".join(w), ""]
        runs = [("Rules, reference text (no speech step)", {k: extract(v["text"]) for k, v in C.items()})]
        for kind in ["clean_small", "radio_small", "radio_small_places"]:
            T = tx(f"{setname}_{kind}")
            if T: runs.append((f"Rules, {LABEL[kind]}", {k: extract(t) for k, t in T.items()}))
        T = tx(f"{setname}_radio_small_places") or tx(f"{setname}_radio_small")
        if T: runs.append(("Rules + validation, " + (LABEL["radio_small_places"] if tx(f"{setname}_radio_small_places") else LABEL["radio_small"]), {k: validate(extract(t)) for k, t in T.items()}))
        for fname in ["goldtext", "radio_small", "radio_small_places", "radio_medium_places"]:
            f = P / f"claude_{setname}_{fname}.json"
            if f.exists():
                pr = json.load(open(f)); label = LABEL[fname]
                runs.append((f"Claude (preview), {label}", pr))
                if fname != "goldtext":
                    runs.append((f"Claude (preview) + validation, {label}", {k: validate(v) for k, v in pr.items()}))
        section(setname, runs, gold, out)
    (ROOT / "evals" / "RESULTS.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
