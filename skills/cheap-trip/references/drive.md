# Drive: fly-vs-drive and road-trip costing

Use when the origin is within ~10 h by road, the user says "drive"/"road trip", or flights eat too much of the budget.

## 1. Get the route

```
python3 scripts/links.py drive --from "Chicago, IL" --to "Nashville, TN"
```

Returns `{"kind":"drive","links":[{"site":"google_maps","url":...}]}`. Read distance, time and toll warning from the live map result. Map not readable but web search works: take the miles and hours from a route page (Rome2Rio, a distance site) and say so. No live tool: give the link, label it "check distance", do not guess miles. A route through two states: use the gas price of the state where most of the miles are.

## 2. Fly or drive (defaults; real numbers override)

| One-way drive | 1 person | 2 people | 3+ people |
|---|---|---|---|
| under ~5 h | Drive | Drive | Drive |
| 5–8 h | Drive if flight costs more than drive | Drive | Drive |
| 8–10 h | Fly | Fly unless budget is tight | Drive |
| over ~10 h | Fly | Fly | Drive only if flights break the budget; add overnight stop |

Adjust:

| Situation | Effect |
|---|---|
| One-way over ~10 h, or one driver over ~8 h | Add 1 hotel night each way to drive cost |
| Trip is 3 nights or fewer | A drive or ride over ~6 h one way is not the plan when something faster fits the budget. This overrides the table above (`intake.md`, "Cheapest is not slowest") |
| Car needed at destination anyway | Driving saves the rental too; lean drive |
| Car-free destination (NYC, Chicago Loop, most European/Japanese cities) | Parking hurts; lean fly, train or bus |
| No car, or under 25 (rental surcharge) | Go to section 6 |
| Winter mountain passes, ferries, borders | Check road status; add time |

Always compute both totals when both are plausible. Show the cheaper one first; show the other as an option.

Own car or rental is asked in intake, never assumed. Own car: the drive costs gas, tolls and parking. No car of their own: the drive needs a rental for the whole trip (`cars.md`), which often makes flying cheaper; price both.

## 3. Cost formula

```
drive total = round-trip distance ÷ fuel economy × fuel price
            + local driving the plan adds (estimate the miles)
            + tolls (both ways)
            + destination parking × nights
            + overnight-stop hotel (if any)
            + rental + rental insurance (if not own car)
```

| Input | Source | If unknown |
|---|---|---|
| Distance, time | Live map result | Link only, "check distance" |
| Fuel economy | User's car | Assume 28 mpg (8.4 L/100 km); say so in the output |
| Fuel price | Live: AAA state averages, GasBuddy along the route | "check price" link; never invent |
| Tolls | Live: Google Maps toll estimate, TollGuru, the road operator's site | "check price" link |
| Parking | Hotel listing or hotel site; SpotHero, ParkWhiz | "check price" link |

- Own car: wear is ignored. Say "own car, wear not counted" once.
- Rental for the drive: add daily rate, taxes, insurance, one-way fee and any mileage cap. See `cars.md`.
- EV: use kWh per mile × fast-charger price (live) instead of fuel.
- Driving costs are per car, not per person. More than 5 people means a second car or a van.

## 4. Compare per person

| | Drive | Fly |
|---|---|---|
| Transport | fuel + tolls | fare × people |
| Extras | parking × nights, overnight stop | bags, seat fees, airport transfers both ends, home-airport parking |
| At destination | none (own car) | rental/Turo or transit, plus its parking |
| Per person | total ÷ people | total ÷ people |

Pick the lower total that fits the hard cap. If the difference is under ~10%, prefer the shorter door-to-door time. Door-to-door for flying = flight time + ~3 h.

## 5. Parking

Downtown hotel parking can cost more than the fuel. Always check it.

| Check | Where |
|---|---|
| Hotel nightly parking fee (self vs valet) | Hotel site or listing fees section. It goes in the 🅿️ Parking section and the Total's Parking row, never inside the room price |
| Cheaper garage near the hotel | SpotHero, ParkWhiz; outside the US: Parkopedia, JustPark (UK) |
| Free-parking lodging | Filter "free parking"; suburbs and motels usually include it |
| Park-and-ride | Transit agency site; park at an outer station, ride in |
| Street parking | City rules; overnight bans and permit zones are common |

A cheaper room plus paid parking can lose to a pricier room with free parking. Compare room + parking when choosing. Full procedure: `cars.md`, Parking.

## 6. No car: bus and train

A ride over ~6 h one way on a trip of 3 nights or fewer is a saving to offer, not the plan, whenever something faster fits the budget (`intake.md`, "Cheapest is not slowest"). Always show the hours each way next to a bus or train price.

Offer as a third option when cheaper than both flying and driving, or when the user has no car.

```
python3 scripts/links.py ground --from "Los Angeles, CA" --to "San Diego, CA" --depart 2027-01-15
```

Returns `rome2rio` (every mode and operator for the route, worldwide) and `wanderu` (bus and train prices for the date; US, Canada, Europe). Read fares live; then confirm on the operator's own site from the table.

| Region | Check |
|---|---|
| USA | Amtrak, FlixBus, Greyhound, Megabus; search aggregator: Wanderu |
| Canada | VIA Rail, FlixBus, Megabus |
| Europe | Trainline, Omio, national rail (DB, SNCF, Renfe, Trenitalia), FlixBus, BlaBlaCar Bus |
| UK | National Rail, Trainline, National Express, Megabus |
| Japan | JR (Shinkansen), highway buses (Willer) |
| Elsewhere | Rome2Rio for which operators run the route, then the operator's site |

Advance fares are far cheaper than walk-up. Quote the fare for the user's dates only.

The dated search will not load (common without a browser):

| You can read | Write |
|---|---|
| A dated fare on the operator's own site | The fare, linked to that page or to the Wanderu search named as a search |
| Only an undated "from $X" or average fare | `check price` in the Price cell, `from $X, undated` in Notes. It never goes in the Total |
| Nothing | `check price` with the `links.py ground` link, and the Total row says `check price` |

The ride back is its own search: `links.py ground --depart D --return D` gives a second Wanderu link for it. When they asked for bus or train, price both if you can, and put the one you could not read on the Also checked line with its link.

## 7. Outside the US

| Item | Rule |
|---|---|
| Units | Kilometres and fuel per litre; economy in L/100 km. Cost = km ÷ 100 × L/100 km × price per litre |
| Fuel price | Live national source (e.g. GlobalPetrolPrices, national auto clubs such as ADAC, RAC, CAA) |
| Tolls | France, Italy, Spain, Japan: per-distance tolls, often rivalling fuel cost. Look up live (ViaMichelin, operator sites) |
| Vignettes | Austria, Switzerland, Czechia, Slovenia, Hungary and others: prepaid sticker or e-vignette required on motorways. Check price live |
| City zones | Low-emission and congestion zones (London ULEZ and Congestion Charge, Paris Crit'Air, Italian ZTL, German Umweltzone). Fines are large; check before routing a car into a centre |
| Permit | An International Driving Permit may be required with the home licence. Check the destination's rule before renting |
| Rental border rules | Cross-border and one-way international fees; some countries excluded. Check the rental terms |
| Rail first | In Europe, Japan, South Korea, China and Taiwan, trains often beat driving on both cost and time. Check rail before costing a drive |

## 8. Worked example (ILLUSTRATIVE numbers, not real prices)

Chicago to Nashville, 2 people, 3 nights, own car. Assume: 475 mi one way, 7 h 15 m, 28 mpg (assumed), gas $3.20/gal, tolls $6 each way, hotel parking $35/night, flight $180 per person, bags $70 total, airport transfers $60 total.

| | Drive | Fly |
|---|---|---|
| Transport | 950 ÷ 28 × $3.20 = $109 | 2 × $180 = $360 |
| Tolls / bags | $12 | $70 |
| Parking / transfers | 3 × $35 = $105 | $60 |
| Total | $226 | $490 |
| Per person | $113 | $245 |

Decision: 5–8 h band with 2 people, and driving is cheaper, so drive. Parking ($105) nearly equals gas ($109): look for a hotel with free parking or a SpotHero garage.

## 9. Output

Layout: the 🚙 Drive, 🚆 Train or 🚌 Bus section in `output.md`, in place of ✈️ Flight. Nothing here overrides it.

- Drive: one bullet with `~$gas+tolls`, time, distance, and the route link. Parking goes in the 🅿️ Parking section.
- Train or bus: a table like flights, cheapest first, price for the whole group.
- Not readable live: `check price` with the link; distance and time still shown if the map gave them.
- State the assumption once: `Assumes 28 mpg, own car, wear not counted.`
