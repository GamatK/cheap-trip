import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
SCORE = os.path.join(ROOT, "evals", "score.py")

_spec = importlib.util.spec_from_file_location("cheap_trip_score", SCORE)
score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(score)

MODES = {"plan", "fail_fast", "anywhere", "question", "one_line", "partial"}


def real_run():
    with open(os.path.join(ROOT, "examples", "san-diego-road-trip.md"), encoding="utf-8") as fh:
        return fh.read().split("**Answered**")[1].split("## Where")[0].strip()


class EvalsTest(unittest.TestCase):
    def setUp(self):
        self.trips = {t["id"]: t for t in score.load_trips()}

    def test_trips_file_is_well_formed(self):
        with open(os.path.join(ROOT, "evals", "trips.json"), encoding="utf-8") as fh:
            trips = json.load(fh)["trips"]
        self.assertGreaterEqual(len(trips), 15)
        self.assertEqual(len({t["id"] for t in trips}), len(trips))
        for t in trips:
            self.assertTrue({"id", "prompt", "expect", "look_for"} <= set(t) <= {"id", "prompt", "expect", "look_for", "reply"}, t["id"])
            self.assertRegex(t["id"], r"^[a-z0-9-]+$")
            self.assertTrue(t["prompt"].strip() and t["look_for"].strip(), t["id"])
            self.assertTrue(set(t["expect"]["mode"]) <= MODES and t["expect"]["mode"], t["id"])
            self.assertTrue(set(t["expect"]) <= {"mode", "has", "lacks"}, t["id"])

    def test_real_run_scores_as_a_pass(self):
        ok, mode, problems = score.score(self.trips["road-trip"], real_run())
        self.assertEqual(problems, [])
        self.assertTrue(ok)
        self.assertEqual(mode, "plan")

    def test_bad_answers_fail(self):
        wrong_sum = real_run().replace("$340 of $500", "$240 of $500")
        ok, _, problems = score.score(self.trips["road-trip"], wrong_sum)
        self.assertFalse(ok)
        self.assertTrue(any("add up" in p for p in problems), problems)
        ok, _, problems = score.score(self.trips["impossible-budget"], real_run())
        self.assertFalse(ok)   # a full plan where an early stop was expected
        self.assertTrue(any("mode is plan" in p for p in problems), problems)

    def test_short_reply_modes(self):
        line = 'Where, when, how many people, total budget? e.g. "Miami, Mar 12–15, 2 people, $500, from Chicago"'
        batch = "1. Where to?\n2. When?\n3. Total budget?\n4. How many people?\n5. Ages? Oldest and youngest traveler"
        self.assertTrue(score.score(self.trips["bare-request"], batch)[0])
        self.assertFalse(score.score(self.trips["bare-request"], line)[0])        # the old one-liner asks too little
        self.assertFalse(score.score(self.trips["bare-request"], real_run())[0])
        q = "1. Total budget?\n2. Fly or drive? Fly / Drive / Cheapest\n3. Hotel or Airbnb? Hotel / Airbnb / Cheapest"
        self.assertTrue(score.score(self.trips["missing-budget"], q)[0])
        self.assertFalse(score.score(self.trips["missing-budget"], real_run())[0])
        self.assertTrue(score.score(self.trips["recheck"], "No change · checked Dec 10")[0])

    def test_cli_scorecard(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "road-trip.md"), "w", encoding="utf-8") as fh:
                fh.write(real_run())
            p = subprocess.run([sys.executable, SCORE, d], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               universal_newlines=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("| road-trip | pass |", p.stdout)
            self.assertIn("1 of 1 run passed (22 not run)", p.stdout)
            with open(os.path.join(d, "anywhere.md"), "w", encoding="utf-8") as fh:
                fh.write(real_run())
            p = subprocess.run([sys.executable, SCORE, d], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               universal_newlines=True)
            self.assertEqual(p.returncode, 1)
            self.assertIn("| anywhere | FAIL |", p.stdout)
        p = subprocess.run([sys.executable, SCORE], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           universal_newlines=True)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
