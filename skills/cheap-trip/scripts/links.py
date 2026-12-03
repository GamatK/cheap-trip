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

Exit code 2 on bad input.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
from urllib.parse import quote

KINDS = ("flights", "hotels", "airbnb", "cars", "activities", "drive")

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
    m = re.fullmatch(r"\s*(.+?)\s*,\s*([A-Za-z]{2})\s*", place)
    if m and m.group(2).upper() in _US_STATES:
        place = "%s, %s, United States" % (m.group(1), _US_STATES[m.group(2).upper()])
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

def flights(origin, dest, depart, return_date=None, adults=2):
    origin = _text(origin, "origin")
    dest = _text(dest, "destination")
    dep = _date(depart, "depart")
    ret = _date(return_date, "return") if return_date else None
    if ret is not None and ret < dep:
        raise ValueError("return date is before depart date")
    n = _adults(adults)
    both_iata = _is_iata(origin) and _is_iata(dest)
    links = []

    # Google Flights: natural-language query, works with codes or city names.
    phrase = "Flights from %s to %s on %s" % (origin, dest, dep.isoformat())
    phrase += (" through %s" % ret.isoformat()) if ret else " one way"
    phrase += " for %s" % _plural(n, "adult")
    links.append(_link("google_flights",
                       "https://www.google.com/travel/flights/search?" + _qs([("q", phrase), ("hl", "en"), ("curr", "USD")])))

    # Kayak: path form needs airport/metro codes; otherwise the flights landing page.
    if both_iata:
        path = "%s-%s/%s" % (origin.upper(), dest.upper(), dep.isoformat())
        if ret:
            path += "/" + ret.isoformat()
        if n != 1:
            path += "/%dadults" % n
        kayak = "https://www.kayak.com/flights/%s?sort=price_a" % path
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
                           % (path, _qs([("adultsv2", n), ("rtn", 1 if ret else 0)]))))
    return links


def _stay(city, checkin, checkout, adults, max_price):
    city = _text(city, "city")
    cin = _date(checkin, "checkin")
    cout = _date(checkout, "checkout")
    if cout <= cin:
        raise ValueError("checkout must be after checkin")
    return city, cin, cout, _adults(adults), _price(max_price)


def hotels(city, checkin, checkout, adults=2, max_price=None, near=None):
    city, cin, cout, n, price = _stay(city, checkin, checkout, adults, max_price)
    near = " ".join(str(near).split()) if near else ""
    where = ("%s %s" % (near, city)) if near else city
    ci, co = cin.isoformat(), cout.isoformat()
    links = []

    booking = [("ss", where), ("checkin", ci), ("checkout", co), ("group_adults", n),
               ("no_rooms", 1), ("group_children", 0), ("order", "price")]
    if price:
        booking += [("selected_currency", "USD"), ("nflt", "price=USD-min-%d-1" % price)]
    links.append(_link("booking", "https://www.booking.com/searchresults.html?" + _qs(booking)))

    # Google Hotels reads "Month D to Month D YYYY"; longer phrases (ISO dates,
    # guests, price) return no results, so max price is not applied here.
    phrase = "hotels in %s %s to %s" % (where, _long_date(cin), _long_date(cout, year=True))
    links.append(_link("google_hotels",
                       "https://www.google.com/travel/search?" + _qs([("q", phrase), ("hl", "en"), ("curr", "USD")])))

    eg = _qs([("destination", where), ("startDate", ci), ("endDate", co),
              ("adults", n), ("rooms", 1), ("sort", "PRICE_LOW_TO_HIGH")])
    links.append(_link("hotels_com", "https://www.hotels.com/Hotel-Search?" + eg))
    links.append(_link("expedia", "https://www.expedia.com/Hotel-Search?" + eg))

    # Kayak resolves the city from the path; neighbourhood text would break it.
    links.append(_link("kayak", "https://www.kayak.com/hotels/%s/%s/%s/%dadults?sort=price_a"
                       % (_kayak_slug(city), ci, co, n)))
    return links


def airbnb(city, checkin, checkout, adults=2, max_price=None):
    city, cin, cout, n, price = _stay(city, checkin, checkout, adults, max_price)
    ci, co = cin.isoformat(), cout.isoformat()

    a = [("checkin", ci), ("checkout", co), ("adults", n)]
    if price:
        a.append(("price_max", price))
    v = [("destination", city), ("startDate", ci), ("endDate", co),
         ("adults", n), ("sort", "PRICE_LOW_TO_HIGH")]
    return [
        _link("airbnb", "https://www.airbnb.com/s/%s/homes?%s" % (_q(city.replace("/", " ")), _qs(a))),
        _link("vrbo", "https://www.vrbo.com/search?" + _qs(v)),
    ]


def cars(city, pickup, dropoff):
    city = _text(city, "city")
    pu = _date(pickup, "pickup")
    do = _date(dropoff, "dropoff")
    if do < pu:
        raise ValueError("dropoff is before pickup")
    return [
        _link("kayak", "https://www.kayak.com/cars/%s/%s/%s?sort=price_a"
              % (_kayak_slug(city), pu.isoformat(), do.isoformat())),
        _link("expedia", "https://www.expedia.com/carsearch?" + _qs([
            ("locn", city), ("date1", _us_date(pu)), ("date2", _us_date(do)),
            ("time1", "1000AM"), ("time2", "1000AM")])),
        _link("turo", "https://turo.com/us/en/search?" + _qs([
            ("location", city), ("startDate", _us_date_padded(pu)), ("startTime", "10:00"),
            ("endDate", _us_date_padded(do)), ("endTime", "10:00"), ("sortType", "PRICE")])),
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


_BUILDERS = {
    "flights": flights,
    "hotels": hotels,
    "airbnb": airbnb,
    "cars": cars,
    "activities": activities,
    "drive": drive,
}


def build(kind, **kwargs):
    """Return a list of {"site", "url"} dicts. Raises ValueError on bad input.

    kwargs per kind:
      flights:    origin, dest, depart, return_date=None, adults=2
      hotels:     city, checkin, checkout, adults=2, max_price=None, near=None
      airbnb:     city, checkin, checkout, adults=2, max_price=None
      cars:       city, pickup, dropoff
      activities: city
      drive:      origin, dest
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

    s = sub.add_parser("hotels", help="booking, google_hotels, hotels_com, expedia, kayak")
    s.add_argument("--city", required=True)
    s.add_argument("--checkin", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--checkout", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--adults", default=2)
    s.add_argument("--max-price", dest="max_price", metavar="PER_NIGHT")
    s.add_argument("--near", help='area folded into the search text, e.g. "Downtown"')

    s = sub.add_parser("airbnb", help="airbnb, vrbo")
    s.add_argument("--city", required=True)
    s.add_argument("--checkin", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--checkout", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--adults", default=2)
    s.add_argument("--max-price", dest="max_price", metavar="PER_NIGHT")

    s = sub.add_parser("cars", help="kayak, expedia, turo")
    s.add_argument("--city", required=True)
    s.add_argument("--pickup", required=True, metavar="YYYY-MM-DD")
    s.add_argument("--dropoff", required=True, metavar="YYYY-MM-DD")

    s = sub.add_parser("activities", help="groupon, tripadvisor, viator, getyourguide")
    s.add_argument("--city", required=True)

    s = sub.add_parser("drive", help="google_maps driving directions")
    s.add_argument("--from", dest="origin", required=True)
    s.add_argument("--to", dest="dest", required=True)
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
