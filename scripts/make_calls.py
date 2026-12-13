"""Generate synthetic operator-to-control radio calls with ground-truth log entries.

Fictional agency ("Bayline Transit"), fictional streets. Seeded; no real data.
Writes data/calls_dev.jsonl.
"""
import json
import random
import sys

rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 11)

ROUTES = ["4", "7", "12", "15", "22", "23", "28", "31", "45", "50", "66", "71", "86", "104", "117", "SL3", "X9", "CT2"]
STREETS = ["Harbor Street", "Linden Avenue", "Fairmount Road", "Mill Street", "Oak Square", "Prescott Avenue",
           "Water Street", "Kendall Road", "Brighton Avenue", "Union Street", "Copley Road", "Meridian Street",
           "Park Drive", "Granite Avenue", "Elm Street", "Bay Road"]
ONES = "zero one two three four five six seven eight nine".split()
TEENS = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def two(n):
    if n < 10: return ONES[n]
    if n < 20: return TEENS[n - 10]
    return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])


def say_vehicle(v):
    s = str(v)
    style = rng.random()
    if style < 0.45: return " ".join(ONES[int(c)] for c in s)                 # one four two two
    if style < 0.85: return two(int(s[:2])) + " " + (two(int(s[2:])) if s[2] != "0" else "oh " + ONES[int(s[3])])  # fourteen twenty-two
    return s                                                                      # digits (TTS reads them)


def say_route(r):
    if r.isdigit():
        n = int(r)
        if n < 100: return rng.choice([two(n), " ".join(ONES[int(c)] for c in r)])
        return rng.choice([" ".join(ONES[int(c)] for c in r), "one " + two(n - 100) if n % 100 >= 10 else r])
    m = {"SL3": "S L three", "X9": "X nine", "CT2": "C T two"}
    return m[r]


def cap(s):
    return s[:1].upper() + s[1:]


def loc():
    a, b = rng.sample(STREETS, 2)
    return rng.choice([(f"{a} and {b}", f"{a} and {b}"), (f"{a} at {b}", f"{a} and {b}"), (f"{a} inbound", a), (f"the {a} stop", a)])


def call(i):
    route = rng.choice(ROUTES); veh = rng.randint(1100, 2399)
    spoken_loc, gold_loc = loc()
    unit = say_vehicle(veh); rt = say_route(route)
    hello = rng.choice([f"Control, {unit}.", f"Control, this is {unit} on the {rt}.", f"{unit} to control.", f"Bus {unit}, route {rt}, come in control."])
    has_route_in_hello = rt in hello
    route_line = "" if has_route_in_hello else rng.choice([f" I'm on the {rt}.", f" Route {rt}.", f" Running the {rt}."])
    kind = rng.choices(
        ["collision", "passenger_injury", "medical_emergency", "disturbance_or_assault", "mechanical_failure",
         "blockage_or_detour", "fire_or_smoke", "operator_request", "no_event"],
        [14, 12, 10, 10, 14, 14, 6, 12, 8])[0]
    gold = dict(event_type=kind, route=route, vehicle=str(veh), location=gold_loc, injuries="no", police="no", ems="no", delay_min=None)
    tricks = []
    if kind == "collision":
        hurt = rng.random() < 0.35
        what = rng.choice(["clipped a parked car mirror", "got rear-ended by a pickup", "made contact with a cyclist", "scraped a delivery truck pulling out"])
        body = f" I {what} at {spoken_loc}." if what.startswith(("clipped", "made", "scraped")) else f" I {what} at {spoken_loc}."
        if "cyclist" in what: hurt = True
        body += " The rider says his wrist is hurting." if hurt and "cyclist" in what else (" One passenger hit her head on the pole." if hurt else " Nobody hurt on board.")
        gold["injuries"] = "yes" if hurt else "no"
        if hurt or rng.random() < 0.6:
            body += " Requesting police" + (" and EMS." if hurt else " for a report."); gold["police"] = "yes"; gold["ems"] = "yes" if hurt else "no"
    elif kind == "passenger_injury":
        what = rng.choice(["an elderly lady fell when I braked", "a passenger got caught in the rear door", "a man slipped on the steps boarding", "a kid fell in the aisle"])
        body = f" At {spoken_loc}, {what}."
        gold["injuries"] = "yes"
        if rng.random() < 0.6: body += " She says she's okay, refusing EMS." if "lady" in what else " Says he's fine, doesn't want an ambulance."; gold["ems"] = "no"
        else: body += " Requesting EMS."; gold["ems"] = "yes"
    elif kind == "medical_emergency":
        body = f" I've got a passenger {rng.choice(['unresponsive in the back', 'having a seizure', 'saying he has chest pains', 'who fainted'])} at {spoken_loc}. Need EMS right away."
        gold.update(ems="yes", injuries="unknown")
        if rng.random() < 0.3: body += " Police too, crowd is getting rowdy."; gold["police"] = "yes"
    elif kind == "disturbance_or_assault":
        what = rng.choice(["two guys fighting in the back", "a passenger threatening me over the fare", "a man spat on me", "a group harassing riders"])
        body = f" {cap(what)}, at {spoken_loc}. Need police."
        gold["police"] = "yes"
        gold["injuries"] = "yes" if ("spat" in what or ("fighting" in what and rng.random() < 0.5)) else "no"
        if "fighting" in what and gold["injuries"] == "yes": body += " One of them is bleeding from the nose."
        if gold["injuries"] == "yes" and rng.random() < 0.5 and "spat" not in what: body += " Send EMS."; gold["ems"] = "yes"
    elif kind == "mechanical_failure":
        what = rng.choice(["check engine light and the bus is losing power", "flat on the rear driver side", "rear door won't close", "air pressure warning, I'm pulling over", "the kneeler is stuck down"])
        body = f" {cap(what)} at {spoken_loc}. Need a road call" + rng.choice([" and a change-off bus.", "."])
        if rng.random() < 0.5:
            d = rng.choice([10, 15, 20, 25, 30, 40]); body += f" Figure I'm down about {two(d)} minutes."; gold["delay_min"] = d
    elif kind == "blockage_or_detour":
        what = rng.choice(["a box truck is double parked and I can't get by", "the road is closed for a water main break", "there's a crash ahead blocking both lanes", "construction crew has the lane coned off"])
        body = f" {cap(what)} at {spoken_loc}."
        d = rng.choice([5, 10, 15, 20, None])
        if d: body += f" Looking at {two(d)} minutes late."; gold["delay_min"] = d
        if rng.random() < 0.5: body += " Requesting a detour."
    elif kind == "fire_or_smoke":
        body = f" Smoke coming from the engine compartment at {spoken_loc}. I've evacuated the bus. Need fire department."
        gold["ems"] = "unknown" if rng.random() < 0.0 else "no"
        if rng.random() < 0.4: body += " Everyone's off, nobody hurt."
    elif kind == "operator_request":
        what = rng.choice(["requesting a restroom break at the end of the line", "I'm running about ten late, can I short-turn", "need a relief, I'm not feeling well", "can you confirm my next trip time"])
        body = f" {cap(what)}."
        if "ten late" in what: gold["delay_min"] = 10
        spoken_loc = None; gold["location"] = None
    else:
        body = rng.choice([" Radio check.", " Just letting you know all clear, never mind that last call.", " Sorry control, wrong channel."])
        spoken_loc = None; gold["location"] = None
    # tricks
    if kind not in ("no_event",) and rng.random() < 0.12:
        wrong = rng.choice([r for r in ROUTES if r != route])
        hello = hello.replace(rt, say_route(wrong) + ", correction, " + rt) if rt in hello else hello
        route_line = route_line.replace(rt, say_route(wrong) + ", correction, " + rt) if rt in route_line else route_line
        tricks.append("route_correction")
    text = hello + route_line + body + rng.choice(["", " Over.", " Copy?", ""])
    if kind in ("operator_request", "no_event") and rng.random() < 0.5:
        gold["route"] = route if (rt in text) else None
    if rt not in text:
        gold["route"] = None
    return {"id": f"D{i:03d}", "text": text, "gold": gold, "tricks": tricks}


if __name__ == "__main__":
    calls = [call(i + 1) for i in range(240)]
    # Label correction (made after the first scored run, disclosed in evals/README.md): being spat on is an
    # assault but not an injury under this project's own definition ("assaulted with harm"). The generator
    # first labelled it as an injury. Applied after generation so the random stream, and every call's text, is unchanged.
    for c in calls:
        if "spat on me" in c["text"]:
            c["gold"]["injuries"] = "no"
    with open("data/calls_dev.jsonl", "w") as f:
        for c in calls:
            f.write(json.dumps(c) + "\n")
    from collections import Counter
    print(Counter(c["gold"]["event_type"] for c in calls))
    for c in calls[:6]:
        print(c["text"], "\n  ", c["gold"])
