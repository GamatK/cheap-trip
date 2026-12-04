# Where to stay

Pick the area BEFORE searching rooms. Pass it to `scripts/links.py hotels ... --near "Area"`.

## Core rule

| Situation | Stay |
|---|---|
| Flying, no car | Walkable area with transit, next to the biggest cluster of what the group wants to see. Pay a bit more per night if it removes a car or rideshares. |
| Flying + rental car | Where parking is free or cheap. A 10–20 min drive out is fine. |
| Driving in with own car | Check the hotel's nightly parking fee first. Add it to the room price before comparing. |

Count transport saved as part of the room price. Compare totals, not nightly rates.

If the traveler named an area ("downtown", "near the beach") and nothing there fits the budget, do not move them: what they said outranks the budget (`SKILL.md`, priority order). Keep the cheapest stay in their area as option ①, let the verdict warn, and offer the nearest area that fits as the first Ways to save bullet (`output.md`).

## Method

1. List the top 8–10 sights/activities for this group (from intake + activities).
2. Find where they cluster (map them; usually 1–2 clusters).
3. Candidates = the cluster itself + 1–2 cheaper areas one direct transit line away (no transfer).
4. Check each candidate:
   - Safe to walk at night (search recent traveler reports, not just memory).
   - Walkability: Walk Score in US/Canada/Australia; elsewhere judge by transit map + street density.
   - Airport transfer: cost and time, and whether it runs at the flight's arrival hour.
5. Pick the cheapest candidate that keeps most sights within ~20–30 min by foot/transit.
6. The area goes in the Area cell of each stay row, and the reason in a few words on the first Getting around bullet (`Car: not needed, walk to the beach`). There is no separate "Stay in ..." line.

No live search available: use the area from the starter table, or the best-known area for what they asked ("near the beach" in Miami: South Beach), name it on the `Assumed:` line, and do not assert safety or prices.

## Decision table

| User wants | No car | Has car |
|---|---|---|
| Downtown | Central core near the main transit hub. First confirm downtown is where the sights are (see Warnings). | Edge of downtown with free/cheap parking, or a park-and-ride on rail. |
| Near the sights | Inside the main sight cluster, or one stop out. | Short drive from the cluster, free parking; walk or transit for the dense core. |
| Cheapest | Cheapest safe area on a direct line to the cluster. Run the trade-off math. | Suburban/highway hotel with free parking and breakfast. |
| Beach | Walk-to-sand area with a bus/tram to town. One block inland is cheaper. | Inland a few minutes; check beach parking fees. |
| Nightlife | Inside or walkable to the bar district; home on foot, not by late taxi. Expect noise. | Same as no car. Do not drive to nightlife. |
| Quiet / family | Residential area on a direct line, near a park and a grocery. Apartment with kitchen. | Suburb with free parking, pool, kitchen. |

## Trade-off math

```
far area wins only if:
  nightly_saving x nights  >  extra_transport_per_day x days  +  extra_airport_transfer
extra_transport_per_day:
  transit   = round-trip fare x people
  rideshare = fare per car x rides per day   (per car, not per person)
```

- Day/week passes cap transit cost: check before multiplying single fares.
- Transit stops at night: add one rideshare per late evening.
- More people -> transit cost scales up, rideshare does not. Groups of 3–4 can favor rideshare.
- Over ~45 min each way: reject unless the saving is large; the trip loses half a day in total.
- Example shape (not real prices): saves 30/night, 2 people, 6 round trip each/day -> net 18/night. With 4 people -> net 6/night: not worth it.

## Warnings

| Pattern | What to do |
|---|---|
| "Downtown" is the business district, dead at night, far from sights (Los Angeles, Houston, Phoenix, Dallas, Atlanta-type cities) | Stay near the sight cluster, not the skyline. |
| Resort/beach town: the hub is the beach strip or hotel zone | Stay on the strip, or in the town centre on the beach bus. |
| Old town is the hub (most European, many Latin American and Asian cities) | Stay in or just outside the old town; inside can mean stairs, noise, no vehicle access. |
| Car-dependent city, no car | Stay on the one good transit corridor, or budget rideshares explicitly in the total. |
| Airport-area hotels | Cheap but isolating. Only for a late arrival / early departure night. |
| Cheapest listing far below the area average | Check the block, not the neighborhood: reviews, street view, distance to the station. |
| Parking in dense cores | Nightly hotel parking can exceed the saving of driving. Check before choosing a core hotel with a car. |
| "X min to centre" in listings | Recompute door to door with a map; listings use best case. |
| Theme parks, national parks, ski areas | The "sight cluster" is the gate. Stay near the gate or on its shuttle. |

## Starter table — starting points, verify live

Areas only, no prices. Neighborhoods change; confirm with a current search before recommending.

| City | Best no-car base | Cheaper, on transit | Car? |
|---|---|---|---|
| New York | Midtown / Lower Manhattan | Long Island City, Downtown Brooklyn, Jersey City (PATH) | No |
| Los Angeles | Santa Monica or Hollywood | Koreatown, Culver City (Metro rail) | Yes for most plans |
| San Francisco | Union Square / Nob Hill side (check the block) | Downtown Oakland / Berkeley on BART | Only for day trips |
| Chicago | Loop / River North | Lakeview, Lincoln Park (L lines) | No |
| Miami | South Beach | Mid/North Beach by bus; Brickell/Downtown (Metromover) | Only for day trips |
| Las Vegas | Center Strip | Downtown / Fremont (Strip bus) | Only for day trips |
| Orlando | Next to the park being visited (Lake Buena Vista, International Drive) | Kissimmee / US-192 | Yes, unless hotel shuttle covers the plan |
| Washington DC | Penn Quarter / Dupont Circle | Arlington: Rosslyn, Crystal City (Metro) | No |
| New Orleans | French Quarter / CBD | Lower Garden District, Mid-City (streetcar) | No |
| Boston | Back Bay / Downtown | Cambridge, Somerville (Red Line) | No |
| Seattle | Downtown / Belltown | Capitol Hill, U District (Link light rail) | Only for day trips |
| Honolulu | Waikiki | Waikiki inland blocks (canal side) | Only for day trips |
| Cancún | Hotel Zone | Downtown (El Centro), bus to the beaches | Only for day trips |
| Mexico City | Roma / Condesa | Centro Histórico | No |
| London | Zone 1: South Bank, Covent Garden, Bloomsbury | Zone 2 on a Tube line (e.g. Paddington, King's Cross, Stratford) | No |
| Paris | Central arrondissements (Marais, Latin Quarter, 1–6) | 9th–11th on the Métro | No |
| Rome | Centro Storico / Monti | Termini–Esquilino, Prati, San Giovanni (Metro A) | No |
| Barcelona | Eixample / Gothic Quarter | Gràcia, Poble Sec, Sants | No |
| Lisbon | Baixa / Chiado | Along the metro green line (Arroios, Alameda) | Only for day trips |
| Amsterdam | Centrum / Jordaan | Noord (free ferry), Oost, De Pijp | No |
| Istanbul | Sultanahmet or Karaköy / Beyoğlu | Kadıköy (ferry) | No |
| Dubai | Downtown or Dubai Marina (Metro Red Line) | Deira / Bur Dubai (Metro) | Optional; taxis fill gaps |
| Bangkok | Siam / Sukhumvit on the BTS | Further out on the BTS; Old Town is cheap but off rail | No |
| Tokyo | Shinjuku, Shibuya or Tokyo Station area | Ueno, Asakusa, Ikebukuro | No |

## City not in the table

Apply the method. Search, in this order:

1. `<city> where to stay first time`
2. `<city> neighborhoods map`
3. `<city> official transit map` (operator site) — find the lines that reach the sight cluster and the airport.
4. `<city> areas to avoid at night` — cross-check two recent sources.
5. `<city> airport to city centre` — cost, time, last departure.

Small town or rural destination: there is one centre; stay in it without a car, anywhere with free parking with one.
Two sources disagree on an area: pick the more central candidate and say nothing you cannot support. If only the farther one fits the budget, it may be the pick up to ~45 min from the sights, with the ride time in the Area cell.
