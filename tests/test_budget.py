import importlib.util
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "cheap-trip", "scripts", "budget.py")

_spec = importlib.util.spec_from_file_location("cheap_trip_budget", SCRIPT)
budget = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(budget)

SUM_KEYS = ("transport", "lodging", "car", "activities", "food", "buffer")
SPLIT_KEYS = set(SUM_KEYS) | {"lodging_per_night"}
TOTALS = (50, 99, 137, 500, 501, 1234, 4999, 10000)


def cat_sum(result):
    return sum(result["split"][k] for k in SUM_KEYS)


def run_cli(*args):
    return subprocess.run([sys.executable, SCRIPT] + list(args),
                          capture_output=True, text=True)


BASE_ARGS = ["--total", "500", "--people", "2", "--nights", "3",
             "--transport", "fly", "--car", "no"]


def args_with(**overrides):
    args = list(BASE_ARGS)
    for key, value in overrides.items():
        flag = "--" + key.replace("_", "-")
        if flag in args:
            args[args.index(flag) + 1] = str(value)
        else:
            args += [flag, str(value)]
    return args


class GridInvariants(unittest.TestCase):
    def test_grid(self):
        for total in TOTALS:
            for people in range(1, 9):
                for nights in range(0, 15):
                    for transport in ("fly", "drive", "none"):
                        for car in ("yes", "no"):
                            for food in ("yes", "no"):
                                r = budget.split(total, people, nights, transport,
                                                 car, food=food)
                                s = r["split"]
                                ctx = (total, people, nights, transport, car, food)
                                self.assertEqual(cat_sum(r), total, ctx)
                                self.assertEqual(set(s), SPLIT_KEYS, ctx)
                                for k, v in s.items():
                                    self.assertIsInstance(v, int, ctx)
                                    self.assertGreaterEqual(v, 0, (ctx, k))
                                self.assertEqual(r["total"], total)
                                self.assertEqual(r["per_person"], total // people)
                                self.assertEqual(r["over_by"], 0)
                                if car == "no":
                                    self.assertEqual(s["car"], 0, ctx)
                                else:
                                    self.assertGreater(s["car"], 0, ctx)
                                if transport == "none":
                                    self.assertEqual(s["transport"], 0, ctx)
                                else:
                                    self.assertGreater(s["transport"], 0, ctx)
                                if food == "no":
                                    self.assertEqual(s["food"], 0, ctx)
                                if nights == 0:
                                    self.assertEqual(s["lodging"], 0, ctx)
                                    self.assertEqual(s["lodging_per_night"], 0, ctx)
                                else:
                                    self.assertEqual(s["lodging_per_night"],
                                                     s["lodging"] // nights, ctx)
                                # buffer is about 5% (plus a few rounding dollars)
                                self.assertGreaterEqual(s["buffer"], total * 4 // 100)
                                self.assertLessEqual(s["buffer"], total * 5 // 100 + 6)

    def test_tiny_totals(self):
        for total in range(1, 30):
            r = budget.split(total, 3, 2, "fly", "yes")
            self.assertEqual(cat_sum(r), total)
            self.assertTrue(all(v >= 0 for v in r["split"].values()))


class Weights(unittest.TestCase):
    def test_fly_defaults(self):
        s = budget.split(1000, 2, 3, "fly", "no")["split"]
        self.assertEqual(s["transport"], 350)
        self.assertEqual(s["lodging"], 350)
        self.assertEqual(s["activities"], 100)
        self.assertEqual(s["food"], 150)
        self.assertEqual(s["buffer"], 50)
        self.assertEqual(s["lodging_per_night"], 116)

    def test_drive_defaults(self):
        s = budget.split(1000, 2, 3, "drive", "no")["split"]
        self.assertEqual((s["transport"], s["lodging"]), (150, 450))

    def test_car_takes_about_12_percent(self):
        s = budget.split(1000, 2, 3, "fly", "yes")["split"]
        self.assertEqual(s["car"], 120)
        self.assertEqual(s["transport"], s["lodging"])
        self.assertLess(s["transport"], 350)

    def test_night_shifts(self):
        one = budget.split(1000, 2, 1, "fly", "no")["split"]
        mid = budget.split(1000, 2, 3, "fly", "no")["split"]
        long_ = budget.split(1000, 2, 10, "fly", "no")["split"]
        self.assertGreater(one["transport"], mid["transport"])
        self.assertLess(one["lodging"], mid["lodging"])
        self.assertGreater(long_["lodging"], mid["lodging"])
        self.assertLess(long_["transport"], mid["transport"])

    def test_bool_and_string_flags_equivalent(self):
        self.assertEqual(budget.split(500, 2, 3, "fly", True, food=False),
                         budget.split(500, 2, 3, "fly", "yes", food="no"))

    def test_food_no_redistributes(self):
        yes = budget.split(1000, 2, 3, "fly", "no")["split"]
        no = budget.split(1000, 2, 3, "fly", "no", food="no")
        self.assertEqual(no["split"]["food"], 0)
        self.assertGreater(no["split"]["lodging"], yes["lodging"])
        self.assertGreater(no["split"]["transport"], yes["transport"])
        self.assertEqual(cat_sum(no), 1000)
        self.assertIn("food_excluded", no["notes"])


class Notes(unittest.TestCase):
    def test_daytrip_note(self):
        r = budget.split(200, 2, 0, "drive", "no")
        self.assertIn("nights_zero_daytrip", r["notes"])
        self.assertNotIn("lodging_per_night_low", r["notes"])

    def test_lodging_low(self):
        self.assertIn("lodging_per_night_low",
                      budget.split(300, 2, 4, "fly", "no")["notes"])
        self.assertNotIn("lodging_per_night_low",
                         budget.split(3000, 2, 4, "fly", "no")["notes"])

    def test_notes_are_strings(self):
        r = budget.split(500, 2, 3, "fly", "no")
        self.assertIsInstance(r["notes"], list)
        self.assertTrue(all(isinstance(n, str) for n in r["notes"]))


class Spent(unittest.TestCase):
    def test_lock_transport(self):
        r = budget.split(500, 2, 3, "fly", "no", spent_transport=212)
        self.assertEqual(r["split"]["transport"], 212)
        self.assertEqual(cat_sum(r), 500)
        self.assertEqual(r["over_by"], 0)
        base = budget.split(500, 2, 3, "fly", "no")["split"]
        self.assertLess(r["split"]["lodging"], base["lodging"])  # 212 > 175 default

    def test_cheaper_than_planned_frees_money(self):
        base = budget.split(500, 2, 3, "fly", "no")["split"]
        r = budget.split(500, 2, 3, "fly", "no", spent_transport=100)["split"]
        self.assertGreater(r["lodging"], base["lodging"])
        self.assertGreater(r["activities"], base["activities"])

    def test_lock_all(self):
        r = budget.split(500, 2, 3, "fly", "yes", food="no", spent_transport=200,
                         spent_lodging=150, spent_car=60, spent_activities=40)
        s = r["split"]
        self.assertEqual((s["transport"], s["lodging"], s["car"], s["activities"]),
                         (200, 150, 60, 40))
        self.assertEqual(s["lodging_per_night"], 50)
        self.assertEqual(s["food"], 0)
        self.assertEqual(s["buffer"], 50)
        self.assertEqual(cat_sum(r), 500)

    def test_spent_rounds_up(self):
        r = budget.split(500, 2, 3, "fly", "no", spent_lodging=199.01)
        self.assertEqual(r["split"]["lodging"], 200)
        self.assertEqual(cat_sum(r), 500)

    def test_spent_zero_locks_at_zero(self):
        r = budget.split(500, 2, 3, "fly", "no", spent_activities=0)
        self.assertEqual(r["split"]["activities"], 0)
        self.assertEqual(cat_sum(r), 500)

    def test_over_by(self):
        r = budget.split(500, 2, 3, "fly", "no", spent_transport=400,
                         spent_lodging=180)
        s = r["split"]
        self.assertEqual(r["over_by"], 80)
        self.assertIn("over_budget", r["notes"])
        self.assertEqual((s["transport"], s["lodging"]), (400, 180))
        self.assertEqual((s["car"], s["activities"], s["food"], s["buffer"]),
                         (0, 0, 0, 0))
        self.assertEqual(cat_sum(r), 500 + 80)

    def test_exactly_at_total(self):
        r = budget.split(500, 2, 3, "fly", "no", spent_transport=300,
                         spent_lodging=200)
        self.assertEqual(r["over_by"], 0)
        self.assertEqual(r["split"]["buffer"], 0)
        self.assertEqual(cat_sum(r), 500)

    def test_nearly_at_total_never_negative(self):
        r = budget.split(500, 2, 3, "fly", "no", spent_transport=300,
                         spent_lodging=190)
        self.assertEqual(r["over_by"], 0)
        self.assertEqual(cat_sum(r), 500)
        self.assertTrue(all(v >= 0 for v in r["split"].values()))

    def test_spent_grid_sum(self):
        for total in TOTALS:
            for spent in (0, 1, total // 3, total - 1, total):
                for transport in ("fly", "drive", "none"):
                    for car in ("yes", "no"):
                        r = budget.split(total, 2, 2, transport, car,
                                         spent_transport=spent,
                                         spent_lodging=spent // 2)
                        self.assertEqual(cat_sum(r), total + r["over_by"])
                        self.assertTrue(all(v >= 0 for v in r["split"].values()))
                        self.assertGreaterEqual(r["over_by"], 0)

    def test_spent_overrides_zeroed_category(self):
        r = budget.split(500, 2, 3, "fly", "no", spent_car=45)
        self.assertEqual(r["split"]["car"], 45)
        self.assertIn("spent_overrides_zeroed_car", r["notes"])
        self.assertEqual(cat_sum(r), 500)


class BadInput(unittest.TestCase):
    def test_split_raises(self):
        for kwargs in (dict(total=0), dict(total=-5), dict(people=0),
                       dict(nights=-1), dict(transport="boat"),
                       dict(spent_transport=-1), dict(total=float("nan"))):
            call = dict(total=500, people=2, nights=3, transport="fly", car="no")
            call.update(kwargs)
            with self.assertRaises(ValueError, msg=kwargs):
                budget.split(**call)

    def test_cli_exit_2(self):
        cases = (
            args_with(total=0), args_with(total=-100), args_with(people=0),
            args_with(nights=-1), args_with(spent_transport=-1),
            args_with(spent_lodging=-0.5), args_with(spent_car=-3),
            args_with(spent_activities=-3), args_with(transport="boat"),
            args_with(car="maybe"), args_with(total="abc"), args_with(total="nan"),
            ["--total", "500"],
        )
        for args in cases:
            p = run_cli(*args)
            self.assertEqual(p.returncode, 2, args)
            self.assertTrue(p.stderr.strip(), args)
            self.assertEqual(p.stdout.strip(), "", args)
            self.assertNotIn("Traceback", p.stderr, args)


class Cli(unittest.TestCase):
    def test_json_shape(self):
        p = run_cli(*BASE_ARGS)
        self.assertEqual(p.returncode, 0, p.stderr)
        r = json.loads(p.stdout)
        self.assertTrue({"total", "per_person", "split"} <= set(r))
        self.assertEqual(set(r["split"]), SPLIT_KEYS)
        self.assertEqual(r["total"], 500)
        self.assertEqual(r["per_person"], 250)
        self.assertEqual(cat_sum(r), 500)
        self.assertEqual(r["over_by"], 0)
        self.assertEqual(r, budget.split(500, 2, 3, "fly", "no"))

    def test_optional_flags(self):
        p = run_cli(*args_with(food="no", spent_transport="212.40", car="yes"))
        self.assertEqual(p.returncode, 0, p.stderr)
        r = json.loads(p.stdout)
        self.assertEqual(r["split"]["transport"], 213)
        self.assertEqual(r["split"]["food"], 0)
        self.assertEqual(cat_sum(r), 500)

    def test_over_by_cli(self):
        p = run_cli(*args_with(spent_transport=600))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["over_by"], 100)

    def test_decimal_total_floors(self):
        p = run_cli(*args_with(total="500.99"))
        self.assertEqual(json.loads(p.stdout)["total"], 500)


class FoodFloorTest(unittest.TestCase):
    def test_food_floor_does_not_move_when_prices_are_locked(self):
        first = budget.split(1500, 3, 3, "fly", False)["food_floor"]
        self.assertEqual(budget.split(1500, 3, 3, "fly", False, spent_transport=783)["food_floor"], first)
        self.assertEqual(budget.split(1500, 3, 3, "fly", False, spent_transport=783, spent_lodging=520)["food_floor"], first)

    def test_food_floor(self):
        r = budget.split(1800, 3, 3, "fly", False)
        self.assertEqual(r["food_floor"], min(r["split"]["food"], 225))
        self.assertEqual(budget.split(200, 2, 2, "drive", False)["food_floor"], budget.split(200, 2, 2, "drive", False)["split"]["food"])
        self.assertEqual(budget.split(500, 2, 0, "drive", False)["food_floor"], min(budget.split(500, 2, 0, "drive", False)["split"]["food"], 50))
        self.assertEqual(budget.split(900, 2, 3, "fly", False, food=False)["food_floor"], 0)


if __name__ == "__main__":
    unittest.main()
