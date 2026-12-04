# Changelog

## 0.13.1 — 2026-12-04

The leftover findings from the last tester reports.

- "Any number of stops" and "any layover" are respected: the flight guide no longer rejects 2 stops or an overnight layover when you said they are fine.
- The area guide asked for a "Stay in ..." line the layout has no place for. The area goes in the stay rows.
- Entry fees have a named row in the total.
- Comparing other dates when the same stay is not on sale; a too-good seller price when no budget is set; hostel tips on any plan.

## 0.13.0 — 2026-12-04

From a real run: asked for the budget, the traveler answered "I don't know, cheap options please".

- **No budget is now an answer.** The skill had no rule for it, so it improvised a layout its own checker rejected. Now the title ends `no budget set`, the verdict reads `💵 Lowest found: $4,947 · about $989 each · food not included`, every pick is the lowest-priced one that meets your answers, and the total has no "of $budget" and no food row. The budget question offers "Not sure, find the lowest price".
- **A cheaper flight that costs a night** may be the pick, but the note says what it costs and option ② keeps all your nights.
- **Paid things to do** stay out of a no-budget total unless you asked for that kind of thing.
- **No restating your answers** before the plan ("I'll price the plan for 5 people flying..."). The next thing you read is the title.
- The checker knows the no-budget layout and rejects a ✅ on it. One new test trip (`no-budget`), 24 in all.

## 0.12.0 — 2026-12-04

The last seven test trips were run, so all 23 have now been run at least once. 6 of 7 passed the scorer; the testers' reports found the rest.

**Wrong behaviour fixed**
- On a very small budget it never offered a hostel private room as the stay, only as a tip, so the Barcelona plan came out €162 over. Three guides gave three different rules. There is one now: a private room may be the stay when you left the type open; it stays a tip when you said hotel; a hostel whose room type cannot be read is never listed as a room.
- The checker refused a warning that the lodging guide required (a stay priced before taxes with a thin margin). Both now use the same 15% test, and a plan that only fits before taxes with no margin can no longer show ✅.
- A warning said "fix below" when no fix existed. Each kind of warning now has its own wording: over budget with a fix, over with nothing that fits, something not priced, taxes unknown, no live prices.
- "Just pick" assumed a carry-on, whose fee often cannot be read, which forced a warning onto a plan that fit. It now prices the bag the fare includes and says so.
- "Just pick" told it to write "cheapest safe area", which its own checker rejects.
- "Drive, no car rental" still got the own-car question. It now means your own car.
- A hotel was picked whose desk closes before a 12:30 AM arrival. Late arrivals now need a 24-hour desk or self check-in.

**Gaps filled**
- Resort fees (Las Vegas, Miami Beach, Orlando): looked up per hotel, or the option is ranked last and marked.
- An answer with no live prices at all now has a full layout, and its target leaves the food money out.
- A flight price from a single feed gets a Google Flights row beside it. In these runs the feed carried only one airline on two routes.
- "A long weekend in March" has a method: 3 nights, weekends compared on flight plus stay.
- One-way trips show the stay dates. One traveler is "1 person".
- Bus and train pages that will not load: what to write, and no undated "from" fare in the total.
- Over budget: savings under $100 are shown, smallest single fix first.
- `links.py flights --nonstop`, `links.py ground --return D`, `links.py airbnb --near "Area"`.

See `evals/README.md` for the scorecard.

## 0.11.0 — 2026-12-04

The test trips were run for the first time: 17 answers from 13 agents acting as Claude with the skill installed, in two rounds. 9 of 11 passed the first round, 6 of 6 the second. Their reports, not the scores, drove this release.

**Wrong behaviour fixed**
- It stopped early at 62% of the budget and refused to plan. Now it stops only when the way there is over ~80% of the budget and confirmed on a second source; otherwise it plans and warns.
- A hotel price "before taxes" could earn a clean ✅. The verdict must now say "fits before hotel taxes".
- A price cap on the flight feed hid the real fare. Removed.
- The food floor changed mid-run. It is now fixed for the whole run.
- Two opposite rules when your area does not fit, three for a hopeless budget, two for when to ask about a rental car: one rule each now.
- The checker rejected the skill's own "save your defaults?" line.

**Gaps filled**
- Day trips, one-part requests (just a hotel), "anywhere" mode and families with children each had missing rules.
- Things it could not read (a bus fare, a bag fee, a cross-check) now have a place in the answer instead of vanishing.
- A seller far below every other price is flagged, and the plan must still fit at the next price.
- "No car", "near the beach" and "A then B" are no longer ambiguous.
- `links.py hotels --rooms N --children N`, `links.py airbnb --children N`.

**Questions**
- Flight questions are worded "If you fly: ..." while the way there is open; "When?" also asks the nights; an option that makes no sense is dropped; an obviously hopeless budget is checked before asking anything else.

See `evals/README.md` for the scorecard and `evals/runs/` for every answer.

## 0.10.0 — 2026-12-03

One full pass over every guide and script, instead of one fix per run.

**Rules that contradicted each other**
- Hotel parking was counted twice (inside the room price and in the Parking row). It now lives in the Parking row only.
- An older drive-or-fly table recommended long drives that the "cheapest is not slowest" rule forbids. Short trips now override it.
- The main file pointed at a section that no longer existed ("Budget can't be met"). There is now an "Over budget" section.
- One line said ages are asked only when flying; they are always asked. Another said to "assume defaults". A shorthand request was told to "ask nothing".
- Parking was listed as something to estimate, while the checker forbids estimated parking prices.

**A priority order, so new situations don't need new rules**
What you said, then whether you can do it (ages, beds), then fitting the budget, then your time, then area and quality, then price.

**Checker**
- Catches a priced section left out of the total, and paid activities left out of it.
- Counts "2 adults + 2 kids" as four people.
- Accepts "2 queens" and similar as a bed description (it used to reject its own example).
- A day trip by car needs a Parking section too.

**Smaller**
- One batch of questions, always: a bare `/trip` no longer asks a short question first and the rest second.
- `links.py cars --driver-age N` pre-sets the driver's age on Turo and Expedia.
- The skill knows its own version: ask it "version". A test keeps the version numbers in step.

## 0.9.4 — 2026-12-03

From a real run that picked a 10-hour bus each way for a 3-night trip:
- **Cheapest is not slowest.** On a short trip, a ride over ~6 hours each way is offered as a saving with its hours, not chosen as the plan, when a faster option fits the budget.
- The transport question now offers bus or train by name.
- If you skip the own-car question it no longer just assumes: it also prices the drive in your own car and shows what it would save.

## 0.9.3 — 2026-12-03

- Stays inside the area you asked for now come first and are the ones counted in the total. A place outside it is shown only if it saves $100 or more.

## 0.9.2 — 2026-12-03

Fixes from a second full review:
- **Any currency now works.** Budgets in yen, rupees, Swiss francs, Canadian dollars and 40 other currencies could never pass the checker; they do now. Amounts are written currency first: `¥90,000`, `CHF 900`.
- A road trip in your own car no longer fails the check when you also said yes to "a car".
- Nights are read from the Stay rows, so a trip across the end of February is counted right.
- Smaller: the scorer allows the longer question list; one rule about when to ask fly-or-drive contradicted another; the README now lists everything `remember` can store, including ages.

## 0.9.1 — 2026-12-03

From a real "anywhere" run that priced a drive as a rental without asking:
- **Asks whether you have your own car.** Two separate questions now: your own car for the drive, and renting one where you land (yes / no / only if the place needs one). A drive in your own car is priced as gas, tolls and parking, never a rental.
- "Anywhere" mode leaves out places you say you've already been.
- One currency per summary; the checker rejects mixed symbols.
- The hotel name check is now a warning: booking sites keep old web addresses after a hotel changes brand.

## 0.9.0 — 2026-12-03

- **Multi-city trips.** A Route section with every leg priced, one Stay section per city, and the reverse order checked. New `links.py multicity` (Kayak multi-city search plus a one-way search per leg).
- **One-way trips**, and round trips are always compared with two one-ways.
- **Ages.** It asks the oldest and youngest traveler's age, then checks hotel minimum check-in age (in each stay's Notes), young-driver fees, and age limits at venues.
- **Your answers hold.** A car, hotel type, nonstop or area you asked for is never swapped out to make the plan fit; the verdict warns and the first tip is the fix. The checker takes `--car yes|no` to enforce it.
- The Car section states which driver age the prices are for.
- Example cities in the guides no longer lean on one home city.
- 22 test trips (added multi-city, one-way, travelers under 21).

## 0.8.2 — 2026-12-03

Fixes from a full review:
- Four guides still showed the old one-line answer format; the layout now lives only in `output.md`.
- Food floor no longer grows with the trip size: it is the food share, capped at a lean $25 a person a day. The old rule would have flagged a plan with $28 a person a day as failing.
- Test trips updated to the current layout; added one that checks it asks everything (19 trips).
- Hotel name check no longer relies on a hard-coded city name.
- README says plainly what the price feeds receive.

## 0.8.1 — 2026-12-03

- Verdict shows food money per person per day: `✅ Fits · $249 left for food · about $28 a person a day`.
- Hotel name check: the checker rejects a stay whose link address names a different property than the row.

## 0.8.0 — 2026-12-03

- **🅿️ Parking section** on any trip with a car: where to park at the hotel and near each activity, with price and opening hours. Stays with parking included are preferred, and room + parking is what gets compared.
- **"Also checked" line**: the alternatives it priced and what each would save, so you can see the search happened.
- **Honest about the area.** If the area you asked for doesn't fit, it says how far out it put you and still shows the cheapest option inside your area.
- **Paid highlights** when the budget has room, not only free things.
- Nothing is written above the title any more.

## 0.7.0 — 2026-12-03

From a real Nashville run that came back $47 over with no food money:
- **Verdict line** under the title: `✅ Fits · $215 left for food` or `⚠️ $47 over · fix below`.
- **No food money counts as not fitting.** "Left for food" is always the real number, negative when over.
- If one change within what you asked for makes the plan fit, it makes that change before answering.
- **Car prices must be read, not estimated.** The checker rejects `~` car totals.
- **Links go to the thing named.** Two options can't share a link; a search page has to be called a search.
- **Stay table has a Notes column** for beds, parking and breakfast. With 3+ people it must say the beds.
- Every Ways to save tip needs its amount and a link to where the number came from.

## 0.6.0 — 2026-12-03

- **🚗 Car section.** When you rent, you get a table of up to 3 cars (Turo, a rental counter, an off-airport pickup) with the all-in total, like flights and stays.
- **Asks the oldest driver's age** and prices the car for that age. If someone 25 or older can book, it says so: that avoids the young-driver fee.

## 0.5.1 — 2026-12-03

- People and budget now sit in the title: `Chicago · May 14–17 · 2 people · $900`.

## 0.5.0 — 2026-12-03

From the second real run:
- **A summary you can read.** One section per topic with space between them: tables for flights and stays, a Total table, short cells. The checker rejects crammed or out-of-order summaries.
- **💡 Ways to save.** It always prices what you did not choose (one stop when you asked for nonstop, an Airbnb for 4+ people, nearby dates and airports) and shows it only if it saves $100 or more. Also member prices and discounts seen on the page. Never invented codes.
- **Asks about bags**: personal item, carry-on, or checked. No more assuming the smallest bag.
- Things to do: up to 5.

## 0.4.1 — 2026-12-03

From the first real run in the Claude app:
- **Asks instead of assuming.** People, hotel or Airbnb, car, where to stay, and for flights nonstop or stops and the longest layover. All in one batch. `just pick` skips them.
- **Layout fix.** Options now use ① ② ③; "1. 2. 3." lists swallowed the lines after them.
- **No dorm beds** unless you asked for a hostel. The checker rejects them.
- Flight lines state stops and layover time. `remember` can store your stop and layover limits.

## 0.4.0 — 2026-12-03

- **Live price feeds, free.** Uses Kiwi.com's flight feed and trivago's hotel feed when connected: priced results in seconds, no key. The Claude Code plugin connects both (`.mcp.json`); in the Claude app, add them as connectors.
- Feeds are a first source, not the only one: Google Flights and a booking site are still cross-checked. In testing, Kiwi's cheapest New York to Miami fare was $778 with a stop while Google Flights had a $752 nonstop.
- New guide: `references/live-feeds.md`.

## 0.3.0 — 2026-12-03

- **Checks its own math.** `check_answer.py` re-adds every answer before it is sent: sums, budget cap, per-person share, food money, 3-option limit, links, filler words.
- **Remembers you.** `remember: I fly from DEN, 2 of us, hotels, no car` saves trip defaults; `forget` clears them. Trip defaults only, nothing personal.
- **`recheck`.** Re-reads the prices on an earlier plan and shows only what moved.
- **Other currencies.** `--currency EUR` on flight, hotel, rental and explore links. Booking, Airbnb and Skyscanner switch; the rest are converted and marked `~`.
- **18 test trips** with a scorer (`evals/`), so changes can be measured. No full run recorded yet.
- Things to do: at most 3, to match the rest of the answer.

## 0.2.0 — 2026-12-03

**Easier to use**
- One-click download: `cheap-trip.zip` on every release, ready to upload to the Claude app.
- One-word follow-ups: `cheaper`, `nicer`, `closer`, `+1 night`, `no car`, `swap 2`, `days`, `why 1`.
- "Anywhere" mode: no destination yet? It shows 3 places you can reach on the budget.
- Bare `/trip` now answers with a one-line example instead of a list of questions.

**Better advice**
- Fail fast: if transport alone eats the budget, it says so first with two priced ways out.
- Food money: the total line shows what is left for food.
- Getting around without a car (airport ride, transit pass) is priced and shown.
- Each answer says when prices were checked and what to book first.
- Unusually high prices trigger a holiday/event check and cheaper nearby dates.
- Bus and train links (Rome2Rio, Wanderu).

**Fixes**
- Google Flights, Google Hotels, Kayak cars and GetYourGuide links, after opening every link live.
- Dorm beds are no longer treated as rooms.
- URL templates for when Python cannot run (`references/links.md`).

## 0.1.0 — 2026-12-03

First version.
