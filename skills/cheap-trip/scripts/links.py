#!/usr/bin/env python3
"""Build pre-filled search deep links for travel sites.

Stdlib only, no network calls. Prints JSON:
    {"kind": "<subcommand>", "links": [{"site": "<site>", "url": "<url>"}]}

Examples:
    links.py flights --from JFK --to MIA --depart 2027-01-10 --return 2027-01-15 --adults 2
    links.py hotels --city "Miami, FL" --checkin 2027-01-10 --checkout 2027-01-15 --max-price 150
    links.py airbnb --city "Miami, FL" --checkin 2027-01-10 --checkout 2027-01-15
    links.py cars --city "Miami, FL" --pickup 2027-01-10 --dropoff 2027-01-15
    links.py activities --city "Miami, FL"
    links.py drive --from "Austin, TX" --to "Houston, TX"
    links.py ground --from "Austin, TX" --to "Houston, TX" --depart 2027-01-10
    links.py explore --from DEN --depart 2027-01-10 --return 2027-01-15
    links.py multicity --leg DEN:JFK:2027-01-10 --leg BOS:DEN:2027-01-16 --adults 2

Exit code 2 on bad input.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
from urllib.parse import quote

KINDS = ("flights", "hotels", "airbnb", "cars", "activities", "drive", "ground", "explore", "multicity")

_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
_IATA_RE = re.compile(r"[A-Za-z]{3}")


# ---------------------------------------------------------------- helpers

def _q(text):
    """Percent-encode a value for use anywhere in a URL (UTF-8, space -> %20)."""
    return quote(str(text), safe="")


def _qs(pairs):
    """Build a query string from (key, value) pairs, skipping None values."""
    return "&".join("%s=%s" % (_q(k), _q(v)) for k, v in pairs if v is not None)


def _text(value, name):
    value = "" if value is None else " ".join(str(value).split())
    if not value:
        raise ValueError("%s must not be empty" % name)
    return value


def _date(value, name):
    value = str(value).strip() if value is not None else ""
    if not _DATE_RE.fullmatch(value):
        raise ValueError("%s must be YYYY-MM-DD, got %r" % (name, value))
    try:
        return _dt.datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("%s is not a valid date: %r" % (name, value))


def _adults(value):
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise ValueError("adults must be an integer, got %r" % (value,))
    if n < 1:
        raise ValueError("adults must be at least 1")
    return n


def _price(value):
    if value is None:
        return None
    try:
        n = int(round(float(value)))
    except (TypeError, ValueError):
        raise ValueError("max price must be a number, got %r" % (value,))
    if n < 1:
        raise ValueError("max price must be positive")
    return n


def _currency(value):
    """ISO 4217 code, upper-cased. Booking, Airbnb and Skyscanner honour it in
    the URL (checked live); the other sites show their own currency."""
    code = str(value or "USD").strip().upper()
    if not re.fullmatch(r"[A-Z]{3}", code):
        raise ValueError("currency must be a 3-letter code like USD, EUR, GBP (got %r)" % value)
    return code


def _count(value, name, low, high):
    try:
        n = int(str(value).strip())
    except ValueError:
        raise ValueError("%s must be a whole number" % name)
    if not low <= n <= high:
        raise ValueError("%s must be between %d and %d" % (name, low, high))
    return n


def _is_iata(text):
    return bool(_IATA_RE.fullmatch(text))


_US_STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia",
    "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
    "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia",
    "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}


def _long_date(d, year=False):
    """date -> 'March 12' or 'March 15 2027'."""
    text = "%s %d" % (d.strftime("%B"), d.day)
    return text + (" %d" % d.year) if year else text


def _kayak_slug(place):
    """'Miami, FL' -> 'Miami,Florida,United-States'; 'São Paulo' -> 'S%C3%A3o-Paulo'.

    Kayak mis-resolves 'City,ST' (e.g. 'Miami,FL' opened Fort Lauderdale), so US
    state codes are expanded to the full state name plus country.
    """
    us = _us_place(place)
    if us:
        place = "%s, %s, United States" % us
    slug = re.sub(r"\s*,\s*", ",", place).replace("/", " ")
    slug = re.sub(r"\s+", "-", slug.strip())
    return quote(slug, safe=",-")


def _us_date(d):
    return "%d/%d/%d" % (d.month, d.day, d.year)


def _us_date_padded(d):
    return d.strftime("%m/%d/%Y")


def _plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def _link(site, url):
    return {"site": site, "url": url}


# ---------------------------------------------------------------- builders

def flights(origin, dest, depart, return_date=None, adults=2, currency="USD", nonstop=False):
    origin = _text(origin, "origin")
    dest = _text(dest, "destination")
    dep = _date(depart, "depart")
    ret = _date(return_date, "return") if return_date else None
    if ret is not None and ret < dep:
        raise ValueError("return date is before depart date")
    n = _adults(adults)
    cur = _currency(currency)
    both_iata = _is_iata(origin) and _is_iata(dest)
    links = []

    # Google Flights: natural-language query, works with codes or city names.
    phrase = "Flights from %s to %s on %s" % (origin, dest, dep.isoformat())
    phrase += (" through %s" % ret.isoformat()) if ret else " one way"
    phrase += " for %s" % _plural(n, "adult")
    links.append(_link("google_flights",
                       "https://www.google.com/travel/flights/search?" + _qs([("q", phrase), ("hl", "en"), ("curr", cur)])))

    # Kayak: path form needs airport/metro codes; otherwise the flights landing page.
    if both_iata:
        path = "%s-%s/%s" % (origin.upper(), dest.upper(), dep.isoformat())
        if ret:
            path += "/" + ret.isoformat()
        if n != 1:
            path += "/%dadults" % n
        kayak = "https://www.kayak.com/flights/%s?sort=price_a" % path
        if nonstop:
            kayak += "&fs=stops=0"      # checked live 2026-12-04: opens with the Nonstop filter on
    else:
        kayak = "https://www.kayak.com/flights"
    links.append(_link("kayak", kayak))

    # Skyscanner: path form needs codes; omitted when we only have city names.
    if both_iata:
        path = "%s/%s/%s/" % (origin.lower(), dest.lower(), dep.strftime("%y%m%d"))
        if ret:
            path += ret.strftime("%y%m%d") + "/"
        links.append(_link("skyscanner",
                           "https://www.skyscanner.com/transport/flights/%s?%s"
                           % (path, _qs([("adultsv2", n), ("rtn", 1 if ret else 0), ("currency", cur)]
                                        + ([("preferdirects", "true")] if nonstop else [])))))
    return links


def _stay(city, checkin, checkout, adults, max_price):
    city = _text(city, "city")
    cin = _date(checkin, "checkin")
    cout = _date(checkout, "checkout")
    if cout <= cin:
        raise ValueError("checkout must be after checkin")
    return city, cin, cout, _adults(adults), _price(max_price)


def hotels(city, checkin, checkout, adults=2, max_price=None, near=None, currency="USD", rooms=1, children=0):
    city, cin, cout, n, price = _stay(city, checkin, checkout, adults, max_price)
    cur = _currency(currency)
    near = " ".join(str(near).split()) if near else ""
    where = ("%s %s" % (near, city)) if near else city
    ci, co = cin.isoformat(), cout.isoformat()
    links = []

    r_, c_ = _count(rooms, "rooms", 1, 8), _count(children, "children", 0, 8)
    booking = [("ss", where), ("checkin", ci), ("checkout", co), ("group_adults", n),
               ("no_rooms", r_), ("group_children", c_), ("order", "price")]
    if price:
        booking += [("selected_currency", cur), ("nflt", "price=%s-min-%d-1" % (cur, price))]
    elif cur != "USD":
        booking += [("selected_currency", cur)]
    links.append(_link("booking", "https://www.booking.com/searchresults.html?" + _qs(booking)))

    # Google Hotels reads "Month D to Month D YYYY"; longer phrases (ISO dates,
    # guests, price) return no results, so max price is not applied here.
    phrase = "hotels in %s %s to %s" % (where, _long_date(cin), _long_date(cout, year=True))
    links.append(_link("google_hotels",
                       "https://www.google.com/travel/search?" + _qs([("q", phrase), ("hl", "en"), ("curr", cur)])))

    eg = _qs([("destination", where), ("startDate", ci), ("endDate", co),
              ("adults", n), ("rooms", r_), ("sort", "PRICE_LOW_TO_HIGH")])
    links.append(_link("hotels_com", "https://www.hotels.com/Hotel-Search?" + eg))
    links.append(_link("expedia", "https://www.expedia.com/Hotel-Search?" + eg))

    # Kayak resolves the city from the path; neighbourhood text would break it.
    links.append(_link("kayak", "https://www.kayak.com/hotels/%s/%s/%s/%dadults?sort=price_a"
                       % (_kayak_slug(city), ci, co, n)))
    return links


def airbnb(city, checkin, checkout, adults=2, max_price=None, currency="USD", children=0, near=None):
    city, cin, cout, n, price = _stay(city, checkin, checkout, adults, max_price)
    near = " ".join(str(near).split()) if near else ""
    if near:
        city = "%s, %s" % (near, city)
    ci, co = cin.isoformat(), cout.isoformat()

    a = [("checkin", ci), ("checkout", co), ("adults", n)]
    if _count(children, "children", 0, 8):
        a.append(("children", _count(children, "children", 0, 8)))
    if price:
        a.append(("price_max", price))
    cur = _currency(currency)
    if cur != "USD":
        a.append(("currency", cur))
    v = [("destination", city), ("startDate", ci), ("endDate", co),
         ("adults", n), ("sort", "PRICE_LOW_TO_HIGH")]
    return [
        _link("airbnb", "https://www.airbnb.com/s/%s/homes?%s" % (_q(city.replace("/", " ")), _qs(a))),
        _link("vrbo", "https://www.vrbo.com/search?" + _qs(v)),
    ]


def cars(city, pickup, dropoff, driver_age=None):
    city = _text(city, "city")
    pu = _date(pickup, "pickup")
    do = _date(dropoff, "dropoff")
    if do < pu:
        raise ValueError("dropoff is before pickup")
    age = []
    if driver_age not in (None, ""):
        try:
            years = int(str(driver_age).strip())
        except ValueError:
            raise ValueError("driver age must be a whole number")
        if not 16 <= years <= 99:
            raise ValueError("driver age must be between 16 and 99")
        age = [("age", years)]       # Turo keeps it (checked live); Expedia accepts it
    return [
        _link("kayak", "https://www.kayak.com/cars/%s/%s/%s?sort=price_a"
              % (_kayak_slug(city), pu.isoformat(), do.isoformat())),
        _link("expedia", "https://www.expedia.com/carsearch?" + _qs([
            ("locn", city), ("date1", _us_date(pu)), ("date2", _us_date(do)),
            ("time1", "1000AM"), ("time2", "1000AM")] + age)),
        _link("turo", "https://turo.com/us/en/search?" + _qs([
            ("location", city), ("startDate", _us_date_padded(pu)), ("startTime", "10:00"),
            ("endDate", _us_date_padded(do)), ("endTime", "10:00"), ("sortType", "PRICE")] + age)),
    ]


def activities(city):
    city = _text(city, "city")
    return [
        _link("groupon", "https://www.groupon.com/search?" + _qs([("query", "things to do in " + city)])),
        _link("tripadvisor", "https://www.tripadvisor.com/Search?" + _qs([("q", "things to do in " + city)])),
        _link("viator", "https://www.viator.com/searchResults/all?" + _qs([("text", city)])),
        # GetYourGuide's own search URL does not pre-fill reliably; a Google
        # site search lands on its pages for the city.
        _link("getyourguide", "https://www.google.com/search?" + _qs([
            ("q", "site:getyourguide.com things to do in " + city)])),
    ]


def drive(origin, dest):
    origin = _text(origin, "origin")
    dest = _text(dest, "destination")
    return [_link("google_maps", "https://www.google.com/maps/dir/?" + _qs([
        ("api", 1), ("origin", origin), ("destination", dest), ("travelmode", "driving")]))]


def _us_place(place):
    """'Austin, TX' -> ('Austin', 'Texas'); anything else -> None."""
    m = re.fullmatch(r"\s*(.+?)\s*,\s*([A-Za-z]{2})\s*", place)
    if m and m.group(2).upper() in _US_STATES:
        return m.group(1), _US_STATES[m.group(2).upper()]
    return None


def _dash_slug(place):
    """'Austin, TX' -> 'Austin-Texas'; 'São Paulo, Brazil' -> 'S%C3%A3o-Paulo-Brazil'."""
    us = _us_place(place)
    if us:
        place = "%s %s" % us
    slug = re.sub(r"[\s,/]+", "-", place.strip()).strip("-")
    return quote(slug, safe="-")


def ground(origin, dest, depart=None, return_date=None):
    """Bus and train. Rome2Rio shows every mode for any route worldwide;
    Wanderu prices buses and trains (US, Canada, Europe) and needs a date."""
    origin = _text(origin, "origin")
    dest = _text(dest, "destination")
    dep = _date(depart, "depart") if depart else None
    ret = _date(return_date, "return") if return_date else None
    if ret is not None and dep is not None and ret < dep:
        raise ValueError("return date is before depart date")
    links = [_link("rome2rio", "https://www.rome2rio.com/map/%s/%s"
                   % (_dash_slug(origin), _dash_slug(dest)))]
    if dep:
        def w(place):
            return _q(place.strip() + ", USA" if _us_place(place) else place.strip())
        links.append(_link("wanderu", "https://www.wanderu.com/en-us/depart/%s/%s/%s/"
                           % (w(origin), w(dest), dep.isoformat())))
        if ret:
            links.append(_link("wanderu_return", "https://www.wanderu.com/en-us/depart/%s/%s/%s/"
                               % (w(dest), w(origin), ret.isoformat())))
    return links


def explore(origin, depart=None, return_date=None, adults=2, currency="USD"):
    """Destination not chosen yet: cheapest places to fly from ORIGIN."""
    origin = _text(origin, "origin")
    dep = _date(depart, "depart") if depart else None
    ret = _date(return_date, "return") if return_date else None
    if ret is not None and dep is None:
        raise ValueError("return date needs a depart date")
    if ret is not None and ret < dep:
        raise ValueError("return date is before depart date")
    n = _adults(adults)
    cur = _currency(currency)
    both = dep is not None and ret is not None

    phrase = "Flights from %s" % origin
    if both:
        phrase += " %s to %s" % (_long_date(dep), _long_date(ret, year=True))
    elif dep:
        phrase += " on %s" % _long_date(dep, year=True)
    links = [_link("google_explore", "https://www.google.com/travel/explore?"
                   + _qs([("q", phrase), ("hl", "en"), ("curr", cur)]))]

    # Kayak and Skyscanner need an airport code in the path.
    if _is_iata(origin):
        kayak = "https://www.kayak.com/explore/%s-anywhere" % origin.upper()
        sky = "https://www.skyscanner.com/transport/flights-from/%s/" % origin.lower()
        if both:
            kayak += "/%s,%s" % (dep.strftime("%Y%m%d"), ret.strftime("%Y%m%d"))
            sky += "%s/%s/" % (dep.strftime("%y%m%d"), ret.strftime("%y%m%d"))
        links.append(_link("kayak_explore", kayak))
        links.append(_link("skyscanner_everywhere", sky + "?" + _qs(
            [("adultsv2", n)] + ([("currency", cur)] if cur != "USD" else []))))
    return links


def multicity(legs, adults=2, currency="USD"):
    """Several flights on one trip (A to B, then C to A), 2 to 6 legs.

    legs: 'ORG:DST:YYYY-MM-DD' strings. Returns one Kayak multi-city search
    (airport codes only; checked live) and a one-way Google Flights search per
    leg, so one ticket can be compared with separate one-ways.
    """
    parsed = []
    for leg in legs or []:
        parts = [p.strip() for p in str(leg).split(":")]
        if len(parts) != 3:
            raise ValueError("each leg is ORIGIN:DEST:YYYY-MM-DD (got %r)" % leg)
        parsed.append((_text(parts[0], "origin"), _text(parts[1], "destination"), _date(parts[2], "leg date")))
    if not 2 <= len(parsed) <= 6:
        raise ValueError("multicity needs 2 to 6 legs")
    for a, b in zip(parsed, parsed[1:]):
        if b[2] < a[2]:
            raise ValueError("legs must be in date order")
    n = _adults(adults)
    links = []
    if all(_is_iata(o) and _is_iata(d) for o, d, _ in parsed):
        path = "/".join("%s-%s/%s" % (o.upper(), d.upper(), day.isoformat()) for o, d, day in parsed)
        if n != 1:
            path += "/%dadults" % n
        links.append(_link("kayak_multicity", "https://www.kayak.com/flights/%s?sort=price_a" % path))
    for i, (o, d, day) in enumerate(parsed, 1):
        one_way = flights(o, d, day.isoformat(), adults=n, currency=currency)[0]["url"]
        links.append(_link("google_flights_leg%d" % i, one_way))
    return links


_BUILDERS = {
    "flights": flights,
    "hotels": hotels,
    "airbnb": airbnb,
    "cars": cars,
    "activities": activities,
    "drive": drive,
    "ground": ground,
    "explore": explore,
    "multicity": multicity,
}


def build(kind, **kwargs):
    """Return a list of {"site", "url"} dicts. Raises ValueError on bad input.

    kwargs per kind:
      flights:    origin, dest, depart, return_date=None, adults=2, currency="USD", nonstop=False
      hotels:     city, checkin, checkout, adults=2, max_price=None, near=None, currency="USD"
      airbnb:     city, checkin, checkout, adults=2, max_price=None, currency="USD", near=None
      cars:       city, pickup, dropoff, driver_age=None
      activities: city
      drive:      origin, dest
      ground:     origin, dest, depart=None, return_date=None
      explore:    origin, depart=None, return_date=None, adults=2, currency="USD"
      multicity:  legs (list of "ORG:DST:YYYY-MM-DD"), adults=2, currency="USD"

    currency (ISO code) is honoured in the URL by Booking, Airbnb and Skyscanner.
    --max-price is read in that currency.
    """
    if kind not in _BUILDERS:
        raise ValueError("unknown kind %r (expected one of: %s)" % (kind, ", ".join(KINDS)))
    try:
        return _BUILDERS[kind](**kwargs)
    except TypeError as exc:
        raise ValueError(str(exc))


# ---------------------------------------------------------------- CLI

def _parser():
    p = argparse.ArgumentParser(prog="links.py", description="Build travel search deep links (JSON on stdout).")
    sub = p.add_subparsers(dest="kind", metavar="{%s}" % ",".join(KINDS))
    sub.required = True

    s = sub.add_parser("flights", help="google_flights, kayak, skyscanner")
    s.add_argument("--from", dest="origin", required=True, help="IATA code or city name")
    s.add_argument("--to", dest="dest", required=True, help="IATA code or city name")
    s.add_argument("--depart", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--return", dest="return_date", metavar="YYYY-MM-DD")
    s.add_argument("--adults", default=2)
    s.add_argument("--currency", default="USD", metavar="CODE", help="ISO code, e.g. EUR; honoured by Booking, Airbnb, Skyscanner")
    s.add_argument("--nonstop", action="store_true", help="nonstop only: sets the filter on Kayak and Skyscanner (Google ignores it)")

    s = sub.add_parser("hotels", help="booking, google_hotels, hotels_com, expedia, kayak")
    s.add_argument("--city", required=True)
    s.add_argument("--checkin", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--checkout", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--adults", default=2)
    s.add_argument("--max-price", dest="max_price", metavar="PER_NIGHT")
    s.add_argument("--near", help='area folded into the search text, e.g. "Downtown"')
    s.add_argument("--rooms", default=1, help="rooms needed (Booking, Hotels.com, Expedia)")
    s.add_argument("--children", default=0, help="children in the group (Booking)")
    s.add_argument("--currency", default="USD", metavar="CODE", help="ISO code, e.g. EUR; honoured by Booking, Airbnb, Skyscanner")

    s = sub.add_parser("airbnb", help="airbnb, vrbo")
    s.add_argument("--city", required=True)
    s.add_argument("--checkin", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--checkout", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--adults", default=2)
    s.add_argument("--max-price", dest="max_price", metavar="PER_NIGHT")
    s.add_argument("--children", default=0, help="children in the group")
    s.add_argument("--near", help='area put in front of the city, e.g. "South Beach"')
    s.add_argument("--currency", default="USD", metavar="CODE", help="ISO code, e.g. EUR; honoured by Booking, Airbnb, Skyscanner")

    s = sub.add_parser("cars", help="kayak, expedia, turo")
    s.add_argument("--city", required=True)
    s.add_argument("--pickup", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--dropoff", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--driver-age", dest="driver_age", metavar="YEARS", help="sets the driver's age on Turo and Expedia")

    s = sub.add_parser("activities", help="groupon, tripadvisor, viator, getyourguide")
    s.add_argument("--city", required=True)

    s = sub.add_parser("drive", help="google_maps driving directions")
    s.add_argument("--from", dest="origin", required=True)
    s.add_argument("--to", dest="dest", required=True)

    s = sub.add_parser("ground", help="rome2rio, wanderu (bus and train)")
    s.add_argument("--from", dest="origin", required=True)
    s.add_argument("--to", dest="dest", required=True)
    s.add_argument("--depart", metavar="YYYY-MM-DD", help="needed for the wanderu link")
    s.add_argument("--return", dest="return_date", metavar="YYYY-MM-DD", help="adds the wanderu link for the ride back")

    s = sub.add_parser("multicity", help="kayak_multicity + a one-way google_flights link per leg")
    s.add_argument("--leg", dest="legs", action="append", required=True, metavar="ORG:DST:YYYY-MM-DD",
                   help="repeat for each flight, in date order (2 to 6)")
    s.add_argument("--adults", default=2)
    s.add_argument("--currency", default="USD", metavar="CODE", help="ISO code, e.g. EUR; honoured by Booking, Airbnb, Skyscanner")

    s = sub.add_parser("explore", help="google_explore, kayak_explore, skyscanner_everywhere (destination open)")
    s.add_argument("--from", dest="origin", required=True, help="IATA code (all three sites) or city name (Google only)")
    s.add_argument("--depart", metavar="YYYY-MM-DD")
    s.add_argument("--return", dest="return_date", metavar="YYYY-MM-DD")
    s.add_argument("--adults", default=2)
    s.add_argument("--currency", default="USD", metavar="CODE", help="ISO code, e.g. EUR; honoured by Booking, Airbnb, Skyscanner")
    return p


def main(argv=None):
    args = vars(_parser().parse_args(argv))
    kind = args.pop("kind")
    try:
        links = build(kind, **args)
    except ValueError as exc:
        sys.stderr.write("links.py: error: %s\n" % exc)
        return 2
    json.dump({"kind": kind, "links": links}, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
