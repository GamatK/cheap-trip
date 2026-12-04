# Activities

Goal: up to 5 things to do, at least one free, total ≤ the `activities` amount from `scripts/budget.py`.

Start: `python3 scripts/links.py activities --city "<city>"` → search links for groupon, tripadvisor, viator, getyourguide. Open them with the live web/browser tool. No live tool → give those links labeled "check price"; name no prices.

Groupon blocks most automated page reads (bot check). Never try to get past it: give the Groupon link as `check price` and price the activity from the other sources. The `getyourguide` link is a Google site search of getyourguide.com.

## Honesty

- Prices, deals, opening days, free days: only from a page seen this session. Never from memory.
- Say "cheapest found", not "cheapest".
- Links only. Never book, reserve or pay.
- Not verified → write "check price" / "check hours" instead of a number or a claim.

## Sources

| Source | Good for | How to use |
|---|---|---|
| TripAdvisor | What's worth doing; ranking; reviews | "Things to do" list. Read recent reviews. Don't trust its "from $" price; verify at the seller. |
| Groupon | Discounted local deals (tours, rentals, shows, food) | Read fine print: expiry, blackout dates, per-person vs per-group, booking required, new customers only. Check recent reviews of the merchant itself. |
| Viator / GetYourGuide | Tours, tickets, day trips | Find the same tour on both plus the operator's own site. Compare final price with fees. Note the free-cancellation cutoff. |
| Klook | Asia: attraction tickets, transit passes, tours | Check it first for Asian cities; compare to the official site. |
| City passes (CityPASS, Go City, local pass) | Groups doing many big paid sights | Do the math (below). Skip if it doesn't win. |
| Official attraction site | Often the cheapest price; free days/hours; timed-entry rules | Always check before any reseller. Search "<attraction> official tickets". |
| Free walking tours | City overview on day 1 | Tip-based: show as "free (tip)". Usually needs online signup. |
| Museum free days | Free or pay-what-you-wish entry | Search "<museum> free admission day". Confirm it falls on the trip dates and whether a reserved ticket is still needed. |
| Parks, beaches, viewpoints, markets | Free anchors | Check parking/entry fee and seasonal closures. |
| Local event calendar | Festivals, concerts, markets during the dates | Search "<city> events <month> <year>"; city tourism board site; Eventbrite filtered to free. |
| Discounts | Student, senior, child, military, resident | Apply only if intake says the group qualifies. Note "ID required". |

## Procedure

1. **Shortlist.** Top things to do from TripAdvisor, filtered to the group's interests (from intake). No stated interests → top-ranked mix.
2. **Filter by place.** Keep what is near the stay area (see `where-to-stay.md`) or on the route (see `drive.md`). Drop anything that needs transport the group doesn't have.
3. **Price each paid one.** Cheapest legitimate price across official site / Groupon / Viator / GetYourGuide (Klook in Asia). Apply the price-compare rule.
4. **Fill the budget.** Free anchors first, then 1–2 paid highlights with what's left.
5. **Verify dates.** Open on the trip days; in season; no advance reservation that is already sold out. Can't verify → say "check hours" or drop it.

## Price-compare rule

- Same activity on several sites → link the cheapest found.
- Compare final checkout prices: ticket + booking/service fees + taxes, × people.
- Same version only: same duration, inclusions, entry type (skip-the-line, guided, timed). Never pick a Groupon that is cheaper only because it is a lesser version.
- Per-group deal → divide by people for the displayed price.
- Tie or within a few dollars → prefer the official site (easier refunds).
- Foreign currency → show as listed plus approximate USD, marked "≈".

## City pass math

| Step | Do |
|---|---|
| 1 | List included sights the group would actually visit in the days available. |
| 2 | Sum their individual cheapest-found prices per person. |
| 3 | Pass wins only if pass price < that sum, and the pace is realistic. |
| 4 | Check: reservations still required? Consecutive-day clock? Child pass price? |

## Fit rules

| Rule | Detail |
|---|---|
| Budget | Σ (per-person price × people) + fees ≤ activities allocation. Hard cap. Over → swap paid for free. |
| Pace | About 1–2 paid things per day max. Don't over-schedule. Short trip → fewer items. |
| Time of day | Mix morning / afternoon / evening. Not three evening things. |
| Kids | Check age/height minimums and child prices. Skip bar crawls, long tours. |
| Mobility | Check accessibility if intake mentions it. Skip strenuous hikes, stair-only sights. |
| Weather / season | Include one indoor option as fallback. Skip things closed off-season. |
| Transport | No car → only walkable or transit-reachable. Count transit/parking cost if significant. |
| Arrival / departure days | Only short, flexible, near-stay items. |

## The headline attraction costs more than the budget

A theme park, a big show, a famous tour. Do not leave it out and do not force it in: list it with its price or `check price`, marked `(optional, not in total)`, so they can see what adding it would do.

## Age limits

Check each pick against the youngest traveler, on the venue's own page.

| Kind | Usual rule (verify live) |
|---|---|
| Bars, clubs, many live-music venues | 21+ in the USA, often after a set hour; 18+ in much of the world |
| Casinos | 21+ in most US states, 18+ elsewhere |
| Tours, rides, ziplines, boat trips | Minimum age or height; under 18 needs an adult |
| Museums, parks | Usually none; child prices differ |

Someone is too young: drop it or flag it in the bullet, `(21+ after 8 PM)`. Never recommend a venue the group cannot all enter without saying so.

## Deal red flags

| Flag | Action |
|---|---|
| Price far below every other source for the same thing | Assume a lesser version or a catch. Read the fine print or skip. |
| No recent reviews of the merchant (roughly the last year), or reviews mention closure | Skip. |
| Reviews say voucher refused, or can never get a booking slot | Skip. |
| Third-party reseller, no refund, no cancellation | Prefer official site even if slightly more; otherwise flag "no refund". |
| Expiry or blackout dates overlap the trip | Skip. |
| Required add-ons (gear rental, mandatory gratuity, "resort fee") | Add them to the price before comparing. |
| "New customers only" / one per household / limit per group | Check it covers the whole group. |
| Needs a car and the group has none | Skip, or add the ride cost to the price. |
| Seller is not the official site and not a known marketplace | Skip. |
| Timed entry sold out for the dates | Drop it; don't suggest "try at the door". |

## $0 budget mode

Activities allocation is $0 or near it → all-free list:

- Free walking tour → "free (tip)"
- Museum free day/hour that falls on the trip dates
- Parks, beaches, hikes, viewpoints
- Markets, historic neighborhoods, street art, waterfronts
- Free events from the local calendar for those dates
- Free public sights (capitols, libraries, campuses, churches)

Still verify open days. Flag any parking or transit cost.

## Output

Layout: the 🎟 Things to do bullets in `output.md`. Nothing here overrides it.

- Prices per person (`$37 each`). Up to 5 items. At least one free.
- Link goes to the cheapest-found page for that item (the deal page, not a homepage).
- Unverified price: `check price`.
- Short flags only when needed: `(tip)`, `(reserve ahead)`, `(Sat only)`, `(no refund)`, `(optional, not in total)`.
