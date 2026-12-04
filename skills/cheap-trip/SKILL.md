---
name: cheap-trip
description: Plan the cheapest trip that fits a total budget - use when the user asks for a trip, vacation, weekend getaway, cheap flights, a hotel or Airbnb, a rental car or Turo, a road trip, bus or train, things to do (Groupon, TripAdvisor, Viator), "where can I go for $X", or says "under $X" / "on a budget" for any city in the USA or the world.
---

# cheap-trip

Find transport, a place to stay, a car (only if needed) and things to do, all under one total budget. Answer with a clean, sectioned summary: tables for choices, short cells, links, a total, and ways to save.

Version 0.13.1. If the traveler asks which version this is, reply `cheap-trip 0.13.1`.

Paths below are relative to this skill folder.

## When rules pull in different directions

Decide in this order. A lower line never overrides a higher one.

1. **What the traveler said.** Their answers and limits, exactly.
2. **Whether they can do it.** Age rules, enough beds, places open on those days.
3. **It fits.** Total within the budget, with at least `food_floor` left for food.
4. **Their time.** Do not spend the trip in transit to save a little.
5. **Where, then how good.** The area they asked for, then the quality floor.
6. **Price.** Only now: the lowest total.

When a higher line forces a worse lower one (their car breaks the budget, nothing in their area fits), keep the higher one, say so in the verdict, and make the change that would fix it the first Ways to save bullet.

## Workflow

Work silently. Write nothing between steps, not even progress notes like "reloading the page" or "pricing flights first": the first thing the traveler reads is either the one batch of questions or the summary title. After they answer the questions, do not confirm or repeat their answers ("I'll price the plan for 5 people flying..."): go straight to the tools, and the next thing they read is the title.

1. **Intake.** Run `python3 scripts/prefs.py show`: saved values are this traveler's defaults (what they type now always wins). Read `references/intake.md`. Need: origin, destination, dates, people, total budget. Ask for everything missing in ONE batch, together with the questions `intake.md` says are always asked, unless already answered. Never assumed: people, the ages of the oldest and youngest traveler, hotel or Airbnb, stay area, whether they have their own car to drive, whether to rent one where they land, and (when flying) stops, longest layover and bags. Ask unless said, saved, or the user says "just pick". Never ask twice. No destination ("anywhere", "somewhere warm"): use Anywhere mode below. Trip basics all known and the budget looks far too small: check the lowest fare first and fail fast instead of asking (`intake.md`, "Check the budget before asking the rest").
2. **Split the budget.**
   `python3 scripts/budget.py --total N --people N --nights N --transport fly|drive|none --car yes|no`
   `split` is a starting target; only the total is fixed. Act on `notes` (table below). Bus or train: use `--transport drive`. One part only (just a hotel, just flights): skip this step; the cap they gave is the budget. They do not know their budget: skip this step and step 11, and build the lowest-priced plan in the "No budget" layout of `references/output.md`.
3. **Price the biggest cost first.** Get the live transport price before anything else (`references/drive.md`; flying: `references/flights.md`). If the cheapest way there, with their bags, is over ~80% of the total and a second source confirms it, stop and use "Fail fast" in `references/output.md`. Otherwise build the plan; the verdict warns if it ends up over.
4. **Fly, drive, or bus/train.** Compare the real totals and the hours. Cheapest does not mean slowest: on a short trip a ride over ~6 h each way is a tip in Ways to save, not the plan, when something faster fits (`references/intake.md`). Rerun `budget.py` with `--spent-transport X`.
5. **Car and area.** Their answer on a car stands; `references/cars.md` decides only when they left it to you ("only if the place needs one"). `references/where-to-stay.md` picks the area. Decide together: a cheap stay far out that forces a car is not cheap.
6. **Lodging.** `references/lodging.md`. Hotel and Airbnb/Vrbo, compared on the all-in total for the stay.
7. **Getting around.** No rental: price the airport transfer and local transit ("No car: getting around" in `references/cars.md`). Driving their own car: the section says `Car: your own` and lists only transit they will still use.
8. **Parking.** Any car on the trip, own or rented: "Parking" in `references/cars.md`. Hotel parking first, then where to park for each activity, with price and hours.
9. **Activities.** `references/activities.md`. Free first, then deals.
10. **Ways to save.** Read `references/savings.md`. Price the option the traveler did not choose (a stop instead of nonstop, an Airbnb instead of rooms for 4+, nearby dates or airports) and look for member prices and discounts on the pages already open. Anything that saves $100 or more becomes a bullet; while the plan is over budget, the biggest savings found are shown whatever their size.
11. **Check the cap.** Add everything including taxes and fees. What is left is the food money: compare it to `food_floor`. Over budget: swap down the biggest line first (stay, transport, car, activities) and re-add. Still over: "Over budget" in `references/output.md`.
12. **Answer.** Read `references/output.md` and write the draft in its template exactly.
13. **Check it.** Pipe the draft to `python3 scripts/check_answer.py - --food-min <food_floor> --car <yes|no> --own-car <yes|no>` (`food_floor` is in the `budget.py` output and stays the same when you rerun it with `--spent-*`; `--car` is their answer about renting where they land and `--own-car` their answer about driving their own; omit one they left to you; driving their own car there with no rental is `--car no --own-car yes`; people, nights and budget are read from the title, so `--people`, `--nights` and `--budget` are only for when it reads them wrong; add `--shared-ok` when they asked for a hostel dorm). Fix every error it lists (wrong sum, over budget shown as fitting, more than 3 options, missing link, extra words), then send. Never send a draft that fails. Tweak and recheck replies (changed lines only): add `--partial`. The question batch is not a summary and is never run through the checker.

Live prices, in this order:
1. **Feeds.** If the session has the Kiwi.com `search-flight` tool or the trivago `trivago-accommodation-radius-search` tool, read `references/live-feeds.md` and call them first: prices in seconds.
2. **Pages.** Open the `links.py` URLs with whatever live tool the session has (web search, web fetch, browser) and read the prices. Do this even after a feed answered, for at least Google Flights and one stay site: one source is not "cheapest found". Without a browser most of these pages come back empty: try each once, then keep the feed price as a single source, name it on the last line, and give the unread page as a `check price` row or link.
3. **Neither.** Give the links marked `check price`.

## Links

```
python3 scripts/links.py flights --from ORIGIN --to DEST --depart YYYY-MM-DD --return YYYY-MM-DD --adults N [--nonstop]
python3 scripts/links.py hotels --city "City, ST" --checkin D --checkout D --adults N [--rooms N] [--children N] [--max-price PER_NIGHT] [--near "Downtown"]
python3 scripts/links.py airbnb --city C --checkin D --checkout D --adults N [--children N] [--max-price PER_NIGHT] [--near "Area"]
python3 scripts/links.py cars --city C --pickup D --dropoff D [--driver-age N]
python3 scripts/links.py activities --city C
python3 scripts/links.py drive --from A --to B
python3 scripts/links.py ground --from A --to B [--depart D] [--return D]
python3 scripts/links.py explore --from ORIGIN [--depart D --return D] [--adults N]
python3 scripts/links.py multicity --leg ORG:DST:DATE --leg ORG:DST:DATE [--adults N]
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
| ground | rome2rio, wanderu, wanderu_return (bus and train; also the airport-to-area link when no fare can be read) |
| explore | google_explore, kayak_explore, skyscanner_everywhere |
| multicity | kayak_multicity, google_flights_leg1, google_flights_leg2 ... (one-way per leg) |

- Pass IATA airport codes to `flights` and `explore` when known (city names only pre-fill Google).
- Pass `lodging_per_night` as `--max-price`. The Booking and Airbnb links then hide dearer places: say the cap in the link name when you hand such a link to the traveler.
- `--nonstop` sets the filter on Kayak and Skyscanner. Google Flights ignores it: name that link `pick Nonstop`. No link carries bags.
- Budget not in US dollars: add `--currency EUR` (any ISO code) to `flights`, `hotels`, `airbnb`, `explore`. Booking, Airbnb and Skyscanner switch currency; every other site shows its own, so read the symbol on the page and convert at a live rate, marked `~`.
- Cannot run Python: build the same URLs by hand from `references/links.md`.

## budget.py notes

| Note | Do |
|---|---|
| `fly_per_person_low` | Flying will likely eat the budget. Where a road or rail route exists, price drive and bus/train before flights |
| `lodging_per_night_low` | Hotels will likely not fit. Search hostel private rooms and guesthouses alongside hotels and a cheaper area. Whether one may be the stay or only a tip depends on what they said: "Hostels" in `references/lodging.md` |
| `nights_zero_daytrip` | Skip lodging |
| Anything printed on a rerun with `--spent-*` | Ignore it. Notes and `food_floor` count from the first run only |
| `over_budget` / `over_by` > 0 | Locked prices already exceed the cap. Swap down or use "Over budget" in `references/output.md` |

## Anywhere mode

Destination not chosen ("where can I go for $400 from Denver?").

1. `links.py explore`. Read the cheapest destinations live. If those pages cannot be read, call the Kiwi `search-flight` tool with a country as `flyTo`. Add drivable places within ~5 h.
2. Keep places where the way there is under ~40% of the budget **and** the cheapest acceptable stay still leaves the food floor: read one stay price per place before offering it. No flight passes: offer drives, and put the cheapest flights on the Also checked line.
3. Show 3, one line each, in the format in `references/output.md`. The user picks; then run the normal workflow.

## Tweaks

After an answer the user may send one word. Redo only that part; reply with only the changed section(s) and the 💰 Total section.

| User says | Do |
|---|---|
| `cheaper` | Swap the biggest line down one step. If that line is already the lowest their answers allow, cut the next one. Never break an answer to do it: offer that as a tip instead |
| `nicer` | Spend what is left on the stay first (rating, location) |
| `closer` | Move the stay nearer the sights; show the price change |
| `+1 night` / `-1 night` | Re-price stay, car, transport dates |
| `car` / `no car` | Flip the car decision; re-check the area |
| `hotel` / `airbnb` / `hostel` | Switch lodging type |
| `swap 2` | Replace option 2 with the next best |
| `take the stop` / `yes to 1` | Accept a Ways to save tip: make it option ① and redo the total |
| `days` | Add the day-by-day plan (`references/output.md`) |
| `why 1` | One line: why that pick |
| `recheck` | Re-open every linked page in the plan (this chat, or one the user pastes), re-read the prices, answer in the Recheck format |
| `remember ...` / `my defaults: ...` | `prefs.py set key=value ...` with what they said. Confirm in one line |
| `forget` | `prefs.py clear`. Confirm in one line |

## Remembering the traveler

`scripts/prefs.py` keeps a small file on the user's machine: home airport, usual group size, hotel or Airbnb, car or not, currency, and a few more (the script lists the allowed keys and refuses the rest).

| Rule | Meaning |
|---|---|
| Read first | `prefs.py show` at the start of every trip. Saved values replace questions, and are listed on the `Assumed:` line |
| Write only on a yes | Save when the user says "remember" or agrees to the offer below. Never silently |
| Offer once | Optional. After the first priced plan (✅, ⚠️ or 💵) with nothing saved, the one allowed question is: `Save DEN · 2 people · hotel · no car as your defaults?` It lists only what the traveler told you, never a default you chose. Not after an answer with no prices, and not again in that chat |
| Nothing personal | No names, emails, document, card or loyalty numbers. The script refuses them; do not work around it |
| No lasting disk | In a sandbox that resets between chats the file is lost. Use the host's memory feature if there is one; otherwise say once that defaults last for this chat only |

## Reference files

| File | Read when |
|---|---|
| `references/intake.md` | Always, first. What to ask, what to assume |
| `references/drive.md` | Always, to decide fly vs drive; road trip, bus and train |
| `references/flights.md` | Flying |
| `references/cars.md` | Always: car vs no car, rental vs Turo, getting around without one |
| `references/where-to-stay.md` | Always, before lodging: which area |
| `references/lodging.md` | Always: hotel vs Airbnb, fees |
| `references/activities.md` | Always, unless the user wants no activities |
| `references/savings.md` | Always, before the answer: the unchosen option and discounts |
| `references/output.md` | Always, last. The summary layout. Line shapes shown in other files describe content only; the layout is this file's |
| `references/links.md` | Only when Python cannot run |
| `references/live-feeds.md` | When the Kiwi.com or trivago tools are in the session |

## Honesty rules

| Rule | Meaning |
|---|---|
| No invented prices | A price appears only if a live search or page in this session showed it |
| No live tool | Give the search link and write `check price`. No estimate dressed as a price |
| Estimates are marked | Gas, tolls and transit fares you worked out get `~`. Flight, stay, car and parking prices are read from a page, never estimated |
| "Cheapest found" | Never "cheapest", "best price" or "guaranteed" |
| Hard cap | Total includes taxes, resort fees, cleaning fees, baggage, parking, tolls, gas, airport transfers. Never present an over-budget plan as fitting |
| Odd prices | A price near 2x the split or more usually means a holiday or event on those dates. Check, and offer the nearest cheaper dates: look up to a week either side, three extra searches at most |
| Their answers hold | Never change what the traveler said yes or no to (car, hotel or Airbnb, nonstop, area, dates) to make the plan fit. Keep it, warn in the verdict, and offer the change as the first tip |
| Age rules checked | Hotel check-in age, driver age and venue age limits are read from the page and compared with the travelers' ages |
| Links only | Never book, reserve, pay, sign in or enter traveler details |
| Bot checks | A site that shows a CAPTCHA or bot check gets a `check price` link. Never try to get past it |
| Prices move | Say the date the prices were checked. The user confirms on the linked page |
| Checked before sent | Every priced answer passes `scripts/check_answer.py` first |
| Real links | Link the page you read, or a `links.py` search URL. Never guess a listing URL |

## Scope

- Round trip, one way and multi-city are all covered (`references/output.md`, `references/flights.md`).
- One call covers the whole trip. The user asking for one part (only flights, only a hotel) gets only that part, same format.
- Any city worldwide. Outside the USA: show prices in the user's budget currency, `~` if converted.
- Words are a cost. Everything the user reads follows `references/output.md`.
