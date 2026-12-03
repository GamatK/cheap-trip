# Intake

Goal: get to searching fast. Parse first, assume defaults, ask at most once.

## Required fields

| Field | Default if not said | Ask? |
|---|---|---|
| Destination | none | Yes, always |
| Origin | `home` from `scripts/prefs.py show`, then the user's known city (memory, earlier messages). Else none | Yes, if unknown and transport is not `none` |
| Dates / nights | Have nights, no dates: cheapest window in the next 4-8 weeks. Have neither: none | Yes, if neither is given |
| People | none | Yes, always. Never assume the group size |
| Budget | none | Yes, always. Never invent a budget |
| Budget scope | **Total for the whole group** | Only if people >= 2 and wording is ambiguous ("$500 each?") |

Budget is a hard cap on everything: transport, stay, car, activities, getting around, taxes, fees.
Food comes out of what is left; the answer shows that amount (`left for food`). User says the budget excludes food -> run `budget.py` with `--food no`.
"Per person" -> multiply by people and work with the total.

## Optional fields

| Field | Default | Ask? |
|---|---|---|
| Fly or drive | Drive if <= 5 h (~300 mi / 480 km) one way, else fly. Check both when 5-8 h | Only when 5-8 h, or flying 3+ people on a route drivable in a day |
| Hotel or Airbnb | none | Yes, always |
| Car | Driving there: own car, no question. Otherwise none | Yes, always when not driving there |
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
| Nothing usable ("plan a trip", bare `/trip`) | Reply with exactly: `Where, when, how many people, total budget? e.g. "Miami, Mar 12–15, 2 people, $500, from Chicago"` |
| Shorthand: `PHX → SAN, Jan 15-17, 2p, $500, drive, hotel, no car` | Parse it all; ask nothing |
| No destination: "anywhere", "somewhere warm", "where can I go for $400" | Anywhere mode (`SKILL.md`): `links.py explore`, show 3 places |
| One part only: "just flights", "only a hotel" | Skip the rest; same format |
| "remember I fly from PHX, 2 of us, hotels, no car" / "my defaults: ..." | `scripts/prefs.py set home=PHX people=2 lodging=hotel car=no`. Reply `Saved: ...` in one line |
| Saved defaults exist | Use them instead of asking. What the user types now always wins |

## Rules

1. Parse the first message completely before asking anything. Use earlier conversation and memory too.
2. Always ask these when the user has not said them and they are not saved in `prefs.py`: **how many people, budget, hotel or Airbnb, rent a car, where to stay**; plus fly or drive when the drive is under ~10 h; plus, when flying, **nonstop or stops**, **longest layover** and **bags**; plus, when renting a car, the **age of the oldest person who can drive**. Never fill them with a guess. Everything else: default silently.
3. ONE batch, up to 10 questions. Each answerable with one tap or one word. Always show the options. If the question tool cannot hold them all, send them as one plain numbered list instead; never two rounds.
4. Use the `AskUserQuestion` tool if available. Otherwise a short numbered list, options inline.
5. Never ask the same thing twice. Never ask a follow-up round; unanswered -> default.
6. "Just pick" / "whatever" / "surprise me" -> use defaults for everything, ask nothing.
7. "Just pick" is the only thing that lets you skip the rule-2 questions. Then use: 1 adult, cheapest of hotel/Airbnb with fees, no car where transit works, cheapest safe area within 30 min of the sights, up to 1 stop with a layover under 4 h, a carry-on each, and list them on the `Assumed:` line.
8. Show assumptions in one line at the top of the answer, e.g. `Assumed: 2 adults, total budget, no car.`
9. Flying + no car -> stay must be walkable / transit-rich. See `where-to-stay.md`.
10. No preamble, no "Great choice!". Questions only.

## Question wording (use verbatim)

| When | Question | Options |
|---|---|---|
| No destination | Where to? | free text / Anywhere cheap |
| No origin | Leaving from? | free text |
| No dates | When? | Specific dates / Cheapest dates next month / Flexible weekend |
| No budget | Total budget? | free text |
| People not said | How many people? | 1 / 2 / 3 / 4+ |
| Scope ambiguous | Is that total or per person? | Total / Per person |
| 5-8 h drive | Fly or drive? | Fly / Drive / Cheapest |
| Flying, not said | Flight stops? | Nonstop only / 1 stop OK / 2+ stops OK |
| Stops OK | Longest layover? | 2 h / 4 h / 6 h / Any |
| Flying, not said | Bags, per person? | Personal item only / Carry-on / Checked bag |
| Renting a car | Age of the oldest driver? | Under 21 / 21–24 / 25 or older |
| Not said | Hotel or Airbnb? | Hotel / Airbnb / Cheapest |
| Not said | Where to stay? | Downtown / Near the sights / Cheapest |
| Not said, not driving there | Rent a car? | Yes / No — keep me walkable |
| Kids mentioned, no ages | Kids' ages? | free text |

Fallback format when no question tool:

```
1. Fly or drive? Fly / Drive / Cheapest
2. Where to stay? Downtown / Near the sights / Cheapest
3. Rent a car? Yes / No — keep me walkable
```

Accept answers like `1 drive, 2 cheapest, 3 no` or `drive, cheapest, no`.

## Edge cases

| Case | Do |
|---|---|
| Flexible dates | Search the cheapest window (midweek, off-peak). Show the dates picked. Don't ask |
| Only a month given | Pick the cheapest matching stretch in that month |
| One-way | Price one-way transport; nights from the user, else ask "How many nights?" |
| Day trip (0 nights) | Skip lodging. `--nights 0` |
| Already there / has transport | `transport: none`; skip origin |
| International | One line: `Check passport validity + visa/entry rules.` Show prices in the user's currency; note the local currency once if the source price was converted |
| Group of 5+ | Airbnb/whole home or 2 rooms. Check vehicle seats (minivan / 2 cars). Flights: price per seat x people |
| Kids | Count seats for age 2+. Check room max occupancy |
| Multi-city | One brief per leg, one shared budget |
| Budget obviously too low | Don't refuse. Search anyway, then one line: `$500 won't cover it. Cheapest found: ~$740.` Then show that plan and the biggest cut available (drive instead of fly, fewer nights, closer city, other dates) |
| Too low, no live prices | Don't quote a minimum. Say `Likely tight — check price` and give links |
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
  "transport": "fly | drive | none | compare",
  "flight": {"max_stops": 1, "max_layover_hours": 4},
  "lodging": "hotel | airbnb | cheapest",
  "car": "yes | no",
  "driver_age": "under_21 | 21_24 | 25_plus",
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
