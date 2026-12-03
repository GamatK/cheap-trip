# cheap-trip

A Claude skill. Tell it where, when, how many people, and your budget. It finds the trip.

```
You:    Miami, Mar 12–15, 2 people, everything under $500
Claude: Fly or drive? · Hotel or Airbnb? · Rent a car?
You:    fly, hotel, no car
```

```
**Miami · Mar 12–15 · 2 people · $500**
✈️ Flight — $142 · [Spirit nonstop](…)
🏨 Stay — pick 1
1. [Hotel A](…) — $89/night · South Beach · 8.6
2. [Hotel B](…) — $94/night · South Beach · 8.9
3. [Hotel C](…) — $101/night · Mid-Beach · 9.1
🚗 Car — not needed, walkable
🎟 Do — [Thing](…) $20 · [Thing](…) free
**Total ≈ $478 / $500**
```

*(example layout — real answers use live prices)*

## What it covers

| | Sources it checks |
|---|---|
| ✈️ Flights | Google Flights, Kayak, Skyscanner |
| 🚗 Drive instead | Google Maps, live gas + tolls + parking |
| 🏨 Hotels | Booking, Google Hotels, Hotels.com, Expedia, Kayak |
| 🏠 Rentals | Airbnb, Vrbo |
| 🚙 Cars | Turo, Kayak, Expedia |
| 🎟 Activities | Groupon, TripAdvisor, Viator, GetYourGuide |

- One budget for everything, fees included.
- 3 options per category, cheapest found first.
- No car? It picks a walkable area close to the sights.
- Any city, USA or abroad.

## Install

**Claude Code**

```
/plugin marketplace add GamatK/cheap-trip
/plugin install cheap-trip@cheap-trip
```

Then: `/trip Miami Mar 12-15, 2 people, under $500` — or just ask in plain words.

**Claude app (claude.ai / desktop)**

1. Download this repo as a ZIP.
2. Zip the `skills/cheap-trip` folder.
3. Settings → Capabilities → Skills → upload it.

## Good to know

- Prices are live only when Claude has web search or a browser on. Without it you get the search links to check yourself.
- "Cheapest found" — not a guarantee. Prices move.
- It never books or pays. Links only.

## Layout

```
skills/cheap-trip/
  SKILL.md          workflow
  references/       intake, flights, drive, lodging, where-to-stay, cars, activities, output
  scripts/links.py  builds search links for every site
  scripts/budget.py splits the budget across categories
tests/              python3 -m unittest discover -s tests
```

MIT
