# Test trips

22 trips that cover what people really ask: fly, drive, bus, one way, several cities, no destination, impossible budget, one part only, groups, kids, travelers under 21, other currencies, no web search, and follow-ups.

"Better" should be measured, not guessed. Run these before and after any change to the skill.

## Run

1. Install the skill and turn web search on.
2. For each trip in [trips.json](trips.json), paste the `prompt` into a new chat.
3. Save the reply as `answers/<id>.md` (e.g. `answers/road-trip.md`).
4. Score:

```bash
python3 evals/score.py answers
```

## What the score checks

| Checked by the script | Checked by you (`look_for` in each trip) |
|---|---|
| Right kind of reply (plan, early stop, 3 places, questions) | Is the area a good pick? |
| Lines add up to the total | Is the price really low for those dates? |
| Budget cap respected, or the gap is stated | Did it miss a fee? |
| Max 3 options, every option linked | Do the links open the right page? |
| No filler ("Here's your trip", "Let me know") | Would you book it? |

## Scorecard

No full run has been recorded yet. Add yours here: date, where you ran it, and the last line `score.py` printed.

| Date | Where | Web search | Result |
|---|---|---|---|
| | | | |
