import importlib.util
import json
import os
import subprocess
import sys
import unittest
from urllib.parse import parse_qs, quote, unquote, urlsplit

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir,
                      "skills", "cheap-trip", "scripts", "links.py")
SCRIPT = os.path.normpath(SCRIPT)

_spec = importlib.util.spec_from_file_location("cheap_trip_links", SCRIPT)
links = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(links)

CIN, COUT = "2027-01-10", "2027-01-15"


def run(*args):
    return subprocess.run([sys.executable, SCRIPT] + list(args),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)


def sites(result):
    return [l["site"] for l in result]


def by_site(result):
    return {l["site"]: l["url"] for l in result}


class LinksTest(unittest.TestCase):
    def assertValid(self, result):
        self.assertTrue(result)
        for link in result:
            self.assertEqual(set(link), {"site", "url"})
            url = link["url"]
            parts = urlsplit(url)
            self.assertEqual(parts.scheme, "https", url)
            self.assertTrue(parts.netloc, url)
            self.assertRegex(url, r"^[\x21-\x7e]+$")  # ASCII, no spaces
            self.assertNotIn("+", parts.query)

    # ---- site order

    def test_flights_sites(self):
        r = links.build("flights", origin="JFK", dest="MIA", depart=CIN, return_date=COUT, adults=2)
        self.assertEqual(sites(r), ["google_flights", "kayak", "skyscanner"])
        self.assertValid(r)
        u = by_site(r)
        self.assertEqual(u["kayak"], "https://www.kayak.com/flights/JFK-MIA/2027-01-10/2027-01-15/2adults?sort=price_a")
        self.assertEqual(u["skyscanner"],
                         "https://www.skyscanner.com/transport/flights/jfk/mia/270110/270115/?adultsv2=2&rtn=1&currency=USD")
        q = parse_qs(urlsplit(u["google_flights"]).query)["q"][0]
        for bit in ("JFK", "MIA", CIN, COUT, "2 adults"):
            self.assertIn(bit, q)

    def test_flights_one_way(self):
        r = links.build("flights", origin="jfk", dest="mia", depart=CIN, adults=1)
        self.assertEqual(sites(r), ["google_flights", "kayak", "skyscanner"])
        self.assertValid(r)
        u = by_site(r)
        self.assertEqual(u["kayak"], "https://www.kayak.com/flights/JFK-MIA/2027-01-10?sort=price_a")
        self.assertIn("/jfk/mia/270110/?", u["skyscanner"])
        self.assertIn("rtn=0", u["skyscanner"])
        q = parse_qs(urlsplit(u["google_flights"]).query)["q"][0]
        self.assertIn("one way", q)
        self.assertIn("1 adult", q)
        self.assertNotIn("through", q)

    def test_flights_city_names(self):
        r = links.build("flights", origin="New York", dest="São Paulo", depart=CIN, return_date=COUT)
        self.assertValid(r)
        self.assertEqual(sites(r)[:2], ["google_flights", "kayak"])
        u = by_site(r)
        self.assertIn(quote("São Paulo", safe=""), u["google_flights"])
        self.assertIn("New%20York", u["google_flights"])
        for url in u.values():
            self.assertNotIn("New York", url)

    def test_flights_same_day_return_ok(self):
        self.assertValid(links.build("flights", origin="JFK", dest="BOS", depart=CIN, return_date=CIN))

    def test_hotels_sites(self):
        r = links.build("hotels", city="Miami, FL", checkin=CIN, checkout=COUT, adults=2)
        self.assertEqual(sites(r), ["booking", "google_hotels", "hotels_com", "expedia", "kayak"])
        self.assertValid(r)
        u = by_site(r)
        for site in ("booking", "google_hotels", "hotels_com", "expedia"):
            self.assertIn("Miami%2C%20FL", u[site], site)
        for site, url in u.items():
            if site == "google_hotels":  # takes "Month D to Month D YYYY"
                self.assertIn("January%2010%20to%20January%2015%202027", url)
                continue
            self.assertIn(CIN, url)
            self.assertIn(COUT, url)
        b = parse_qs(urlsplit(u["booking"]).query)
        self.assertEqual(b["ss"], ["Miami, FL"])
        self.assertEqual(b["checkin"], [CIN])
        self.assertEqual(b["checkout"], [COUT])
        self.assertEqual(b["group_adults"], ["2"])
        self.assertNotIn("nflt", b)
        self.assertEqual(u["kayak"], "https://www.kayak.com/hotels/Miami,Florida,United-States/2027-01-10/2027-01-15/2adults?sort=price_a")

    def test_hotels_near_and_max_price(self):
        r = links.build("hotels", city="Miami, FL", checkin=CIN, checkout=COUT, adults=3,
                        max_price=150, near="Downtown")
        self.assertValid(r)
        u = by_site(r)
        b = parse_qs(urlsplit(u["booking"]).query)
        self.assertEqual(b["ss"], ["Downtown Miami, FL"])
        self.assertEqual(b["nflt"], ["price=USD-min-150-1"])
        self.assertEqual(b["group_adults"], ["3"])
        g = parse_qs(urlsplit(u["google_hotels"]).query)["q"][0]
        self.assertIn("Downtown Miami, FL", g)
        self.assertNotIn("150", g)  # Google Hotels returns nothing with a price phrase
        self.assertEqual(parse_qs(urlsplit(u["expedia"]).query)["destination"], ["Downtown Miami, FL"])
        self.assertEqual(parse_qs(urlsplit(u["hotels_com"]).query)["destination"], ["Downtown Miami, FL"])

    def test_airbnb_sites(self):
        r = links.build("airbnb", city="Miami, FL", checkin=CIN, checkout=COUT, adults=4, max_price=120)
        self.assertEqual(sites(r), ["airbnb", "vrbo"])
        self.assertValid(r)
        u = by_site(r)
        self.assertTrue(u["airbnb"].startswith("https://www.airbnb.com/s/Miami%2C%20FL/homes?"))
        a = parse_qs(urlsplit(u["airbnb"]).query)
        self.assertEqual((a["checkin"], a["checkout"], a["adults"], a["price_max"]),
                         ([CIN], [COUT], ["4"], ["120"]))
        v = parse_qs(urlsplit(u["vrbo"]).query)
        self.assertEqual((v["destination"], v["startDate"], v["endDate"], v["adults"]),
                         (["Miami, FL"], [CIN], [COUT], ["4"]))

    def test_airbnb_no_price(self):
        r = links.build("airbnb", city="Austin", checkin=CIN, checkout=COUT)
        self.assertNotIn("price_max", by_site(r)["airbnb"])
        self.assertIn("adults=2", by_site(r)["airbnb"])

    def test_cars_sites(self):
        r = links.build("cars", city="Miami, FL", pickup=CIN, dropoff=COUT)
        self.assertEqual(sites(r), ["kayak", "expedia", "turo"])
        self.assertValid(r)
        u = by_site(r)
        self.assertEqual(u["kayak"], "https://www.kayak.com/cars/Miami,Florida,United-States/2027-01-10/2027-01-15?sort=price_a")
        e = parse_qs(urlsplit(u["expedia"]).query)
        self.assertEqual((e["locn"], e["date1"], e["date2"]), (["Miami, FL"], ["1/10/2027"], ["1/15/2027"]))
        t = parse_qs(urlsplit(u["turo"]).query)
        self.assertEqual((t["location"], t["startDate"], t["endDate"]),
                         (["Miami, FL"], ["01/10/2027"], ["01/15/2027"]))

    def test_cars_driver_age(self):
        u = by_site(links.build("cars", city="Nashville, TN", pickup=CIN, dropoff=COUT, driver_age=21))
        self.assertEqual(parse_qs(urlsplit(u["turo"]).query)["age"], ["21"])
        self.assertEqual(parse_qs(urlsplit(u["expedia"]).query)["age"], ["21"])
        self.assertNotIn("age", parse_qs(urlsplit(by_site(links.build("cars", city="X", pickup=CIN, dropoff=COUT))["turo"]).query))
        for bad in ("old", 12, 140):
            with self.assertRaises(ValueError):
                links.build("cars", city="X", pickup=CIN, dropoff=COUT, driver_age=bad)
        p = run("cars", "--city", "Nashville, TN", "--pickup", CIN, "--dropoff", COUT, "--driver-age", "23")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("age=23", p.stdout)

    def test_rooms_and_children(self):
        u = by_site(links.build("hotels", city="Austin, TX", checkin=CIN, checkout=COUT, adults=6, rooms=2, children=1))
        b = parse_qs(urlsplit(u["booking"]).query)
        self.assertEqual((b["no_rooms"], b["group_children"]), (["2"], ["1"]))
        self.assertEqual(parse_qs(urlsplit(u["expedia"]).query)["rooms"], ["2"])
        a = by_site(links.build("airbnb", city="Orlando, FL", checkin=CIN, checkout=COUT, adults=2, children=2))
        self.assertEqual(parse_qs(urlsplit(a["airbnb"]).query)["children"], ["2"])
        self.assertNotIn("children", parse_qs(urlsplit(by_site(links.build("airbnb", city="X", checkin=CIN, checkout=COUT))["airbnb"]).query))
        with self.assertRaises(ValueError):
            links.build("hotels", city="X", checkin=CIN, checkout=COUT, rooms=0)
        p = run("hotels", "--city", "Austin, TX", "--checkin", CIN, "--checkout", COUT, "--rooms", "2")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("no_rooms=2", p.stdout)

    def test_activities_sites(self):
        r = links.build("activities", city="Miami, FL")
        self.assertEqual(sites(r), ["groupon", "tripadvisor", "viator", "getyourguide"])
        self.assertValid(r)
        for link in r:
            self.assertIn("Miami%2C%20FL", link["url"], link["site"])

    def test_currency(self):
        r = by_site(links.build("hotels", city="Lisbon", checkin=CIN, checkout=COUT,
                                max_price=90, currency="eur"))
        b = parse_qs(urlsplit(r["booking"]).query)
        self.assertEqual(b["selected_currency"], ["EUR"])
        self.assertEqual(b["nflt"], ["price=EUR-min-90-1"])
        a = by_site(links.build("airbnb", city="Lisbon", checkin=CIN, checkout=COUT, currency="EUR"))
        self.assertEqual(parse_qs(urlsplit(a["airbnb"]).query)["currency"], ["EUR"])
        fl = by_site(links.build("flights", origin="JFK", dest="LIS", depart=CIN, return_date=COUT,
                                 currency="GBP"))
        self.assertEqual(parse_qs(urlsplit(fl["skyscanner"]).query)["currency"], ["GBP"])
        ex = by_site(links.build("explore", origin="LIS", currency="EUR"))
        self.assertEqual(parse_qs(urlsplit(ex["skyscanner_everywhere"]).query)["currency"], ["EUR"])
        # default stays USD and adds nothing to Airbnb / Skyscanner
        d = by_site(links.build("airbnb", city="Lisbon", checkin=CIN, checkout=COUT))
        self.assertNotIn("currency", parse_qs(urlsplit(d["airbnb"]).query))
        for bad in ("EURO", "e", "12A"):
            with self.assertRaises(ValueError):
                links.build("hotels", city="Lisbon", checkin=CIN, checkout=COUT, currency=bad)
        p = run("hotels", "--city", "Lisbon", "--checkin", CIN, "--checkout", COUT, "--currency", "EUR")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("selected_currency=EUR", p.stdout)

    def test_ground(self):
        r = links.build("ground", origin="Los Angeles, CA", dest="San Diego, CA", depart=CIN)
        self.assertEqual(sites(r), ["rome2rio", "wanderu"])
        self.assertValid(r)
        u = by_site(r)
        self.assertEqual(u["rome2rio"], "https://www.rome2rio.com/map/Los-Angeles-California/San-Diego-California")
        self.assertEqual(u["wanderu"], "https://www.wanderu.com/en-us/depart/"
                         "Los%20Angeles%2C%20CA%2C%20USA/San%20Diego%2C%20CA%2C%20USA/2027-01-10/")
        # no date -> Wanderu (needs one) is left out; non-US names pass through
        r = links.build("ground", origin="München", dest="São Paulo, Brazil")
        self.assertEqual(sites(r), ["rome2rio"])
        self.assertValid(r)
        self.assertIn("M%C3%BCnchen/S%C3%A3o-Paulo-Brazil", r[0]["url"])

    def test_explore(self):
        r = links.build("explore", origin="DEN", depart=CIN, return_date=COUT, adults=2)
        self.assertEqual(sites(r), ["google_explore", "kayak_explore", "skyscanner_everywhere"])
        self.assertValid(r)
        u = by_site(r)
        q = parse_qs(urlsplit(u["google_explore"]).query)["q"][0]
        self.assertEqual(q, "Flights from DEN January 10 to January 15 2027")
        self.assertEqual(u["kayak_explore"], "https://www.kayak.com/explore/DEN-anywhere/20270110,20270115")
        self.assertEqual(u["skyscanner_everywhere"],
                         "https://www.skyscanner.com/transport/flights-from/den/270110/270115/?adultsv2=2")
        # city name, no dates -> Google only
        r = links.build("explore", origin="Denver")
        self.assertEqual(sites(r), ["google_explore"])
        self.assertValid(r)
        with self.assertRaises(ValueError):
            links.build("explore", origin="DEN", return_date=COUT)
        with self.assertRaises(ValueError):
            links.build("explore", origin="DEN", depart=COUT, return_date=CIN)

    def test_multicity(self):
        r = links.build("multicity", legs=["DEN:JFK:2027-01-10", "BOS:DEN:2027-01-16"], adults=2)
        self.assertEqual(sites(r), ["kayak_multicity", "google_flights_leg1", "google_flights_leg2"])
        self.assertValid(r)
        self.assertEqual(by_site(r)["kayak_multicity"],
                         "https://www.kayak.com/flights/DEN-JFK/2027-01-10/BOS-DEN/2027-01-16/2adults?sort=price_a")
        self.assertIn("one%20way", by_site(r)["google_flights_leg2"])
        # city names: no Kayak link, the per-leg searches still work
        r = links.build("multicity", legs=["Denver:New York:2027-01-10", "Boston:Denver:2027-01-16"])
        self.assertEqual(sites(r), ["google_flights_leg1", "google_flights_leg2"])
        for bad in (["DEN:JFK:2027-01-10"], ["DEN:JFK:2027-01-16", "BOS:DEN:2027-01-10"], ["DEN-JFK", "BOS:DEN:2027-01-16"], []):
            with self.assertRaises(ValueError):
                links.build("multicity", legs=bad)
        p = run("multicity", "--leg", "DEN:JFK:2027-01-10", "--leg", "BOS:DEN:2027-01-16")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["kind"], "multicity")
        self.assertEqual(run("multicity", "--leg", "DEN:JFK:2027-01-10").returncode, 2)

    def test_nonstop_return_ride_and_rental_area(self):
        u = by_site(links.build("flights", origin="JFK", dest="MIA", depart=CIN, return_date=COUT, nonstop=True))
        self.assertTrue(u["kayak"].endswith("?sort=price_a&fs=stops=0"), u["kayak"])
        self.assertIn("preferdirects=true", u["skyscanner"])
        self.assertNotIn("onstop", u["google_flights"])      # the word breaks Google's search link
        plain = by_site(links.build("flights", origin="JFK", dest="MIA", depart=CIN, return_date=COUT))
        self.assertNotIn("stops", plain["kayak"])
        self.assertNotIn("preferdirects", plain["skyscanner"])

        r = links.build("ground", origin="Philadelphia, PA", dest="New York, NY", depart=CIN, return_date=COUT)
        self.assertEqual(sites(r), ["rome2rio", "wanderu", "wanderu_return"])
        self.assertValid(r)
        back = by_site(r)["wanderu_return"]
        self.assertLess(back.index("New%20York"), back.index("Philadelphia"))
        self.assertTrue(back.endswith("/%s/" % COUT))
        self.assertEqual(sites(links.build("ground", origin="Philadelphia, PA", dest="New York, NY", depart=CIN)),
                         ["rome2rio", "wanderu"])
        with self.assertRaises(ValueError):
            links.build("ground", origin="A", dest="B", depart=COUT, return_date=CIN)

        r = links.build("airbnb", city="Miami, FL", checkin=CIN, checkout=COUT, near="South Beach")
        self.assertValid(r)
        self.assertIn("South%20Beach%2C%20Miami%2C%20FL", by_site(r)["airbnb"])

    def test_drive(self):
        r = links.build("drive", origin="Austin, TX", dest="München")
        self.assertEqual(sites(r), ["google_maps"])
        self.assertValid(r)
        self.assertEqual(r[0]["url"],
                         "https://www.google.com/maps/dir/?api=1&origin=Austin%2C%20TX"
                         "&destination=M%C3%BCnchen&travelmode=driving")

    # ---- encoding

    def test_non_ascii_cities(self):
        for city in ("São Paulo", "München", "Québec, QC"):
            enc = quote(city, safe="")
            for kind, kw in (
                ("hotels", dict(city=city, checkin=CIN, checkout=COUT)),
                ("airbnb", dict(city=city, checkin=CIN, checkout=COUT)),
                ("cars", dict(city=city, pickup=CIN, dropoff=COUT)),
                ("activities", dict(city=city)),
            ):
                r = links.build(kind, **kw)
                self.assertValid(r)
                for link in r:
                    if link["site"] == "kayak":
                        slug = unquote(urlsplit(link["url"]).path.split("/")[2])
                        self.assertEqual(slug, city.replace(", ", ",").replace(" ", "-"))
                    else:
                        self.assertIn(enc, link["url"], (kind, link["site"]))

    def test_special_characters_do_not_break_query(self):
        r = links.build("activities", city="A&B=C #1?")
        self.assertValid(r)
        self.assertEqual(parse_qs(urlsplit(by_site(r)["viator"]).query)["text"], ["A&B=C #1?"])

    # ---- validation (importable)

    def test_build_rejects_bad_input(self):
        bad = [
            ("flights", dict(origin="JFK", dest="MIA", depart="01/10/2027")),
            ("flights", dict(origin="JFK", dest="MIA", depart="2027-02-30")),
            ("flights", dict(origin="JFK", dest="MIA", depart=COUT, return_date=CIN)),
            ("flights", dict(origin="JFK", dest="MIA", depart=CIN, adults=0)),
            ("hotels", dict(city="Miami", checkin=CIN, checkout=CIN)),
            ("hotels", dict(city="Miami", checkin=COUT, checkout=CIN)),
            ("airbnb", dict(city="Miami", checkin=CIN, checkout=COUT, adults=-1)),
            ("cars", dict(city="Miami", pickup=COUT, dropoff=CIN)),
            ("activities", dict(city="  ")),
            ("nope", dict()),
        ]
        for kind, kw in bad:
            with self.assertRaises(ValueError, msg=(kind, kw)):
                links.build(kind, **kw)

    # ---- CLI

    def test_cli_json_all_subcommands(self):
        cases = {
            "flights": ["--from", "JFK", "--to", "MIA", "--depart", CIN, "--return", COUT, "--adults", "2"],
            "hotels": ["--city", "Miami, FL", "--checkin", CIN, "--checkout", COUT,
                       "--max-price", "150", "--near", "Downtown"],
            "airbnb": ["--city", "São Paulo", "--checkin", CIN, "--checkout", COUT, "--max-price", "90"],
            "cars": ["--city", "Miami, FL", "--pickup", CIN, "--dropoff", COUT],
            "activities": ["--city", "München"],
            "drive": ["--from", "Austin, TX", "--to", "Houston, TX"],
            "ground": ["--from", "Austin, TX", "--to", "Houston, TX", "--depart", CIN],
            "explore": ["--from", "DEN", "--depart", CIN, "--return", COUT],
        }
        expected = {
            "flights": ["google_flights", "kayak", "skyscanner"],
            "hotels": ["booking", "google_hotels", "hotels_com", "expedia", "kayak"],
            "airbnb": ["airbnb", "vrbo"],
            "cars": ["kayak", "expedia", "turo"],
            "activities": ["groupon", "tripadvisor", "viator", "getyourguide"],
            "drive": ["google_maps"],
            "ground": ["rome2rio", "wanderu"],
            "explore": ["google_explore", "kayak_explore", "skyscanner_everywhere"],
        }
        for kind, argv in cases.items():
            p = run(kind, *argv)
            self.assertEqual(p.returncode, 0, p.stderr)
            data = json.loads(p.stdout)
            self.assertEqual(data["kind"], kind)
            self.assertEqual(sites(data["links"]), expected[kind])
            self.assertValid(data["links"])

    def test_cli_adults_defaults_to_two(self):
        p = run("flights", "--from", "JFK", "--to", "MIA", "--depart", CIN)
        self.assertEqual(p.returncode, 0, p.stderr)
        u = by_site(json.loads(p.stdout)["links"])
        self.assertIn("2adults", u["kayak"])
        self.assertIn("adultsv2=2", u["skyscanner"])

    def test_cli_bad_input_exits_2(self):
        cases = [
            ["flights", "--from", "JFK", "--to", "MIA", "--depart", "Jan 10"],
            ["flights", "--from", "JFK", "--to", "MIA", "--depart", COUT, "--return", CIN],
            ["flights", "--from", "JFK", "--to", "MIA", "--depart", CIN, "--adults", "0"],
            ["flights", "--from", "JFK", "--to", "MIA", "--depart", CIN, "--adults", "two"],
            ["hotels", "--city", "Miami", "--checkin", CIN, "--checkout", CIN],
            ["airbnb", "--city", "Miami", "--checkin", COUT, "--checkout", CIN],
            ["cars", "--city", "Miami", "--pickup", "2027-13-01", "--dropoff", COUT],
            ["activities"],
            ["bogus"],
            [],
        ]
        for argv in cases:
            p = run(*argv)
            self.assertEqual(p.returncode, 2, argv)
            self.assertEqual(p.stdout, "", argv)
            self.assertTrue(p.stderr.strip(), argv)


if __name__ == "__main__":
    unittest.main()
