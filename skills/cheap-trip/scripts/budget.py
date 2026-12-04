#!/usr/bin/env python3
"""Split a hard trip budget into per-category caps.

Usage:
    python3 budget.py --total 500 --people 2 --nights 3 --transport fly --car no
    python3 budget.py --total 500 --people 2 --nights 3 --transport fly --car no \
        --spent-transport 212        # a real fare was found: lock it, re-split the rest

Output (JSON on stdout, whole dollars):
    {"total": N, "per_person": N,
     "split": {"transport": N, "lodging": N, "lodging_per_night": N,
               "car": N, "activities": N, "food": N, "buffer": N},
     "over_by": N, "notes": [...]}

These numbers are STARTING allocations, not predictions. As real prices come
in, re-run with --spent-transport / --spent-lodging / --spent-car /
--spent-activities: each locks that category to the real price and the
remainder is re-split across the categories that are still open.

Default weights (percent of total, before adjustments)

    transport | transport | lodging | activities | food | buffer
    ----------+-----------+---------+------------+------+-------
    fly       |    35     |   35    |     10     |  15  |   5
    drive     |    15     |   45    |     15     |  20  |   5     (gas/tolls/parking)
    none      |     0     |   50    |     20     |  25  |   5

Adjustments, applied in this order:

    --car yes     car takes 12% of the total; the non-buffer categories above
                  shrink proportionally (each x 83/95) to make room.
    nights == 1   10 points move from lodging to transport (to activities when
                  transport is "none"): getting there dominates a short trip.
    nights >= 7   5 points move toward lodging: from transport when flying,
                  from activities otherwise.
    nights == 0   day trip: lodging 0, its share is redistributed.
    --car no      car 0.          --transport none   transport 0.
    --food no     the user's budget excludes food: food 0, share redistributed.

Rules:
    * buffer targets 5% of the total (taxes, fees, surprises), is capped at
      whatever is left after locked amounts, and also absorbs the rounding
      remainder. It is never negative.
    * transport + lodging + car + activities + food + buffer == total exactly.
      The one exception: when locked (--spent-*) amounts already exceed the
      total, "over_by" is that excess (> 0), every open category is 0, and the
      categories sum to total + over_by.
    * lodging_per_night = lodging // nights (0 for a day trip). It is derived
      and not part of the sum.
    * per_person = total // people.
    * --spent-* values are rounded UP to a whole dollar (the cap is hard). A
      spent value always wins, even over --car no / --transport none / 0 nights.
    * --total is rounded DOWN to a whole dollar.

Notes (machine-readable hints, may be empty):
    nights_zero_daytrip       nights == 0, no lodging allocated
    food_excluded             --food no
    lodging_per_night_low     under $60/night per room (2 people per room):
                              hostels / private rooms are the realistic option
    fly_per_person_low        open flight budget under $120 per person: look at
                              bus/train/drive or budget carriers
    over_budget               locked amounts exceed the total (see over_by)
    spent_overrides_zeroed_<category>
                              a --spent-* amount was given for a category the
                              other flags would have zeroed

Exit code 2 with a message on stderr for bad input.
Stdlib only; runs on Python 3.9+.
"""

import argparse
import json
import math
import sys

CATEGORIES = ("transport", "lodging", "car", "activities", "food")

# Percent of total; each row sums to 95, the remaining 5 is the buffer.
BASE_WEIGHTS = {
    "fly": {"transport": 35, "lodging": 35, "activities": 10, "food": 15},
    "drive": {"transport": 15, "lodging": 45, "activities": 15, "food": 20},
    "none": {"transport": 0, "lodging": 50, "activities": 20, "food": 25},
}
BUFFER_PCT = 5
CAR_PCT = 12
SHORT_TRIP_SHIFT = 10  # nights == 1: lodging -> transport
LONG_STAY_NIGHTS = 7
LONG_STAY_SHIFT = 5  # nights >= 7: -> lodging

LODGING_LOW_PER_ROOM_NIGHT = 60
PEOPLE_PER_ROOM = 2
FLY_LOW_PER_PERSON = 120


def _whole(value, name, round_up):
    """Coerce a dollar amount to int, rejecting NaN/inf/non-numbers."""
    if isinstance(value, bool):
        raise ValueError("%s must be a number" % name)
    try:
        f = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % name)
    if math.isnan(f) or math.isinf(f):
        raise ValueError("%s must be a finite number" % name)
    return int(math.ceil(f)) if round_up else int(math.floor(f))


def _count(value, name):
    if isinstance(value, bool):
        raise ValueError("%s must be a whole number" % name)
    try:
        f = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a whole number" % name)
    if math.isnan(f) or math.isinf(f) or f != int(f):
        raise ValueError("%s must be a whole number" % name)
    return int(f)


def _yes(value, name):
    if isinstance(value, bool):
        return value
    v = str(value).strip().lower()
    if v in ("yes", "y", "true", "1"):
        return True
    if v in ("no", "n", "false", "0"):
        return False
    raise ValueError("%s must be yes or no" % name)


def _weights(transport, car, nights, food):
    """Integer relative weights for the non-buffer categories."""
    w = dict(BASE_WEIGHTS[transport])
    if nights == 1:
        shift = min(SHORT_TRIP_SHIFT, w["lodging"])
        w["lodging"] -= shift
        w["activities" if transport == "none" else "transport"] += shift
    elif nights >= LONG_STAY_NIGHTS:
        src = "transport" if transport == "fly" else "activities"
        shift = min(LONG_STAY_SHIFT, w[src])
        w[src] -= shift
        w["lodging"] += shift
    non_buffer = 100 - BUFFER_PCT
    if car:
        # Others shrink by (95-12)/95; kept in integers by scaling everything.
        w = {k: v * (non_buffer - CAR_PCT) for k, v in w.items()}
        w["car"] = CAR_PCT * non_buffer
    else:
        w["car"] = 0
    if nights == 0:
        w["lodging"] = 0
    if not food:
        w["food"] = 0
    return w


def split(total, people, nights, transport, car, food=True,
          spent_transport=None, spent_lodging=None, spent_car=None,
          spent_activities=None):
    """Return the budget split dict. Raises ValueError on bad input.

    car / food accept bools or "yes"/"no". spent_* are real prices already
    found (None = still open).
    """
    total = _whole(total, "total", round_up=False)
    people = _count(people, "people")
    nights = _count(nights, "nights")
    if total <= 0:
        raise ValueError("total must be greater than 0")
    if people < 1:
        raise ValueError("people must be at least 1")
    if nights < 0:
        raise ValueError("nights must be 0 or more")
    transport = str(transport).strip().lower()
    if transport not in BASE_WEIGHTS:
        raise ValueError("transport must be fly, drive or none")
    car = _yes(car, "car")
    food = _yes(food, "food")

    locked = {}
    for name, value in (("transport", spent_transport), ("lodging", spent_lodging),
                        ("car", spent_car), ("activities", spent_activities)):
        if value is None:
            continue
        amount = _whole(value, "spent-" + name, round_up=True)
        if amount < 0 or float(value) < 0:
            raise ValueError("spent-%s must be 0 or more" % name)
        locked[name] = amount

    notes = []
    if nights == 0:
        notes.append("nights_zero_daytrip")
    if not food:
        notes.append("food_excluded")

    weights = _weights(transport, car, nights, food)
    for name, amount in locked.items():
        if amount > 0 and weights[name] == 0:
            notes.append("spent_overrides_zeroed_" + name)

    out = dict.fromkeys(CATEGORIES, 0)
    out.update(locked)
    remainder = total - sum(locked.values())
    over_by = max(0, -remainder)
    buffer = 0
    if remainder > 0:
        open_w = {k: v for k, v in weights.items() if k not in locked and v > 0}
        weight_sum = sum(open_w.values())
        if weight_sum == 0:
            buffer = remainder
        else:
            buffer = min(remainder, (total * BUFFER_PCT + 50) // 100)
            pool = remainder - buffer
            for name, w in open_w.items():
                out[name] = pool * w // weight_sum
            buffer = remainder - sum(out[k] for k in open_w)  # + rounding leftovers
    if over_by:
        notes.append("over_budget")

    per_night = out["lodging"] // nights if nights > 0 else 0
    rooms = -(-people // PEOPLE_PER_ROOM)
    if nights > 0 and per_night < LODGING_LOW_PER_ROOM_NIGHT * rooms:
        notes.append("lodging_per_night_low")
    if (transport == "fly" and "transport" not in locked
            and out["transport"] < FLY_LOW_PER_PERSON * people):
        notes.append("fly_per_person_low")

    return {
        "total": total,
        "per_person": total // people,
        "split": {
            "transport": out["transport"],
            "lodging": out["lodging"],
            "lodging_per_night": per_night,
            "car": out["car"],
            "activities": out["activities"],
            "food": out["food"],
            "buffer": buffer,
        },
        # Least food money a plan may leave before the summary must warn:
        # the food share of the untouched split (so it does not move when --spent-*
        # locks a price), but never more than a lean $25 a person a day.
        "food_floor": min(int(total * weights.get("food", 0) / max(1, sum(weights.values())) * 0.95),
                          25 * people * max(nights, 1)),
        "over_by": over_by,
        "notes": notes,
    }


def _parser():
    p = argparse.ArgumentParser(
        description="Split a hard trip budget into per-category caps (JSON).")
    p.add_argument("--total", required=True, type=float,
                   help="total budget in dollars for the whole party")
    p.add_argument("--people", required=True, type=int)
    p.add_argument("--nights", required=True, type=int, help="0 = day trip")
    p.add_argument("--transport", required=True, choices=("fly", "drive", "none"))
    p.add_argument("--car", required=True, choices=("yes", "no"),
                   help="rental car needed at the destination")
    p.add_argument("--food", default="yes", choices=("yes", "no"),
                   help="no = the budget does not have to cover food")
    for name in ("transport", "lodging", "car", "activities"):
        p.add_argument("--spent-" + name, type=float, default=None, metavar="X",
                       help="real %s price already found; locks that category" % name)
    return p


def main(argv=None):
    args = _parser().parse_args(argv)  # argparse itself exits 2 on usage errors
    try:
        result = split(args.total, args.people, args.nights, args.transport,
                       args.car, food=args.food,
                       spent_transport=args.spent_transport,
                       spent_lodging=args.spent_lodging,
                       spent_car=args.spent_car,
                       spent_activities=args.spent_activities)
    except ValueError as exc:
        sys.stderr.write("budget.py: error: %s\n" % exc)
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
