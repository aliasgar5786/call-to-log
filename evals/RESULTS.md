# Call-to-Log results

## Results in plain English

- **Headline:** with Whisper medium, the place-name hint and validation, 45 of 60 blind calls were logged with all 8 fields right, with 14 of 14 injuries and 13 of 13 EMS requests caught and nothing invented.
- **What it means:** the drafts would remove most of a controller's typing. 11 of the 16 remaining field errors were highlighted for review. The 5 that were not: two look-alike streets, one misheard bus number, one missed police request and one event type.
- **Compared with:** a regex baseline got 3 of 60 from the same audio. Claude got 60 of 60 from the perfect script.
- **Caveat:** synthetic audio, one preview run per configuration.

---

## Blind holdout: 60 calls written by a separate session, 33 deliberately hard

Word error rate (Whisper small, CPU): clean audio, Whisper small: 6.4%; radio audio, Whisper small: 19.4%; radio audio, Whisper small + domain hint: 17.9%; radio audio, Whisper small + place-name hint: 16.1%; radio audio, Whisper medium + place-name hint: 9.5%

| Extractor, input | All 8 fields right | Event type | Route | Bus | Location | Injury recall | EMS recall | Police recall | Values invented | Field errors flagged uncertain | Keystrokes vs typing by hand |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Rules, reference text (no speech step) | 9/60 (15%, CI 8% to 26%) | 39/60 | 58/60 | 60/60 | 22/60 | 6/14 | 13/13 | 12/12 | 2 | n/a | 39% |
| Rules, clean audio, Whisper small | 5/60 (8%, CI 4% to 18%) | 36/60 | 52/60 | 56/60 | 17/60 | 6/14 | 13/13 | 12/12 | 2 | n/a | 43% |
| Rules, radio audio, Whisper small | 3/60 (5%, CI 2% to 14%) | 33/60 | 37/60 | 48/60 | 11/60 | 6/14 | 9/13 | 11/12 | 2 | n/a | 50% |
| Rules, radio audio, Whisper small + place-name hint | 2/60 (3%, CI 1% to 11%) | 31/60 | 33/60 | 52/60 | 16/60 | 6/14 | 9/13 | 11/12 | 2 | n/a | 48% |
| Rules + validation, radio audio, Whisper small + place-name hint | 3/60 (5%, CI 2% to 14%) | 31/60 | 33/60 | 52/60 | 18/60 | 6/14 | 9/13 | 11/12 | 2 | 9/137 | 48% |
| Claude (preview), reference text (no speech step) | 60/60 (100%, CI 94% to 100%) | 60/60 | 60/60 | 60/60 | 60/60 | 14/14 | 13/13 | 12/12 | 0 | 0/0 | 2% |
| Claude (preview), radio audio, Whisper small | 31/60 (52%, CI 39% to 64%) | 59/60 | 53/60 | 52/60 | 35/60 | 13/14 | 12/13 | 12/12 | 0 | 12/43 | 9% |
| Claude (preview) + validation, radio audio, Whisper small | 39/60 (65%, CI 52% to 76%) | 59/60 | 53/60 | 52/60 | 45/60 | 13/14 | 12/13 | 12/12 | 0 | 17/33 | 10% |
| Claude (preview), radio audio, Whisper small + place-name hint | 44/60 (73%, CI 61% to 83%) | 60/60 | 54/60 | 52/60 | 50/60 | 13/14 | 12/13 | 11/12 | 0 | 15/27 | 6% |
| Claude (preview) + validation, radio audio, Whisper small + place-name hint | 45/60 (75%, CI 63% to 84%) | 60/60 | 54/60 | 52/60 | 51/60 | 13/14 | 12/13 | 11/12 | 0 | 18/26 | 8% |
| Claude (preview), radio audio, Whisper medium + place-name hint | 44/60 (73%, CI 61% to 83%) | 59/60 | 57/60 | 58/60 | 50/60 | 14/14 | 13/13 | 11/12 | 0 | 7/17 | 4% |
| Claude (preview) + validation, radio audio, Whisper medium + place-name hint | 45/60 (75%, CI 63% to 84%) | 59/60 | 57/60 | 58/60 | 51/60 | 14/14 | 13/13 | 11/12 | 0 | 11/16 | 6% |

## Dev set: 240 template-generated calls (the rules baseline was written against these)

Word error rate (Whisper small, CPU): clean audio, Whisper small: 3.7%; radio audio, Whisper small: 15.8%

| Extractor, input | All 8 fields right | Event type | Route | Bus | Location | Injury recall | EMS recall | Police recall | Values invented | Field errors flagged uncertain | Keystrokes vs typing by hand |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Rules, reference text (no speech step) | 190/240 (79%, CI 74% to 84%) | 224/240 | 238/240 | 240/240 | 220/240 | 38/51 | 54/54 | 69/69 | 0 | n/a | 6% |
| Rules, clean audio, Whisper small | 143/240 (60%, CI 53% to 66%) | 223/240 | 213/240 | 226/240 | 204/240 | 38/51 | 47/54 | 69/69 | 0 | n/a | 8% |
| Rules, radio audio, Whisper small | 52/240 (22%, CI 17% to 27%) | 188/240 | 131/240 | 194/240 | 173/240 | 36/51 | 39/54 | 67/69 | 0 | n/a | 18% |
| Rules + validation, radio audio, Whisper small | 57/240 (24%, CI 19% to 30%) | 188/240 | 131/240 | 194/240 | 194/240 | 36/51 | 39/54 | 67/69 | 0 | 45/297 | 16% |
| Claude (preview), radio audio, Whisper small | 174/240 (72%, CI 67% to 78%) | 240/240 | 221/240 | 211/240 | 230/240 | 49/51 | 53/54 | 69/69 | 0 | 42/71 | 5% |
| Claude (preview) + validation, radio audio, Whisper small | 174/240 (72%, CI 67% to 78%) | 240/240 | 221/240 | 211/240 | 230/240 | 49/51 | 53/54 | 69/69 | 0 | 44/71 | 5% |
