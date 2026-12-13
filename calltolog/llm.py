"""LLM extractor: transcript -> event-log entry, with a rule that it never fills a field the call did not say.

Uses the Anthropic API when ANTHROPIC_API_KEY is set:  python -m calltolog.llm TRANSCRIPTS.jsonl OUT.json
The saved preview predictions in evals/preds/ were produced by Claude Code sessions given exactly SYSTEM_PROMPT
and the transcripts (no API key in the build environment); see evals/README.md.
"""
import json
import os
import sys

from .schema import EVENT_TYPES

SYSTEM_PROMPT = f"""You turn a transcribed bus radio call (operator to control center) into a draft event-log entry.
The transcript comes from speech recognition on noisy radio audio, so words may be misheard; numbers may appear as
digits or words. Return only JSON with exactly these keys:

event_type: one of {EVENT_TYPES}
route: route as said, canonical ("28", "117", "SL3", "X9"), or null if not said. If the operator corrects
  themselves ("forty, correction, forty-one"), use the corrected value.
vehicle: the 4-digit bus number, or null if not said. Apply corrections the same way.
location: where the event is, as "Street A and Street B" or one street or place, or null if not said. If two
  places are mentioned, use where the bus or the event is now.
injuries: "yes" if anyone is hurt, struck, fell, or was assaulted with harm; "no" if the call says nobody is hurt or
  nothing suggests harm; "unknown" for a medical condition or when it is unclear.
police: "yes" if police are requested or said to be needed, else "no".
ems: "yes" if EMS or an ambulance is requested, else "no". Refused EMS is "no".
delay_min: integer minutes if the operator states a delay ("half hour" = 30), else null.
uncertain: list of keys you are unsure of because the transcript looks misheard or garbled.

Never guess. If a value was not said, it is null. A wrong route or bus number sends a supervisor to the wrong place,
and a missed injury is the most costly error, so when an injury might be mentioned, flag "injuries" as uncertain."""


def extract_api(transcript: str, model: str = "claude-sonnet-5-5") -> dict:
    import anthropic
    client = anthropic.Anthropic()
    msg = client.messages.create(model=model, max_tokens=400, system=SYSTEM_PROMPT,
                                 messages=[{"role": "user", "content": transcript}])
    text = msg.content[0].text
    return json.loads(text[text.find("{"): text.rfind("}") + 1])


if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY to run the API extractor.")
    rows = [json.loads(l) for l in open(sys.argv[1])]
    json.dump({r["id"]: extract_api(r["text"]) for r in rows}, open(sys.argv[2], "w"), indent=1)
