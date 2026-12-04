# cheap-trip

**Tell Claude your budget. Get the whole trip back under one total.**

Flights or driving, hotel or Airbnb, a car if you need one, things to do — up to three picks each, every fee counted, as links you can book.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/GamatK/cheap-trip?style=social)](https://github.com/GamatK/cheap-trip/stargazers)

![A real run: the questions answered in one go, the live price search, then one summary — Las Vegas, 4 people, $1,159 of $2,000.](assets/demo.gif)

A real run, shortened:

```
You:  LA → San Diego, Jan 15–17, 2 people, $500, driving, hotel

✅ Fits · $160 left for food · about $40 a person a day
🚙 Drive   ~$46 gas · 2 h 8 m each way
🏨 Stay    $110/night · Ocean Beach · 8.1 · 1 full bed
🎟 Do      harbor cruise, $37 each
💰 Total   $340 of $500
```

[See it in full, with where every number came from →](examples/san-diego-road-trip.md)

Ask any chatbot to plan a trip and the prices are guesses. This one shows a number only if a live page had it, keeps your budget as a hard cap with taxes and fees inside it, and re-adds every line with a script before you ever see it.

## Install

**Claude app** (web, desktop, phone)

1. Download **[cheap-trip.zip](https://github.com/GamatK/cheap-trip/releases/latest/download/cheap-trip.zip)**
2. In Claude: **Customize → Skills → + → Create skill → Upload a skill**, pick the zip
3. Turn on **web search** in the chat, so it can read live prices

Skills need "Code execution and file creation" switched on under Settings → Capabilities. Menu names can differ by app version and plan.

**Claude Code**

```
/plugin marketplace add GamatK/cheap-trip
/plugin install cheap-trip@cheap-trip
```

Then type a trip and it takes over:

```
Miami, Mar 12–15, 2 people, $800, from Atlanta
```

## Faster, real prices (free)

Two travel companies run free price feeds Claude can query directly: **Kiwi.com** for flights and **trivago** for hotels. No key, no account. With them connected, prices come back in seconds instead of Claude reading web pages.

- **Claude Code:** nothing to do. The plugin connects both.
- **Claude app:** Customize → Connectors, then add Kiwi.com and trivago. If one isn't listed, add it as a custom connector with its address: `https://mcp.kiwi.com` or `https://mcp.trivago.com/mcp`.

It still double-checks Google Flights and a booking site, because no single feed has every fare. Without the feeds everything works as before, just slower.

## Say this

| You want | Type |
|---|---|
| A whole trip | `Miami, Mar 12–15, 2 people, $500, from Chicago` |
| A road trip | `LA → San Diego, Jan 15–17, 2 people, $500, driving` |
| No idea where | `Where can I go from Denver for $400, Mar 12–15?` |
| Several cities | `New York then Boston, Jan 15–21, 3 nights each, 2 people, $2,400` |
| One way | `One way Denver to Austin, Mar 12, 2 people, $700, 3 nights` |
| One thing only | `Just a hotel in Lisbon, May 3–7, under $90 a night` |

It asks once, in one go, for anything you didn't say: how many people, budget, hotel or Airbnb, where to stay, whether you have your own car to drive, whether to rent one where you land, the ages of the oldest and youngest traveler, and for flights: stops, longest layover, and what bags you're bringing. Say `just pick` to skip the questions. Don't know your budget? Say so, and it finds the lowest price instead.

In Claude Code you can also start with `/trip`. Ask it `version` to see which version you have installed.

## Then change it with one word

| Say | It does |
|---|---|
| `cheaper` | Swaps the biggest cost down |
| `nicer` | Spends what's left on a better stay |
| `closer` | Moves the stay nearer the sights |
| `+1 night` | Re-prices for a longer stay |
| `no car` | Drops the car, picks a walkable area |
| `swap 2` | Replaces option 2 |
| `days` | Adds a day-by-day plan |
| `why 1` | One line on why that pick |
| `recheck` | Re-reads the prices on a plan from earlier and shows what moved |

## Tell it once

```
remember: I fly from DEN, 2 of us, hotels, no car
```

Next time just type `Miami, Mar 12–15, $500`. Say `forget` to wipe it.

It keeps only trip defaults: home airport, group size, the ages of the oldest and youngest traveler, hotel or Airbnb, whether you have a car, flight and bag preferences, currency. No names, emails, documents or card numbers; the script refuses them. In Claude Code they are saved in a small file on your computer. In the Claude app they last for the chat, unless Claude's memory is on.

## What it checks

| | Sites |
|---|---|
| ✈️ Flights | Kiwi.com feed, Google Flights, Kayak, Skyscanner |
| 🚙 Drive | Google Maps, live gas and tolls |
| 🚆 Bus and train | Rome2Rio, Wanderu |
| 🏨 Hotels | trivago feed, Booking, Google Hotels, Hotels.com, Expedia, Kayak |
| 🏠 Rentals | Airbnb, Vrbo |
| 🚗 Cars | Turo, Kayak, Expedia |
| 🎟 Things to do | TripAdvisor, Viator, GetYourGuide, Groupon |

## What makes it different

- **One number.** Your budget covers everything: bags, resort fees, cleaning fees, parking, airport rides. It shows what's left for food.
- **Shows you the cheaper road not taken.** Asked for nonstop? It still prices one stop, and tells you if it saves $100 or more. Four or more people in hotel rooms? It prices one Airbnb split between you. Plus member prices and discounts it actually saw.
- **Verdict first.** The line under the title says whether it fits and how much is left for food. If it doesn't fit, the fix is the first tip.
- **Parking sorted.** Bringing or renting a car? It favors stays with parking included and adds a Parking section: where to park at the hotel and near each activity, with price and opening hours.
- **Shows its work.** An "Also checked" line lists the alternatives it priced and what each would have saved.
- **Your answers hold.** Say yes to a car or nonstop only and it stays in the plan. If that breaks the budget, it tells you and offers the change; it doesn't quietly swap it out.
- **Age rules checked.** Hotel minimum check-in age (18, 21, sometimes 25), young-driver fees, and 21+ venues are checked against your group.
- **Tells you early.** If flights alone break the budget, it says so first and offers two priced ways out.
- **No car, no problem.** Flying without a car? It picks an area you can walk, close to what you came to see.
- **No made-up prices.** A price shows only if it was read live. Otherwise you get the link, marked "check price".
- **Checks its own math.** Before you see an answer, a script re-adds every line and rejects it if the sum is off, the budget is broken, or there are more than 3 options.
- **Any city, your currency.** USA or abroad. Booking, Airbnb and Skyscanner open in your currency; other prices are converted and marked `~`.

## Honest limits

- It finds and links. It never books or pays.
- It only knows where you're leaving from if you say so, saved it with `remember`, or Claude already knows it from your own chats or memory. It always shows the starting point it used, so you can correct it.
- "Cheapest found", not guaranteed cheapest. It can only compare pages it could read, and prices move.
- Without web search or the price feeds you get pre-filled search links instead of prices.
- Without a browser, most travel sites cannot be read, so prices rest on the two feeds. The flight feed often shows only one or two airlines on a route, and hotel prices come before taxes. The answer says so and gives you the Google Flights link to compare.
- With the feeds connected, your search details (cities, dates, group size) go to Kiwi.com and trivago. Nothing personal is sent by the skill.
- The feeds are run by Kiwi.com and trivago, not by this project. They can change or go away; the skill then falls back to reading pages.
- Groupon and some other sites block automated reading. You get the link to check yourself.
- Travel sites change their URLs. If a link opens the wrong page, [tell me](https://github.com/GamatK/cheap-trip/issues/new/choose).

## A real run

[Los Angeles → San Diego, $340 of $500](examples/san-diego-road-trip.md), with where every number came from.

## Help make it better

- ⭐ Star it if it saved you money.
- A link broke or a plan was bad? [Open an issue](https://github.com/GamatK/cheap-trip/issues/new/choose).
- Ran a trip? Add it to [examples/](examples). See [CONTRIBUTING.md](CONTRIBUTING.md).
- Changing the skill? Run the [24 test trips](evals) before and after. Every trip has been run at least once; the answers and a scorecard are in [evals/](evals).

## Inside

```
skills/cheap-trip/
  SKILL.md           the workflow
  references/        intake, flights, drive, lodging, where-to-stay, cars, activities, output, links
  scripts/links.py         builds the search link for every site
  scripts/budget.py        splits the budget across categories
  scripts/check_answer.py  re-adds an answer and checks the rules before it is sent
  scripts/prefs.py         remembers your trip defaults
evals/               24 test trips and a scorer
tests/               python3 -m unittest discover -s tests
```

MIT
