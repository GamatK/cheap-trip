# Cars

Default answer: **no car**. Recommend one only when it is cheaper all-in than the alternative, or the trip cannot work without it.
Lodging location decides most of this: read `where-to-stay.md` first. A slightly dearer room near transit often beats a cheap room plus a car.

## 1. Need a car?

| Trip type | 1-2 people | 3-5 people | 6+ people |
|---|---|---|---|
| Dense transit city (NYC, Chicago, DC, SF, London, Tokyo, Paris) | none | none | none |
| Car city, staying central (LA, Miami, Austin, Nashville) | rideshare-only | compare rideshare vs rent | rent (minivan) or 2 rideshares |
| Car city, staying outside the core / spread-out plans | rent whole trip | rent whole trip | rent whole trip |
| Resort, national park, rural, island without transit | rent whole trip | rent whole trip | rent whole trip |
| City trip + 1 day trip | rent 1 day only | rent 1 day only | rent 1 day only |
| City trip + 2 or more day trips | compare 1-day rentals vs whole trip | same | same |
| Driving to the destination (`drive.md`) | own car; add parking only | same | same |

Rules:
- Dense city + rental = pay for parking and never use it. Say no.
- 1-day rental: pick up in the city (not the airport) on the day-trip morning, return same evening. No overnight parking.
- Before renting for a day trip, check a bus/train/tour to the same place (`activities.md`).
- Airport to hotel alone never justifies a rental. Use transit, shuttle or one rideshare.
- Any driver constraint in section 5 fails -> fall back to rideshare/transit.

## 2. Turo vs rental counter vs rideshare

| | Best for | Fees that change the real price |
|---|---|---|
| **Turo** (peer-to-peer) | Cheap older cars, specific models, drivers who meet its age rules, pickup near lodging | Trip fee; protection plan (per tier); delivery fee (airport or address); daily mileage limit + per-mile overage; young-driver fee; cleaning/fuel/late-return charges; airport parking or lot fees passed on by the host; deposit on some trips |
| **Rental counter** (via Kayak/Expedia) | Unlimited mileage, one-way trips, long drives, last-minute, breakdown swap | Airport concession/facility fees; state and local taxes; under-25 fee; one-way/drop fee; additional-driver fee; CDW/LDW and liability upsell; fuel policy (prepaid vs full-to-full); tolls transponder fee; deposit hold; debit-card rules (extra hold, credit check, proof of return travel, or refusal) |
| **Rideshare / taxi** (Uber, Lyft, Bolt, Grab, local) | A few short trips per day, no parking, nobody wants to drive | Surge pricing; airport pickup surcharge; larger-vehicle price for 5+ people; tips; poor coverage in parks and rural areas |

- **Do not hard-code any fee amount.** Look up the current figure live for this city, company and driver age. Fees change by location and date.
- Read the fee from the checkout page, not the search card. Search cards usually exclude taxes and fees.
- Insurance: do not assume the user's card or personal policy covers them. State "insurance: check your card/policy" unless the user said they have cover. Card cover often excludes Turo, vans, trucks and some countries.

## 3. Search procedure

1. Run `python3 scripts/links.py cars --city C --pickup YYYY-MM-DD --dropoff YYYY-MM-DD --driver-age N` (the oldest traveler's age; it pre-sets the age on Turo and Expedia, set it by hand on the others). Returns Kayak, Expedia and Turo links.
2. Open each link (browser or web search). For each, take the cheapest car that seats the group plus bags.
3. Record the **all-in checkout total**, not the daily headline rate. On Turo include trip fee, the cheapest acceptable protection plan and delivery. On rental sites include taxes and fees.
4. Re-run with an **off-airport / city pickup**. Often cheaper (no airport fees). Add the transfer cost both ways (transit fare or rideshare) and check the branch opening hours against arrival and departure times. Keep whichever total is lower.
5. Extra places to check:

| Where | When |
|---|---|
| Costco Travel, other warehouse-club portals | User says they are a member. Often includes an additional driver; verify live. |
| AutoSlash | US trips; applies coupons and tracks price drops. Quote arrives by email, so give it as a link, not a price. |
| Discover Cars, Rentalcars.com | Outside the US. Add the local leader if web search shows one. |
| Membership rates (AAA, AARP, employer, airline) | Only if the user mentions them. May waive the young-driver fee; verify live. |

6. Outside the US: Turo operates only in some countries. **Verify live** with web search which countries it serves now before linking it. Skip the Turo line when it does not serve the destination.
7. Prefer free-cancellation, pay-later rates. Say so only if the page shows it.
8. No live tool: output the search links labeled "check price". Never estimate a rate.

## 4. All-in cost

```
car total = (daily rate x days)
          + taxes and fees (checkout page)
          + insurance, if the driver has none
          + gas (planned miles / mpg x local price, looked up live)
          + parking at the hotel x nights
          + parking and tolls at destinations
          + transfer to an off-airport pickup, both ways
```

- Rental days are 24-hour blocks from pickup time. Returning later than the pickup hour can add a day.
- Hotel parking: read it from the hotel listing (`lodging.md`). Downtown hotels often charge per night; unknown -> "parking: check".
- EVs: replace gas with charging cost; check the return charge-level rule.
- **Compare against rideshare.** List the planned rides (airport both ways + daily trips), get a live fare estimate for each, sum them. Recommend the cheaper of car total vs rideshare total. Within about 10% -> choose rideshare (no deposit, no parking risk).
- The car total, not the daily rate, goes into `scripts/budget.py`. The budget cap includes all of it.
- Any figure not found live stays out of the total and is flagged "check price". Never fill a gap with a guess.

## 5. Driver constraints

**The oldest traveler's age comes from intake (it is always asked).** Price the car for that person as the driver, unless they say someone else drives. Age changes the price more than the car does. Under the Car table, write which age the prices are for: `- Priced for a driver aged 25+`.

- Read the total from the page with the age set. A guessed fee (`~$100 under-25 fee`) is not a price: the checker rejects `~` car prices. Page unreadable: `check price`.
- Search and price with that driver's age set on the site (Turo, Kayak and the rental counters all have an age field). Never quote the default 25+ rate to a younger driver.
- The oldest eligible driver should be the one who books and drives: 25 or older avoids the young-driver fee. Say so in one note when the group has both: `book under the 25+ driver`.
- 21–24: add the young-driver fee to the total; check Turo's young-driver rules for that car. Under 21: many companies will not rent; say which do, read live.
- Adding a second, younger driver can bring the fee back. Mention it only if they ask for two drivers.
- Abroad, some companies also set an upper age limit or a senior fee. Check when the driver is 70+.

Check before recommending. Ask only if unknown and it changes the answer.

| Constraint | Check |
|---|---|
| Age under 25 | Young-driver fee applies at most companies and on Turo. Look up the amount and add it. Some car classes are barred. |
| Age under 21 | Many companies refuse; minimum age varies by company, state and country. Verify live or drop the car. |
| Age 70+ abroad | Some countries and companies set an upper age limit or extra fee. Verify live. |
| Licence abroad | Check if the destination requires an International Driving Permit or a translation alongside the home licence. Verify live per country. |
| Payment card | Most counters want a credit card in the driver's name for the deposit hold. Debit-card rules vary by company and branch. Verify live. |
| Deposit hold | The hold ties up available credit for the trip. Mention it when the budget is tight. |
| Transmission | Outside North America the cheapest cars are manual. Filter to automatic unless the user drives manual; price the automatic. |
| Driving side | Flag left-hand-traffic countries (UK, Ireland, Japan, Australia, NZ, South Africa, India, Thailand, and others). |
| Cross-border / ferries | Often banned or surcharged. Check the rental terms if the route crosses a border. |
| Local access rules | Low-emission or restricted-traffic zones, vignettes, winter-tyre rules. Check when driving into European city centres or mountain areas. |

## 6. Parking (any trip with a car)

A car is not priced until its parking is. Do this for a rental and for the traveler's own car.

1. **Stay first.** Filter stays for free or included parking and prefer them: compare `room + parking` totals, never room alone. Put the parking fact in the stay's Notes (`parking incl.`, `parking $35/night`).
2. **Hotel charges for parking:** look for a cheaper garage within a few minutes' walk (SpotHero, ParkWhiz, the city's public garages; abroad Parkopedia). Take the cheaper of the two.
3. **Each activity or area they will drive to:** the closest lot that is also the cheapest found. The attraction's own "parking" page first, then the apps. A deal found on Groupon or elsewhere gets the same: where to park for it.
4. **Read and report three things:** the place (as a link), the price (`$12/day`, `$3/h`, `free`), and the hours it is open, with overnight rules when they stay late. Street parking only with the posted rule read live.
5. Not readable: `check price` and `check hours` with the search link. Never a guessed rate.
6. Add it up into the Total's Parking row: nights at the hotel + each paid visit, times the number of cars. It is counted there only, never also inside the room price. Parking that comes with an entry fee is written `in the $20 entry` and counted once, under Things to do. Hours not published: `check hours`.

These go in the 🅿️ Parking section (`output.md`): one row per place, hotel first.

## 7. No car: getting around

Price it; it counts toward the cap and gets its own line.

| Cost | How to price (live) |
|---|---|
| Airport to stay, both ways | Official transit or airport site for the train/bus fare. Compare with one rideshare estimate when 3+ people share it |
| Local transit | Transit agency site. Day or multi-day pass vs pay-per-ride: `rides per day × fare × days` against the pass price. Buy the pass only if it wins |
| Rideshare gaps | Late nights, places transit misses. Count the planned rides only |
| Free | Walking, free trolleys/shuttles, hotel shuttle. Check they run on the trip days |

- Multiply fares by people. Kids' fares differ; check.
- The ride from home to their own airport or station is not counted unless they ask.
- Bike/scooter share: only if the user asked.
- These are bullets in the 🚇 Getting around section (`output.md`). No live fare: `check price` with the transit agency's fares page if you read it, else the `links.py ground --from "<airport>" --to "<area>"` link.
- Everything walkable from the stay and the airport ride is the only cost: put that one fare on the line.

## 8. Pick rules and output

Layout: the 🚗 Car table in `output.md`. Nothing here overrides it.

| Situation | Show |
|---|---|
| No car needed | No Car section. First bullet of Getting around: `Car: not needed, walkable` (or `transit`) |
| Car only for a day trip | One row, cheapest 1-day option, with the day in Notes: `1 day (Sat)` |
| Car needed | Up to 3 rows, cheapest all-in first |
| Only one source has a live price | That line, then the other links labeled "check price" |
| No live prices at all | The 3 search links labeled "check price" |
| Nothing fits the budget | Cheapest found plus how far over, or drop the car and say what changes |

These go in the 🚗 Car section of the summary (`output.md`): a table of up to 3 cars, total for the trip with all fees for the driver's age.

Choosing the 3:
1. **Cheapest found** all-in, any source.
2. Cheapest from the **other source type** (if #1 is Turo, show the best counter rental; and the reverse).
3. A real alternative: off-airport pickup, the next size up when the group plus bags is tight, or rideshare-only if within about 20% of #1.

- Never show 3 near-identical cars from one site. Drop a slot instead of padding.
- Sort by all-in total. The Total column is the whole trip, never a per-day rate.
- Each row: total, car class or model (the link), source and pickup, one note.
- Add a short flag only when it changes the decision: `under-25 fee incl.`, `200 mi/day limit`, `manual`, `off-airport`, `+ parking $X/night`.
- Say "cheapest found", never "cheapest". Links only; never book, reserve or pay.
