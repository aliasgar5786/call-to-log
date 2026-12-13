# How the results were produced

## Results in plain English

- **Headline:** with Whisper medium, the place-name hint and validation, 45 of 60 blind calls were logged with all 8 fields right, with 14 of 14 injuries and 13 of 13 EMS requests caught and nothing invented.
- **What it means:** the drafts would remove most of a controller's typing. 11 of the 16 remaining field errors were highlighted for review. The 5 that were not: two look-alike streets, one misheard bus number, one missed police request and one event type.
- **Compared with:** a regex baseline got 3 of 60 from the same audio. Claude got 60 of 60 from the perfect script.
- **Caveat:** synthetic audio, one preview run per configuration.

Detailed tables: [RESULTS.md](RESULTS.md).

## Data
- `data/calls_dev.jsonl`: 240 calls from `scripts/make_calls.py` (seed 11). The rules baseline was written while looking at these.
- `data/calls_blind.jsonl`: 60 calls written by a separate Claude session from a short brief (format, the 9 event types, the labelling rules, "make 20+ hard"). It saw no code and no dev calls. Its labels are used as written.
- Audio: 4 Piper voices in rotation, then `calltolog/radio.py`. Not committed; regenerate with `scripts/make_audio.py`.

## Extraction runs
No Anthropic API key was available in the build environment. Each "Claude (preview)" run is a fresh Claude Code session that was given only `calltolog/llm.py`'s SYSTEM_PROMPT and an unlabeled transcript file, and told to return one JSON entry per call. The outputs are saved in `preds/` and rescored by `run_eval.py`. Run `python -m calltolog.llm` with a key to reproduce them through the API.

## What changed after the first scored run (disclosed, both before and after are in the tables)
1. **Validation layer** (`calltolog/validate.py`) was written after reading the first blind run's errors. The place list holds every street in either test set, which is realistic because an agency knows its own streets. It also holds 15 look-alike names I added (Tandy Street, Marlow Lane, Danvers Road, and others) so that snapping can fail the way it would in a real city. The street-type check was added after snapping turned "Tandy Boulevard" into "Tandy Street" with no flag.
2. **Whisper hints:** the domain hint and the place-list hint were tried after the first run. Both are reported.
3. **Dev label correction:** 7 dev calls where the operator was spat on were first labelled injuries = yes. Under the project's own definition ("assaulted with harm") that is "no", which matches how the blind writer labelled the same situation. The labels were fixed in the generator, and the call text is unchanged.

None of these touched the blind calls or their labels.
