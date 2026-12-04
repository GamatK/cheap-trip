import importlib.util
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
SKILL = os.path.join(ROOT, "skills", "cheap-trip")
SCRIPT = os.path.join(SKILL, "scripts", "check_answer.py")

_spec = importlib.util.spec_from_file_location("cheap_trip_check", SCRIPT)
ca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ca)

GOOD = """## Chicago · May 14–17 · 2 people · $900
✅ Fits · $208 left for food · about $35 a person a day

### ✈️ Flight
| | Price | Flight | Times | Bags |
|---|---|---|---|---|
| ① | **$236** | [Example Air nonstop](https://air.test/f1) | Out 8:10 AM → 11:25 AM · Back 6:40 PM | carry-on included |
| ② | $268 | [Sample Jet nonstop](https://air.test/f2) | Out 1:15 PM → 4:30 PM · Back 8:05 PM | carry-on included |

### 🏨 Stay
| | Per night | Place | Area | Rating | Notes |
|---|---|---|---|---|---|
| ① | **$98** | [Loop Hotel](https://stay.test/1) | Loop | 8.4 | 1 queen · check-in 21+ |
| ② | $109 | [River Studio](https://stay.test/2) | River North | 4.8★ | kitchen · check-in 18+ |
| ③ | $121 | [Lake Inn](https://stay.test/3) | Streeterville | 8.9 | breakfast · check-in 21+ |

### 🚇 Getting around
- Car: not needed, trains go everywhere
- ~$40 · [3-day pass × 2](https://transit.test/pass), airport train included

### 🎟 Things to do
- [Lakefront trail](https://do.test/1) — free
- [Architecture boat tour](https://do.test/2) — $29 each
- [Art museum](https://do.test/3) — $32 each

### 💰 Total
| | |
|---|---|
| Flight ① | $236 |
| Stay ① · 3 nights | $294 |
| Getting around | $40 |
| Things to do | $122 |
| **Total** | **$692 of $900** |
| Each | $346 |
| Left for food | $208 |

### 💡 Ways to save
- **Take 1 stop instead of nonstop** — saves $110 · [Example Air via Detroit](https://air.test/f3) · adds 1 h 50 m

Also checked: Airbnb (no saving) · Wed–Sat (saves $30)
Prices checked May 2 · book the flight first
"""

MULTI = """## New York → Boston · Jan 15–21 · 2 people · $2,400
✅ Fits · $570 left for food · about $48 a person a day

### 🧭 Route
| Leg | When | How | Price |
|---|---|---|---|
| Denver → New York | Fri Jan 15 | [Example Air nonstop](https://air.test/1) · 8:10 AM → 1:55 PM | $310 |
| New York → Boston | Mon Jan 18 | [Example Rail](https://rail.test/1) · 4 h | $98 |
| Boston → Denver | Thu Jan 21 | [Sample Jet 1 stop](https://air.test/2) · 2 h in Chicago | $342 |

### 🏨 Stay · New York
| | Per night | Place | Area | Rating | Notes |
|---|---|---|---|---|---|
| ① | **$160** | [Midtown Inn](https://stay.test/ny1) | Midtown | 8.3 | 1 queen · check-in 21+ |
| ② | $175 | [Chelsea Rooms](https://stay.test/ny2) | Chelsea | 8.6 | 1 queen · check-in 18+ |

### 🏨 Stay · Boston
| | Per night | Place | Area | Rating | Notes |
|---|---|---|---|---|---|
| ① | **$140** | [Back Bay House](https://stay.test/bo1) | Back Bay | 8.8 | 1 queen · check-in 21+ |

### 🚇 Getting around
- Car: not needed in either city
- **New York** — ~$34 · [subway, pay per ride](https://transit.test/ny)
- **Boston** — ~$26 · [subway day passes](https://transit.test/bo)

### 🎟 Things to do
- **New York** — [Staten Island Ferry](https://do.test/ny1) — free
- **New York** — [Observation deck](https://do.test/ny2) — $40 each
- **Boston** — [Freedom Trail](https://do.test/bo1) — free
- **Boston** — [Harbor cruise](https://do.test/bo2) — $20 each

### 💰 Total
| | |
|---|---|
| Route | $750 |
| Stay · New York ① · 3 nights | $480 |
| Stay · Boston ① · 3 nights | $420 |
| Getting around | $60 |
| Things to do | $120 |
| **Total** | **$1,830 of $2,400** |
| Each | $915 |
| Left for food | $570 |

Also checked: Boston first (saves $22) · one multi-city ticket (+$40)
Prices checked Jan 2 · book the flights first
"""


def errs(text, **kw):
    return ca.check(text, **kw)["errors"]


def has(errors, needle):
    return any(needle in e for e in errors)


class CheckAnswerTest(unittest.TestCase):
    def test_good_summary_passes_and_adds_up(self):
        r = ca.check(GOOD)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["mode"], "plan")
        self.assertEqual(r["computed"]["total"], 692.0)
        self.assertEqual(r["stated"], {"budget": 900.0, "total": 692.0})

    def test_doc_examples_pass(self):
        """Every example shipped in the skill must satisfy its own checker."""
        with open(os.path.join(SKILL, "references", "output.md"), encoding="utf-8") as fh:
            out = fh.read()
        block = re.search(r"## Example[^\n]*\n\n```\n(.*?)\n```", out, re.S).group(1)
        r = ca.check(block, allow_example=True)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["computed"]["total"], 692.0)
        for name, mode in (("Fail fast", "fail_fast"), ("Anywhere mode", "anywhere")):
            block = re.search(r"## %s.*?```\n(.*?)\n```" % name, out, re.S).group(1)
            r = ca.check(block.replace("(url)", "(https://x.test/a)"))
            self.assertEqual(r["errors"], [], name)
            self.assertEqual(r["mode"], mode)
        block = re.search(r"No live tool at all.*?```\n(.*?)\n```", out, re.S).group(1)
        r = ca.check(block.replace("(url)", "(https://x.test/a)"), food_min=119)
        self.assertEqual(r["errors"], [], "no live prices")
        with open(os.path.join(SKILL, "references", "savings.md"), encoding="utf-8") as fh:
            self.assertIn("### 💡 Ways to save", fh.read())

    def test_real_run_passes(self):
        with open(os.path.join(ROOT, "examples", "san-diego-road-trip.md"), encoding="utf-8") as fh:
            answer = fh.read().split("**Answered**")[1].split("## Where")[0]
        r = ca.check(answer)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["computed"]["total"], 340.0)

    def test_arithmetic(self):
        self.assertTrue(has(errs(GOOD.replace("**$692 of $900**", "**$592 of $900**")
                                 .replace("| $346 |", "| $296 |").replace("| $208 |", "| $308 |")), "does not add up"))
        self.assertTrue(has(errs(GOOD.replace("| Flight ① | $236 |", "| Flight ① | $200 |")), "Flight row"))
        self.assertTrue(has(errs(GOOD.replace("| Stay ① · 3 nights | $294 |", "| Stay ① · 3 nights | $98 |")), "differs from option ①"))
        self.assertTrue(has(errs(GOOD.replace("| Each | $346 |", "| Each | $400 |")), "per-person"))
        self.assertTrue(has(errs(GOOD.replace("| Left for food | $208 |", "| Left for food | $308 |")), "left for food"))

    def test_budget_cap(self):
        over = GOOD.replace("2 people · $900", "2 people · $600").replace("$692 of $900", "$692 of $600") \
                   .replace("| Left for food | $208 |\n", "")
        self.assertTrue(has(errs(over), "presented as fitting"))
        flagged = over.replace("**$692 of $600**", "**$692 of $600 — $92 over**") \
                      .replace("✅ Fits · $208 left for food · about $35 a person a day", "⚠️ $92 over · fix below")
        self.assertTrue(has(errs(flagged.replace("⚠️ $92 over · fix below", "✅ Fits")), "verdict says it fits"))
        self.assertEqual(errs(flagged), [])                      # the fix lives in Ways to save
        no_fix = flagged.split("### 💡 Ways to save")[0] + "Prices checked May 2 · book the flight first\n"
        self.assertTrue(has(errs(no_fix), "no fix in Ways to save"))
        self.assertTrue(has(errs(GOOD.replace("$692 of $900", "$692 of $950").replace("| $208 |", "| $258 |")), "differ"))

    def test_layout(self):
        self.assertTrue(has(errs(GOOD.replace("## Chicago", "**Chicago")), "title"))
        split = GOOD.replace("## Chicago · May 14–17 · 2 people · $900", "## Chicago · May 14–17\n2 people · budget $900")
        self.assertTrue(has(errs(split), "belong in the title"))
        self.assertTrue(has(errs(GOOD.replace("| ① | **$98**", "| 1 | **$98**")), "① ② ③"))
        crammed = GOOD.replace("\n\n### 🏨 Stay", "\n### 🏨 Stay")
        self.assertTrue(has(errs(crammed), "no blank line"))
        swapped = GOOD.replace("### 🏨 Stay", "### X").replace("### 🎟 Things to do", "### 🏨 Stay") \
                      .replace("### X", "### 🎟 Things to do")
        self.assertTrue(has(errs(swapped), "out of order"))
        self.assertTrue(has(errs(GOOD.replace("### 🚇 Getting around", "### 🎲 Fun facts")), "unknown section"))
        long_cell = GOOD.replace("carry-on included |\n| ②", "carry-on included, and the airline also lets you bring a small personal item under the seat in front of you at no extra charge on this fare |\n| ②")
        self.assertTrue(has(errs(long_cell), "cell too long"))
        chatty = GOOD + "\n".join("This is extra talk number %d." % i for i in range(6))
        self.assertTrue(has(errs(chatty), "too much prose"))

    def test_limits_links_and_dorms(self):
        four = GOOD.replace("| ③ | $121 |", "| ③ | $119 | [X](https://stay.test/x) | Loop | 8.0 |\n| ④ | $121 |")
        self.assertTrue(has(errs(four), "more than 3 stay options"))
        self.assertTrue(has(errs(GOOD.replace("[Loop Hotel](https://stay.test/1)", "Loop Hotel")), "option 1 has no link"))
        self.assertTrue(has(errs(GOOD.replace("[Lakefront trail](https://do.test/1)", "Lakefront trail")), "no link"))
        self.assertTrue(has(errs(GOOD.replace("[Loop Hotel](https://stay.test/1)", "https://stay.test/1")), "bare URL"))
        self.assertTrue(has(errs(GOOD.replace("https://air.test/f1", "https://example.com/f")), "example.com"))
        dorm = GOOD.replace("| Loop | 8.4 |", "| Loop · bed in a shared dorm | 8.4 |")
        self.assertTrue(has(errs(dorm), "dorm bed"))
        self.assertEqual(errs(dorm, shared_ok=True), [])
        tips = GOOD.replace("- **Take 1 stop", "- a\n- b\n- c\n- d\n- **Take 1 stop")
        self.assertTrue(has(errs(tips), "more than 4 ways to save"))

    def test_car_section(self):
        car = """### 🚗 Car
| | Total | Car | From | Notes |
|---|---|---|---|---|
| ① | **$212** | [Toyota Corolla](https://car.test/1) | Turo · ORD | 200 mi/day |
| ② | $248 | [Economy](https://car.test/2) | Rentals · Loop | unlimited miles |
- Priced for a driver aged 25+

"""
        with_car = GOOD.replace("### 🚇 Getting around", car + "### 🚇 Getting around") \
            .replace("| Getting around | $40 |", "| Car ① | $212 |\n| Getting around | $40 |") \
            .replace("$692 of $900", "$904 of $1200").replace("2 people · $900", "2 people · $1200") \
            .replace("| Each | $346 |", "| Each | $452 |").replace("| Left for food | $208 |", "| Left for food | $296 |") \
            .replace("$208 left for food · about $35", "$296 left for food · about $49")
        self.assertTrue(has(errs(with_car), "no 🅿️ Parking section"))
        parking = """### 🅿️ Parking
| Near | Park at | Price | Hours |
|---|---|---|---|
| Hotel | [Included at the hotel](https://stay.test/1p) | free | 24 h |
| Boat tour | [Dock Garage](https://park.test/1) | $12/day | 6 AM–midnight |

"""
        with_car = with_car.replace("### 💰 Total", parking + "### 💰 Total") \
            .replace("| Things to do | $122 |", "| Things to do | $122 |\n| Parking | $12 |") \
            .replace("$904 of $1200", "$916 of $1200").replace("| Each | $452 |", "| Each | $458 |") \
            .replace("| Left for food | $296 |", "| Left for food | $284 |").replace("$296 left for food · about $49", "$284 left for food · about $47")
        r = ca.check(with_car)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["computed"]["total"], 916.0)
        self.assertTrue(has(errs(with_car.replace("| $12/day | 6 AM–midnight |", "| $12/day | |")), "needs the hours"))
        self.assertTrue(has(errs(with_car.replace("| $12/day |", "| ~$12/day |")), "is an estimate"))
        self.assertTrue(has(errs(with_car.replace("[Dock Garage](https://park.test/1)", "Dock Garage")), "no link to the lot"))
        self.assertTrue(has(errs(with_car.replace("| $12/day |", "| cheap |")), "needs a price"))
        self.assertTrue(has(errs(with_car.replace("- Priced for a driver aged 25+\n", "")), "which driver age"))
        self.assertEqual(errs(with_car, car="yes"), [])
        self.assertTrue(has(errs(with_car, car="no"), "said no car"))
        self.assertTrue(has(errs(with_car.replace("| Car ① | $212 |", "| Car ① | $112 |")), "Car row"))
        self.assertTrue(has(errs(with_car.replace("| ① | **$212** |", "| ① | **~$212** |")), "is an estimate"))
        self.assertTrue(has(errs(with_car.replace("https://car.test/2", "https://car.test/1")), "share one link"))
        self.assertTrue(has(errs(with_car.replace("[Toyota Corolla](https://car.test/1)", "Toyota Corolla")), "car option 1 has no link"))
        late = GOOD.replace("### 💰 Total", car + "### 💰 Total")
        self.assertTrue(has(errs(late), "out of order"))

    def test_verdict_and_food_money(self):
        self.assertTrue(has(errs(GOOD.replace("✅ Fits · $208 left for food · about $35 a person a day\n", "")), "no verdict line"))
        self.assertTrue(has(errs(GOOD.replace("✅ Fits · $208 left for food · about $35 a person a day", "⚠️ Tight")), "verdict warns"))
        self.assertTrue(has(errs(GOOD, food_min=300), "too little is left for food"))
        tight = GOOD.replace("✅ Fits · $208 left for food · about $35 a person a day", "⚠️ Fits, but only $208 left for food · fix below")
        self.assertEqual(errs(tight, food_min=300), [])
        self.assertTrue(has(errs(GOOD.replace("| Left for food | $208 |", "| Left for food | none |")), "must be a number"))
        over = GOOD.replace("2 people · $900", "2 people · $650").replace("✅ Fits · $208 left for food · about $35 a person a day", "⚠️ $42 over · fix below") \
                   .replace("**$692 of $900**", "**$692 of $650 — $42 over**").replace("| Left for food | $208 |", "| Left for food | −$42 |")
        self.assertEqual(errs(over), [])
        self.assertTrue(has(errs(over.replace("−$42 |", "$42 |")), "left for food is wrong"))

    def test_stay_notes_links_and_estimates(self):
        self.assertTrue(has(errs(GOOD.replace("| Loop | 8.4 | 1 queen · check-in 21+ |", "| Loop | 8.4 · queen + sofa bed · parking | check-in 21+ |")), "Rating cell"))
        three = GOOD.replace("2 people", "3 people").replace("| Each | $346 |", "| Each | $231 |") \
                    .replace("| Things to do | $122 |", "| Things to do | $122 |")
        self.assertTrue(has(errs(three), "must say the beds"))
        self.assertTrue(has(errs(GOOD.replace("https://stay.test/2", "https://stay.test/1")), "share one link"))
        self.assertTrue(has(errs(GOOD.replace("https://stay.test/3", "https://www.expedia.com/Hotel-Search?destination=Chicago")), "links to a search page"))
        ok = GOOD.replace("[Lake Inn](https://stay.test/3)", "[Expedia search, Streeterville](https://www.expedia.com/Hotel-Search?destination=Chicago)")
        self.assertEqual(errs(ok), [])
        self.assertTrue(has(errs(GOOD.replace("saves $110 · [Example Air via Detroit](https://air.test/f3)", "saves a lot")), "needs an amount and a link"))

    def test_food_per_day_and_name_check(self):
        self.assertTrue(has(errs(GOOD.replace(" · about $35 a person a day", "")), "per person per day"))
        self.assertTrue(has(errs(GOOD.replace("about $35 a person", "about $60 a person")), "per person per day is wrong"))
        wrong = GOOD.replace("[Loop Hotel](https://stay.test/1)",
                             "[Holiday Inn Stadium](https://www.booking.com/hotel/us/days-inn-at-the-stadium.html)")
        self.assertTrue(any("names a different property" in w for w in ca.check(wrong)["warnings"]))
        right = GOOD.replace("[Loop Hotel](https://stay.test/1)",
                             "[La Quinta Inn Stadium](https://www.booking.com/hotel/us/la-quinta-inn-suites-stadium.html)")
        self.assertEqual(errs(right), [])

    def test_car_answer_and_ages(self):
        e = errs(GOOD, car="yes")
        self.assertTrue(has(e, "asked for a car but there is no"), e)
        self.assertEqual(errs(GOOD, car="no"), [])
        self.assertTrue(has(errs(GOOD.replace("1 queen · check-in 21+", "1 queen")), "minimum check-in age"))
        self.assertEqual(errs(GOOD.replace("1 queen · check-in 21+", "1 queen · check-in age: ask")), [])

    def test_multi_city(self):
        r = ca.check(MULTI)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["computed"]["total"], 1830.0)
        self.assertTrue(has(errs(MULTI.replace("| Stay · Boston ① · 3 nights | $420 |", "| Stay · Boston ① · 3 nights | $140 |")
                                 .replace("$1,830 of", "$1,550 of").replace("| Each | $915 |", "| Each | $775 |")
                                 .replace("| Left for food | $570 |", "| Left for food | $850 |")
                                 .replace("$570 left for food · about $48", "$850 left for food · about $71")), "Stay · Boston"))
        self.assertTrue(has(errs(MULTI.replace("[Example Rail](https://rail.test/1)", "Example Rail")), "route leg 2 has no link"))
        self.assertTrue(has(errs(MULTI.replace("### 🏨 Stay · Boston", "### 🏨 Stay")), "section appears twice"))
        merged = MULTI.replace("| Stay · New York ① · 3 nights | $480 |\n| Stay · Boston ① · 3 nights | $420 |", "| Stays | $900 |")
        self.assertTrue(has(errs(merged), "one Stay row per city"))

    def test_own_car_currency_and_rebrands(self):
        anywhere = """## From Denver · Jan 15–18 · 3 people · $1,500

| | Place | Getting there | Why |
|---|---|---|---|
| ① | [Salt Lake City](https://x.test/1) | ✈️ $279 for all 3 | mountains |
| ② | [Santa Fe](https://x.test/2) | 🚙 ~5 h 30 m · rental from $136 + under-25 fee | red rocks |

Pick 1, 2 or 3.
"""
        self.assertEqual(errs(anywhere), [])
        self.assertTrue(has(errs(anywhere, own_car="yes"), "drive their own car"))
        self.assertEqual(errs(anywhere.replace("rental from $136 + under-25 fee", "~$70 gas"), own_car="yes"), [])
        self.assertTrue(has(errs(GOOD.replace("Wed–Sat (saves $30)", "Airbnb cabins (from €406)")), "mixed currencies"))
        # a hotel that changed brand keeps its old address: a warning, never an error
        r = ca.check(GOOD.replace("[Loop Hotel](https://stay.test/1)",
                                  "[Quality Inn Stadium](https://www.booking.com/hotel/us/super-8-arena.html)"))
        self.assertEqual(r["errors"], [])
        self.assertTrue(any("confirm the name" in w for w in r["warnings"]))

    def test_other_currencies(self):
        base = GOOD.replace("### 💡 Ways to save\n- **Take 1 stop instead of nonstop** — saves $110 · [Example Air via Detroit](https://air.test/f3) · adds 1 h 50 m\n\n", "")
        for money in ("¥", "CHF ", "CA$", "€", "₹", "AED "):
            text = base.replace("$", money)
            r = ca.check(text)
            self.assertEqual(r["errors"], [], money)
            self.assertEqual(r["computed"]["total"], 692.0, money)
        # an airport code before a time is not a currency
        self.assertEqual(errs(GOOD.replace("Out 8:10 AM → 11:25 AM", "Out DEN 8:10 AM → ORD 11:25 AM")), [])
        self.assertTrue(has(errs(GOOD.replace("Wed–Sat (saves $30)", "Wed–Sat (saves CHF 30)")), "mixed currencies"))

    def test_own_car_road_trip(self):
        drive = GOOD.replace("### ✈️ Flight", "### 🚙 Drive").replace("| Flight ① | $236 |", "| Drive | $236 |")
        parking = "### 🅿️ Parking\n| Near | Park at | Price | Hours |\n|---|---|---|---|\n| Hotel | [At the hotel](https://stay.test/1p) | free | 24 h |\n\n"
        drive = drive.replace("### 💰 Total", parking + "### 💰 Total")
        self.assertEqual(errs(drive, own_car="yes"), [])
        self.assertEqual(errs(drive, own_car="yes", car="yes"), [])      # their own car already is the car
        self.assertTrue(has(errs(drive, own_car="no"), "needs a 🚗 Car section"))
        self.assertTrue(has(errs(GOOD, car="yes", own_car="yes"), "asked for a car"))   # flying: still needs one

    def test_nights_come_from_the_stay_row(self):
        text = GOOD.replace("May 14–17", "Feb 27–Mar 2").replace("| Stay ① · 3 nights | $294 |", "| Stay ① · 4 nights | $392 |") \
                   .replace("2 people · $900", "2 people · $1,100").replace("$692 of $900", "$790 of $1,100").replace("| Each | $346 |", "| Each | $395 |") \
                   .replace("| Left for food | $208 |", "| Left for food | $310 |") \
                   .replace("$208 left for food · about $35", "$310 left for food · about $39")
        self.assertEqual(errs(text), [])     # 4 nights in a leap year, whatever year the check runs in

    def test_group_size_and_beds(self):
        four = GOOD.replace("2 people · $900", "2 adults + 2 kids · $1,300").replace("| Each | $346 |", "| Each | $204 |") \
                   .replace("| Things to do | $122 |", "| Things to do | $244 |").replace("$692 of $900", "$814 of $1,300") \
                   .replace("| Left for food | $208 |", "| Left for food | $486 |") \
                   .replace("$208 left for food · about $35", "$486 left for food · about $41") \
                   .replace("1 queen · check-in 21+", "2 queens · check-in 21+").replace("kitchen · check-in 18+", "king + sofa · check-in 18+") \
                   .replace("breakfast · check-in 21+", "2 doubles · check-in 21+")
        r = ca.check(four)
        self.assertEqual(r["errors"], [])              # 4 people counted; "2 queens" is a bed description
        self.assertEqual(r["warnings"], [])

    def test_every_priced_section_is_in_the_total(self):
        no_stay = GOOD.replace("| Stay ① · 3 nights | $294 |\n", "").replace("$692 of $900", "$398 of $900") \
                      .replace("| Each | $346 |", "| Each | $199 |").replace("| Left for food | $208 |", "| Left for food | $502 |") \
                      .replace("$208 left for food · about $35", "$502 left for food · about $84")
        self.assertTrue(has(errs(no_stay), "no Stay row"))
        no_things = GOOD.replace("| Things to do | $122 |\n", "").replace("$692 of $900", "$570 of $900") \
                        .replace("| Each | $346 |", "| Each | $285 |").replace("| Left for food | $208 |", "| Left for food | $330 |") \
                        .replace("$208 left for food · about $35", "$330 left for food · about $55")
        self.assertTrue(has(errs(no_things), "missing from the Total"))
        optional = no_things.replace("— $29 each", "— $29 each (optional, not in total)").replace("— $32 each", "— $32 each (optional, not in total)")
        self.assertEqual(errs(optional), [])
        wrong = ca.check(GOOD.replace("— $32 each", "— $52 each"))
        self.assertTrue(any("Things to do row" in w for w in wrong["warnings"]))

    def test_day_trip_with_a_car_needs_parking(self):
        day = """## Salem · Oct 17 · 2 people · $120
✅ Fits · $74 left for food

### 🚙 Drive
- ~$16 gas · 40 m · [route](https://maps.test/r)

### 🎟 Things to do
- [Witch Museum](https://do.test/1) — $15 each

### 💰 Total
| | |
|---|---|
| Drive | $16 |
| Things to do | $30 |
| **Total** | **$46 of $120** |
| Each | $23 |
| Left for food | $74 |

Also checked: the train (+$20)
Prices checked Oct 2 · book nothing yet
"""
        self.assertTrue(has(errs(day), "no 🅿️ Parking section"))
        parked = day.replace("### 💰 Total", "### 🅿️ Parking\n| Near | Park at | Price | Hours |\n|---|---|---|---|\n| Museum | [City garage](https://park.test/1) | free | 24 h |\n\n### 💰 Total")
        self.assertEqual(errs(parked), [])

    def test_some_lines_not_priced(self):
        mixed = GOOD.replace("| Getting around | $40 |", "| Getting around | check price |") \
                    .replace("$692 of $900**", "$652 of $900 · getting around not included**") \
                    .replace("| Each | $346 |", "| Each | $326 |").replace("| Left for food | $208 |", "| Left for food | $248 |")
        self.assertTrue(has(errs(mixed), "cannot say it fits"))
        warned = mixed.replace("✅ Fits · $208 left for food · about $35 a person a day", "⚠️ Getting around not priced · $248 left before it")
        self.assertEqual(errs(warned), [])
        # the rows that are priced must still add up to the Total
        self.assertTrue(has(errs(warned.replace("| Things to do | $122 |", "| Things to do | $22 |")), "the priced rows give"))

    def test_lean_food_floor_without_a_flag(self):
        lean = GOOD.replace("2 people · $900", "2 people · $800").replace("$692 of $900", "$692 of $800") \
                   .replace("| Left for food | $208 |", "| Left for food | $108 |")
        tight = lean.replace("✅ Fits · $208 left for food · about $35 a person a day", "⚠️ Fits, but only $108 left for food · fix below")
        self.assertEqual(errs(tight), [])                 # $108 for 2 people over 3 nights is under $25 a day each
        self.assertTrue(has(errs(lean.replace("$208 left for food · about $35", "$108 left for food · about $18")), "too little is left for food"))

    def test_stay_before_taxes(self):
        untaxed = GOOD.replace("1 queen · check-in 21+", "1 queen · check-in 21+ · before taxes")
        self.assertTrue(has(errs(untaxed), "before hotel taxes"))
        self.assertEqual(errs(untaxed.replace("✅ Fits ·", "✅ Fits before hotel taxes ·")), [])

    def test_untaxed_stay_with_a_thin_margin_must_warn(self):
        # $165 left; 15% tax on the $294 stay would leave $121, under the $150 lean floor.
        thin = GOOD.replace("1 queen · check-in 21+", "1 queen · check-in 21+ · before taxes") \
                   .replace("2 people · $900", "2 people · $857").replace("$692 of $900", "$692 of $857") \
                   .replace("| Left for food | $208 |", "| Left for food | $165 |")
        fits = thin.replace("✅ Fits · $208 left for food · about $35", "✅ Fits before hotel taxes · $165 left for food · about $28")
        self.assertTrue(has(errs(fits), "the verdict must warn"))
        warned = thin.replace("✅ Fits · $208 left for food · about $35 a person a day",
                              "⚠️ Fits before hotel taxes, but they may leave under $150 for food")
        self.assertEqual(errs(warned), [])                # no fix needed for a tax warning
        # with taxes known the same plan simply fits, and a warning would be wrong
        taxed = warned.replace(" · before taxes", "")
        self.assertTrue(has(errs(taxed), "verdict warns, but the plan fits"))

    def test_no_budget_set(self):
        plan = GOOD.replace("2 people · $900", "2 people · no budget set") \
                   .replace("✅ Fits · $208 left for food · about $35 a person a day",
                            "💵 Lowest found: $692 · about $346 each · food not included") \
                   .replace("**$692 of $900**", "**$692**").replace("| Left for food | $208 |\n", "")
        r = ca.check(plan)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["computed"]["total"], 692.0)
        self.assertTrue(has(errs(plan.replace("💵 Lowest found: $692", "✅ Cheapest found: $692")), "nothing to fit"))
        self.assertTrue(has(errs(plan.replace("**$692**", "**$692 of $900**")), "just the sum"))
        self.assertTrue(has(errs(plan.replace("| Each | $346 |", "| Each | $346 |\n| Left for food | $208 |")), "no Left for food row"))
        self.assertTrue(has(errs(plan.replace("Lowest found: $692", "Lowest found: $650")), "must give the trip total"))
        self.assertTrue(has(errs(plan.replace("| Things to do | $122 |", "| Things to do | $100 |")), "does not add up"))
        untaxed = plan.replace("1 queen · check-in 21+", "1 queen · check-in 21+ · before taxes")
        self.assertTrue(has(errs(untaxed), "before hotel taxes"))
        self.assertEqual(errs(untaxed.replace("$692 ·", "$692 before hotel taxes ·")), [])
        self.assertTrue(has(errs(plan.replace("Also checked: Airbnb (no saving) · Wed–Sat (saves $30)\n", "")), "Also checked"))
        # and a budgeted plan cannot borrow the no-budget verdict
        self.assertTrue(has(errs(GOOD.replace("✅ Fits · $208 left for food · about $35 a person a day",
                                              "💵 Lowest found: $692 · about $346 each")), "only for a trip with no budget"))

    def test_fail_fast_needs_a_date_and_priced_ways_out(self):
        ff = """## Tokyo · Mar 12–19 · 2 people · $600

✈️ Flights alone: $2,062 · [1 stop, 30 h each way](https://air.test/1)

Fits instead: [Philadelphia by bus, 3 nights](https://bus.test/1) ~$410 for the whole trip

Prices checked Dec 4

Which one?
"""
        r = ca.check(ff)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["mode"], "fail_fast")
        self.assertTrue(has(errs(ff.replace("Prices checked Dec 4\n\n", "")), "Prices checked"))
        self.assertTrue(has(errs(ff.replace("~$410 for the whole trip", "a lot less")), "needs a link and a price"))

    def test_defaults_offer_may_quote_a_preference(self):
        self.assertEqual(errs(GOOD + "\nSave DEN · 2 people · cheapest stay · no car as your defaults?\n"), [])
        self.assertTrue(has(errs(GOOD + "\nThis is the cheapest plan.\n"), "cheapest"))

    def test_wording(self):
        for bad in (GOOD.replace("### ✈️ Flight", "Here's your trip!\n\n### ✈️ Flight"),
                    GOOD + "Let me know if you want changes.\n",
                    GOOD.replace("| Loop | 8.4 |", "| Loop, guaranteed lowest | 8.4 |"),
                    GOOD.replace("| Loop | 8.4 |", "| the cheapest in town | 8.4 |")):
            self.assertTrue(errs(bad), bad[:40])
        self.assertEqual(errs(GOOD.replace("| Loop | 8.4 |", "| Loop · cheapest found | 8.4 |")), [])

    def test_also_checked_required(self):
        self.assertTrue(has(errs(GOOD.replace("Also checked: Airbnb (no saving) · Wed–Sat (saves $30)\n", "")), "Also checked"))

    def test_checked_line_required(self):
        self.assertTrue(has(errs(GOOD.replace("Prices checked May 2 · book the flight first\n", "")), "Prices checked"))

    def test_check_price_summary(self):
        text = """## Miami · Mar 12–15 · 2 people · $500

### ✈️ Flight
| | Price | Search |
|---|---|---|
| ① | check price | [Google Flights](https://g.test/f) |
| ② | check price | [Kayak](https://k.test/f) |

### 💰 Total
| | |
|---|---|
| **Total** | **check prices · target ≤ $500** |
"""
        r = ca.check(text)
        self.assertEqual(r["errors"], [])
        self.assertNotIn("total", r["computed"])
        warned = text.replace("$500\n", "$500\n⚠️ No live prices · open each link\n", 1)
        self.assertEqual(ca.check(warned)["errors"], [])
        fits = text.replace("$500\n", "$500\n✅ Fits · $100 left for food\n", 1)
        self.assertTrue(has(ca.check(fits)["errors"], "nothing is priced"))

    def test_partial_replies(self):
        with open(os.path.join(SKILL, "references", "output.md"), encoding="utf-8") as fh:
            out = fh.read()
        block = re.search(r"## Recheck.*?```\n(.*?)\n```", out, re.S).group(1).replace("(url)", "(https://x.test/a)")
        self.assertTrue(errs(block))                       # not a full summary
        r = ca.check(block, partial=True)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["stated"], {"total": 727.0, "budget": 800.0})
        for one_liner in ("No change · checked May 9", "Saved: DEN · 2 people · hotel · no car.", "Cleared."):
            self.assertEqual(ca.check(one_liner, partial=True)["errors"], [], one_liner)
        self.assertTrue(has(errs(block.replace("$727 / $800", "$827 / $800"), partial=True), "presented as fitting"))
        self.assertTrue(has(errs(block.replace("$73 left for food", "$173 left for food"), partial=True), "left for food"))
        self.assertTrue(errs(block + "\nLet me know if you want more.", partial=True))

    def test_cli(self):
        def run(text, *flags):
            return subprocess.run([sys.executable, SCRIPT, "-"] + list(flags), input=text, universal_newlines=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        p = run(GOOD)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertTrue(json.loads(p.stdout)["ok"])
        self.assertEqual(run(GOOD.replace("$692 of", "$392 of")).returncode, 1)
        self.assertEqual(run("").returncode, 1)
        self.assertEqual(run("No change · checked May 9", "--partial").returncode, 0)
        p = subprocess.run([sys.executable, SCRIPT, "/no/such/file.md"], universal_newlines=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
