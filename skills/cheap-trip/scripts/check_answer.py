#!/usr/bin/env python3
"""Check a cheap-trip summary before it is sent.

Reads the draft (file path or stdin) and verifies what is easy to get wrong by
eye: the layout, the arithmetic, the budget cap, the option limit, links and
wording. Stdlib only, no network.

Usage:
    check_answer.py draft.md
    echo "$DRAFT" | check_answer.py - [--people N] [--nights N] [--budget N]
    echo "$DRAFT" | check_answer.py - --partial     # a recheck / one-line reply
    flags: --shared-ok (traveler asked for a hostel)  --allow-example (docs only)

Prints JSON: {"ok", "mode", "errors", "warnings", "computed", "stated"}
Exit code: 0 ok, 1 errors found, 2 bad usage.

The summary format is in references/output.md: a "## City · dates · N people · $budget" title, then
"### " sections (Flight, Stay, Car, Getting around, Things to do, Total, Ways to
save). The rows of the Total table must add up to its Total row.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys

MONEY = r"~?(?:US)?[$€£]\s?(\d[\d,]*(?:\.\d+)?)"
LINK = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")
TOKEN = "⟦L⟧"
CIRCLES = "①②③④⑤"

SECTIONS = [  # (key, words that identify the heading), in the required order
    ("transport", ("flight", "drive", "train", "bus")),
    ("stay", ("stay",)),
    ("car", ("car",)),
    ("around", ("getting around",)),
    ("activities", ("things to do",)),
    ("parking", ("parking",)),
    ("days", ("day by day",)),
    ("total", ("total",)),
    ("save", ("ways to save",)),
]
ORDER = [k for k, _ in SECTIONS]

BANNED = [
    "guaranteed", "best price", "best deal", "here's", "here is your", "here are your",
    "let me know", "want me to", "would you like me", "i found", "great choice",
    "happy to", "feel free", "i hope", "i recommend",
]
GENERIC = ("hotel", "hotels", "suites", "suite", "downtown", "stadium", "resort", "hostel", "airport",
           "house", "apartment", "apartments", "rooms", "room", "city", "center", "centre", "north",
           "south", "east", "west", "beach", "park", "plaza", "place", "lodge", "motel", "collection")
MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def _num(text):
    return float(text.replace(",", ""))


def _prices(text):
    return [_num(m) for m in re.findall(MONEY, text)]


def _nights(title, today=None):
    m = re.search(r"\b([A-Z][a-z]{2})[a-z]*\.?\s+(\d{1,2})\s*[–—-]\s*(?:([A-Z][a-z]{2})[a-z]*\.?\s+)?(\d{1,2})\b", title)
    if m:
        m1 = MONTHS.get(m.group(1).lower())
        m2 = MONTHS.get((m.group(3) or m.group(1)).lower())
        if not m1 or not m2:
            return None
        year = (today or _dt.date.today()).year
        try:
            start = _dt.date(year, m1, int(m.group(2)))
            end = _dt.date(year + (1 if m2 < m1 else 0), m2, int(m.group(4)))
        except ValueError:
            return None
        n = (end - start).days
        return n if 0 <= n <= 60 else None
    if re.search(r"\b([A-Z][a-z]{2})[a-z]*\.?\s+\d{1,2}\b", title):
        return 0
    return None


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _is_separator(line):
    return bool(re.fullmatch(r"\|[\s:|-]+\|?", line.strip()))


def _section_key(heading):
    low = heading.lower()
    for key, words in reversed(SECTIONS):          # "ways to save" before "total" etc.
        if any(w in low for w in words):
            return key
    return None


def check(text, people=None, nights=None, budget=None, allow_example=False, partial=False, shared_ok=False, food_min=None):
    errors, warnings = [], []
    raw = [l.rstrip() for l in text.replace("️", "").strip().splitlines()]
    lines = [l for l in raw if l.strip()]
    if not lines:
        return _result(["empty answer"], [], "empty", {}, {})

    # ---- links and wording (every mode)
    urls = [u for l in lines for _, u in LINK.findall(l)]
    if not allow_example and any("example.com" in u for u in urls):
        errors.append("example.com link in a real answer")
    stripped = [LINK.sub(TOKEN, l) for l in lines]
    for l in stripped:
        if re.search(r"https?://", l):
            errors.append("bare URL (every link needs a name): %s" % l.strip()[:70])
    prose = " ".join(stripped).lower()
    for phrase in BANNED:
        if phrase in prose:
            errors.append('banned wording: "%s"' % phrase)
    if re.search(r"\bcheapest\b(?!\s+found)", prose):
        errors.append('"cheapest" without "found"')

    if partial:
        return _check_partial(stripped, errors, warnings)

    # ---- title
    title = lines[0]
    if not (title.startswith("## ") and "·" in title):
        errors.append('first line must be the title: "## City · dates · N people · $budget"')
    if len(stripped) > 1 and re.match(r"^\d+\s+(people|person)\b.*budget", stripped[1], re.I):
        errors.append("people and budget belong in the title line, not on a line of their own")
    top = " ".join(stripped[:3])
    hp = re.search(r"(\d+)\s*(?:people|person|adults?|travelers?|travellers?)", top, re.I)
    if people is None and hp:
        people = int(hp.group(1))
    hb = re.search(r"budget\s+" + MONEY, top, re.I)
    if budget is None and hb:
        budget = _num(hb.group(1))
    elif budget is None and _prices(LINK.sub(TOKEN, title)):
        budget = _prices(LINK.sub(TOKEN, title))[-1]
    per_night_cap = bool(re.search(r"/\s*night", top))
    if nights is None:
        nights = _nights(title)

    joined = "\n".join(stripped)
    if "Fits instead:" in joined:
        mode = "fail_fast"
    elif re.search(r"^Pick 1(, 2)?( or 3)?\.?$", joined, re.M):
        mode = "anywhere"
    else:
        mode = "plan"

    # ---- blank line before every section
    for i, l in enumerate(raw):
        if l.startswith("### ") and i > 0 and raw[i - 1].strip():
            errors.append("no blank line before section: %s" % l[4:].strip())

    # ---- walk
    current, seen = None, []
    option_rows, first_price, bullets = {}, {}, {}
    total_rows, total_cell, each_cell, food_cell = [], None, None, None
    prose_lines, checked = 0, False
    headers, verdict = [], None
    parking_rows, has_drive, also_checked = 0, False, False
    section_links, car_rows = {}, []
    prev_was_table_line = False

    for i, line in enumerate(stripped):
        s = line.strip()
        if i == 0:
            continue
        if s.startswith("### "):
            current = _section_key(s[4:])
            if current == "transport" and "drive" in s.lower():
                has_drive = True
            if current is None:
                errors.append("unknown section: %s" % s[4:].strip())
            elif current in seen:
                errors.append("section appears twice: %s" % s[4:].strip())
            else:
                if seen and ORDER.index(current) < ORDER.index(seen[-1]):
                    errors.append("sections out of order: %s comes after %s" % (current, seen[-1]))
                seen.append(current)
            prev_was_table_line = False
            continue
        if s.startswith("|"):
            is_header = i + 1 < len(stripped) and _is_separator(stripped[i + 1])
            if is_header:
                headers = [c.lower() for c in _cells(s)]
                continue
            if _is_separator(s):
                continue
            cells = _cells(s)
            for c in cells:
                if len(c.replace(TOKEN, "link")) > 80:
                    errors.append("table cell too long (a few words per cell): %s..." % c[:40])
            first = cells[0].replace("*", "").strip()
            if current == "total":
                label = cells[0].replace("*", "").strip()
                value = cells[1] if len(cells) > 1 else ""
                low = label.lower()
                if low.startswith("total"):
                    total_cell = value.replace("*", "")
                elif low.startswith("each"):
                    each_cell = value
                elif low.startswith("left for food"):
                    food_cell = value
                else:
                    total_rows.append((label, value))
                continue
            if current == "parking":
                parking_rows += 1
                col = dict(zip(headers, cells)) if len(headers) == len(cells) else {}
                if TOKEN not in s:
                    errors.append("parking row %d has no link to the lot or garage" % parking_rows)
                price_ = col.get("price", "")
                if not (_prices(price_) or re.search(r"free|check price", price_, re.I)):
                    errors.append("parking row %d needs a price, free, or check price" % parking_rows)
                if "~" in price_:
                    errors.append("parking row %d price is an estimate (~): read it or write check price" % parking_rows)
                if not col.get("hours", "").strip():
                    errors.append("parking row %d needs the hours it is open (or check hours)" % parking_rows)
                continue
            if first[:1] in CIRCLES or re.fullmatch(r"\d[.)]?", first):
                if first[:1] not in CIRCLES:
                    errors.append("option rows must start with ① ② ③, not %r" % first)
                key = current or "options"
                option_rows[key] = option_rows.get(key, 0) + 1
                n = option_rows[key]
                if TOKEN not in s:
                    errors.append("%s option %d has no link" % (key, n))
                if key == "stay" and not shared_ok and re.search(r"\bdorm", s, re.I):
                    errors.append("stay option %d is a dorm bed (only if the traveler asked for a hostel: --shared-ok)" % n)
                if n == 1 and _prices(s) and "check price" not in s.lower():
                    first_price[key] = _prices(s)[0]
                col = dict(zip(headers, cells)) if len(headers) == len(cells) else {}
                for text_, url in LINK.findall(lines[i]):
                    is_search = "search" in text_.lower()
                    if key in ("transport", "stay", "car") and url in section_links.setdefault(key, []) and not is_search:
                        errors.append("two %s options share one link: each named option needs its own page, or call the link a search" % key)
                    section_links.setdefault(key, []).append(url)
                    if key == "stay" and not is_search and "/hotel/" in url:
                        slug = re.sub(r"[^a-z]+", " ", url.split("/hotel/")[1].split("?")[0].lower())
                        words = [w for w in re.findall(r"[a-z]{4,}", text_.lower())
                                 if w not in GENERIC and w not in title.lower()]
                        if words and not any(w in slug for w in words):
                            errors.append("stay option %d: the link address names a different property than %r; open it and use the name on the page" % (n, text_))
                    if key == "stay" and not is_search and re.search(r"Hotel-Search|searchresults|/search\?|[?&]q=", url):
                        errors.append("stay option %d is named but links to a search page: link the place itself, or name the link a search" % n)
                if key == "car":
                    price_cell = cells[1] if len(cells) > 1 else ""
                    if "~" in price_cell:
                        errors.append("car option %d price is an estimate (~): set the driver's age on the site and read the total, or write check price" % n)
                    car_rows.append((col.get("from", "").split("·")[0].strip().lower(), _prices(price_cell)))
                if key == "stay":
                    if "rating" in col and len(col["rating"]) > 14:
                        errors.append("stay option %d: the Rating cell holds more than the rating; put beds, parking and breakfast in Notes" % n)
                    if people and people >= 3 and "bed" not in col.get("notes", "").lower():
                        errors.append("stay option %d: with %d people the Notes must say the beds (e.g. 2 queens)" % (n, people))
            continue
        if s.startswith(("- ", "* ")):
            bullets[current] = bullets.get(current, 0) + 1
            if current == "activities" and TOKEN not in s:
                errors.append("a thing to do has no link: %s" % s[:50])
            if current == "save" and (TOKEN not in s or not re.search(MONEY, s)):
                errors.append("a way to save needs an amount and a link to where it came from: %s" % s[:50])
            continue
        if s.startswith("Prices checked "):
            checked = True
            continue
        if s.startswith("Also checked:"):
            also_checked = True
            continue
        if s.startswith(("✅", "⚠")):
            verdict = s
            continue
        prose_lines += 1

    for key, n in option_rows.items():
        if n > 3:
            errors.append("more than 3 %s options (%d)" % (key, n))
    if bullets.get("activities", 0) > 5:
        errors.append("more than 5 things to do (%d)" % bullets["activities"])
    if bullets.get("save", 0) > 4:
        errors.append("more than 4 ways to save (%d)" % bullets["save"])
    for a in range(len(car_rows)):
        for b in range(a + 1, len(car_rows)):
            (sa, pa), (sb, pb) = car_rows[a], car_rows[b]
            if sa and sa == sb and pa and pb and abs(pa[0] - pb[0]) <= 0.1 * max(pa[0], pb[0]):
                warnings.append("two cars from %s within 10%% of each other: show cars that differ (source, pickup, fees)" % sa)
    if parking_rows > 6:
        errors.append("more than 6 parking rows (%d)" % parking_rows)
    if prose_lines > 5:
        errors.append("too much prose: %d plain lines (keep it to the sections)" % prose_lines)

    stated = {"budget": budget} if budget is not None else {}
    if mode != "plan":
        return _result(errors, warnings, mode, {}, stated)

    # ---- total
    if "total" not in seen or total_cell is None:
        errors.append("no 💰 Total section with a Total row")
        return _result(errors, warnings, mode, {}, stated)
    if "check price" in total_cell.lower():
        if checked:
            warnings.append('"Prices checked" line present but nothing was priced')
        return _result(errors, warnings, mode, {}, stated)

    m = re.search(MONEY + r"\s+of\s+" + MONEY, total_cell)
    if not m:
        errors.append("Total row must read: **$sum of $budget**")
        return _result(errors, warnings, mode, {}, stated)
    total, line_budget = _num(m.group(1)), _num(m.group(2))
    stated.update(total=total, budget=line_budget)
    if budget is not None and not per_night_cap and abs(budget - line_budget) > 0.5:
        errors.append("budget under the title (%g) and in the Total row (%g) differ" % (budget, line_budget))

    over = total - line_budget
    says_over = bool(re.search(r"\bover\b", total_cell, re.I))
    if over > 0.5 and not says_over:
        errors.append("over budget by %g but presented as fitting" % over)
    if over <= 0.5 and says_over:
        errors.append('says "over" but the total is within the budget')

    computed = {}
    unpriced = False
    for label, value in total_rows:
        p = _prices(value)
        if not p:
            unpriced = True
            continue
        computed[label] = p[0]
    if not unpriced:
        row_sum = round(sum(computed.values()), 2)
        computed["total"] = row_sum
        if abs(row_sum - total) > max(2.0, 0.01 * total):
            errors.append("total does not add up: rows give %g, Total row says %g" % (row_sum, total))

    for label, amount in list(computed.items()):
        low = label.lower()
        if low.startswith("flight") and "transport" in first_price and abs(first_price["transport"] - amount) > 2:
            errors.append("Flight row (%g) differs from flight option ① (%g)" % (amount, first_price["transport"]))
        if re.fullmatch(r"car( ①)?", low) and "car" in first_price and abs(first_price["car"] - amount) > 2:
            errors.append("Car row (%g) differs from car option ① (%g)" % (amount, first_price["car"]))
        if low.startswith("stay") and "stay" in first_price and nights:
            expect = first_price["stay"] * nights
            if abs(expect - amount) > max(5.0, 0.02 * expect):
                errors.append("Stay row (%g) differs from option ① × %d nights (%g)" % (amount, nights, expect))

    if each_cell and people and people >= 2 and _prices(each_cell) \
            and abs(_prices(each_cell)[0] - total / people) > 1:
        errors.append("per-person share is wrong: %g each, expected %g" % (_prices(each_cell)[0], round(total / people)))
    if each_cell and people == 1:
        warnings.append('"Each" shown for one traveler')
    left = line_budget - total
    if food_cell:
        if not _prices(food_cell):
            errors.append("Left for food must be a number (%g), not %r" % (left, food_cell))
        else:
            shown = _prices(food_cell)[0] * (-1 if re.match(r"^\s*[−–-]", food_cell) else 1)
            if abs(shown - left) > 1:
                errors.append("left for food is wrong: %g, expected %g" % (shown, left))
    floor = food_min if food_min is not None else 0.01
    tight = bool(food_cell) and left < floor
    if verdict is None:
        errors.append("no verdict line under the title (✅ Fits · ... or ⚠️ ...)")
    elif verdict.startswith("✅") and (over > 0.5 or tight):
        errors.append("verdict says it fits, but %s" % ("the plan is over budget" if over > 0.5 else "too little is left for food (%g)" % left))
    elif verdict.startswith("⚠") and over <= 0.5 and not tight:
        errors.append("verdict warns, but the plan fits with %g left for food" % left)
    if verdict and verdict.startswith("✅") and food_cell and people and nights:
        m_day = re.search(MONEY + r"\s+a person a day", verdict)
        expect_day = left / people / nights
        if not m_day:
            errors.append("verdict should end with the food money per person per day (about %d a person a day)" % round(expect_day))
        elif abs(_num(m_day.group(1)) - expect_day) > 2:
            errors.append("food money per person per day is wrong: %g, expected about %d" % (_num(m_day.group(1)), round(expect_day)))
    if (over > 0.5 or tight) and not bullets.get("save"):
        errors.append("over budget or no food money, with no fix in Ways to save")
    if not food_cell and over <= 0.5 and not per_night_cap:
        warnings.append('no "Left for food" row (fine only if the budget excludes food)')
    if not checked:
        errors.append('priced answer without a "Prices checked {date}" line')
    if not also_checked:
        errors.append('no "Also checked:" line (the alternatives you priced and what each would save)')
    if ("car" in seen or has_drive) and "stay" in seen and not parking_rows:
        errors.append("a car is on the trip but there is no 🅿️ Parking section (hotel first, then each activity: place, price, hours)")
    return _result(errors, warnings, mode, computed, stated)


def _check_partial(stripped, errors, warnings):
    """A recheck or one-line reply: only the cap and the food money on a Total line."""
    stated = {}
    for l in stripped:
        tl = l.replace("*", "")
        m = re.search(r"Total\s*≈\s*" + MONEY + r"\s*/\s*" + MONEY, tl) or \
            re.search(r"Total\s*\|?\s*" + MONEY + r"\s+of\s+" + MONEY, tl)
        if not m:
            continue
        total, line_budget = _num(m.group(1)), _num(m.group(2))
        stated = {"total": total, "budget": line_budget}
        if total - line_budget > 0.5 and not re.search(r"\bover\b", tl, re.I):
            errors.append("over budget by %g but presented as fitting" % (total - line_budget))
        f = re.search(MONEY + r"\s+left for food", tl)
        if f and abs(_num(f.group(1)) - (line_budget - total)) > 1:
            errors.append("left for food is wrong: %g, expected %g" % (_num(f.group(1)), line_budget - total))
    return _result(errors, warnings, "partial", {}, stated)


def _result(errors, warnings, mode, computed, stated):
    return {"ok": not errors, "mode": mode, "errors": errors, "warnings": warnings,
            "computed": computed, "stated": stated}


def main(argv=None):
    p = argparse.ArgumentParser(prog="check_answer.py", description="Check a cheap-trip summary (JSON on stdout).")
    p.add_argument("file", nargs="?", default="-", help="draft answer file, or - for stdin")
    p.add_argument("--people", type=int)
    p.add_argument("--nights", type=int)
    p.add_argument("--budget", type=float)
    p.add_argument("--food-min", type=float, help="food_floor from budget.py: less than this left for food is a warning verdict")
    p.add_argument("--allow-example", action="store_true", help="accept example.com links (docs only)")
    p.add_argument("--shared-ok", action="store_true", help="the traveler asked for a hostel or shared room")
    p.add_argument("--partial", action="store_true", help="a recheck or one-line reply, not a full summary")
    args = p.parse_args(argv)
    try:
        if args.file == "-":
            text = sys.stdin.read()
        else:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read()
    except OSError as exc:
        sys.stderr.write("check_answer.py: error: %s\n" % exc)
        return 2
    result = check(text, people=args.people, nights=args.nights, budget=args.budget,
                   allow_example=args.allow_example, partial=args.partial, shared_ok=args.shared_ok, food_min=args.food_min)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
