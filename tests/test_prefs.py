import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir,
                                       "skills", "cheap-trip", "scripts", "prefs.py"))

_spec = importlib.util.spec_from_file_location("cheap_trip_prefs", SCRIPT)
prefs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prefs)


class PrefsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.file = os.path.join(self.tmp.name, "nested", "prefs.json")
        self.env = dict(os.environ, CHEAP_TRIP_PREFS=self.file)
        self._old = os.environ.get("CHEAP_TRIP_PREFS")
        os.environ["CHEAP_TRIP_PREFS"] = self.file

    def tearDown(self):
        if self._old is None:
            os.environ.pop("CHEAP_TRIP_PREFS", None)
        else:
            os.environ["CHEAP_TRIP_PREFS"] = self._old
        self.tmp.cleanup()

    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT] + list(args), env=self.env,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)

    def test_show_empty(self):
        p = self.run_cli("show")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(data["prefs"], {})
        self.assertEqual(data["path"], self.file)
        self.assertFalse(os.path.exists(self.file))  # show never creates the file

    def test_set_show_roundtrip(self):
        p = self.run_cli("set", "home=DEN", "people=2", "lodging=Hotel", "car=no",
                         "currency=eur", "mpg=31.5", "stay-area=near sights")
        self.assertEqual(p.returncode, 0, p.stderr)
        saved = json.loads(self.run_cli("show").stdout)["prefs"]
        self.assertEqual(saved, {"home": "DEN", "people": 2, "lodging": "hotel", "car": "no",
                                 "currency": "EUR", "mpg": 31.5, "stay_area": "near_sights"})
        # a later set merges, it does not replace
        p = self.run_cli("set", "stops=0", "layover=3")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.run_cli("set", "stops=9").returncode, 2)
        self.run_cli("set", "people=4")
        saved = json.loads(self.run_cli("show").stdout)["prefs"]
        self.assertEqual(saved["people"], 4)
        self.assertEqual(saved["home"], "DEN")

    def test_unset_and_clear(self):
        self.run_cli("set", "home=Chicago, IL", "car=yes")
        p = self.run_cli("unset", "car")
        self.assertEqual(json.loads(p.stdout)["prefs"], {"home": "Chicago, IL"})
        p = self.run_cli("clear")
        self.assertEqual(json.loads(p.stdout)["prefs"], {})
        self.assertFalse(os.path.exists(self.file))

    def test_rejects_bad_input(self):
        bad = [
            ["set", "passport=X1234567"],          # unknown key
            ["set", "email=a@b.com"],              # unknown key
            ["set", "home=me@example.com"],        # contact detail in free text
            ["set", "memberships=AAA 123456789"],  # account number
            ["set", "people=0"],
            ["set", "people=two"],
            ["set", "lodging=castle"],
            ["set", "currency=EURO"],
            ["set", "mpg=900"],
            ["set", "bags=9"],
            ["set", "home"],                       # no '='
            ["set"],
            ["unset", "nope"],
            ["bogus"],
        ]
        for args in bad:
            p = self.run_cli(*args)
            self.assertEqual(p.returncode, 2, args)
            self.assertTrue(p.stderr.strip(), args)
        self.assertFalse(os.path.exists(self.file))  # nothing bad was written

    def test_load_ignores_unknown_keys_and_broken_files(self):
        os.makedirs(os.path.dirname(self.file))
        with open(self.file, "w") as fh:
            json.dump({"home": "DEN", "secret": "x"}, fh)
        self.assertEqual(prefs.load(), {"home": "DEN"})
        with open(self.file, "w") as fh:
            fh.write("{not json")
        self.assertEqual(prefs.load(), {})

    def test_file_is_private(self):
        self.run_cli("set", "home=DEN")
        if os.name == "posix":
            self.assertEqual(os.stat(self.file).st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
