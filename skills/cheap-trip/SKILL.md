---
name: cheap-trip
description: Plan the cheapest trip that fits a total budget - use when the user asks for a trip, vacation, weekend getaway, cheap flights, a hotel or Airbnb, a rental car or Turo, a road trip or driving plan, things to do (Groupon, TripAdvisor, Viator), or says "under $X" / "on a budget" for any city in the USA or the world.
---

# cheap-trip

Find transport, a place to stay, a car (only if needed) and things to do, all under one total budget. Answer with links and prices, almost no words.

Paths below are relative to this skill folder.

## Workflow

1. **Intake.** Read `references/intake.md`. Need: origin, destination, dates, people, total budget. Ask for everything missing in ONE batch, together with the branch questions that change the plan (fly or drive, hotel or Airbnb, rent a car, where to stay) unless already answered. Never ask twice; "just pick" means use defaults.
2. **Split the budget.**
   `python3 scripts/budget.py --total N --people N --nights N --transport fly|drive|none --car yes|no`
   Use `split` as starting targets, not fixed limits. Only the total is fixed.
3. **Fly or drive.** Read `references/drive.md`. Driving: plan it there. Flying: read `references/flights.md`. If the choice flips, rerun `budget.py`.
4. **Car and area.** Read `references/cars.md` to decide car vs no car. Read `references/where-to-stay.md` to pick the area. Decide together: a cheap stay far out that forces a car is not cheap.
5. **Lodging.** Read `references/lodging.md`. Hotel and Airbnb/Vrbo, compared on the all-in total for the stay.
6. **Activities.** Read `references/activities.md`. Free first, then deals.
7. **Links and live prices.** Build search links with `scripts/links.py` (commands below). Then get real prices with whatever live tool the session has: web search, web fetch, or a browser. Open the links, read the prices. No live tool: give the links marked `check price`.
8. **Check the cap.** Add everything including taxes and fees. Over budget: swap down the biggest line first (stay, then transport, then car, then activities) and re-add. Still over: follow "Budget can't be met" in `references/output.md`.
9. **Answer.** Read `references/output.md` and follow its template exactly.

## Link commands

```
python3 scripts/links.py flights --from ORIGIN --to DEST --depart YYYY-MM-DD --return YYYY-MM-DD --adults N
python3 scripts/links.py hotels --city "City, ST" --checkin D --checkout D --adults N [--max-price PER_NIGHT] [--near "Downtown"]
python3 scripts/links.py airbnb --city C --checkin D --checkout D --adults N [--max-price PER_NIGHT]
python3 scripts/links.py cars --city C --pickup D --dropoff D
python3 scripts/links.py activities --city C
python3 scripts/links.py drive --from A --to B
```

Output: `{"kind": "...", "links": [{"site": "...", "url": "..."}]}`

| Kind | Sites |
|---|---|
| flights | google_flights, kayak, skyscanner |
| hotels | booking, google_hotels, hotels_com, expedia, kayak |
| airbnb | airbnb, vrbo |
| cars | kayak, expedia, turo |
| activities | groupon, tripadvisor, viator, getyourguide |
| drive | google_maps |

Pass `lodging_per_night` from `budget.py` as `--max-price`. Pass IATA airport codes to `flights` when known (city names only pre-fill Google Flights). Rerun `budget.py` with `--spent-transport/--spent-lodging/--spent-car/--spent-activities X` as real prices come in; `over_by` > 0 means over the cap. No Python available: build the search URLs by hand for the same sites.

## Reference files

| File | Read when |
|---|---|
| `references/intake.md` | Always, first. What to ask, what to assume |
| `references/drive.md` | Always, to decide fly vs drive; road trip costs and stops |
| `references/flights.md` | Flying |
| `references/cars.md` | Always, to decide car vs no car; rental vs Turo |
| `references/where-to-stay.md` | Always, before lodging: which area |
| `references/lodging.md` | Always: hotel vs Airbnb, fees |
| `references/activities.md` | Always, unless the user wants no activities |
| `references/output.md` | Always, last. The answer format |

## Honesty rules

| Rule | Meaning |
|---|---|
| No invented prices | A price appears only if a live search or page in this session showed it |
| No live tool | Give the search link and write `check price`. No estimate dressed as a price |
| Estimates are marked | Gas, tolls, food, parking computed by you get `~` |
| "Cheapest found" | Never "cheapest", "best price" or "guaranteed" |
| Hard cap | Total includes taxes, resort fees, cleaning fees, baggage, parking, tolls, gas. Never present an over-budget plan as fitting |
| Links only | Never book, reserve, pay, sign in or enter traveler details |
| Prices move | The user confirms the price on the linked page; do not promise it holds |
| Real links | Link the page you read, or a `links.py` search URL. Never guess a listing URL |

## Scope

- One call covers the whole trip. The user asking for one part (only flights, only a hotel) gets only that part, same format.
- Any city worldwide. Outside the USA: show prices in the user's budget currency, `~` if converted.
- Words are a cost. Everything the user reads follows `references/output.md`.
