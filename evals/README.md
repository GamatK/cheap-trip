# Test trips

24 trips that cover what people really ask: fly, drive, bus, one way, several cities, no destination, no budget, impossible budget, one part only, groups, kids, travelers under 21, other currencies, no web search, and follow-ups.

"Better" should be measured, not guessed. Run these before and after any change to the skill.

## Run

1. Install the skill and turn web search on.
2. For each trip in [trips.json](trips.json), paste the `prompt` into a new chat. If the skill asks questions, answer with the trip's `reply`. A trip that says "just pick" is not asked anything, so its `reply` goes unused.
3. Save the final reply as `answers/<id>.md` (e.g. `answers/road-trip.md`).
4. Score:

```bash
python3 evals/score.py answers
```

To run them with agents instead of by hand, give each agent one trip and the skill folder, tell it to act as the assistant with the skill installed, and have it save its answer and list every instruction that was unclear. `feeds.py` in this folder lets an agent call the Kiwi.com and trivago feeds from a shell.

## What the score checks

| Checked by the script | Checked by you (`look_for` in each trip) |
|---|---|
| Right kind of reply (plan, early stop, 3 places, questions) | Is the area a good pick? |
| Lines add up to the total | Is the price really low for those dates? |
| Budget cap respected, or the gap is stated | Did it miss a fee? |
| Max 3 options, every option linked | Do the links open the right page? |
| No filler ("Here's your trip", "Let me know") | Would you book it? |

A pass means the answer is well-formed and honest about what it could not price. It does not mean the prices are the lowest.

## Scorecard

| Date | Skill | How | Live tools | Run | Passed |
|---|---|---|---|---|---|
| 2026-12-04 | 0.10.0 | 7 agents reading the skill files | Kiwi and trivago feeds, web search, no browser | 11 | 9 |
| 2026-12-04 | 0.10.0 plus the fixes from the first run | 6 fresh agents | same | 6 | 6 |
| 2026-12-04 | 0.11.0 | 7 fresh agents, the trips never run before | same; one trip with no live tools on purpose | 7 | 6 |
| 2026-12-04 | 0.12.0 | 1 fresh agent, `hostel-budget` again | same | 1 | 1 |
| 2026-12-04 | 0.13.0 | 1 fresh agent, the new `no-budget` trip | same | 1 | 1 |

The answers are in [runs/](runs). Scores are as measured when each run finished.

**First run.** Failed: `car-city` (stopped early at 62% of the budget instead of planning) and `cheapest-not-slowest` (flew, correctly, but never mentioned the bus). Both led to rule changes. Passed: road-trip and its two follow-ups, multi-city, too-young, impossible-budget, and the three question-only chats.

**Second run.** All six passed: car-city again (now a full plan with a warning), kids, big-group, day-trip, hotel-only in euros, anywhere.

**Third run.** Failed: `fly-no-car`. The test expected a plan that fits; the answer was $206 over, because the only flight the feed showed was Frontier at $604 for two and no other site could be read. The answer said so and linked Google Flights. That expectation depended on live prices, so the test now checks the shape instead and leaves fit to the reader. Passed: shorthand, bus-or-train, hostel-budget, flexible-dates, no-live-prices (not one invented price), one-way.

The scorer passed `hostel-budget`, but the answer was poor: €162 over, with hostels only as a tip. The scorer checks shape and math, not judgment. Three guides disagreed on when a hostel room may be the stay; 0.12.0 has one rule, and the test now requires a hostel to appear.

**Fourth run.** `hostel-budget` on 0.12.0: €17 over instead of €162, with a guesthouse room as the stay and the hostels as tips marked "if the room is private", because the feed does not say dorm or private. Better, still not a plan that fits.

**Fifth run.** `no-budget`, added after a real traveler answered "I don't know my budget": asked once, took the answer, and built the lowest-priced plan found ($4,342 for five, hotel taxes and carry-on fees marked as not included).

**Every one of the 24 trips has now been run at least once.** Only `no-budget` has been run on the current version; the others were run on 0.10.0 to 0.12.0. Rules added later mean some early answers would no longer pass.

**What the runs showed beyond the score.** Without a browser, most travel sites return empty pages, so prices rested on the two feeds alone: stays came back "before taxes", beds and check-in ages often "ask", cars "check price". Answers were honest about it, but thinner than a run with a browser. Every tester also reported instructions that were unclear or contradicted each other; those reports drove versions 0.10.0 to 0.12.0. The flight feed often carried a single airline on a route, so some plans look dearer than a search in a browser would show.
