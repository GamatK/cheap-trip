# Intake

Goal: ask everything that changes the plan once, in one batch, then search. Read what they already said first and never ask for it again.

## Required fields

| Field | Default if not said | Ask? |
|---|---|---|
| Destination | none | Yes, always |
| Origin | `home` from `scripts/prefs.py show`, then the user's known city (memory, earlier messages). Else none | Yes, if unknown and transport is not `none` |
| Dates / nights | Have nights, no dates: cheapest window in the next 4-8 weeks. Have neither: none | Yes, if neither is given |
| People | none | Yes, always. Never assume the group size |
| Budget | none | Yes, always. Never invent a budget. "I don't know", "not sure" or "as cheap as possible" is an answer: do not ask again, and use "No budget" in `output.md` |
| Budget scope | **Total for the whole group**; the budget question says so | No. An unclear amount is taken as the total and listed on the `Assumed:` line |

Budget is a hard cap on everything: transport, stay, car, activities, getting around, taxes, fees.
Food comes out of what is left; the answer shows that amount (`left for food`). User says the budget excludes food -> run `budget.py` with `--food no`.
"Per person" -> multiply by people and work with the total.

## Optional fields

| Field | Default | Ask? |
|---|---|---|
| Fly or drive | none when the drive is under ~10 h one way; over that, fly | Yes, when the drive is under ~10 h. "Cheapest" means price both |
| Hotel or Airbnb | none | Yes, always |
| Own car | none | Yes, whenever driving is possible (they did not say fly only): do they have a car of their own to drive there? Never assume either way |
| Car at the destination | none | Yes, when they may fly: rent one there, stay walkable, or decide for them |
| Stay location | none | Yes, always |
| Interests | Top free + cheapest well-rated activities | No |
| Kids | None. If present, need ages (fares, room occupancy) | Ages only, if kids mentioned |
| Bags | none | Yes, always when flying: personal item only, carry-on, or checked bag. Price the fare with that bag for every traveler |
| Flight stops | none | Yes, always when flying: nonstop only or stops OK, and how many |
| Longest layover | none | Yes, when stops are OK |
| Cabin | Economy | No |
| Currency | Saved `currency`, else the user's currency (from their budget symbol / locale). Pass it to `links.py --currency` | No |

## Fast paths

| User sends | Do |
|---|---|
| Nothing usable ("plan a trip", bare `/trip`) | Send the whole question batch at once, starting with where, when, leaving from and budget. Never a short first question followed by a second round |
| Shorthand: `LAX → SAN, Jan 15-17, 2p, $500, drive, hotel, no car` | Parse it all; ask only the rule-2 items it leaves out, in one batch |
| No destination: "anywhere", "somewhere warm", "where can I go for $400" | Anywhere mode (`SKILL.md`): `links.py explore`, show 3 places |
| One part only: "just flights", "only a hotel" | Skip the rest; same format |
| "remember I fly from DEN, 2 of us, hotels, no car" / "my defaults: ..." | `scripts/prefs.py set home=DEN people=2 lodging=hotel car=no`. Reply `Saved: ...` in one line |
| Saved defaults exist | Use them instead of asking. What the user types now always wins |

## What the ages are for

| Used for | Rule |
|---|---|
| Hotel check-in | Many hotels require the person checking in to be 18, 21 or even 25. Read each listing's policy; drop stays the oldest traveler is too young for (`lodging.md`) |
| Rental car | Priced for the oldest traveler as the driver; under 25 pays a young-driver fee, under 21 often cannot rent (`cars.md`) |
| Things to do | Bars and many music venues are 21+ in the USA (18+ in much of the world); tours have minimum ages. Check against the youngest traveler (`activities.md`) |
| Flights and rooms | Under 18: child fares and room occupancy rules. A traveler under 18 with no adult: say that most hotels and airlines have unaccompanied-minor rules, and stop to ask |

## Two different car questions

| Question | It decides |
|---|---|
| Own car for the drive? | How a drive is priced. **Yes**: gas, tolls and parking only, never a rental. **No**: a drive needs a rental for the whole trip, so price it with every fee for the driver's age, and compare with flying |
| Rent a car where you land? | Only matters when they fly. **Only if the place needs one**: you decide per destination and say why in one line (parks and spread-out places need one; dense cities do not) |

"Rent a car? Yes" never turns a drive in their own car into a rental.

## "Cheapest" is not "slowest"

Time on the road is part of the price. When they say cheapest (or leave it to you):

| Travel time, one way | Trip of 3 nights or fewer | Longer trips |
|---|---|---|
| Up to ~6 h by bus, train or car | Fine as the plan | Fine as the plan |
| Over ~6 h | The plan is the cheapest option under ~6 h door to door (usually a flight) **if it fits the budget with the food floor**. The long ride goes in Ways to save with its saving and its hours: `saves $336 · 10 h each way` | Fine as the plan if it saves $100 or more; say the hours |

Only pick the long ride as the plan when nothing faster fits, or they asked for bus, train or driving by name.

## A must-ask question went unanswered

They answered the batch but skipped one. Do not ask again. A skipped budget means the "No budget" layout (`output.md`). Take the cautious default (no car of their own; ages unknown means check every age rule and say so), put it on the `Assumed:` line, and price the other answer too: it goes in Ways to save if it saves $100 or more, else on the Also checked line. Example: `**If you have a car, drive it** — saves $260 · ~$120 gas · 7 h 15 m each way`.

## Explicit answers are binding

What the traveler answered is never changed to make the plan fit: a car they asked for, hotel vs Airbnb, nonstop only, their area, their dates. Build the plan with their answers. If that breaks the budget, the verdict says so and the first Ways to save bullet is the change that fixes it. "Not sure" is not an answer: decide for them and say why in one line.

## Rules

1. Parse the first message completely before asking anything. Use earlier conversation and memory too.
2. Always ask these when the user has not said them and they are not saved in `prefs.py`: **how many people, budget, the ages of the oldest and youngest traveler, hotel or Airbnb, where to stay**. Ask **whether they have their own car** only when driving there is possible, and **whether to rent a car where they land** only when they may fly. When they may fly, also ask **stops, longest layover and bags**. Never fill any of these with a guess. Everything else: default silently.
3. ONE batch, up to 14 questions, numbered, in this order: where, when, leaving from, budget, people, ages, getting there, own car, flight stops, layover, bags, hotel or Airbnb, where to stay, car where you land. Skip the ones already answered. Each answerable with one tap or one word. Always show the options. End with one example reply line. If the question tool cannot hold them all, send them as one plain numbered list instead; never two rounds.
4. Use the `AskUserQuestion` tool if available. Otherwise a short numbered list, options inline.
5. Never ask the same thing twice. Never ask a follow-up round; unanswered -> default.
6. "Just pick" / "whatever" / "surprise me" -> use defaults for everything, ask nothing.
7. "Just pick" is the only thing that lets you skip the rule-2 questions. What they did say still stands; defaults fill only the gaps: 1 adult; hotel or Airbnb, whichever costs less with fees (a hostel private room when the budget is too small for either, `lodging.md` section 1); no car of their own; no rental where transit works; everyone 25 or older; a safe area within 30 min of the sights at the lowest price found; up to 1 stop with a layover under 4 h; and the bag the lowest fare includes, usually a personal item. List the ones you used on the `Assumed:` line, and say what a carry-on adds when a page shows it.
8. Show assumptions in one line at the top of the answer, e.g. `Assumed: 2 adults, total budget, no car.`
9. Flying + no car -> stay must be walkable / transit-rich. See `where-to-stay.md`.
10. No preamble, no "Great choice!". Questions only.

## Building the batch

| Situation | Do |
|---|---|
| The way there is still open | Ask the flight questions anyway, worded "If you fly: ...". Skip them only when flying is ruled out (they said drive, bus or train, or "don't want to fly") |
| Origin not known yet, or no live map to read the drive time | The drive time cannot be known: ask how they want to get there and whether they have a car |
| They wrote "no car" and nothing more | It answers both car questions: no car of their own, and no rental. Ask neither |
| They said "drive" and ruled out a rental ("drive, no car rental") | They drive their own car. Ask neither car question |
| They ruled out a rental but have not said how they travel | The own-car options are just `Yes / No` |
| One traveler | Ask "Your age?", and write `1 person` in the title |
| The city's visitor area has its own name | Use it in place of `Downtown` in the where-to-stay options (Las Vegas: `The Strip`, where Downtown means Fremont Street) |
| They said they are flying, gave flight details (stops, bags, an airline), or the drive is over ~10 h or impossible | The way there is settled as flying. Do not ask how they want to get there or about their own car, and drop the "If you fly:" opening |
| "A then B" | The order is fixed. Ask about the order only when cities come with none ("A and B") |
| Day trip, or they already have a place to stay | No hotel-or-Airbnb question and no where-to-stay question |
| Part of a question is already answered | Ask only the missing part. Kids' ages given: "Age of the oldest traveler?". They said they fly: drop the "If you fly:" opening |
| One part only (just a hotel, just flights) | Ask only what that part needs: a hotel needs ages and area; flights need stops, layover and bags |
| Anywhere mode | Ask the batch first, since fares depend on stops and bags, but leave "Where to stay?" until a place is picked |
| "Near the beach", "near the parks", in a place with several | Take the best-known one and say so on the `Assumed:` line |
| An option makes no sense for this trip | Leave it out: no "Fly" for a place under ~3 h by road, no "Drive" across an ocean |
| Free-text question (where, when, leaving from, budget, ages) | No options to show; the example reply line shows the shape |
| Example reply line | The last line. One made-up answer per question, in order: `Example reply: 1 Nashville, 2 Jan 15–18, 3 Chicago, 4 $1,500, 5 3, 6 26 and 19, ...` |
| A place name or date is ambiguous | Do not spend a question on it. Take the best-known place of that name and the next time those dates occur, and say so on the `Assumed:` line |
| Budget given with no "total" or "each", 2+ people | Treat it as the total for the group and say so on the `Assumed:` line |

## Check the budget before asking the rest

Origin, destination, dates, people and budget are all known, and a live tool is available: look up the lowest fare or ride of any kind first (any stops, smallest bag). If that alone is over ~80% of the budget, no answer to the other questions can save the plan: skip the batch and send the fail-fast answer (`output.md`). Otherwise send the batch as usual.

- They said how they travel: look up only that way. Driving their own car is distance × gas (`drive.md`), which rarely gets near 80%.
- An undated "from $X" fare on an operator's page is enough for this check. It is never a price for the plan.
- Nothing readable in one or two tries: skip the check and send the batch.

## Question wording (use verbatim)

| When | Question | Options |
|---|---|---|
| No destination | Where to? | free text / Anywhere cheap (and any places to skip, e.g. already been) |
| No origin | Leaving from? | free text |
| No dates, or no nights | When, and how many nights? | Specific dates / Cheapest dates next month / Flexible weekend |
| No budget | Total budget for the whole group? | free text / Not sure, find the lowest price |
| People not said | How many people? | 1 / 2 / 3 / 4+ |
| Scope ambiguous | Is that total or per person? | Total / Per person |
| Always | Ages? Oldest and youngest traveler | free text, e.g. `26 and 19` |
| Drive is possible | How do you want to get there? | Fly / Drive / Bus or train / Cheapest that doesn't eat the trip |
| Drive is possible | Do you have your own car for the drive? | Yes, my own car / No, I would rent one |
| They may fly | If you fly: stops? | Nonstop only / 1 stop OK / 2+ stops OK |
| They may fly | If you fly with a stop: longest layover? | 2 h / 4 h / 6 h / Any |
| They may fly | If you fly: bags, per person? | Personal item only / Carry-on / Checked bag |
| Several cities named | Nights in each city? Fixed order, or cheapest order? | free text / Fixed / Cheapest order |
| A date but no return and no nights | One way or round trip? | One way / Round trip |
| Not said | Hotel or Airbnb? | Hotel / Airbnb / Cheapest |
| Not said | Where to stay? | Downtown / Near the sights / Cheapest |
| They may fly | Rent a car where you land? | Yes / No, keep me walkable / Only if the place needs one |
| Kids mentioned, no ages | Kids' ages? | free text |

Fallback format when no question tool:

```
1. How do you want to get there? Fly / Drive / Bus or train / Cheapest that doesn't eat the trip
2. Do you have your own car for the drive? Yes, my own car / No, I would rent one
3. Where to stay? Downtown / Near the sights / Cheapest
4. Rent a car where you land? Yes / No, keep me walkable / Only if the place needs one

Example reply: `1 cheapest, 2 yes, 3 downtown, 4 only if needed`
```

Accept answers with or without the numbers: `drive, yes, cheapest, no`.

## Edge cases

| Case | Do |
|---|---|
| Flexible dates | Search the cheapest window (midweek, off-peak). Show the dates picked. Don't ask |
| Only a month given | Pick the cheapest matching stretch in that month, judged on the way there plus the stay together. Compare its weekends with one flex-days flight search, or one search per weekend (4 at most), then price the stay for the best two. A "long weekend" is 3 nights, Thu–Sun or Fri–Mon |
| One-way | Price one-way transport; nights from the user, else ask "How many nights?". Layout: "One-way trips" in `output.md` |
| Day trip (0 nights) | Skip lodging. `--nights 0` |
| Already there / has transport | `transport: none`; skip origin |
| International | On the `Note:` line: `check passport validity + visa/entry rules` (it may share that line with one other item, joined by ` · `). Show prices in the user's currency; note the local currency once if the source price was converted |
| Group of 5+ | Airbnb/whole home or 2 rooms. Check vehicle seats (minivan / 2 cars). Flights: price per seat x people |
| Kids | Count seats for age 2+. Check room max occupancy |
| Multi-city | Ask nights per city and whether the order is fixed. One shared budget. Layout: "Multi-city" in `output.md`; pricing: `flights.md` |
| Budget obviously too low | One rule, in `output.md`: "Fail fast" when the way there alone is over ~80% of the budget, otherwise build the plan and let the verdict warn ("Over budget") |
| No live prices at all | Do not judge the budget or quote a minimum. Every cell is `check price` with its link ("No live price" in `output.md`) |
| Budget in another currency | Keep the user's currency throughout |
| Vague destination ("somewhere warm") | Anywhere mode: `links.py explore --from ORIGIN`, 3 cheapest-to-reach candidates that match |
| Dates in the past / impossible | Assume next occurrence; state it |

## Trip brief (fill internally before searching; never show unless asked)

```json
{
  "origin": "Chicago, IL",
  "destination": "Nashville, TN",
  "depart": "2027-03-12",
  "return": "2027-03-15",
  "nights": 3,
  "flexible_dates": false,
  "one_way": false,
  "people": {"adults": 2, "kids_ages": []},
  "budget": {"total": 500, "currency": "USD", "as_given": "total", "includes_food": true},
  "transport": "fly | drive | bus_train | none | compare",
  "flight": {"max_stops": 1, "max_layover_hours": 4},
  "lodging": "hotel | airbnb | cheapest",
  "own_car": "yes | no",
  "car": "yes | no | if_needed",
  "ages": {"oldest": 26, "youngest": 19},
  "trip_type": "round_trip | one_way | multi_city",
  "legs": [{"city": "New York, NY", "nights": 3}, {"city": "Boston, MA", "nights": 3}],
  "stay_area": "downtown | near_sights | cheapest",
  "walkable_required": true,
  "interests": [],
  "bags": "personal | carry_on | checked",
  "international": false,
  "assumed": ["people", "budget_scope", "car"]
}
```

- `nights` = return - depart. `budget.total` is always the group total.
- `walkable_required` = true when `transport: fly` and `car: no`.
- `assumed` lists every field that came from a default; print it as the `Assumed:` line.
- Next: `scripts/budget.py --total <total> --people <n> --nights <n> --transport <fly|drive|none> --car <yes|no>`
  (for `compare`, run it once per mode), then the per-category references.
