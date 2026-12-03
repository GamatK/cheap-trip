# Output

The answer is the template below and nothing else.

## Template

```
**{City} · {Mon D–D} · {N} people · ${budget}**
✈️ Flight — ${total all travelers} · [{Airline} {nonstop|1 stop}]({url})
🏨 Stay — pick 1
1. [{Name}]({url}) — ${n}/night · {area} · {rating}
2. [{Name}]({url}) — ${n}/night · {area} · {rating}
3. [{Name}]({url}) — ${n}/night · {area} · {rating}
🚗 Car — ${total} · [{Company or Turo car}]({url})
🎟 Do — [{Thing}]({url}) ${n} · [{Thing}]({url}) free · [{Thing}]({url}) ${n}
**Total ≈ ${sum} / ${budget}**
```

## Line rules

| Line | Rule |
|---|---|
| Header | City, dates, people, budget. Nothing else |
| ✈️ Flight | Price is round trip for all travelers, bags included if needed. One pick; up to 3 numbered lines only if they differ in a way that matters (price vs stops vs times) |
| 🚙 Drive | Replaces ✈️ on a road trip: `~${gas+tolls} · {hours} h · {miles} mi · [route]({url})` |
| 🏨 Stay | Up to 3, cheapest first. Price per night all-in (taxes, resort and cleaning fees spread over the nights). Then area, then rating |
| 🚗 Car | Total for the trip with fees. Not needed: `🚗 Car — not needed, {walkable|transit|own car}` |
| 🎟 Do | Up to 3 on one line, free ones included. Price per person; the total counts it × people |
| Total | Sum of option 1 of every category (the cheapest). `≈` always |

- Max 3 options per category. Fewer is fine.
- Each option is one line: linked name, price, one deciding fact.
- A category the user did not ask for or does not need: drop the line (except 🚗, which says why not).
- Every name is a link. No bare URLs.
- Skip the food and buffer lines unless food is what breaks the budget.

## Wording rules

| Do not | Instead |
|---|---|
| Intro ("Here's your trip", "Great choice") | Start with the header line |
| Recap of the request | Nothing |
| Explain the method or the split | Nothing |
| Closing offers ("Want me to...", "Let me know") | Nothing |
| Several questions | At most one, only if the answer changes the plan, as the last line |
| Tips, warnings, packing advice | Nothing, unless it changes cost (then it is the deciding fact) |
| "Cheapest", "best deal", "guaranteed" | "cheapest found", and only if asked |

One note line is allowed under the total, only for something that changes what the user pays (e.g. `Flight price is carry-on only.`).

If any field came from a default (see `intake.md`), add one line right under the header: `Assumed: 2 adults, total budget, no car.`

## No live price

No live tool, or the page did not show a price: give the search link from `links.py`, write `check price`, never a number.

```
✈️ Flight — check price · [Google Flights](url) · [Kayak](url) · [Skyscanner](url)
🏨 Stay — check price · [Booking under $90](url) · [Airbnb under $90](url) · [Google Hotels](url)
```

- Use `--max-price` so the link opens already filtered to the budget.
- Mixed case: priced lines get prices, the rest get `check price`.
- Total with any unpriced line: `**Total — check prices · target ≤ $500**`. With only some unpriced: `**Total ≈ $310 + flight / $500**`.

## Budget can't be met

After swapping down every category, still over. Show the cheapest plan found, then the gap and the 2 cheapest trade-offs. Never hide the gap; never present it as fitting.

```
**Total ≈ $612 / $500 — $112 over**
Fix: fly Tue–Fri instead (−$90) · or drop the car, stay Downtown (−$130)
```

- Gap in one line. Trade-offs in one line, each with its saving.
- Trade-offs must be real: priced in this session, or marked `~`.
- Usual levers, cheapest pain first: shift dates ±2 days, nearby airport, fewer nights, drive instead of fly, drop the car, cheaper area, hostel/private room.
- Far beyond reach (cheapest plan more than 2x the budget): one line with the lowest total found and the closest destination or trip length that does fit.

## Examples

Illustrative data only. Names, prices and links are made up to show the shape. Never reuse them.

### Example 1: fly, no car (EXAMPLE DATA)

```
**Chicago · May 14–17 · 2 people · $700**
✈️ Flight — $236 · [Example Air nonstop](https://example.com/flight)
🏨 Stay — pick 1
1. [Example Loop Hotel](https://example.com/stay1) — $98/night · Loop · 8.4
2. [Example River Studio](https://example.com/stay2) — $109/night · River North · 4.8★
3. [Example Hostel private room](https://example.com/stay3) — $74/night · Lincoln Park · 8.9
🚗 Car — not needed, transit
🎟 Do — [Architecture boat tour](https://example.com/do1) $29 · [Lakefront trail](https://example.com/do2) free · [Art museum](https://example.com/do3) $32
**Total ≈ $652 / $700**
```

### Example 2: road trip (EXAMPLE DATA)

```
**Dallas → Austin · Jun 5–7 · 4 people · $450**
🚙 Drive — ~$62 · 3 h · 195 mi · [route](https://example.com/route)
🏨 Stay — pick 1
1. [Example East Side House](https://example.com/stay1) — $128/night · East Austin · 4.9★
2. [Example Motor Inn](https://example.com/stay2) — $92/night · South Congress · 7.9 · 2 rooms needed
3. [Example Suites](https://example.com/stay3) — $141/night · Downtown · 8.5
🚗 Car — not needed, own car · parking free at stay 1
🎟 Do — [Springs pool](https://example.com/do1) $5 · [Bat bridge at sunset](https://example.com/do2) free · [Kayak rental deal](https://example.com/do3) $12
**Total ≈ $386 / $450**
```
