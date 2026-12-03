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

GOOD = """**Chicago · May 14–17 · 2 people · $800**
✈️ Flight — $236 · [Example Air nonstop](https://air.test/f)
🏨 Stay — pick 1
① [Loop Hotel](https://stay.test/1) — $98/night · Loop · 8.4
② [River Studio](https://stay.test/2) — $109/night · River North · 4.8★
③ [Hostel private room](https://stay.test/3) — $74/night · Lincoln Park · 8.9
🚗 Car — not needed, transit
🚇 Around — ~$40 · [3-day pass ×2](https://transit.test/pass)
🎟 Do — [Boat tour](https://do.test/1) $29 · [Lakefront trail](https://do.test/2) free · [Art museum](https://do.test/3) $32
**Total ≈ $692 / $800** · $346 each · $108 left for food
Checked May 2 · book the flight first
"""


def errs(text, **kw):
    return ca.check(text, **kw)["errors"]


class CheckAnswerTest(unittest.TestCase):
    def test_good_answer_passes_and_adds_up(self):
        r = ca.check(GOOD)
        self.assertEqual(r["errors"], [])
        self.assertTrue(r["ok"])
        self.assertEqual(r["mode"], "plan")
        self.assertEqual(r["computed"], {"transport": 236.0, "stay": 294.0, "car": 0.0,
                                         "around": 40.0, "activities": 122.0, "total": 692.0})
        self.assertEqual(r["stated"], {"budget": 800.0, "total": 692.0})

    def test_doc_examples_pass(self):
        """Every example answer shipped in the skill must satisfy its own checker."""
        with open(os.path.join(SKILL, "references", "output.md"), encoding="utf-8") as fh:
            out = fh.read()
        blocks = re.findall(r"### Example[^\n]*\n\n```\n(.*?)```", out, re.S)
        self.assertGreaterEqual(len(blocks), 2)
        for block in blocks:
            r = ca.check(block, allow_example=True)
            self.assertEqual(r["errors"], [], block.splitlines()[0])
            self.assertIn("total", r["computed"])
        for name, mode in (("Fail fast", "fail_fast"), ("Anywhere mode", "anywhere")):
            block = re.search(r"## %s.*?```\n(.*?)```" % name, out, re.S).group(1)
            r = ca.check(block.replace("(url)", "(https://x.test/a)"))
            self.assertEqual(r["errors"], [], name)
            self.assertEqual(r["mode"], mode)

    def test_real_run_passes(self):
        with open(os.path.join(ROOT, "examples", "san-diego-road-trip.md"), encoding="utf-8") as fh:
            answer = fh.read().split("**Answered**")[1].split("## Where")[0]
        r = ca.check(answer)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["computed"]["total"], 340.0)

    def test_wrong_total(self):
        e = errs(GOOD.replace("$692 / $800", "$592 / $800").replace("$346 each", "$296 each")
                 .replace("$108 left", "$208 left"))
        self.assertTrue(any("does not add up" in x for x in e), e)

    def test_over_budget_must_say_so(self):
        over = GOOD.replace("· $800**", "· $600**").replace("$692 / $800", "$692 / $600")
        e = errs(over)
        self.assertTrue(any("presented as fitting" in x for x in e), e)
        flagged = over.replace("**Total ≈ $692 / $600** · $346 each · $108 left for food",
                               "**Total ≈ $692 / $600 — $92 over**")
        e = errs(flagged)
        self.assertTrue(any('"Fix:"' in x for x in e), e)
        fixed = flagged.replace("Checked May 2", "Fix: skip the museum (−$64) · hostel room (−$72)\nChecked May 2")
        self.assertEqual(errs(fixed), [])

    def test_header_and_total_budget_must_match(self):
        e = errs(GOOD.replace("$692 / $800", "$692 / $900").replace("$108 left", "$208 left"))
        self.assertTrue(any("differ" in x for x in e), e)

    def test_share_and_food_money(self):
        e = errs(GOOD.replace("$346 each", "$400 each"))
        self.assertTrue(any("per-person" in x for x in e), e)
        e = errs(GOOD.replace("$108 left for food", "$208 left for food"))
        self.assertTrue(any("left for food" in x for x in e), e)

    def test_max_three_options(self):
        four = GOOD.replace("🚗 Car", "④ [Fourth](https://stay.test/4) — $120/night · Loop · 8.0\n🚗 Car")
        e = errs(four)
        self.assertTrue(any("more than 3 stay options" in x for x in e), e)
        many = GOOD.replace("$32", "$32 · [Zoo](https://do.test/4) free")
        e = errs(many)
        self.assertTrue(any("more than 3 things" in x for x in e), e)

    def test_links(self):
        e = errs(GOOD.replace("[Loop Hotel](https://stay.test/1)", "Loop Hotel"))
        self.assertTrue(any("option 1 has no link" in x for x in e), e)
        e = errs(GOOD.replace("[Example Air nonstop](https://air.test/f)", "https://air.test/f"))
        self.assertTrue(any("bare URL" in x for x in e), e)
        e = errs(GOOD.replace("https://air.test/f", "https://example.com/f"))
        self.assertTrue(any("example.com" in x for x in e), e)
        self.assertEqual(errs(GOOD.replace("https://air.test/f", "https://example.com/f"),
                              allow_example=True), [])

    def test_wording(self):
        for bad in ("Here's your trip!\n" + GOOD,
                    GOOD + "Let me know if you want changes.\n",
                    GOOD.replace("· Loop · 8.4", "· Loop · guaranteed lowest"),
                    GOOD.replace("· Loop · 8.4", "· the cheapest in town")):
            self.assertTrue(errs(bad), bad[:40])
        self.assertEqual(errs(GOOD.replace("· Loop · 8.4", "· cheapest found")), [])

    def test_too_much_prose(self):
        chatty = GOOD + "This plan keeps you central.\nThe hotel has good reviews.\nYou can walk everywhere.\n"
        e = errs(chatty)
        self.assertTrue(any("too much prose" in x for x in e), e)
        self.assertEqual(errs(GOOD + "Flight price is carry-on only.\n"), [])
        days = GOOD + "Fri — arrive 2 pm · check in\nSat — boat tour 10 am\nSun — museum · fly home\n"
        self.assertEqual(errs(days), [])

    def test_checked_line_required_when_priced(self):
        e = errs(GOOD.replace("Checked May 2 · book the flight first\n", ""))
        self.assertTrue(any("Checked" in x for x in e), e)

    def test_check_price_skips_arithmetic(self):
        text = """**Miami · Mar 12–15 · 2 people · $500**
✈️ Flight — check price · [Google Flights](https://g.test/f) · [Kayak](https://k.test/f)
🏨 Stay — check price · [Booking under $90](https://b.test/s) · [Airbnb under $90](https://a.test/s)
🚗 Car — not needed, walkable
**Total — check prices · target ≤ $500**
"""
        r = ca.check(text)
        self.assertEqual(r["errors"], [])
        self.assertNotIn("total", r["computed"])
        partial = text.replace("🏨 Stay — check price · [Booking under $90](https://b.test/s) · [Airbnb under $90](https://a.test/s)",
                               "🏨 Stay — [Inn](https://b.test/i) — $80/night · Beach · 8.2") \
                      .replace("**Total — check prices · target ≤ $500**",
                               "**Total ≈ $240 + flight / $500**\nChecked Mar 1 · book the flight first")
        self.assertEqual(ca.check(partial)["errors"], [])

    def test_per_person_transport_and_cross_month_nights(self):
        text = """**Boston · Mar 30–Apr 2 · 3 people · $900**
🚆 Train — $40 pp · 4 h · [Amtrak](https://rail.test/t)
🏨 Stay — [Inn](https://stay.test/i) — $150/night · Back Bay · 8.8
🚗 Car — not needed, transit
**Total ≈ $570 / $900** · $190 each · $330 left for food
Checked Mar 1 · book the stay first
"""
        r = ca.check(text)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["computed"], {"transport": 120.0, "stay": 450.0, "car": 0.0, "total": 570.0})

    def test_car_total_vs_per_day(self):
        base = """**Maui · Jun 1–5 · 2 people · $1500**
✈️ Flight — $600 · [Air](https://air.test/f)
🏨 Stay — [Condo](https://stay.test/c) — $150/night · Kihei · 4.9★
🚗 Car — %s · [Turo Corolla](https://car.test/c)
**Total ≈ $1364 / $1500** · $682 each · $136 left for food
Checked May 1 · book the flight first
"""
        r = ca.check(base % "$41/day · $164 total")
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["computed"]["car"], 164.0)
        r = ca.check(base % "$41/day")
        self.assertEqual(r["errors"], [])
        self.assertTrue(any("per day" in w for w in r["warnings"]))

    def test_partial_replies(self):
        """Tweak and recheck replies carry only the changed lines."""
        with open(os.path.join(SKILL, "references", "output.md"), encoding="utf-8") as fh:
            out = fh.read()
        block = re.search(r"## Recheck.*?```\n(.*?)```", out, re.S).group(1).replace("(url)", "(https://x.test/a)")
        self.assertTrue(errs(block))                       # not a full plan...
        r = ca.check(block, partial=True)                  # ...but a valid partial reply
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["mode"], "partial")
        self.assertEqual(r["stated"], {"total": 727.0, "budget": 800.0})
        for one_liner in ("No change · checked May 9", "Saved: PHX · 2 people · hotel · no car.", "Cleared."):
            self.assertEqual(ca.check(one_liner, partial=True)["errors"], [], one_liner)
        # the cap, the food money and the wording still apply
        e = errs(block.replace("$727 / $800", "$827 / $800"), partial=True)
        self.assertTrue(any("presented as fitting" in x for x in e), e)
        e = errs(block.replace("$73 left for food", "$173 left for food"), partial=True)
        self.assertTrue(any("left for food" in x for x in e), e)
        self.assertTrue(errs(block + "Let me know if you want more.\n", partial=True))
        p = subprocess.run([sys.executable, SCRIPT, "-", "--partial"], input=block, universal_newlines=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_layout_and_dorm_rules(self):
        e = errs(GOOD.replace("① [Loop Hotel]", "1. [Loop Hotel]"))
        self.assertTrue(any("numbered list" in x for x in e), e)
        dorm = GOOD.replace("· Loop · 8.4", "· Loop · 8.4 · bed in a shared dorm")
        self.assertTrue(any("dorm bed" in x for x in errs(dorm)))
        self.assertEqual(errs(dorm, shared_ok=True), [])

    def test_cli(self):
        p = subprocess.run([sys.executable, SCRIPT, "-"], input=GOOD, universal_newlines=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertTrue(json.loads(p.stdout)["ok"])
        p = subprocess.run([sys.executable, SCRIPT, "-"], input=GOOD.replace("$692 /", "$392 /"),
                           universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 1)
        self.assertFalse(json.loads(p.stdout)["ok"])
        p = subprocess.run([sys.executable, SCRIPT, "/no/such/file.md"], universal_newlines=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 2)
        p = subprocess.run([sys.executable, SCRIPT, "-"], input="", universal_newlines=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 1)


if __name__ == "__main__":
    unittest.main()
