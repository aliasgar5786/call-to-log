"""The event-log entry a controller would otherwise type by hand."""
EVENT_TYPES = [
    "collision",               # vehicle struck or was struck by anything
    "passenger_injury",        # fall, door strike, injury on board or boarding
    "medical_emergency",       # illness on board, unresponsive person
    "disturbance_or_assault",  # fight, threats, assault on operator or passenger
    "mechanical_failure",      # breakdown, warning light, flat tire, door fault
    "blockage_or_detour",      # road blocked, double-parked, construction, detour
    "fire_or_smoke",           # smoke, burning smell, fire
    "operator_request",        # relief, restroom, schedule question, running late
    "no_event",                # radio check, all clear, wrong channel
]
FIELDS = ["event_type", "route", "vehicle", "location", "injuries", "police", "ems", "delay_min"]
# injuries / police / ems: "yes" | "no" | "unknown". route, vehicle, location: string or null. delay_min: int or null.
SAFETY_FIELDS = ["injuries", "police", "ems"]
