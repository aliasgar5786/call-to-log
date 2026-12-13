"""Proxy for controller effort: characters a controller types to log the call by hand, versus characters to
correct the draft (edit distance on each wrong field) plus one keystroke to accept. A proxy, not a timed test."""
from .score import FIELDS, same


def lev(a: str, b: str) -> int:
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(b) + 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (a[i - 1] != b[j - 1]))
    return d[len(b)]


def as_text(v):
    return "" if v is None else str(v)


def effort(gold: dict, pred: dict) -> tuple[int, int]:
    by_hand = sum(len(as_text(g[f])) for g in gold.values() for f in FIELDS)
    fix = sum(1 + sum(  # 1 = the accept keystroke
lev(as_text(pred.get(i, {}).get(f)), as_text(gold[i][f]))
                      for f in FIELDS if not same(f, gold[i][f], pred.get(i, {}).get(f))) for i in gold)
    return by_hand, fix
