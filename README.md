# Call-to-Log: bus radio calls into a draft event log

## Results in plain English

- **Headline:** from noisy radio audio, the pipeline drafted the complete log entry (all 8 fields) correctly for **45 of 60** hard, blind-written calls, caught **every injury (14 of 14)** and **every EMS request (13 of 13)**, and never filled in a value the operator did not say.
- **What it means:** a controller would type about **6%** of the characters they type today. They would mostly accept drafts and fix the fields highlighted as uncertain, instead of typing every call while also working the radio.
- **Compared with:** a keyword-and-regex baseline got **3 of 60** entries fully right from the same audio. The same AI extractor given a perfect transcript got **60 of 60**, so the weak link is hearing the radio, not understanding it.
- **Caveat:** the audio is synthetic (open text-to-speech voices plus simulated radio noise), and the Claude runs are a preview run in Claude Code, not through the API. Real radio is harder.

**What it does:** a controller at a bus control center types every radio call into the event log while still handling the radio. Call-to-Log listens to the call, transcribes it locally, and drafts the log entry: event type, route, bus number, location, injuries, police, EMS and delay. Every field it is unsure of is marked for review, and the controller accepts, edits or rejects the draft.

Built on synthetic calls for a fictional agency ("Bayline Transit") with fictional streets. It uses no real radio traffic and no agency data. I worked in bus operations at the MBTA, and the problem comes from that work; this project is independent and built only on synthetic data.

```
radio clip -> Whisper (local, CPU, with the agency's place list as a hint)
           -> Claude: transcript -> JSON entry, "never guess, flag what you are unsure of"
           -> validation: snap to known place names, reject bus numbers outside the fleet
           -> review screen: accept / edit / reject
```

Listen: [samples/](samples) has six radio clips with the transcript and the draft each produced ([review page](samples/review.html)).

## Results

The main test is a **blind holdout**: 60 calls written by a separate session that never saw the code. They were written the way operators talk ("eighteen oh seven on the one seventeen", "forty, correction, forty-one"), and 33 are deliberately hard: injuries mentioned in passing, EMS refused, alarming calls that are cancelled. Each call was spoken by one of 4 open voices, then degraded to sound like a bus radio (8 kHz, band-limited, compressed, static at 4 to 14 dB, dropouts, clipped first syllables).

| Pipeline (blind set, radio audio) | Word error rate | All 8 fields right | Route | Bus | Location | Injury recall | Values invented | Keystrokes vs typing |
|---|---|---|---|---|---|---|---|---|
| Rules on the transcript (baseline) | 19.4% | 3/60 | 37/60 | 48/60 | 11/60 | 6/14 | 2 | 50% |
| Claude on the transcript | 19.4% | 31/60 | 53/60 | 52/60 | 35/60 | 13/14 | 0 | 9% |
| + place list as a Whisper hint, + validation | 16.1% | 45/60 | 54/60 | 52/60 | 51/60 | 13/14 | 0 | 8% |
| **+ Whisper medium instead of small** | **9.5%** | **45/60** | **57/60** | **58/60** | **51/60** | **14/14** | **0** | **6%** |
| Claude on the perfect script (no speech step) | 0% | 60/60 | 60/60 | 60/60 | 60/60 | 14/14 | 0 | 2% |

Full tables, including the 240-call dev set, clean audio, EMS and police recall, and how many errors were flagged: [evals/RESULTS.md](evals/RESULTS.md). How the numbers were produced, and what changed after the first run: [evals/README.md](evals/README.md).

**What I learned**

1. **Hearing is the bottleneck, not understanding.** The extractor is perfect on a clean script and loses half its fully-correct entries on radio audio. Effort belongs in the speech step.
2. **The cheapest fix was the agency's own street list.** Passing the place names to Whisper as a vocabulary hint raised correctly heard place names from 47 to 75 of 87 and moved fully-correct entries from 31 to 44 of 60, with no model change.
3. **Look-alike names are the remaining risk.** "Tansy Boulevard" heard as "Tandy" matches a real "Tandy Street". The validator now checks the street type (Boulevard vs Street) and flags the mismatch instead of silently snapping, but 2 wrong locations still pass unflagged. A real deployment should cross-check the bus's GPS position.
4. **Templates flatter rules.** The rules baseline got 79% fully right on the template-generated dev set it was written against, and 15% on blind-written calls, even with a perfect transcript.

## Run it

```bash
pip install -r requirements.txt
python evals/run_eval.py          # rescores every saved run, writes evals/RESULTS.md
pytest -q                         # 17 tests

# regenerate audio and transcripts (downloads Piper voices and Whisper weights from Hugging Face)
python scripts/make_calls.py                                         # 240 template dev calls
python scripts/make_audio.py data/calls_blind.jsonl data/audio/blind VOICE_DIR
python -m calltolog.transcribe data/audio/blind out.jsonl --kind radio --prompt --places config/bayline_places.txt --model medium
ANTHROPIC_API_KEY=... python -m calltolog.llm out.jsonl preds.json   # extraction through the API
python -m calltolog.review data/calls_blind.jsonl out.jsonl preds.json data/audio/blind review.html
```

## Layout

```
calltolog/radio.py       clean speech -> bus-radio audio
calltolog/transcribe.py  faster-whisper, local CPU, optional place-list hint
calltolog/llm.py         extraction prompt ("never guess; flag what you are unsure of")
calltolog/rules.py       keyword/regex baseline
calltolog/validate.py    snap to known places (street type must match), fleet-range check
calltolog/score.py       field accuracy, safety recall, invented values, word error rate
calltolog/effort.py      keystroke proxy for controller effort
calltolog/review.py      static review screen
data/                    calls (dev + blind) with gold entries, transcripts
evals/                   scoring script, saved predictions, results
samples/                 six radio clips (CC0 voice) and a review page
```

## Limits

- Synthetic speech, even degraded, is cleaner than a real bus radio with engine noise, accents and crosstalk. The next test is recorded human calls.
- One preview run per configuration, through Claude Code sessions that saw only the prompt and the transcripts. Runs through the API with repeats are next.
- The blind calls were written by a Claude session, and the extractor is Claude, so they may share conventions. The 60/60 on the perfect script is partly that.
- The keystroke figure is a proxy (characters to type versus characters to correct), not a timed test with controllers.
- A real deployment needs union, privacy and records-retention review before radio audio is processed.

## License

MIT. Voice samples use the Piper "joe" voice (CC0). Other voices used to generate the test audio have their own licenses, so that audio is regenerated by script rather than committed.
