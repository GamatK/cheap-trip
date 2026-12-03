# Intake

Goal: get to searching fast. Parse first, assume defaults, ask at most once.

## Required fields

| Field | Default if not said | Ask? |
|---|---|---|
| Destination | none | Yes, always |
| Origin | `home` from `scripts/prefs.py show`, then the user's known city (memory, earlier messages). Else none | Yes, if unknown and transport is not `none` |
| Dates / nights | Have nights, no dates: cheapest window in the next 4-8 weeks. Have neither: none | Yes, if neither is given |
| People | 1 adult | No. State the assumption |
| Budget | none | Yes, always. Never invent a budget |
| Budget scope | **Total for the whole group** | Only if people >= 2 and wording is ambiguous ("$500 each?") |

Budget is a hard cap on everything: transport, stay, car, activities, getting around, taxes, fees.
Food comes out of what is left; the answer shows that amount (`left for food`). User says the budget excludes food -> run `budget.py` with `--food no`.
"Per person" -> multiply by people and work with the total.

## Optional fields

| Field | Default | Ask? |
|---|---|---|
| Fly or drive | Drive if <= 5 h (~300 mi / 480 km) one way, else fly. Check both when 5-8 h | Only when 5-8 h, or flying 3+ people on a route drivable in a day |
| Hotel or Airbnb | Whichever is cheaper per night with fees. 1-2 people: hotel first. 5+: Airbnb first | Only if both are within ~10% |
| Car | No car if flying to a walkable/transit city. Yes if the destination needs one (parks, rural, sprawl). Driving: own car | Only if it changes where to stay |
| Stay location | Cheapest area that is safe and <= 30 min from the sights | Yes, when price gap between areas is large |
| Interests | Top free + cheapest well-rated activities | No |
| Kids | None. If present, need ages (fares, room occupancy) | Ages only, if kids mentioned |
| Bags | Personal item + carry-on, no checked bag | No. Add bag fees to the fare if the user mentions checked bags |
| Cabin / stops | Economy, any stops | No |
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
2. Ask only what is missing **and** changes the result. Everything else: default silently.
3. ONE batch. Max 4 questions. Each answerable with one tap or one word. Always show the options.
4. Use the `AskUserQuestion` tool if available. Otherwise a short numbered list, options inline.
5. Never ask the same thing twice. Never ask a follow-up round; unanswered -> default.
6. "Just pick" / "whatever" / "surprise me" -> use defaults for everything, ask nothing.
7. Missing destination or budget is the only reason to block. Anything else, proceed.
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
| Scope ambiguous | Is that total or per person? | Total / Per person |
| 5-8 h drive | Fly or drive? | Fly / Drive / Cheapest |
| Close call | Hotel or Airbnb? | Hotel / Airbnb / Cheapest |
| Area matters | Where to stay? | Downtown / Near the sights / Cheapest |
| Car changes the plan | Rent a car? | Yes / No — keep me walkable |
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
  "lodging": "hotel | airbnb | cheapest",
  "car": "yes | no",
  "stay_area": "downtown | near_sights | cheapest",
  "walkable_required": true,
  "interests": [],
  "bags": {"checked": 0},
  "international": false,
  "assumed": ["people", "budget_scope", "car"]
}
```

- `nights` = return - depart. `budget.total` is always the group total.
- `walkable_required` = true when `transport: fly` and `car: no`.
- `assumed` lists every field that came from a default; print it as the `Assumed:` line.
- Next: `scripts/budget.py --total <total> --people <n> --nights <n> --transport <fly|drive|none> --car <yes|no>`
  (for `compare`, run it once per mode), then the per-category references.
