# Three-minute demo script

1. **The problem (30s).** "In a bus control center, every radio call gets typed into the event log by the same person who is answering the radio. Entries end up late, short and inconsistent."
2. **Play a clip (30s).** `samples/B22_radio.wav`: a fight on board, a bloody nose, police needed. Open `samples/review.html`: transcript, draft entry, injuries highlighted for review.
3. **The result (1 min).** README table. A regex baseline gets 3 of 60 fully right. Claude on the transcript gets 31. Adding the agency's street list as a hint for Whisper gets 44, and a bigger Whisper model plus validation gets 45, with every injury and every EMS request caught and nothing invented. On the perfect script Claude gets 60 of 60, so the remaining problem is hearing, not understanding.
4. **The honest part (1 min).** Look-alike street names ("Tansy" heard as "Tandy") still slip through, and synthetic audio is easier than a real radio. Next steps: cross-check location against the bus's GPS, and test on recorded human calls.

## Likely interview questions
- **Why not just use a bigger model?** It helped (word error rate 16% to 9.5%), but the street-list hint was free and gave the bigger jump in fully-correct entries. Start with what the agency already knows.
- **What would you never automate here?** Dispatching EMS or police. The tool drafts the log; a person decides and acts. Safety fields are always shown for review.
- **How would you pilot it?** Shadow mode for 4 weeks: drafts are made but not shown, then compared with what controllers typed. Measure field agreement, missed injuries and time per entry before anyone relies on it.
