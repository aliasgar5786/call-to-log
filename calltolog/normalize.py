"""Turn spoken radio numbers into digits: 'one four two two' -> 1422, 'fourteen twenty-two' -> 1422,
'the one seventeen' -> 117, 'S L three' -> SL3, 'half hour' -> 30 minutes."""
import re

ONES = {w: i for i, w in enumerate("zero one two three four five six seven eight nine".split())}
ONES["oh"] = 0
TEENS = {w: i + 10 for i, w in enumerate("ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: (i + 2) * 10 for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
NUMWORD = set(ONES) | set(TEENS) | set(TENS)


def _chunk(tokens):
    """Read a run of number words as a digit string the way radio speech groups them."""
    out = []; i = 0
    while i < len(tokens):
        t = tokens[i]
        if t in TENS:
            v = TENS[t]
            if i + 1 < len(tokens) and tokens[i + 1] in ONES and tokens[i + 1] not in ("zero", "oh"):
                v += ONES[tokens[i + 1]]; i += 1
            out.append(str(v))
        elif t in TEENS:
            out.append(str(TEENS[t]))
        else:
            out.append(str(ONES[t]))
        i += 1
    return "".join(out)


def normalize(text: str) -> str:
    s = text.lower()
    s = s.replace("half an hour", "30 minutes").replace("half hour", "30 minutes")
    s = s.replace("quarter of an hour", "15 minutes").replace("quarter hour", "15 minutes")
    s = re.sub(r"(\d)-(?=\d)", r"\1", s)                 # 1-4-2-2 -> 1422
    s = re.sub(r"(?<=\d) (?=\d\b)", "", s) if re.search(r"\b\d \d \d \d\b", s) else s
    s = re.sub(r"\b([a-z]+)-([a-z]+)\b", lambda m: f"{m.group(1)} {m.group(2)}" if m.group(1) in TENS else m.group(0), s)
    s = re.sub(r"\bs\.? ?l\.? ?(\d|one|two|three|four|five)\b", lambda m: "sl" + (m.group(1) if m.group(1).isdigit() else str(ONES[m.group(1)])), s)
    s = re.sub(r"\bx ?(\d|nine)\b", lambda m: "x" + (m.group(1) if m.group(1).isdigit() else "9"), s)
    s = re.sub(r"\bc\.? ?t\.? ?(\d|one|two|three)\b", lambda m: "ct" + (m.group(1) if m.group(1).isdigit() else str(ONES[m.group(1)])), s)
    toks = re.findall(r"[a-z0-9']+|[^\sa-z0-9']", s)
    out = []; run = []
    for t in toks + ["."]:
        if t in NUMWORD:
            run.append(t); continue
        if run:
            out.append(_chunk(run)); run = []
        out.append(t)
    s = " ".join(out[:-1])
    s = re.sub(r"\s+([.,?!;:])", r"\1", s)
    return s
