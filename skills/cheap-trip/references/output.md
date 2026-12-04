# Output

The answer is the summary below and nothing else (the one-time saved-defaults offer may follow its last line). It must be easy to read at a glance: one section per topic, a blank line between sections, tables for choices, short cells.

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
| ① | **${n}** | [{Name}]({url}) | {area} | {rating} | {beds · check-in age · parking · breakfast} |
| ② | ${n} | [{Name}]({url}) | {area} | {rating} | {notes} |
| ③ | ${n} | [{Name}]({url}) | {area} | {rating} | {notes} |

### 🚗 Car
| | Total | Car | From | Notes |
|---|---|---|---|---|
| ① | **${total}** | [{Model or class}]({url}) | {Turo / company} · {pickup place} | {one deciding fact} |
| ② | ${total} | [{Model or class}]({url}) | {source} · {pickup} | {fact} |
| ③ | ${total} | [{Model or class}]({url}) | {source} · {pickup} | {fact} |
- Priced for a driver aged {25+ / 21–24}

### 🚇 Getting around
- Car: not needed, {subway / walkable}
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
| Title | One heading holds it all: `## City · dates · N people · $budget` (they do not know their budget: `· no budget set`, see "No budget"). No separate people/budget line. Always `N people` (one traveler: `1 person`; with children: `4 people (2 kids)`). Under it comes the verdict line, then at most one short `Assumed:` line when a default was used |
| Verdict | The line right under the title, so the answer is known in one second. `✅ Fits · $249 left for food · about $28 a person a day` (left ÷ people ÷ nights, so they can judge it themselves) when the total is within budget and at least `food_floor` (from `budget.py`) is left. Otherwise ⚠️, in one of the shapes under "Warning verdicts" below |
| Sections | Always in this order. A blank line before every `###`. Drop a section the trip does not need (no Flight section on a road trip) |
| Option rows | Start with ① ② ③. Max 3. Cheapest first. The pick you counted in the total has its price in **bold** |
| Cells | A few words. Times as `1:35 PM → 8:13 PM`. No sentences in a table |
| ✈️ Flight | Price is round trip for everyone, with the bags they said they bring. Shows stops and, if any, the layover: `1 stop · 2 h in ATL` |
| 🚙 Drive / 🚆 Train / 🚌 Bus | Replace the Flight section. Drive is bullets: `~$46 gas · 2 h 8 m · 120 mi · [route](url)` |
| 🏨 Stay | Price per night all-in (taxes and fees spread over the nights). Rating holds only the rating. Notes holds beds, the minimum check-in age read from the listing (`check-in 21+`; not stated: `check-in age: ask`), parking, breakfast; with 3 or more people it must say the beds (`2 queens`, `1 queen + sofa bed`). Never list a stay the oldest traveler is too young to check into. A hostel private room says so. A dorm bed is never listed unless the user asked for a hostel |
| 🚗 Car | Only when a car is rented. Up to 3 cars, cheapest all-in first, from different sources where possible (Turo, a rental counter, an off-airport pickup). Price is the total for the trip with every fee, read from the page with the driver's age set: never a `~` estimate (page unreadable: `check price`). The three must differ in a way that matters, not three near-identical cars from one site. Under the table, one bullet says which driver age the prices are for. Notes: `unlimited miles`, `200 mi/day`, `under-25 fee incl.`, `15 min shuttle` |
| 🚇 Getting around | No car on the trip: first bullet is `Car: not needed, ...`, then airport ride and transit for everyone. Driving their own car: first bullet is `Car: your own`, then any transit they will still use; drop the section if there is nothing else to say. With a rental: no car bullet; list `~$48 gas` here |
| 🎟 Things to do | Up to 5 bullets, at least one free. Price per person, written `$37 each`. When money is left beyond the food floor, include 1 or 2 paid highlights the place is known for and count them in the total. A paid one that would not fit is written `$32 each (optional, not in total)` |
| 🅿️ Parking | **Whenever there is a car on the trip** (own or rented). One row per place they will park: the hotel first, then each activity or area. The closest lot or garage that is also the cheapest found, as a link, with its price and its opening hours, all read live (see `cars.md`). Unknown: `check price` / `check hours`, never a guess. Free at the hotel: say `included at the hotel`. The Total gets a Parking row |
| Also checked | One line above "Prices checked": every alternative you priced that did not make Ways to save, with its result: `Also checked: 1 stop (saves $38) · Airbnb (no saving) · Sat–Tue (saves $20)`. It proves the search happened. Something you tried and could not read is listed with what you do know and a link: `bus about 10 h each way · [check price](url)`, `Google Flights not readable · [check price](url)`. Never a made-up number |
| 💰 Total | One row per section with what it adds for the whole group, then **Total**, then `Each` (2+ people), then `Left for food`. The rows must add up to the Total. Every section that shows a price has a row here; leaving one out makes the total wrong. Hotel parking is in the Parking row, never inside the stay |
| 💡 Ways to save | See `savings.md`. Up to 4 bullets, each with a real number and a link. No tip worth showing: drop the section |
| Last line | `Prices checked {date} · book the {flight|stay} first`. Flight first when flying |

- Sources: when a price rests on one source you could not cross-check, the last line says so, before the booking advice: `Prices checked Dec 4 · flights from Kiwi only · stays from trivago only · book the flight first`.
- A flight price from one source: row ② of the Flight table is the Google Flights search as a `check price` row (`[Google Flights search, other airlines](url)`), so they can see the airlines that source lacks.
- Stay taxes not confirmed: `before taxes` in Notes, and the verdict reads `✅ Fits before hotel taxes · ...` (`lodging.md`).
- Something you could not read: `beds: ask`, `check-in age: ask`, `check hours`, `1 stop in Boston, within your layover limit`. Never a guess.
- A fee every traveler must pay to enter or leave (visa, tourist card, entry tax): its own Total row, `Entry fees`, and a word on the `Note:` line saying when it is paid.
- One `Note:` line is allowed under the verdict for something that changes the trip and has no other home: a strike, a curfew, a closure, a public holiday, a very late arrival, passport and entry rules, proof of onward travel. Two such items share the line, joined by ` · `.
- Keep Notes short: join what you could not read, `ask: beds, check-in age`. A Notes cell may run to about 110 characters; every other cell stays at a few words.
- Also checked holds at most 5 items, the most useful first. Things you could not read share one item: `not readable: [Google Flights](url) · [Airbnb](url)`.
- Day trip: no Stay section. The verdict gives food money per person (`about $26 a person`). The last line names whatever sells out first (`buy the timed tickets first`), or stops after the date.
- Train and bus tables use `| | Price | Train | Times | Notes |`.
- One part only: the title ends with their cap (`≤ €90/night`), the verdict reads `✅ €6 a night under your cap`, and their cap is all-in, city tax included. No food row.
- A published rate (transit fare, ticket, city tax) that does not exist yet for their dates: use the current one and say so on the last line (`2026 rates`). A flight, stay or car with no price for their dates yet is `check price`, never this year's price.
- One currency in the whole summary: the budget's. A page showed another: convert at a live rate and mark it `~`.
- Write every amount currency first, then the number with comma thousands: `$1,200`, `€90`, `¥90,000`, `CA$450`, `CHF 900`. A currency with no symbol uses its three-letter code and a space.
- Every place, flight and thing is a link. No bare URLs.
- **What the traveler said yes or no to is never changed to make the plan fit**: a car they asked for, hotel vs Airbnb, nonstop only, their area. Keep their choice in the plan; if it breaks the budget the verdict is ⚠️ and the first Ways to save bullet is the change that fixes it. They decide.
- The traveler named an area: stays inside it come first, cheapest first, and option ① (the one counted in the total) is inside it whenever one fits the budget. A stay outside the area is listed after them, only if it saves $100 or more over the stay, with its distance in the Area cell. A dollar or two cheaper is not a reason to move them out.
- Nothing in their area fits the budget: keep the cheapest stay inside the area as option ①, let the verdict warn, and make the first Ways to save bullet the nearest area that does fit, with its distance and its saving. Keep every Area cell exact (`East Bank, 0.6 mi from downtown`).
- Nothing before the title. No "first I'll price the flights" line.
- The name in a row is the name shown on the linked page today, with nothing added: no remarks about the link inside the name. If the page says something else (a rebrand, a different property), use the page's name or drop the option.
- A named option links to its own page. If all you have is a search page, name the link that way: `[Kayak search, economy](url)`. Two options never share one link.
- Every Ways to save bullet carries its amount and a link to where the number came from.
- Left for food is always the real number, `budget − total`, negative when over: `−$47`. Never "none". Budget excludes food: drop that row.
- Over budget: the Total row reads `**$2,612 of $2,300 — $312 over**`, the verdict is ⚠️, and the first bullet in Ways to save is the fix.
- Too little left for food counts as not fitting, even when the total is under the budget.
- A single change that makes the plan fit and touches nothing the traveler answered (a cheaper stay of the same kind, a different flight within their limits): make it before answering. Fitting needs something they answered the other way (dropping their car, adding a stop): show the ⚠️ plan.
- One part only ("just a hotel under $90 a night"): only that section, then Total against cap × nights.
- Before sending, the draft must pass `python3 scripts/check_answer.py - --food-min <food_floor>` (add `--car yes` or `--car no` when the traveler answered the car question).

## Warning verdicts

One ⚠️ line, in the first shape that applies. Only the first two need a fix in Ways to save.

| Situation | Verdict | Ways to save |
|---|---|---|
| Over budget, or under the food floor, and one change fixes it | `⚠️ $47 over, nothing left for food · fix below` · `⚠️ Fits, but only $20 left for food · fix below` | First bullet: the smallest single change that makes it fit |
| Over budget and no change you found makes it fit | `⚠️ $162 over, nothing left for food · no option found fits · closest below` | Biggest saving first, whatever its size, with what would still be missing: `leaves you $23 over`. A saving that rests on something you could not confirm (a hostel whose room type is not shown) belongs here too, worded `if the room is private` |
| Over, and something is also not priced | `⚠️ $206 over before carry-on fees · fix below`. Total row: `**$1,106 of $900 — $206 over · carry-on fees not included**` | As the first two rows |
| Fits, but a line is not priced | `⚠️ Not priced: carry-on fees · $309 left before them` (several: `Not priced: carry-on fees, the car`). Total row: `**$391 of $700 · carry-on fees not included**` | None needed |
| Fits before hotel taxes, but 15% on the stay would break the budget or the food floor | `⚠️ Fits before hotel taxes, but they may leave under $150 for food` | None needed |
| Nothing could be priced | `⚠️ No live prices · open each link` ("No live price" below) | None |

Never write "fix below" when Ways to save has no fix.

With a rental car the middle of the summary looks like this (EXAMPLE DATA):

```
### 🚗 Car
| | Total | Car | From | Notes |
|---|---|---|---|---|
| ① | **$212** | [Toyota Corolla](https://example.com/c1) | Turo · LAX | 200 mi/day |
| ② | $248 | [Economy, Kia Rio or similar](https://example.com/c2) | Example Rentals · Culver City | unlimited miles · 15 min shuttle |
| ③ | $295 | [Compact SUV](https://example.com/c3) | Sample Cars · LAX | unlimited miles |
- Priced for a driver aged 25+

### 🚇 Getting around
- ~$48 gas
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

The Total row then reads `**check prices · target ≤ $681 before food**` (the budget minus `food_floor`), and the "Prices checked" line is dropped.

No live tool at all: every section is links. Use the `budget.py` split as the amount to aim for. Call every link a search, and say their limits in the link names, since most search links cannot carry them.

```
## Miami · Mar 12–15 · 2 people · $800
⚠️ No live prices · open each link

### ✈️ Flight
| | Price | Search |
|---|---|---|
| ① | check price · aim ≤ $240 | [Google Flights search, pick Nonstop](url) |
| ② | check price | [Kayak search, nonstop](url) |

### 🏨 Stay
| | Per night | Search |
|---|---|---|
| ① | check price · aim ≤ $93 | [Booking search, South Beach, up to $93 a night](url) |
| ② | check price | [Google Hotels search, South Beach](url) |

### 🚇 Getting around
- Car: not needed, buses and walking
- check price · [airport to South Beach](url)

### 🎟 Things to do
- [TripAdvisor, things to do in Miami](url) — check price
- [Groupon deals in Miami](url) — check price

### 💰 Total
| | |
|---|---|
| Flight | check price |
| Stay · 3 nights | check price |
| Getting around | check price |
| **Total** | **check prices · target ≤ $681 before food** |
```

- No Ways to save, no Also checked, no "Prices checked" line, no saved-defaults offer: nothing was searched.
- Nothing is called free, safe or open from memory. The area is the best-known one for what they asked, named on the `Assumed:` line.
- The airport ride link is `links.py ground --from "<airport>" --to "<area>"`.

Some lines priced, some not (say the car page could not be read): the unpriced option and its Total row say `check price`. The Total row adds up only what was priced and names what is missing: `**$812 of $1,800 · car not included**`. The verdict cannot say it fits: `⚠️ Car not priced · $988 left before it`. Keep the "Prices checked" line.

## No budget

They do not know their budget, or said "as cheap as possible". Build the lowest-priced plan their answers allow. There is nothing to fit, so nothing is ✅ or ⚠️.

```
## Cancun · Mar 7–14 · 5 people · no budget set
💵 Lowest found: $4,947 before hotel taxes · about $989 each · food not included
```

| Part | Rule |
|---|---|
| Steps skipped | `budget.py` (no split, no food floor, no nightly target). Check with `check_answer.py -` and no `--food-min` |
| Verdict | Starts with 💵 and gives the trip total and the share each. Add `before hotel taxes` when a stay is marked so, and name anything not priced (`· carry-on fees not included`) |
| Picks | Every option ① is the lowest-priced one that meets their answers and the quality floor. Do not spend more for nicer |
| Stay search with no nightly target | A feed returns a handful of unsorted results, so cap it: start `maxPrice` at about $30 a person a night ($100 at least) and raise it by half until three stays pass the quality floor |
| A cheaper flight that costs them a night or most of a day | It may be option ①. The `Note:` line says what it costs them, the stay is priced for the nights they really have, and option ② is the lowest fare that keeps all their nights |
| Things to do | Free ones, plus one paid thing only if they named an activity (they said they are going to party: one club night). Where they want to stay ("near the nightlife") is not such a request. Every other paid one is `(optional, not in total)` |
| Total | Rows as usual, then `**Total** \| **$4,947**` and `Each`. No "of $budget", no Left for food row |
| Ways to save, Also checked, last line | As usual, with the $100 bar |

They give a budget later: redo the plan in the normal layout.

## Fail fast: the trip cannot fit

Use this only when the cheapest way there, priced with their bags, costs more than ~80% of the budget by itself, so no stay could fit. Between 60% and 80%, build the plan and let the verdict warn. Never fail fast on a price from one source you could not cross-check: build the plan, name the source on the last line, and warn.

```
## Tokyo · Mar 12–19 · 2 people · $600

✈️ Flights alone: $2,062 · [1 stop, 30 h each way](url)

Fits instead: [Philadelphia by bus, 3 nights](url) ~$410 for the whole trip · [Washington by train, 2 nights](url) ~$520 for the whole trip

Prices checked Dec 4

Which one?
```

- "Fits instead" offers whole trips that fit, not just a cheaper ticket. Say what changes (dates, place, nights) and give the rough total for the trip, marked `~`.
- Try in this order: other dates, a nearby airport, more stops than they wanted, bus, train or drive, fewer nights, a closer place. Offer the first two that really fit.
- This is the only rule for a budget that is far too small. No other file overrides it.

## Anywhere mode

Destination open. Three places, then the user picks.

```
## From Denver · Mar 12–15 · 2 people · $500

| | Place | Getting there | Why |
|---|---|---|---|
| ① | [Salt Lake City](url) | ✈️ $118 | mountains, walkable center |
| ② | [Santa Fe](url) | 🚙 ~$70 gas · 5 h 30 m | no flight needed |
| ③ | [Chicago](url) | ✈️ $156 | nonstop |

Also checked: Las Vegas ($164) · Austin ($210)
Prices checked Feb 20

Pick 1, 2 or 3.

- A 🚙 row is priced the way they travel: their own car is gas only (`~$70 gas`); no car of their own means the rental total for the trip, never "from $X + fees".
- They named places to skip, or say "been there": leave those out and show three new ones.
```

## Over budget

Nothing within the traveler's answers fits. Show the plan with their answers anyway:

- Verdict: `⚠️ $312 over · fix below`, or `⚠️ Fits, but only $20 left for food · fix below`.
- Total row: `**$2,612 of $2,300 — $312 over**`. Left for food is the real negative number.
- First Ways to save bullet: the smallest single change that makes it fit, with its saving. Then the next best. No single change fits: see "Warning verdicts".
- Far out of reach (more than twice the budget): say the lowest total found and the nearest trip that would fit (fewer nights, a closer place).

## One-way trips

No return date, or the traveler says one way.

- Title shows the single date: `## Denver → Austin · Mar 12 · one way · 2 people · $600`.
- ✈️ Flight Times shows only `Out`. The price is one way for everyone.
- A stay is priced only if they gave nights. Its heading carries the dates, since the title has only one: `### 🏨 Stay · Mar 12–15`. Its Total row says the nights: `Stay ① · 3 nights`.
- International one-way: add one note line, `Some countries ask for proof of onward travel: check before booking.`

Round trips: always price two one-ways as well (they can be on different airlines). Cheaper by $100 or more: Ways to save. Otherwise it goes on the Also checked line.

## Multi-city

Two or more places on one trip. Same summary, three differences:

1. The title lists the stops with arrows, and a 🧭 Route section replaces ✈️ Flight: one row per leg, in travel order, each with its link and price.
2. One 🏨 Stay section per city, named `### 🏨 Stay · {City}`, each with up to 3 options. The Total has one Stay row per city with its nights.
3. Getting around, Things to do and Parking stay single sections; start each bullet or row with the city in bold. Up to 3 things to do per city.

```
## New York → Boston · Jan 15–21 · 2 people · $2,400
✅ Fits · $570 left for food · about $48 a person a day

### 🧭 Route
| Leg | When | How | Price |
|---|---|---|---|
| Denver → New York | Fri Jan 15 | [Example Air nonstop](url) · 8:10 AM → 1:55 PM | $310 |
| New York → Boston | Mon Jan 18 | [Example Rail](url) · 4 h | $98 |
| Boston → Denver | Thu Jan 21 | [Sample Jet 1 stop](url) · 2 h in Chicago | $342 |

### 🏨 Stay · New York
(table, as usual)

### 🏨 Stay · Boston
(table, as usual)

### 💰 Total
| | |
|---|---|
| Route | $750 |
| Stay · New York ① · 3 nights | $480 |
| Stay · Boston ① · 3 nights | $420 |
```

- Route prices are for everyone. Price the flights three ways and use the lowest: one multi-city ticket, separate one-ways, and bus or train between cities that are close (`flights.md`).
- Order is the traveler's to fix. If they did not, try the reverse order and put the result on the Also checked line, or in Ways to save at $100 or more.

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

- After `remember`: `Saved: DEN · 2 people · hotel · no car.`
- The one-time offer is the last line of a priced plan: `Save DEN · 2 people · hotel · no car as your defaults?` It lists only what the traveler told you (their own car: `own car`), never a default you chose.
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
| ① | **$98** | [Example Loop Hotel](https://example.com/s1) | Loop | 8.4 | 1 queen · check-in 21+ |
| ② | $109 | [Example River Studio](https://example.com/s2) | River North | 4.8★ | kitchen · check-in 18+ |
| ③ | $121 | [Example Lake Inn](https://example.com/s3) | Streeterville | 8.9 | breakfast · check-in 21+ |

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
