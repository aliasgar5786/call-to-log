"""Score extracted entries against gold. Field accuracy, safety recall, invented values, word error rate."""
import math
import re

FIELDS = ["event_type", "route", "vehicle", "location", "injuries", "police", "ems", "delay_min"]


def norm_loc(x):
    if x is None: return None
    s = re.sub(r"[^a-z ]", " ", str(x).lower())
    s = re.sub(r"\b(street|st|avenue|ave|road|rd|boulevard|blvd|drive|dr|square|sq|the|stop|inbound|outbound|of|at|near)\b", " ", s)
    return frozenset(s.replace(" and ", " ").split())


def same(field, a, b):
    if field == "location":
        A, B = norm_loc(a), norm_loc(b)
        if A is None or B is None: return A is B
        return bool(A) and A == B or (len(A & B) >= max(1, min(len(A), len(B))))  # same street words
    if field in ("route", "vehicle"):
        return (str(a).upper() if a is not None else None) == (str(b).upper() if b is not None else None)
    if field == "delay_min":
        return (a is None and b is None) or (a is not None and b is not None and int(a) == int(b))
    return a == b


def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def score(gold: dict, pred: dict) -> dict:
    """gold, pred: id -> entry."""
    ids = sorted(gold)
    res = {f: sum(same(f, gold[i][f], pred.get(i, {}).get(f)) for i in ids) for f in FIELDS}
    res["n"] = len(ids)
    res["all_fields"] = sum(all(same(f, gold[i][f], pred.get(i, {}).get(f)) for f in FIELDS) for i in ids)
    for f in ("injuries", "police", "ems"):
        pos = [i for i in ids if gold[i][f] == "yes"]
        res[f"{f}_recall"] = (sum(pred.get(i, {}).get(f) == "yes" for i in pos), len(pos))
    res["invented"] = sum(1 for i in ids for f in ("route", "vehicle", "location", "delay_min")
                          if gold[i][f] is None and pred.get(i, {}).get(f) is not None)
    return res


def wer(ref: str, hyp: str) -> tuple[int, int]:
    from .normalize import normalize
    r = re.findall(r"[a-z0-9']+", normalize(ref)); h = re.findall(r"[a-z0-9']+", normalize(hyp))
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1]))
            prev, d[j] = d[j], cur
    return d[len(h)], len(r)
