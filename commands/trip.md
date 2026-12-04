---
description: Plan a trip under one budget — flights or drive, stay, car, things to do
argument-hint: "[where] [dates] [people] [budget]  e.g. Miami Mar 12-15, 2 people, $500, from Chicago"
---

Plan this trip with the `cheap-trip` skill: $ARGUMENTS

- Nothing above after the colon: reply with exactly `Where, when, how many people, total budget? e.g. "Miami, Mar 12–15, 2 people, $500, from Chicago"` and stop.
- No destination ("anywhere"): use the skill's Anywhere mode.
- Otherwise ask for anything essential that is missing in one batch, then answer with the skill's summary layout (`references/output.md`): verdict line, sections with tables, total, ways to save.
