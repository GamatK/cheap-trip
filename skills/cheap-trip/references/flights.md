# Flights

Find the cheapest *sensible* flight. Prices only from live results. Never invent a fare, airline, time or flight number.

## 1. Search procedure

1. Build links:
   `python3 scripts/links.py flights --from ORIGIN --to DEST --depart YYYY-MM-DD --return YYYY-MM-DD --adults N`
   Returns `google_flights`, `kayak`, `skyscanner` URLs.
2. Kiwi.com `search-flight` tool in the session: call it first (`live-feeds.md`). Then open **Google Flights** anyway; it often has nonstops the feed lacks. Read cheapest total, cheapest nonstop, times, stops, bag icons.
3. Cross-check **one** aggregator (Kayak for US, Skyscanner for international). Keep the lower price.
4. Check carriers aggregators miss or show badly (table below) on the airline's own site.
5. Re-run with alternate airports (section 2) on both ends.
6. If the user allowed flexible dates: check ±1–3 days with the date grid / price graph. Tue/Wed/Sat departures are often cheapest; verify, don't assume.
7. No live web/browser tool: output the links.py URLs labeled "check price". No dollar figures.

| Carrier / case | Why check directly |
|---|---|
| Southwest (US) | On Google Flights and Kayak, missing from most others (e.g. Skyscanner, many OTAs). Confirm on southwest.com. |
| Allegiant (US) | Spotty aggregator coverage; flies few days per week from secondary airports. Check allegiantair.com. |
| Avelo, Breeze, Sun Country (US) | Coverage varies by site. Check direct if they serve the route. |
| Ryanair, Wizz, easyJet, other LCCs | Listed, but aggregator price is often an OTA resale. Use airline site price. |
| Any fare from an unknown OTA | Link to the airline's own page when the price is within a few dollars. |

Always link to the airline or Google Flights result, not a no-name OTA.

## 2. Alternate airports

Search the metro code or each airport. Add the transfer cost difference before calling one cheaper.

| Metro | Airports |
|---|---|
| New York | JFK, LGA, EWR (+ HPN, ISP, SWF) |
| Los Angeles | LAX, BUR, LGB, SNA, ONT |
| SF Bay | SFO, OAK, SJC |
| Chicago | ORD, MDW |
| Washington DC | DCA, IAD, BWI |
| South Florida | MIA, FLL, PBI |
| Dallas | DFW, DAL |
| Houston | IAH, HOU |
| Boston | BOS, PVD, MHT |
| Orlando / Tampa | MCO, SFB / TPA, PIE |
| Phoenix | PHX, AZA |
| London | LHR, LGW, STN, LTN, LCY, SEN |
| Paris | CDG, ORY, BVA (far) |
| Milan | MXP, LIN, BGY |
| Rome | FCO, CIA |
| Tokyo | HND, NRT |
| Osaka | KIX, ITM |
| Seoul | ICN, GMP |
| Bangkok | BKK, DMK |
| São Paulo | GRU, CGH, VCP |
| Toronto | YYZ, YTZ (+ YHM) |

Budget-carrier "city" airports can be 60–100+ km out (BVA, SEN, HHN, NYO, SWF). Count the bus fare and time.

## 3. True cost

`flight total = fare × people + bags + seats + airport transfers`

- Read the price as the **all-in total for all travelers, round trip**. Confirm the passenger count is set.
- Bags: use the traveler's answer (personal item only, carry-on, or checked bag), for every traveler. Never assume a smaller bag to make a fare look cheaper. Look up the carrier's **current** bag fee page; never quote fees from memory.
- Ultra-low-cost carriers charge for carry-on and checked bags, often more at the airport than online: Spirit, Frontier, Allegiant, Avelo, Breeze, Ryanair, Wizz Air, easyJet, Vueling, Volaris, AirAsia, Scoot. Add the fee before comparing.
- Basic economy on legacy carriers: check whether a carry-on is included (varies by airline and route). If the group needs bags, compare basic + bag fee vs. main cabin.
- Seats: assume free random seating. Add seat fees only if the user needs to sit together (e.g. kids) and the airline charges for it.
- Airport transfer into the city (train, bus, rideshare, parking at origin) counts toward the cap. Search the real fare; a cheap flight to a far airport can lose.
- Use Google Flights' bag filter where available to price with a carry-on included.
- Fare far above the budget split: check for a holiday, school break or big event on those dates (Google Flights price graph / date grid). Offer the nearest cheaper dates with their price.
- Book-first rule: fares move faster than room rates, so the answer tells the user to book the flight first. In the US, airline-direct bookings made 7+ days before departure can be cancelled free within 24 hours; mention it only if the user hesitates.

## 4. Pick rules

Whatever they chose, also price the option they did not choose (nonstop chosen: search 1 stop; a layover limit: the next longer one). If it saves $100 or more for the group it goes in Ways to save, with the extra time (`savings.md`).

The traveler's answers come first: never show a flight with more stops or a longer layover than they accepted (`flight.max_stops`, `flight.max_layover_hours` in the trip brief). Each flight line states stops and the longest layover: `1 stop · 2 h 10 m in ATL`. Nothing fits their limits: say so in one line and show the nearest option with its stops and layover.

Within those limits, cheapest **true cost** wins, unless it has any of:

| Reject if | Then |
|---|---|
| Overnight layover, unless they said any layover is fine | Show next cheapest |
| 2+ stops, unless they said that is fine | Show next cheapest |
| Arrives so late (or leaves so early) it costs an extra hotel night or loses a trip day | Show next cheapest, or add the night to its cost |
| Layover under ~45 min domestic / ~90 min international, or separate tickets | Show next cheapest |
| Total travel time more than ~2× the nonstop | Show next cheapest |

If the rejected fare is much cheaper, mention it in one short line; let the user decide.

Options to show (max 3):

| Slot | What |
|---|---|
| 1 | Cheapest that passes the rules |
| 2 | Best nonstop (if not already #1) |
| 3 | Best timing: maximizes time at destination |

Show only **1** when: the others cost over ~25% more, only one fits the budget, or all three are the same flight at different sites. Never pad with worse options.

Layout: the ✈️ Flight table in `output.md`. Price is the true-cost total for the group, with their bags. Say "cheapest found", never "guaranteed cheapest". Fares move; no booking, links only.

## One-way and multi-city

| Case | Do |
|---|---|
| Round trip asked | Also price two one-ways, mixing airlines. On budget carriers a one-way is about half a round trip, so the mix often wins. $100 or more cheaper: Ways to save. Otherwise: Also checked |
| One way asked | `links.py flights` without `--return`. International: some countries ask for proof of onward travel; one note line |
| Multi-city (A to B, later C to A) | Price three ways and use the lowest: (1) one multi-city ticket: `links.py multicity --leg A:B:DATE --leg C:A:DATE`; (2) separate one-ways (the same command gives a one-way link per leg); (3) bus or train between cities under ~5 h apart: `links.py ground` |
| Order not fixed | Try the reverse order. Flying into one city and out of another (open-jaw) saves the trip back |
| Separate tickets | If a leg is late, the next airline owes nothing. Leave a night between them, and say so in one note line when the plan depends on it |

## 5. Flights blow the budget

Try in this order, stop at the first that fits:

1. Alternate airports + bag-free packing.
2. Shift dates ±1–3 days (ask first if dates were given as fixed).
3. Drive: if under roughly 6–7 h one way, go to `drive.md`. With 3+ people driving usually wins well beyond that.
4. Bus / train (`python3 scripts/links.py ground --from A --to B --depart D` gives Rome2Rio and Wanderu links):

| Region | Check |
|---|---|
| USA / Canada | Amtrak, FlixBus, Greyhound, Megabus, regional (Brightline, VIA Rail) |
| Europe | FlixBus, national rail (DB, SNCF/Ouigo, Trenitalia/Italo, Renfe), Eurostar; compare on Trainline or Omio |
| Asia | JR / Shinkansen, KTX, China high-speed rail, 12Go for SE Asia buses/trains |
| Latin America | Long-distance coach (ADO, Busbud listings) |

5. Still over: tell the user the lowest total found and the gap. Do not shrink lodging below safe/sane to force a fit.

## 6. International

- Passport/visa: one-line reminder to check passport validity (often 6 months) and visa/eTA/ESTA/ETIAS rules on the official government site. Entry fees count toward the cap: an `Entry fees` row in the Total (`output.md`).
- Open-jaw (fly into A, out of B): price it with multi-city search when the trip covers two cities; skips the backtrack fare.
- Low-cost long-haul: check carriers such as Norse Atlantic, French bee, PLAY, ZIPAIR, Scoot, AirAsia X, Jetstar, LEVEL. Verify they still fly the route; bags and meals are extra.
- Self-transfer / separate tickets: only with a long buffer, and say plainly that a missed connection is not protected.
- Prices in other currencies: convert with the live rate and note card foreign-transaction fees may apply.
