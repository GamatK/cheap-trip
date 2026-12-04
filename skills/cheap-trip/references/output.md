# Output

The answer is the summary below and nothing else. It must be easy to read at a glance: one section per topic, a blank line between sections, tables for choices, short cells.

## Template

```
## {City} · {Mon D–D} · {N} people · ${budget}
✅ Fits · ${left} left for food · about ${n} a person a day

### ✈️ Flight
| | Price | Flight | Times | Bags |
|---|---|---|---|---|
| ① | **${total}** | [{Airline} {nonstop / 1 stop}]({url}) | Out {time} → {time} · Back {time} | {what is included} |
| ② | ${total} | [{Airline} {stops}]({url}) | Out {time} → {time} · Back {time} | {included} |

### 🏨 Stay
| | Per night | Place | Area | Rating | Notes |
|---|---|---|---|---|---|
| ① | **${n}** | [{Name}]({url}) | {area} | {rating} | {beds · parking · breakfast} |
| ② | ${n} | [{Name}]({url}) | {area} | {rating} | {notes} |
| ③ | ${n} | [{Name}]({url}) | {area} | {rating} | {notes} |

### 🚗 Car
| | Total | Car | From | Notes |
|---|---|---|---|---|
| ① | **${total}** | [{Model or class}]({url}) | {Turo / company} · {pickup place} | {one deciding fact} |
| ② | ${total} | [{Model or class}]({url}) | {source} · {pickup} | {fact} |
| ③ | ${total} | [{Model or class}]({url}) | {source} · {pickup} | {fact} |

### 🚇 Getting around
- Car: not needed, {subway / walkable / own car}
- ~${total} · [{airport ride}]({url}) + [{transit}]({url})

### 🎟 Things to do
- [{Thing}]({url}) — free
- [{Thing}]({url}) — ${n} each

### 🅿️ Parking
| Near | Park at | Price | Hours |
|---|---|---|---|
| Hotel | [{Garage or "included at the hotel"}]({url}) | {$n/night or free} | {24 h or open–close} |
| {Activity or area} | [{Garage or lot}]({url}) | {$n/day or $n/h} | {open–close} |

### 💰 Total
| | |
|---|---|
| Flight ① | ${n} |
| Stay ① · {N} nights | ${n} |
| Car ① | ${n} |
| Getting around | ${n} |
| Things to do | ${n} |
| Parking | ${n} |
| **Total** | **${sum} of ${budget}** |
| Each | ${sum ÷ people} |
| Left for food | ${budget − sum} |

### 💡 Ways to save
- **{What to do}** — saves ${n} · [{link}]({url})

Also checked: {1 stop (saves $38)} · {Airbnb (no saving)}
Prices checked {Mon D} · book the {flight|stay} first
```

## Rules

| Part | Rule |
|---|---|
| Title | One heading holds it all: `## City · dates · N people · $budget`. No separate people/budget line. The only thing allowed under it is one short `Assumed:` line when a default was used |
| Verdict | The line right under the title, so the answer is known in one second. `✅ Fits · $249 left for food · about $28 a person a day` (left ÷ people ÷ nights, so they can judge it themselves) when the total is within budget and at least `food_floor` (from `budget.py`) is left. Otherwise `⚠️ $47 over, nothing left for food · fix below` or `⚠️ Fits, but only $20 left for food · fix below`. A ⚠️ always comes with a fix as the first Ways to save bullet |
| Sections | Always in this order. A blank line before every `###`. Drop a section the trip does not need (no Flight section on a road trip) |
| Option rows | Start with ① ② ③. Max 3. Cheapest first. The pick you counted in the total has its price in **bold** |
| Cells | A few words. Times as `1:35 PM → 8:13 PM`. No sentences in a table |
| ✈️ Flight | Price is round trip for everyone, with the bags they said they bring. Shows stops and, if any, the layover: `1 stop · 2 h in ATL` |
| 🚙 Drive / 🚆 Train / 🚌 Bus | Replace the Flight section. Drive is bullets: `~$46 gas · 2 h 8 m · 120 mi · [route](url)` |
| 🏨 Stay | Price per night all-in (taxes and fees spread over the nights). Rating holds only the rating. Notes holds beds, parking, breakfast; with 3 or more people it must say the beds (`2 queens`, `1 queen + sofa bed`). A hostel private room says so. A dorm bed is never listed unless the user asked for a hostel |
| 🚗 Car | Only when a car is rented. Up to 3 cars, cheapest all-in first, from different sources where possible (Turo, a rental counter, an off-airport pickup). Price is the total for the trip with every fee, read from the page with the driver's age set: never a `~` estimate (page unreadable: `check price`). The three must differ in a way that matters, not three near-identical cars from one site. Notes: `unlimited miles`, `200 mi/day`, `under-25 fee incl.`, `15 min shuttle` |
| 🚇 Getting around | No rental: first bullet is `Car: not needed, ...`, then airport ride and transit for everyone. With a rental: no car bullet; list `~$48 gas` and `~$40 parking` here |
| 🎟 Things to do | Up to 5 bullets, at least one free. Price per person, written `$37 each`. When money is left beyond the food floor, include 1 or 2 paid highlights the place is known for and count them in the total. A paid one that would not fit is written `$32 each (optional, not in total)` |
| 🅿️ Parking | **Whenever there is a car on the trip** (own or rented). One row per place they will park: the hotel first, then each activity or area. The closest lot or garage that is also the cheapest found, as a link, with its price and its opening hours, all read live (see `cars.md`). Unknown: `check price` / `check hours`, never a guess. Free at the hotel: say `included at the hotel`. The Total gets a Parking row |
| Also checked | One line above "Prices checked": every alternative you priced that did not make Ways to save, with its result: `Also checked: 1 stop (saves $38) · Airbnb (no saving) · Sat–Tue (saves $20)`. It proves the search happened. Never list something you did not price |
| 💰 Total | One row per section with what it adds for the whole group, then **Total**, then `Each` (2+ people), then `Left for food`. The rows must add up to the Total |
| 💡 Ways to save | See `savings.md`. Up to 4 bullets, each with a real number and a link. No tip worth showing: drop the section |
| Last line | `Prices checked {date} · book the {flight|stay} first`. Flight first when flying |

- Every place, flight and thing is a link. No bare URLs.
- Asked-for area does not fit the budget: say it, do not hide it. Keep the Area cell exact (`East Bank, 0.6 mi from downtown`), and make the last stay option the cheapest one inside the area they asked for, with `your area · +$210 total` in Notes, even if that option is over budget.
- Nothing before the title. No "first I'll price the flights" line.
- The name in a row is the name shown on the linked page today. If the page says something else (a rebrand, a different property), use the page's name or drop the option.
- A named option links to its own page. If all you have is a search page, name the link that way: `[Kayak search, economy](url)`. Two options never share one link.
- Every Ways to save bullet carries its amount and a link to where the number came from.
- Left for food is always the real number, `budget − total`, negative when over: `−$47`. Never "none". Budget excludes food: drop that row.
- Over budget: the Total row reads `**$2,612 of $2,300 — $312 over**`, the verdict is ⚠️, and the first bullet in Ways to save is the fix.
- Too little left for food counts as not fitting, even when the total is under the budget.
- A single change that makes the plan fit (dropping the car, one stop, a cheaper stay) and stays within what the traveler asked for: make it before answering. Only show a ⚠️ plan when fitting needs something they said no to.
- One part only ("just a hotel under $90 a night"): only that section, then Total against cap × nights.
- Before sending, the draft must pass `python3 scripts/check_answer.py - --food-min <food_floor>`.

With a rental car the middle of the summary looks like this (EXAMPLE DATA):

```
### 🚗 Car
| | Total | Car | From | Notes |
|---|---|---|---|---|
| ① | **$212** | [Toyota Corolla](https://example.com/c1) | Turo · LAX | 200 mi/day |
| ② | $248 | [Economy, Kia Rio or similar](https://example.com/c2) | Example Rentals · Culver City | unlimited miles · 15 min shuttle |
| ③ | $295 | [Compact SUV](https://example.com/c3) | Sample Cars · LAX | unlimited miles |

### 🚇 Getting around
- ~$48 gas · ~$40 parking at the stay
```

With a car, parking gets its own section (EXAMPLE DATA):

```
### 🅿️ Parking
| Near | Park at | Price | Hours |
|---|---|---|---|
| Hotel | [Included at the hotel](https://example.com/h) | free | 24 h |
| Broadway | [Example Library Garage](https://example.com/p1) | $12/day | 6 AM–midnight |
| Studio tour | [Lot C at the venue](https://example.com/p2) | $15/day | 8 AM–6 PM |
```

## Wording rules

| Do not | Instead |
|---|---|
| Intro ("Here's your trip", "Great choice") | Start with the title |
| Recap of the request, explaining the method | Nothing |
| Closing offers ("Want me to...", "Let me know") | Nothing |
| Long sentences inside tables or bullets | A few words per cell |
| Several questions | At most one, as the very last line |
| "Cheapest", "best deal", "guaranteed" | "cheapest found", and only if asked |

## No live price

No live tool, or the page did not show a price: the cell says `check price` and links the pre-filled search. Never a number.

```
### ✈️ Flight
| | Price | Search |
|---|---|---|
| ① | check price | [Google Flights](url) |
| ② | check price | [Kayak](url) |
```

The Total row then reads `**check prices · target ≤ $500**`, and the "Prices checked" line is dropped.

## Fail fast: transport eats the budget

Transport alone is over ~60% of the total. Do not build the plan. Short and plain:

```
## Miami · Mar 12–15 · 2 people · $500

✈️ Flights alone: $752 · [Google Flights](url)

Fits instead: [fly Tue–Fri](url) $410 · [Tampa, same dates](url) $298

Which one?
```

Each way out has a live price or `~`. Ways out, in order: other dates, nearby airport, a stop instead of nonstop, drive or bus/train, a closer destination.

## Anywhere mode

Destination open. Three places, then the user picks.

```
## From Phoenix · Mar 12–15 · 2 people · $500

| | Place | Getting there | Why |
|---|---|---|---|
| ① | [San Diego](url) | ✈️ $118 | beach, walkable |
| ② | [Las Vegas](url) | 🚙 ~$70 · 4 h 30 m | no flight needed |
| ③ | [Denver](url) | ✈️ $156 | nonstop |

Pick 1, 2 or 3.
```

## Tweaks, `days`, `why`

A tweak (`cheaper`, `nicer`, `swap 2`, `+1 night` ...) gets only the changed section(s) plus the 💰 Total section.

`days` adds a section, one bullet per day:

```
### 🗓 Day by day
- **Fri** — arrive 2 pm · check in · Balboa Park (free)
- **Sat** — harbor cruise 10 am · La Jolla Cove (free)
- **Sun** — Old Town (free) · drive home by 3 pm
```

`why 1` gets one line.

## Recheck

Show only what moved, then the new total.

```
✈️ Flight ① — $236 → $271 ↑ · [Example Air nonstop](url)
🏨 Stay ② — $109 → $96/night ↓ · [River Studio](url)
**Total ≈ $727 / $800** · was $692 · $73 left for food
Checked May 9
```

- Nothing moved: `No change · checked May 9`.
- A listing is gone: `🏨 Stay ① — gone`, then the next best.
- A page could not be read: `check price` for that line.

## Saved defaults

- After `remember`: `Saved: PHX · 2 people · hotel · no car.`
- The one-time offer is the last line of a finished plan: `Save PHX · 2 people · hotel · no car as your defaults?`
- After `forget`: `Cleared.`

## Example (EXAMPLE DATA: names, prices and links are made up)

```
## Chicago · May 14–17 · 2 people · $900
✅ Fits · $208 left for food · about $35 a person a day

### ✈️ Flight
| | Price | Flight | Times | Bags |
|---|---|---|---|---|
| ① | **$236** | [Example Air nonstop](https://example.com/f1) | Out 8:10 AM → 11:25 AM · Back 6:40 PM | carry-on included |
| ② | $268 | [Sample Jet nonstop](https://example.com/f2) | Out 1:15 PM → 4:30 PM · Back 8:05 PM | carry-on included |

### 🏨 Stay
| | Per night | Place | Area | Rating | Notes |
|---|---|---|---|---|---|
| ① | **$98** | [Example Loop Hotel](https://example.com/s1) | Loop | 8.4 | 1 queen |
| ② | $109 | [Example River Studio](https://example.com/s2) | River North | 4.8★ | kitchen |
| ③ | $121 | [Example Lake Inn](https://example.com/s3) | Streeterville | 8.9 | breakfast |

### 🚇 Getting around
- Car: not needed, trains go everywhere
- ~$40 · [3-day pass × 2](https://example.com/pass), airport train included

### 🎟 Things to do
- [Lakefront trail](https://example.com/d1) — free
- [Architecture boat tour](https://example.com/d2) — $29 each
- [Art museum](https://example.com/d3) — $32 each

### 💰 Total
| | |
|---|---|
| Flight ① | $236 |
| Stay ① · 3 nights | $294 |
| Getting around | $40 |
| Things to do | $122 |
| **Total** | **$692 of $900** |
| Each | $346 |
| Left for food | $208 |

### 💡 Ways to save
- **Take 1 stop instead of nonstop** — saves $110 · [Example Air via Detroit](https://example.com/f3) · adds 1 h 50 m
- **Join the hotel's free member program** — saves $12 a night · [member rate](https://example.com/member)

Also checked: Airbnb (no saving) · Wed–Sat (saves $30)
Prices checked May 2 · book the flight first
```
