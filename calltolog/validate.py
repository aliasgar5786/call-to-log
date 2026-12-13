"""Check an extracted entry against what the agency already knows: its place list and its fleet.

- Locations are snapped to the closest known place name (speech recognition mishears unusual street names).
  If no known place is close, or two are equally close, the field is kept as heard and flagged uncertain.
- A bus number outside the fleet range is set to null and flagged; a controller would see the bad number at once.
"""
import difflib
import pathlib
import re

SUFFIX = r"\b(street|st|avenue|ave|road|rd|boulevard|blvd|drive|dr|square|sq|plaza|way|lane|ln|station|market|terminal)\b"
HERE = pathlib.Path(__file__).resolve().parents[1]


def load_places(path=HERE / "config" / "bayline_places.txt"):
    return [l.strip() for l in open(path) if l.strip() and not l.startswith("#")]


def head(name: str) -> str:
    return re.sub(r"\s+", " ", re.sub(SUFFIX, "", name.lower())).strip()


def suffix(name: str):
    m = re.findall(SUFFIX, name.lower())
    return m[-1][:2] if m else None   # st/av/ro/bo/dr/sq/pl/wa/la


def snap(part: str, places: list[str], cutoff: float = 0.75):
    """Return (place, uncertain). The street type that was heard (Road, Boulevard) counts toward the match,
    because look-alike names often differ only in it (Tandy Street vs Tansy Boulevard)."""
    h, sfx = head(part), suffix(part)
    if not h:
        return part, True
    def sc(p):
        return difflib.SequenceMatcher(None, h, head(p)).ratio() + (0.1 if sfx and suffix(p) == sfx else 0)
    scored = sorted(((sc(p), p) for p in places), reverse=True)
    best, second = scored[0], scored[1]
    exact = head(best[1]) == h and (sfx is None or suffix(best[1]) == sfx)
    if best[0] < cutoff:
        return part, True
    if best[0] - second[0] < 0.05 and head(best[1]) != head(second[1]):
        return part, True
    return best[1], not exact


def validate(entry: dict, places=None, fleet=(1100, 2399)) -> dict:
    places = places or load_places()
    e = dict(entry); unc = set(e.get("uncertain") or [])
    if e.get("location"):
        parts = re.split(r"\s+(?:and|at|&)\s+", e["location"], flags=re.I)
        fixed = []
        for p in parts:
            name, flag = snap(p, places)
            fixed.append(name)
            if flag: unc.add("location")
        e["location"] = " and ".join(fixed)
    v = e.get("vehicle")
    if v is not None:
        try:
            ok = fleet[0] <= int(str(v)) <= fleet[1]
        except ValueError:
            ok = False
        if not ok:
            e["vehicle"] = None; unc.add("vehicle")
    e["uncertain"] = sorted(unc)
    return e
