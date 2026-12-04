#!/usr/bin/env python3
"""Check a cheap-trip summary before it is sent.

Reads the draft (file path or stdin) and verifies what is easy to get wrong by
eye: the layout, the arithmetic, the budget cap, the option limit, links and
wording. Stdlib only, no network.

Usage:
    check_answer.py draft.md
    echo "$DRAFT" | check_answer.py - [--people N] [--nights N] [--budget N]
    echo "$DRAFT" | check_answer.py - --partial     # a recheck / one-line reply
    flags: --car yes|no  --own-car yes|no (what the traveler answered)  --food-min N (food_floor from budget.py)
           --shared-ok (traveler asked for a hostel)  --allow-example (docs only)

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

# An amount is a currency (a symbol, optionally prefixed as in CA$ or R$, or an
# ISO code such as CHF) followed by the number: $1,200  €90  ¥90,000  CHF 900
SYMBOLS = "$€£¥₹₩₪₺₽฿₫₱"
CODES = ("USD|EUR|GBP|CAD|AUD|NZD|JPY|CNY|INR|MXN|BRL|CHF|SEK|NOK|DKK|PLN|CZK|HUF|RON|BGN|ISK|TRY|AED|SAR|QAR|ILS|"
         "ZAR|KRW|SGD|HKD|TWD|THB|PHP|IDR|MYR|VND|ARS|CLP|COP|PEN|EGP|MAD|NGN|KES")
CURRENCY = r"(?:[A-Z]{1,3})?[" + SYMBOLS + r"]|\b(?:" + CODES + r")\b"
MONEY = r"~?(?:" + CURRENCY + r")\s?(\d[\d,]*(?:\.\d+)?)"
CURRENCY_USED = re.compile(r"(" + CURRENCY + r")\s?\d")
LINK = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")
TOKEN = "⟦L⟧"
CIRCLES = "①②③④⑤"

SECTIONS = [  # (key, words that identify the heading), in the required order
    ("transport", ("flight", "drive", "train", "bus", "route")),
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


def check(text, people=None, nights=None, budget=None, allow_example=False, partial=False, shared_ok=False, food_min=None, car=None, own_car=None):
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
    # The saved-defaults offer may quote a preference such as "cheapest stay".
    prose = " ".join(l for l in stripped if not re.match(r"^\s*Save .* as your defaults\?\s*$", l)).lower()
    for phrase in BANNED:
        if phrase in prose:
            errors.append('banned wording: "%s"' % phrase)
    if re.search(r"\bcheapest\b(?!\s+found)", prose):
        errors.append('"cheapest" without "found"')
    symbols = sorted(set(CURRENCY_USED.findall(" ".join(stripped))))
    if len(symbols) > 1:
        errors.append("mixed currencies (%s): convert everything to the budget's currency and mark conversions with ~" % " ".join(symbols))
    if own_car == "yes":
        for l in stripped:
            if "\U0001F699" in l and re.search(r"(?<!no )\brent(al|ing)?\b", l, re.I):
                errors.append("they drive their own car, but a drive is priced with a rental: price gas, tolls and parking only")
                break

    if partial:
        return _check_partial(stripped, errors, warnings)

    # ---- title
    title = lines[0]
    if not (title.startswith("## ") and "·" in title):
        errors.append('first line must be the title: "## City · dates · N people · $budget"')
    if len(stripped) > 1 and re.match(r"^\d+\s+(people|person)\b.*budget", stripped[1], re.I):
        errors.append("people and budget belong in the title line, not on a line of their own")
    top = " ".join(stripped[:3])
    hp = re.search(r"(\d+)\s*(?:people|person|travelers?|travellers?)", top, re.I)
    if people is None and hp:
        people = int(hp.group(1))
    elif people is None:      # "2 adults + 2 kids": everyone counts
        groups = re.findall(r"(\d+)\s*(?:adults?|kids?|children|child|teens?|infants?|seniors?)", top, re.I)
        if groups:
            people = sum(int(g) for g in groups)
    hb = re.search(r"budget\s+" + MONEY, top, re.I)
    if budget is None and hb:
        budget = _num(hb.group(1))
    elif budget is None and _prices(LINK.sub(TOKEN, title)):
        budget = _prices(LINK.sub(TOKEN, title))[-1]
    per_night_cap = bool(re.search(r"/\s*night", top))
    # "## City · dates · N people · no budget set": they do not know their budget.
    no_budget = bool(re.search(r"\bno budget\b", title, re.I))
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
    inst_count, stay_firsts, car_text = {}, [], []
    activity_each, activity_flat = 0.0, 0.0
    untaxed = False
    is_route, route_rows = False, 0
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
                # a multi-city trip has one Stay section per city: "### 🏨 Stay · Boston"
                if not (current == "stay" and "·" in s):
                    errors.append("section appears twice: %s" % s[4:].strip())
            else:
                if seen and ORDER.index(current) < ORDER.index(seen[-1]):
                    errors.append("sections out of order: %s comes after %s" % (current, seen[-1]))
                seen.append(current)
            is_route = current == "transport" and "route" in s.lower()
            if current:
                inst_count[current] = inst_count.get(current, 0) + 1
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
                if len(c.replace(TOKEN, "link")) > 120:
                    errors.append("table cell too long (a few words per cell): %s..." % c[:40])
            first = cells[0].replace("*", "").strip()
            if current == "car":
                car_text.append(s)
            if current == "transport" and is_route:
                route_rows += 1
                if TOKEN not in s:
                    errors.append("route leg %d has no link" % route_rows)
                if not (_prices(s) or "check price" in s.lower()):
                    errors.append("route leg %d needs a price or check price" % route_rows)
                continue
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
                inst = "%s#%d" % (key, inst_count.get(key, 0))
                option_rows[inst] = option_rows.get(inst, 0) + 1
                n = option_rows[inst]
                priced = bool(_prices(s)) and "check price" not in s.lower()
                if key == "stay" and n == 1:
                    stay_firsts.append(_prices(s)[0] if priced else None)
                if TOKEN not in s:
                    errors.append("%s option %d has no link" % (key, n))
                if key == "stay" and not shared_ok and re.search(r"\bdorm", s, re.I):
                    errors.append("stay option %d is a dorm bed (only if the traveler asked for a hostel: --shared-ok)" % n)
                if n == 1 and priced:
                    first_price[inst] = _prices(s)[0]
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
                            # Booking keeps old addresses after a hotel changes brand, so this is a prompt to look, not a failure.
                            warnings.append("stay option %d: the link address names a different property than %r; confirm the name on the page" % (n, text_))
                    if key == "stay" and not is_search and re.search(r"Hotel-Search|searchresults|/search\?|[?&]q=", url):
                        errors.append("stay option %d is named but links to a search page: link the place itself, or name the link a search" % n)
                if key == "car":
                    price_cell = cells[1] if len(cells) > 1 else ""
                    if "~" in price_cell:
                        errors.append("car option %d price is an estimate (~): set the driver's age on the site and read the total, or write check price" % n)
                    car_rows.append((col.get("from", "").split("·")[0].strip().lower(), _prices(price_cell)))
                if key == "stay" and re.search(r"before tax", s, re.I):
                    untaxed = True
                if key == "stay" and priced:
                    if "check-in" not in col.get("notes", "").lower():
                        errors.append("stay option %d: Notes must give the minimum check-in age read from the listing (check-in 21+), or say check-in age: ask" % n)
                    if "rating" in col and len(col["rating"]) > 14:
                        errors.append("stay option %d: the Rating cell holds more than the rating; put beds, parking and breakfast in Notes" % n)
                    if people and people >= 3 and not re.search(
                            r"bed|queen|king|twin|double|full|single|sofa|bunk|futon", col.get("notes", ""), re.I):
                        errors.append("stay option %d: with %d people the Notes must say the beds (e.g. 2 queens)" % (n, people))
            continue
        if s.startswith(("- ", "* ")):
            bullets[current] = bullets.get(current, 0) + 1
            if current == "car":
                car_text.append(s)
            if current == "activities" and TOKEN not in s:
                errors.append("a thing to do has no link: %s" % s[:50])
            if current == "activities" and "optional" not in s.lower():
                tail = s.split(TOKEN)[-1]
                for m_ in re.finditer(MONEY + r"(\s+each)?", tail):
                    if m_.group(2):
                        activity_each += _num(m_.group(1))
                    else:
                        activity_flat += _num(m_.group(1))
            if current == "save" and (TOKEN not in s or not re.search(MONEY, s)):
                errors.append("a way to save needs an amount and a link to where it came from: %s" % s[:50])
            continue
        if s.startswith("Prices checked "):
            checked = True
            continue
        if s.startswith("Also checked:"):
            also_checked = True
            continue
        if s.startswith(("✅", "⚠", "💵")):
            verdict = s
            continue
        prose_lines += 1

    for key, n in option_rows.items():
        if n > 3:
            errors.append("more than 3 %s options (%d)" % (key.split("#")[0], n))
    cities = max(1, inst_count.get("stay", 1))
    if bullets.get("activities", 0) > max(5, 3 * cities):
        errors.append("too many things to do (%d): up to 5, or 3 a city on a multi-city trip" % bullets["activities"])
    if "car" in seen and not re.search(r"\b\d\d\+|\b\d\d[–-]\d\d\b|under \d\d|aged? \d\d", " ".join(car_text)):
        errors.append("the Car section must say which driver age the prices are for (- Priced for a driver aged 25+)")
    # Driving their own car there: "yes" to a car is already met, no rental section needed.
    if car == "yes" and "car" not in seen and mode == "plan" and not (has_drive and own_car == "yes"):
        errors.append("the traveler asked for a car but there is no 🚗 Car section: never drop what they asked for; "
                      "show it, and if it breaks the budget say so in the verdict with the fix as the first tip")
    if car == "no" and "car" in seen:
        errors.append("the traveler said no car but there is a 🚗 Car section")
    if own_car == "yes" and has_drive and "car" in seen:
        errors.append("they drive their own car, so there should be no 🚗 Car (rental) section")
    if own_car == "no" and has_drive and "car" not in seen and mode == "plan":
        errors.append("they have no car of their own, so a drive needs a 🚗 Car section with the rental total")
    if bullets.get("save", 0) > 4:
        errors.append("more than 4 ways to save (%d)" % bullets["save"])
    for a in range(len(car_rows)):
        for b in range(a + 1, len(car_rows)):
            (sa, pa), (sb, pb) = car_rows[a], car_rows[b]
            if sa and sa == sb and pa and pb and abs(pa[0] - pb[0]) <= 0.1 * max(pa[0], pb[0]):
                warnings.append("two cars from %s within 10%% of each other: show cars that differ (source, pickup, fees)" % sa)
    if parking_rows > max(6, 4 * cities):
        errors.append("too many parking rows (%d)" % parking_rows)
    if prose_lines > 5:
        errors.append("too much prose: %d plain lines (keep it to the sections)" % prose_lines)

    stated = {"budget": budget} if budget is not None else {}
    if mode == "fail_fast":
        if not checked:
            errors.append('fail-fast answer without a "Prices checked {date}" line')
        fits = [l for l in stripped if l.strip().startswith("Fits instead:")]
        if fits and (TOKEN not in fits[0] or not _prices(fits[0])):
            errors.append('"Fits instead" needs a link and a price for each way out')
    if mode != "plan":
        return _result(errors, warnings, mode, {}, stated)

    # ---- total
    if "total" not in seen or total_cell is None:
        errors.append("no 💰 Total section with a Total row")
        return _result(errors, warnings, mode, {}, stated)
    if "check price" in total_cell.lower():
        if checked:
            warnings.append('"Prices checked" line present but nothing was priced')
        if verdict and verdict.startswith("✅"):
            errors.append("nothing is priced, so the verdict cannot say it fits (⚠️ No live prices · ...)")
        return _result(errors, warnings, mode, {}, stated)

    m = re.search(MONEY + r"\s+of\s+" + MONEY, total_cell)
    if no_budget:
        m1 = re.search(MONEY, total_cell)
        if m or not m1:
            errors.append("with no budget set, the Total row reads just the sum: **$4,947**")
            return _result(errors, warnings, mode, {}, stated)
        total, line_budget, over = _num(m1.group(1)), None, 0.0
        stated.update(total=total)
    else:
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
    row_sum = round(sum(computed.values()), 2)
    if not unpriced:
        computed["total"] = row_sum
    # With a row marked check price, the Total still adds up everything that was priced.
    if abs(row_sum - total) > max(2.0, 0.01 * total):
        errors.append("total does not add up: %s give %g, Total row says %g"
                      % ("the priced rows" if unpriced else "rows", row_sum, total))

    for label, amount in list(computed.items()):
        low = label.lower()
        if low.startswith("flight") and "transport#1" in first_price and abs(first_price["transport#1"] - amount) > 2:
            errors.append("Flight row (%g) differs from flight option ① (%g)" % (amount, first_price["transport#1"]))
        if re.fullmatch(r"car( ①)?", low) and "car#1" in first_price and abs(first_price["car#1"] - amount) > 2:
            errors.append("Car row (%g) differs from car option ① (%g)" % (amount, first_price["car#1"]))
    # Every section that shows a price must be in the Total, or the total is too low.
    labels = [l.lower() for l, _ in total_rows]
    def _has_row(*starts):
        return any(l.startswith(starts) for l in labels)
    if "transport#1" in first_price and not _has_row("flight", "train", "bus", "drive", "route", "ferry"):
        errors.append("the transport section has a price but the Total has no row for it")
    if any(stay_firsts) and not _has_row("stay"):
        errors.append("the Stay section has a price but the Total has no Stay row")
    if "car#1" in first_price and not _has_row("car"):
        errors.append("the Car section has a price but the Total has no Car row")
    activity_cost = activity_each * (people or 1) + activity_flat
    if activity_cost > 0 and not _has_row("things to do"):
        errors.append("priced things to do are missing from the Total (mark extras: optional, not in total)")
    for l_, a_ in computed.items():
        if l_.lower().startswith("things to do") and activity_cost and abs(a_ - activity_cost) > max(2.0, 0.02 * activity_cost):
            warnings.append("Things to do row (%g) differs from the bullets (%g for %s people)" % (a_, activity_cost, people or 1))
    stay_rows = [(l, a) for l, a in computed.items() if l.lower().startswith("stay")]
    for idx, (label, amount) in enumerate(stay_rows):     # one row per Stay section, same order
        mn = re.search(r"(\d+)\s+nights?", label)
        n_here = int(mn.group(1)) if mn else nights
        per_night = stay_firsts[idx] if idx < len(stay_firsts) else None
        if per_night and n_here:
            expect = per_night * n_here
            if abs(expect - amount) > max(5.0, 0.02 * expect):
                errors.append("%s (%g) differs from option ① × %d nights (%g)" % (label, amount, n_here, expect))
    if inst_count.get("stay", 0) > 1 and len(stay_rows) != inst_count["stay"]:
        errors.append("multi-city: the Total needs one Stay row per city (%d Stay sections, %d rows)" % (inst_count["stay"], len(stay_rows)))

    if each_cell and people and people >= 2 and _prices(each_cell) \
            and abs(_prices(each_cell)[0] - total / people) > 1:
        errors.append("per-person share is wrong: %g each, expected %g" % (_prices(each_cell)[0], round(total / people)))
    if each_cell and people == 1:
        warnings.append('"Each" shown for one traveler')
    if no_budget:
        return _finish_no_budget(errors, warnings, mode, computed, stated, total, verdict, untaxed, unpriced,
                                 food_cell, checked, also_checked, seen, has_drive, parking_rows)
    left = line_budget - total
    if food_cell:
        if not _prices(food_cell):
            errors.append("Left for food must be a number (%g), not %r" % (left, food_cell))
        else:
            shown = _prices(food_cell)[0] * (-1 if re.match(r"^\s*[−–-]", food_cell) else 1)
            if abs(shown - left) > 1:
                errors.append("left for food is wrong: %g, expected %g" % (shown, left))
    _nights_on_rows = sum(int(m_.group(1)) for l_, _ in stay_rows for m_ in [re.search(r"(\d+)\s+nights?", l_)] if m_)
    lean = 25.0 * (people or 0) * (_nights_on_rows or nights or 0)      # $25 a person a day
    floor = food_min if food_min is not None else (lean or 0.01)
    tight = bool(food_cell) and left < floor
    # A stay priced before taxes: would 15% on top of it break the budget or the food floor?
    stay_sum = sum(a for _, a in stay_rows)
    tax_tight = untaxed and bool(food_cell) and not tight and over <= 0.5 and left - 0.15 * stay_sum < floor
    if untaxed and verdict and verdict.startswith("✅") and not re.search(r"before (hotel )?tax", verdict, re.I):
        errors.append("a stay is marked before taxes, so the verdict must read: ✅ Fits before hotel taxes · ...")
    if verdict is None:
        errors.append("no verdict line under the title (✅ Fits · ... or ⚠️ ...)")
    elif verdict.startswith("💵"):
        errors.append("a 💵 verdict is only for a trip with no budget (title ends: no budget set)")
    elif verdict.startswith("✅") and (over > 0.5 or tight):
        errors.append("verdict says it fits, but %s" % ("the plan is over budget" if over > 0.5 else "too little is left for food (%g)" % left))
    elif verdict.startswith("✅") and unpriced:
        errors.append("a line in the Total is not priced, so the verdict cannot say it fits (⚠️ Car not priced · ...)")
    elif verdict.startswith("✅") and tax_tight:
        errors.append("the stay is before taxes and 15%% on top would leave %d for food, under the floor: "
                      "the verdict must warn (⚠️ Fits before hotel taxes, but they may leave under ... for food)"
                      % round(left - 0.15 * stay_sum))
    elif verdict.startswith("⚠") and over <= 0.5 and not tight and not unpriced and not tax_tight:
        errors.append("verdict warns, but the plan fits with %g left for food" % left)
    # Nights written on the Stay rows are exact; the title's dates carry no year.
    label_nights = sum(int(m_.group(1)) for l_, _ in stay_rows for m_ in [re.search(r"(\d+)\s+nights?", l_)] if m_)
    trip_nights = label_nights or nights
    if verdict and verdict.startswith("✅") and food_cell and people and trip_nights:
        m_day = re.search(MONEY + r"\s+a person a day", verdict)
        expect_day = left / people / trip_nights
        if not m_day:
            errors.append("verdict should end with the food money per person per day (about %d a person a day)" % round(expect_day))
        elif abs(_num(m_day.group(1)) - expect_day) > 2:
            errors.append("food money per person per day is wrong: %g, expected about %d" % (_num(m_day.group(1)), round(expect_day)))
    if (over > 0.5 or tight) and not unpriced and not bullets.get("save"):
        errors.append("over budget or no food money, with no fix in Ways to save")
    if not food_cell and over <= 0.5 and not per_night_cap:
        warnings.append('no "Left for food" row (fine only if the budget excludes food)')
    if not checked:
        errors.append('priced answer without a "Prices checked {date}" line')
    if not also_checked:
        errors.append('no "Also checked:" line (the alternatives you priced and what each would save)')
    if ("car" in seen or has_drive) and ("stay" in seen or "activities" in seen) and not parking_rows:
        errors.append("a car is on the trip but there is no 🅿️ Parking section (hotel first, then each activity: place, price, hours)")
    return _result(errors, warnings, mode, computed, stated)


def _finish_no_budget(errors, warnings, mode, computed, stated, total, verdict, untaxed, unpriced,
                      food_cell, checked, also_checked, seen, has_drive, parking_rows):
    """They do not know their budget: there is nothing to fit, so no ✅/⚠️ and no food row."""
    shape = "💵 Lowest found: $4,947 · about $989 each · food not included"
    if verdict is None:
        errors.append("no verdict line under the title (%s)" % shape)
    elif not verdict.startswith("💵"):
        errors.append("with no budget there is nothing to fit or miss: the verdict reads %s" % shape)
    else:
        vp = _prices(verdict)
        if not vp or abs(vp[0] - total) > 1:
            errors.append("the verdict must give the trip total (%g)" % total)
        if untaxed and not re.search(r"before (hotel |stay )?tax", verdict, re.I):
            errors.append("a stay is marked before taxes, so the verdict must say so: 💵 Lowest found: ... before hotel taxes · ...")
        if unpriced and not re.search(r"not priced|not included|before ", verdict, re.I):
            errors.append("a line in the Total is not priced, so the verdict must name it (… · carry-on fees not included)")
    if food_cell:
        errors.append("no Left for food row when no budget is set")
    if not checked:
        errors.append('priced answer without a "Prices checked {date}" line')
    if not also_checked:
        errors.append('no "Also checked:" line (the alternatives you priced and what each would save)')
    if ("car" in seen or has_drive) and ("stay" in seen or "activities" in seen) and not parking_rows:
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
    p.add_argument("--car", choices=("yes", "no"), help="whether they rent a car at the destination (driving their own car there: no)")
    p.add_argument("--own-car", choices=("yes", "no"), help="whether they have their own car to drive there")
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
                   allow_example=args.allow_example, partial=args.partial, shared_ok=args.shared_ok, food_min=args.food_min, car=args.car, own_car=args.own_car)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
