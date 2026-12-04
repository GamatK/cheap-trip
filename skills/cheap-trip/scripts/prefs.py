#!/usr/bin/env python3
"""Remember a traveler's defaults between trips, so they type less.

Stdlib only, no network. Stores one small JSON file on the user's own machine:
    $CHEAP_TRIP_PREFS, or ~/.config/cheap-trip/prefs.json

Usage:
    prefs.py show
    prefs.py set home=DEN people=2 lodging=hotel car=no currency=USD
    prefs.py unset home car
    prefs.py clear

Prints JSON: {"path": "...", "prefs": {...}}. Exit code 2 on bad input.

Only the keys below can be stored. Anything else is refused, on purpose:
never names, emails, passport or card numbers, loyalty numbers or passwords.

| Key         | Value                                         |
|-------------|-----------------------------------------------|
| home        | Home city or airport code, e.g. "DEN"         |
| people      | Usual number of travelers, 1-20               |
| transport   | fly | drive | cheapest                        |
| lodging     | hotel | airbnb | hostel | cheapest            |
| car         | yes | no  (rent one where they land)          |
| own_car     | yes | no  (has a car to drive there)          |
| stay_area   | downtown | near_sights | cheapest | beach | quiet |
| currency    | ISO code, e.g. USD, EUR                       |
| mpg         | Own car's fuel economy, 5-150                 |
| bags        | personal | carry_on | checked (per person)    |
| oldest_age  | Age of the oldest traveler, 16-99 (check-in, car) |
| youngest_age| Age of the youngest traveler, 0-99 (age limits) |
| stops       | Most flight stops accepted, 0-3 (0 = nonstop) |
| layover     | Longest layover accepted, hours 1-24          |
| interests   | Short comma list, e.g. "food, hiking"         |
| memberships | Discounts held, e.g. "Costco, AAA, student"   |
"""
from __future__ import annotations

import json
import os
import re
import sys

CHOICES = {
    "transport": ("fly", "drive", "cheapest"),
    "lodging": ("hotel", "airbnb", "hostel", "cheapest"),
    "car": ("yes", "no"),
    "own_car": ("yes", "no"),
    "stay_area": ("downtown", "near_sights", "cheapest", "beach", "quiet"),
    "bags": ("personal", "carry_on", "checked"),
}
KEYS = ("home", "people", "transport", "lodging", "car", "own_car", "stay_area",
        "currency", "mpg", "bags", "oldest_age", "youngest_age", "stops", "layover", "interests", "memberships")

# Free-text values that look like identifiers or contact details are refused.
_SENSITIVE = re.compile(r"@|\d{5,}|\b(passport|password|card|ssn|cvv)\b", re.I)


def path():
    return os.environ.get("CHEAP_TRIP_PREFS") or os.path.join(
        os.path.expanduser("~"), ".config", "cheap-trip", "prefs.json")


def load():
    try:
        with open(path(), encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {k: data[k] for k in KEYS if k in data}


def save(prefs):
    p = path()
    folder = os.path.dirname(p)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(prefs, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass


def _int(value, key, low, high):
    try:
        n = int(str(value).strip())
    except ValueError:
        raise ValueError("%s must be a whole number" % key)
    if not low <= n <= high:
        raise ValueError("%s must be between %d and %d" % (key, low, high))
    return n


def _text(value, key, limit):
    text = " ".join(str(value).split())
    if not text:
        raise ValueError("%s is empty" % key)
    if len(text) > limit:
        raise ValueError("%s is too long (max %d characters)" % (key, limit))
    if _SENSITIVE.search(text):
        raise ValueError("%s looks like personal or account data; not stored" % key)
    return text


def clean(key, value):
    """Validate one value. Raises ValueError."""
    if key not in KEYS:
        raise ValueError("unknown key %r (allowed: %s)" % (key, ", ".join(KEYS)))
    if key in CHOICES:
        v = str(value).strip().lower().replace(" ", "_").replace("-", "_")
        if v not in CHOICES[key]:
            raise ValueError("%s must be one of: %s" % (key, ", ".join(CHOICES[key])))
        return v
    if key == "people":
        return _int(value, key, 1, 20)
    if key == "oldest_age":
        return _int(value, key, 16, 99)
    if key == "youngest_age":
        return _int(value, key, 0, 99)
    if key == "stops":
        return _int(value, key, 0, 3)
    if key == "layover":
        return _int(value, key, 1, 24)
    if key == "mpg":
        try:
            n = float(str(value).strip())
        except ValueError:
            raise ValueError("mpg must be a number")
        if not 5 <= n <= 150:
            raise ValueError("mpg must be between 5 and 150")
        return int(n) if n == int(n) else round(n, 1)
    if key == "currency":
        code = str(value).strip().upper()
        if not re.fullmatch(r"[A-Z]{3}", code):
            raise ValueError("currency must be a 3-letter code like USD")
        return code
    if key == "home":
        return _text(value, key, 60)
    return _text(value, key, 120)


def set_many(pairs):
    """pairs: iterable of 'key=value'. Returns the saved prefs."""
    updates = {}
    for pair in pairs:
        if "=" not in pair:
            raise ValueError("expected key=value, got %r" % pair)
        key, value = pair.split("=", 1)
        key = key.strip().lower().replace("-", "_")
        updates[key] = clean(key, value)
    if not updates:
        raise ValueError("nothing to set")
    prefs = load()
    prefs.update(updates)
    save(prefs)
    return prefs


def unset_many(keys):
    prefs = load()
    for key in keys:
        key = key.strip().lower().replace("-", "_")
        if key not in KEYS:
            raise ValueError("unknown key %r" % key)
        prefs.pop(key, None)
    save(prefs)
    return prefs


def clear():
    try:
        os.remove(path())
    except OSError:
        pass
    return {}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    command = argv[0] if argv else "show"
    rest = argv[1:]
    try:
        if command == "show" and not rest:
            prefs = load()
        elif command == "set":
            prefs = set_many(rest)
        elif command == "unset" and rest:
            prefs = unset_many(rest)
        elif command == "clear" and not rest:
            prefs = clear()
        else:
            raise ValueError("usage: prefs.py show | set key=value ... | unset key ... | clear")
    except ValueError as exc:
        sys.stderr.write("prefs.py: error: %s\n" % exc)
        return 2
    except OSError as exc:
        sys.stderr.write("prefs.py: error: cannot write %s (%s)\n" % (path(), exc.strerror))
        return 2
    json.dump({"path": path(), "prefs": prefs}, sys.stdout, ensure_ascii=False, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
