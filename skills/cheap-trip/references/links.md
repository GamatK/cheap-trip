# Links by hand

Use only when `scripts/links.py` cannot run. Same URLs the script builds. URL-encode every `{...}` value (space = `%20`, comma = `%2C`). Dates are `YYYY-MM-DD` unless shown otherwise.

Other currency: Booking takes `selected_currency={CUR}` and `price%3D{CUR}-min-{MAX}-1`; Airbnb and Skyscanner take `&currency={CUR}`. Google, Expedia, Hotels.com and Viator ignore a currency in the URL.

Driver's age on car searches: add `&age={N}` to the Turo and Expedia car URLs.

Checked live 2026-12-03; the nonstop filters 2026-12-04. Sites change; if a link opens an empty or wrong page, fall back to the site's home page and say `check price`.

| Site | URL |
|---|---|
| Google Flights | `https://www.google.com/travel/flights/search?q=Flights from {ORIGIN} to {DEST} on {depart} through {return} for {N} adults&hl=en&curr=USD` |
| Kayak flights | `https://www.kayak.com/flights/{ORG}-{DST}/{depart}/{return}/{N}adults?sort=price_a` (IATA codes only; nonstop only: add `&fs=stops=0`) |
| Skyscanner | `https://www.skyscanner.com/transport/flights/{org}/{dst}/{YYMMDD}/{YYMMDD}/?adultsv2={N}&rtn=1&currency=USD` (IATA, lowercase; nonstop only: add `&preferdirects=true`) |
| Booking | `https://www.booking.com/searchresults.html?ss={area city}&checkin={in}&checkout={out}&group_adults={N}&no_rooms=1&order=price&selected_currency=USD&nflt=price%3DUSD-min-{MAX}-1` |
| Google Hotels | `https://www.google.com/travel/search?q=hotels in {area city} {Month D} to {Month D YYYY}&hl=en&curr=USD` (no price or guest words: they return nothing) |
| Hotels.com | `https://www.hotels.com/Hotel-Search?destination={area city}&startDate={in}&endDate={out}&adults={N}&rooms=1&sort=PRICE_LOW_TO_HIGH` |
| Expedia hotels | Same as Hotels.com on `www.expedia.com` |
| Airbnb | `https://www.airbnb.com/s/{city}/homes?checkin={in}&checkout={out}&adults={N}&price_max={MAX}` |
| Vrbo | `https://www.vrbo.com/search?destination={city}&startDate={in}&endDate={out}&adults={N}&sort=PRICE_LOW_TO_HIGH` |
| Kayak cars | `https://www.kayak.com/cars/{City,State-Name,United-States}/{pickup}/{dropoff}?sort=price_a` (full state name; `City,ST` resolves wrong) |
| Expedia cars | `https://www.expedia.com/carsearch?locn={city}&date1={M/D/YYYY}&date2={M/D/YYYY}&time1=1000AM&time2=1000AM` |
| Turo | `https://turo.com/us/en/search?location={city}&startDate={MM/DD/YYYY}&startTime=10:00&endDate={MM/DD/YYYY}&endTime=10:00&sortType=PRICE` |
| Groupon | `https://www.groupon.com/search?query=things to do in {city}` (bot check likely: `check price`) |
| TripAdvisor | `https://www.tripadvisor.com/Search?q=things to do in {city}` |
| Viator | `https://www.viator.com/searchResults/all?text={city}` |
| GetYourGuide | `https://www.google.com/search?q=site:getyourguide.com things to do in {city}` |
| Google Maps drive | `https://www.google.com/maps/dir/?api=1&origin={A}&destination={B}&travelmode=driving` |
| Rome2Rio (all modes) | `https://www.rome2rio.com/map/{City-State}/{City-State}` (spaces and commas become `-`) |
| Wanderu (bus, train) | `https://www.wanderu.com/en-us/depart/{City, ST, USA}/{City, ST, USA}/{depart}/` (the ride back: swap the cities, use the return date) |
| Google Explore | `https://www.google.com/travel/explore?q=Flights from {ORIGIN} {Month D} to {Month D YYYY}&hl=en&curr=USD` |
| Kayak Explore | `https://www.kayak.com/explore/{ORG}-anywhere/{YYYYMMDD},{YYYYMMDD}` |
| Skyscanner Everywhere | `https://www.skyscanner.com/transport/flights-from/{org}/{YYMMDD}/{YYMMDD}/?adultsv2={N}` |
