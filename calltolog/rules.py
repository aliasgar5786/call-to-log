"""Baseline: keyword and regex extraction over the normalized transcript. No model."""
import re

from .normalize import normalize

KEYWORDS = [  # first match wins, most specific first
    ("fire_or_smoke", r"\b(smoke|fire|burning|flames?)\b"),
    ("medical_emergency", r"\b(unresponsive|seizure|chest pain|fainted|passed out|not breathing|overdose|diabetic)\b"),
    ("disturbance_or_assault", r"\b(fight|fighting|threaten\w*|spat|assault\w*|harass\w*|punch\w*|knife|weapon)\b"),
    ("collision", r"\b(clipped|rear.ended|sideswiped|hit (a|the|my)|struck|contact with|scraped|collision|crash(ed)? into)\b"),
    ("passenger_injury", r"\b(fell|fall|slipped|caught in the (rear |front )?door|tripped)\b"),
    ("mechanical_failure", r"\b(engine|flat|tire|door won't|air pressure|warning|kneeler|road call|change.off|brake|overheat\w*|broke down|breakdown)\b"),
    ("blockage_or_detour", r"\b(double.parked|blocked|blocking|closed|detour|construction|coned|can't get (by|through))\b"),
    ("operator_request", r"\b(restroom|relief|bathroom|short.turn|next trip|running \d+ late|late)\b"),
    ("no_event", r"\b(radio check|disregard|never ?mind|wrong channel|all clear)\b"),
]
SUFFIX = r"(?:street|st|avenue|ave|road|rd|boulevard|blvd|drive|dr|square|sq|plaza|way|lane|place|parkway|circle|court|terrace|bridge|station|park)"
STREET = rf"[a-z]+(?: [a-z]+)? {SUFFIX}"


def extract(transcript: str) -> dict:
    s = normalize(transcript)
    out = {"event_type": "no_event", "route": None, "vehicle": None, "location": None,
           "injuries": "no", "police": "no", "ems": "no", "delay_min": None}
    for et, pat in KEYWORDS:
        if re.search(pat, s):
            out["event_type"] = et; break
    m = re.findall(r"\b(1[1-9]\d\d|2[0-3]\d\d)\b", s)
    if m: out["vehicle"] = m[-1] if "correction" in s else m[0]
    routes = re.findall(r"\b(?:route|the|on the|running the|on a)\s+(sl\d|x\d|ct\d|\d{1,3})\b(?!\s*(?:minutes|mins))", s)
    routes = [r for r in routes if r != out["vehicle"]]
    corr = re.search(r"\b(sl\d|x\d|ct\d|\d{1,3}),? correction,? (sl\d|x\d|ct\d|\d{1,3})\b", s)
    if corr: out["route"] = corr.group(2).upper()
    elif routes: out["route"] = routes[0].upper()
    pair = re.findall(rf"({STREET}) (?:and|at|&) ({STREET}|[a-z]+)\b", s)
    if pair:
        a, b = pair[-1]; out["location"] = f"{a} and {b}".title()
    else:
        one = re.findall(rf"\b({STREET})\b", s)
        if one: out["location"] = one[-1].title()
    if re.search(r"\b(nobody|no one|no)( is| was)? (hurt|injur\w*)|no injuries|everyone's (ok|fine)\b", s): out["injuries"] = "no"
    elif re.search(r"\b(hurt|hurting|injur\w*|bleeding|hit (her|his) head|fell|bloody)\b", s): out["injuries"] = "yes"
    if out["event_type"] == "medical_emergency" and out["injuries"] == "no": out["injuries"] = "unknown"
    if re.search(r"\bpolice|cops|transit pd|officer\b", s): out["police"] = "yes"
    if re.search(r"\b(ems|ambulance|medics?|paramedics?)\b", s) and not re.search(r"\b(refus\w+|doesn't want|don't need|declin\w+|no need for)( an?)? (ems|ambulance|medics?)", s):
        out["ems"] = "yes"
    d = re.search(r"\b(\d{1,3}) (?:minutes|mins|min)\b", s) or re.search(r"\b(\d{1,3}) late\b", s)
    if d: out["delay_min"] = int(d.group(1))
    return out
