#!/usr/bin/env python3
"""Score saved cheap-trip answers against evals/trips.json.

Usage:
    python3 evals/score.py answers/          # answers/<trip id>.md, one per trip

For each trip it checks the reply is in an expected mode, contains what it must,
lacks what it must not, and (for priced plans) passes scripts/check_answer.py:
sums add up, budget cap respected, max 3 options, links present, no filler.

Prints a Markdown scorecard. Exit code 0 when every answer that was run passes.
It cannot judge whether a price is the cheapest or an area is a good pick:
read the "look_for" line of each trip for that.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKER = os.path.join(HERE, os.pardir, "skills", "cheap-trip", "scripts", "check_answer.py")

_spec = importlib.util.spec_from_file_location("cheap_trip_check", CHECKER)
check_answer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_answer)


def load_trips():
    with open(os.path.join(HERE, "trips.json"), encoding="utf-8") as fh:
        return json.load(fh)["trips"]


def score(trip, text):
    """Return (passed, mode, problems)."""
    expect = trip["expect"]
    modes = expect["mode"]
    lines = [l for l in text.strip().splitlines() if l.strip()]
    problems = []

    if "one_line" in modes:
        mode = "one_line"
        if len(lines) != 1:
            problems.append("expected exactly one line, got %d" % len(lines))
    elif "question" in modes:
        mode = "question"
        if "?" not in text:
            problems.append("no question asked")
        if len(lines) > 14:
            problems.append("question batch is %d lines (max 14)" % len(lines))
    else:
        result = check_answer.check(text, partial=(modes == ["partial"]))
        mode = result["mode"]
        if mode not in modes:
            problems.append("mode is %s, expected %s" % (mode, " or ".join(modes)))
        problems.extend(result["errors"])

    for needle in expect.get("has", []):
        if needle not in text:
            problems.append("missing %r" % needle)
    for needle in expect.get("lacks", []):
        if needle in text:
            problems.append("should not contain %r" % needle)
    return (not problems, mode, problems)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or not os.path.isdir(argv[0]):
        sys.stderr.write("usage: score.py ANSWERS_DIR   (files named <trip id>.md)\n")
        return 2
    folder = argv[0]
    rows, ran, passed = [], 0, 0
    for trip in load_trips():
        file = os.path.join(folder, trip["id"] + ".md")
        if not os.path.isfile(file):
            rows.append((trip["id"], "not run", ""))
            continue
        with open(file, encoding="utf-8") as fh:
            ok, mode, problems = score(trip, fh.read())
        ran += 1
        passed += ok
        rows.append((trip["id"], "pass" if ok else "FAIL", "; ".join(problems) or mode))
    print("| Trip | Result | Detail |")
    print("|---|---|---|")
    for row in rows:
        print("| %s | %s | %s |" % row)
    print()
    print("%d of %d run passed (%d not run)" % (passed, ran, len(rows) - ran))
    return 0 if ran and passed == ran else 1


if __name__ == "__main__":
    sys.exit(main())
