# Lodging

Find up to 3 places to stay, aiming at `lodging_per_night` (a starting target from `scripts/budget.py`, not a cap), inside the area chosen in `where-to-stay.md`.

Hard rules: prices, names and ratings come only from live search/browser results. Never invent them. No live tool -> output the search links labeled "check price". Say "cheapest found". Links only; never book or pay.

## 1. Hotel or rental?

| Situation | Search first | Why |
|---|---|---|
| 1–2 people, 1–3 nights | Hotel | Cleaning + service fees wreck short rental stays |
| 1–2 people, 4 nights | Both | Compare totals |
| 4+ people | Rental (Airbnb/Vrbo) | One rental usually beats 2+ rooms |
| 5+ nights, any size | Rental | Weekly discounts; cleaning fee spread thin |
| Kitchen needed (food budget tight, kids, diet) | Rental or aparthotel | Saved meals count toward the budget |
| 3 people | Both | One room with 2 beds vs. small rental |
| `budget.py` prints `lodging_per_night_low`, or no hotel or rental in the area fits the budget | Hostel **private rooms** and guesthouses, alongside hotels | Often the only thing that fits. See "Hostels" below |
| Car on the trip, big city | Hotel/rental with free parking | Parking can cost $30–70/night |
| Late arrival / 1-night stopover | Hotel | 24h desk, no check-in coordination |

Always price the type they did not choose as well, whatever the group size (`savings.md`). With 4 or more people, search one Airbnb/Vrbo for the whole group even if they said hotel: split between them it usually beats several rooms. $100 or more saved: it goes in Ways to save.

Cleaning-fee test: `(nightly × nights + cleaning + service + tax) ÷ nights`. If that is over the hotel all-in rate, pick the hotel.

Hostels, one rule for every file:

| Traveler said | A hostel private room is |
|---|---|
| "Hostel", or left the type to you ("cheapest", "just pick"), and hotels do not fit | A normal Stay row, even option ①, when it passes the quality floor. Notes say `hostel, private room` and `shared bath` if so |
| "Hotel" or "Airbnb" | A Ways to save bullet only. Their answer stays option ① |
| Anything, but the room type cannot be read (a feed lists the hostel without saying dorm or private) | A Ways to save bullet at most, with `room type: ask`. Never a Stay row |

A guesthouse room with a shared bathroom follows the same table. A dorm bed is listed only when they asked for a hostel or a shared room.

## 2. Search procedure

Build links:

```
python3 scripts/links.py hotels --city "City, ST" --checkin D --checkout D --adults N --max-price PER_NIGHT --near "Area"
python3 scripts/links.py airbnb --city "City, ST" --checkin D --checkout D --adults N --max-price PER_NIGHT
```

trivago tool in the session: call `trivago-accommodation-radius-search` first (`live-feeds.md`), then cross-check the pick on one site below.

Hotels:
1. Open `google_hotels` (aggregates most sites). Sort by price, filter rating 4.0+, read the map for the chosen area.
2. Take the 4–6 cheapest that pass the quality floor.
3. Cross-check the 1–2 cheapest on `booking` and the hotel's own site (member/direct rates are sometimes lower).
4. Use `hotels_com`, `expedia`, `kayak` only if the first two disagree or return little.
5. Hostels (very low cap): search "hostel <city>" on Hostelworld / Booking property-type filter.

Live-search traps (seen in real runs):

| Trap | Do |
|---|---|
| Price-sorted results start with dorm beds ("Bed in 8-Bed Dormitory") | Read the room type on every card. Never list a dorm bed unless the user asked for a hostel or shared room (`check_answer.py` rejects it). Label a hostel private room as such |
| Booking shows `Per night $X` and the stay total, taxes not always included | Open the listing for the all-in total before quoting |
| `--max-price` only filters Booking and Airbnb | Google Hotels, Hotels.com, Expedia, Kayak, Vrbo links open unfiltered, sorted by price where supported |
| Kayak hotels link opens a pre-filled search form, not results | Use it as a `check price` link only |
| Listings with under ~20 reviews scoring 10 | Fail the review-count floor; skip |

Rentals:
1. Open `airbnb` and `vrbo`. Turn on total-price display (fees included).
2. Filter: entire place (or private room if cap is very low), guest count = headcount, beds >= needed.
3. Take the 4–6 cheapest totals that pass the floor.

Same property on several sites -> link the cheapest found all-in price. Link the property page with dates filled in, not a search page, when possible.

## 3. All-in price rule

Compare **total for the stay**, then divide by nights for the displayed `/night`.

Total = room rate × nights + taxes + resort/destination/amenity fee + cleaning fee + service fee + tourist tax paid on site.

Parking is not part of the room price: it has its own row in the 🅿️ Parking section and the Total. On a trip with a car, choose between stays on room + parking, then show the two separately.

| Fee trap | Where | What to do |
|---|---|---|
| Resort fee | Las Vegas, Orlando, Hawaii, beach resorts | Add per night; often not in the headline rate |
| Resort / amenity fee | Miami Beach | Add per night |
| Destination / facility fee | NYC, some big-city hotels | Add per night |
| Cleaning + service fee | Airbnb, Vrbo | Use total-price view; brutal on 1–2 nights |
| City tourist tax, paid at property | Much of Europe (Italy, France, Spain, Netherlands, Germany...), per person per night | Add it; usually not in the online total |
| Hotel parking | Any downtown | Add per night or pick a place with free parking |
| Extra-guest fee | Rentals, some hotels over 2 adults | Search with the real headcount |
| Currency / "pay at property" | Abroad | Convert to user's currency; note it is approximate |
| Non-refundable rate | Everywhere | Label it; see quality floor |

Fee amount not visible in the results -> read it from the booking page. Still unknown -> `before taxes` in Notes (table below).

Resort-fee places (the first three rows above): search "<hotel name> resort fee" and add what the hotel publishes to the nightly price. Not found: `+ resort fee: ask` in Notes, rank the option after every stay with a known all-in price, and never make it option ① while a stay with a known price fits.

The nightly target may be exceeded when the whole trip still fits the total with the food floor. Only the total is a hard cap.

When the listing cannot be opened (a feed price, a blocked page):

| Unknown | Write | Effect |
|---|---|---|
| Taxes and fees | `before taxes` in Notes | The verdict reads `✅ Fits before hotel taxes · ...`. If adding 15% of the stay would break the budget or the food floor, it reads `⚠️ Fits before hotel taxes, but they may leave under $150 for food` (the food floor), with no fix needed. `check_answer.py` applies the same 15% test |
| Beds | `beds: ask` | None |
| Check-in age | `check-in age: ask` | None. Sites disagree (18 on one, 21 on another): use the stricter one |

Rates 2x the split or more across the whole area: an event or holiday is likely. Search "<city> events <dates>", then offer the nearest dates where rates drop, with the price.

What the words mean, and what to distrust:

- **Hotel** is a private room with its own bathroom, in a hotel, guesthouse or B&B. Hostels and whole apartments are other types ("Hostels" in section 1). A bathroom that is private but outside the room, or shared: say so in Notes. Not stated: `private bath: ask`.
- **Airbnb** is a whole-home rental from Airbnb or Vrbo. Name the site in Notes.
- A tax you found and added (a city tax per person per night) is written `incl. city tax`. The 15% test is only for taxes you could not find, never on top of ones you added. Only last year's rate is published: use it and say so on the last line (`city tax at the 2026 rate`). City tax added but other taxes still unknown: write both, `incl. €21 city tax · before other taxes`.
- One seller 40% or more below every other price for the same room: add `far below other sellers: confirm`, and make sure the plan still fits at the next price. If it would not, the verdict is ⚠️. With no budget set, show the next price in Notes instead (`next seller $148`).
- A group needing more than one room: say `2 rooms` and price them together. Parking is per car.

## 4. Quality floor

Car on the trip: free or included parking is a first filter, and the price compared is always room + parking (`cars.md`, Parking).

Name check: write the property name exactly as the linked page shows it. A link whose address names a different hotel than your row means you mixed up two listings: re-open it before quoting.

Check-in rules, read from the listing's policies / house rules / "fine print" every time:

| Rule | Do |
|---|---|
| Minimum check-in age (18, 21, sometimes 25 in resort and party areas) | Compare with the oldest traveler. Too young: drop the stay. Otherwise put it in Notes: `check-in 21+` |
| Not stated on the page | Notes: `check-in age: ask`. Never guess |
| Airbnb / Vrbo | The account holder must be 18+; some hosts set 21+ or 25+ or ban parties. Read the house rules |
| Deposit or card hold at check-in | In Notes when it is large or cash-only: `$100 hold`. It is not a cost, but they need the money available |
| Credit card in the guest's name, ID required | Mention only when the page says a debit card or cash is refused |
| Guests under 18 | Must share a room with an adult; check the listing's child policy and occupancy |
| They arrive after ~11 PM or before ~7 AM (read the flight or ride times) | The stay needs a 24 h desk or self check-in, read from the listing. Desk closed when they arrive: drop the stay. Not stated: `late check-in: ask` in Notes |

Beds must fit the group: 3 adults need two real beds, or the Notes say plainly `1 queen + sofa bed`. Prefer two real beds when the price is within ~10%.

| Check | Default minimum |
|---|---|
| Score | 8.0/10 (Booking) or 4.0/5 (Google, Airbnb 4.5/5) |
| Review count | 100+ hotels, 20+ rentals, 50+ hostels |
| Recent reviews (last ~6 months) | No bedbugs, roaches, mold, theft, break-ins, unsafe block, fake photos, host cancellations |
| Rental host | Not brand new with zero reviews |
| Bathroom | Private, unless user accepted hostel/shared |
| Cancellation | Prefer free cancellation when within ~10% of the non-refundable price |

Sites disagree on a rating: use the one with the most reviews and put the other in Notes when it is under the floor (`7.2 on Stayz`).

Skip anything failing the red-flag check, whatever the price. Lower the score floor (to 7.5 / 3.8) only after the over-budget levers in section 7, and say so in one short line.

## 5. Picking the 3

The area they asked for outranks price. Inside the area first; a place outside it earns a slot only by saving $100 or more over the stay, and never takes slot ① while an in-area stay fits the budget (`output.md`).


| Slot | Pick |
|---|---|
| 1 | Cheapest all-in that passes the floor in the chosen area |
| 2 | Best value: highest rating + best location per dollar |
| 3 | Best location still under the cap (walkable to the trip's main things / transit) |

- All three inside the area from `where-to-stay.md`.
- Order cheapest first. Nothing in the area fits the budget: show only the cheapest stay there as option ① and let the verdict warn; do not list dearer ones.
- Three different properties. Mix hotel and rental if both fit.
- Fewer than 3 fit, and you chose the area: widen it along transit lines before lowering quality. They named the area: never widen it; a find outside it goes in Ways to save. Still fewer -> show what exists, do not pad.

## 6. Groups

| Headcount | Hotel rooms | Compare against |
|---|---|---|
| 1–2 | 1 room | — |
| 3–4 | 1 room with 2 queens/doubles (check max occupancy) or 2 rooms | 1 rental, 2 bedrooms |
| 5–6 | 2 rooms (3 if couples need privacy) | 1 rental, 3 bedrooms |
| 7+ | 3+ rooms | 1 large rental or 2 rentals close together |

- Compare **total for the group for the stay**: `rooms × all-in rate × nights` vs. rental all-in total.
- Search with the real headcount; never 2 adults for a group of 5.
- Count real beds, not sofa beds, unless the user said that is fine.
- 5 or more people: a stay whose beds you could not read is never option ① while one with known beds exists. If none has, say `beds for 5: ask before booking` in Notes.
- Kids: enter ages when the site asks; many hotels sleep kids free in existing beds.
- Displayed price is the group total per night; add per-person in brackets if the group splits costs.

## 7. Over budget — levers, in order

1. Shift the area one transit stop/line out (keep the ride under ~30 min; up to ~45 min when nothing closer fits, with the ride time in the Area cell).
2. Drop a star class (4★ -> 3★, 3★ -> 2★ / motel with good reviews).
3. Hostel private room, private room in a rental, or guesthouse ("Hostels" in section 1).
4. Shorten the stay by a night (ask first; one line).
5. Shift dates off the weekend / event if the user is flexible.
6. Move budget from another category (re-run `budget.py`).

Nothing works -> say so in one line with the cheapest all-in price found and the gap to the cap.

## 8. Output

Layout: the 🏨 Stay table in `output.md` (Per night, Place, Area, Rating, Notes). Nothing here overrides it.

- Price = all-in per night, for the whole group.
- Notes: beds (always with 3+ people), `parking incl.` / `parking $35/night`, `breakfast`, `free cancel`, `kitchen`, `2 rooms`, `+ city tax on site`.
- No live prices: the cell says `check price` and links the pre-filled search.
