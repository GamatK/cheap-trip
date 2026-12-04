---
description: Plan a trip under one budget — flights or drive, stay, car, things to do
argument-hint: "[where] [dates] [people] [budget]  e.g. Miami Mar 12-15, 2 people, $500, from Chicago"
---

Plan this trip with the `cheap-trip` skill: $ARGUMENTS

- Nothing above after the colon: send the skill's whole question batch at once (where, when, leaving from, budget, people, then the rest), and stop.
- No destination ("anywhere"): use the skill's Anywhere mode.
- Otherwise ask for anything essential that is missing in one batch, then answer with the skill's summary layout (`references/output.md`): verdict line, sections with tables, total, ways to save.
