#!/usr/bin/env python3
"""Check a cheap-trip answer before it is sent.

Reads the draft answer (file path or stdin) and verifies the things that are
easy to get wrong by eye: the arithmetic, the budget cap, the 3-option limit,
links, and wording. Stdlib only, no network.

Usage:
    check_answer.py draft.md
    echo "$DRAFT" | check_answer.py - [--people N] [--nights N] [--budget N] [--allow-example]
    echo "$DRAFT" | check_answer.py - --partial     # a tweak or recheck reply: changed lines only

Prints JSON: {"ok": bool, "mode": "...", "errors": [...], "warnings": [...],
              "computed": {...}, "stated": {...}}
Exit code: 0 ok, 1 errors found, 2 bad usage.

How the total is recomputed (same rules as references/output.md):
    transport   first price on the Flight / Drive / Train / Bus line (x people if marked "pp")
    stay        option 1 price per night x nights
    car         "$X total" if shown, else "$X/day" x days, else the first price; "not needed" = 0
    around      first price on the Around line
    activities  every price on the Do line x people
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

CATEGORIES = {
    "✈": "transport",     # ✈ flight
    "\U0001F699": "transport",  # 🚙 drive
    "\U0001F686": "transport",  # 🚆 train
    "\U0001F68C": "transport",  # 🚌 bus
    "\U0001F3E8": "stay",       # 🏨
    "\U0001F697": "car",        # 🚗
    "\U0001F687": "around",     # 🚇
    "\U0001F39F": "activities",  # 🎟
}

BANNED = [
    "guaranteed", "best price", "best deal", "here's", "here is your", "here are your",
    "let me know", "want me to", "would you like me", "i found", "great choice",
    "happy to", "feel free", "i hope", "i recommend",
]

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
DAY_LINE = re.compile(r"^(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*\s+[—-]\s")


def _num(text):
    return float(text.replace(",", ""))


def _prices(text):
    return [_num(m) for m in re.findall(MONEY, text)]


def _nights_from_header(header, today=None):
    m = re.search(r"\b([A-Z][a-z]{2})[a-z]*\.?\s+(\d{1,2})\s*[–—-]\s*(?:([A-Z][a-z]{2})[a-z]*\.?\s+)?(\d{1,2})\b", header)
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
        nights = (end - start).days
        return nights if 0 <= nights <= 60 else None
    if re.search(r"\b([A-Z][a-z]{2})[a-z]*\.?\s+\d{1,2}\b", header):
        return 0  # a single date: day trip
    return None


def check(text, people=None, nights=None, budget=None, allow_example=False, partial=False, shared_ok=False):
    errors, warnings = [], []
    raw_lines = [l.rstrip() for l in text.replace("️", "").strip().splitlines()]
    lines = [l for l in raw_lines if l.strip()]
    if not lines:
        return {"ok": False, "mode": "empty", "errors": ["empty answer"], "warnings": [],
                "computed": {}, "stated": {}}

    # ---- links
    urls = [u for l in lines for _, u in LINK.findall(l)]
    if not allow_example and any("example.com" in u for u in urls):
        errors.append("example.com link in a real answer")
    stripped = [LINK.sub(TOKEN, l) for l in lines]
    for l in stripped:
        if re.search(r"https?://", l):
            errors.append("bare URL (every link needs a name): %s" % l.strip()[:70])

    # ---- wording
    prose = " ".join(stripped).lower()
    for phrase in BANNED:
        if phrase in prose:
            errors.append('banned wording: "%s"' % phrase)
    if re.search(r"\bcheapest\b(?!\s+found)", prose):
        errors.append('"cheapest" without "found"')

    # ---- header
    header = "" if partial else lines[0]
    if not partial and not (header.startswith("**") and "·" in header
                            and not header.lstrip("*").startswith("Total")):
        errors.append("first line is not the bold header (City · dates · people · budget)")
    hp = re.search(r"(\d+)\s*(?:people|person|adults?|travelers?|travellers?)", header, re.I)
    if people is None and hp:
        people = int(hp.group(1))
    header_money = _prices(header)
    if budget is None and header_money:
        budget = header_money[-1]
    if nights is None:
        nights = _nights_from_header(header)

    # ---- mode
    joined = "\n".join(stripped)
    if partial:
        mode = "partial"
    elif "Fits instead:" in joined:
        mode = "fail_fast"
    elif re.search(r"^Pick 1(, 2)?( or 3)?\.?$", joined, re.M):
        mode = "anywhere"
    else:
        mode = "plan"

    # ---- walk the lines
    amounts = {}          # category -> amount
    unpriced = []         # categories shown as "check price"
    options = {}          # category -> numbered option count
    option1 = {}          # category -> text of option 1
    current = None
    prose_lines = 0
    total_line = None
    has_checked = False

    for i, line in enumerate(stripped):
        s = line.strip()
        bare = s.lstrip("*").strip()
        cat = CATEGORIES.get(s[:1])
        if i == 0 and not partial:
            continue
        if cat:
            current = cat
            body = s.split("—", 1)[1] if "—" in s else s
            if "check price" in body.lower():
                unpriced.append(cat)
            elif cat == "car" and "not needed" in body.lower():
                amounts[cat] = 0.0
            elif cat == "activities":
                n_items = body.count(TOKEN)
                if n_items > 3:
                    errors.append("more than 3 things on the Do line (%d)" % n_items)
                if _prices(body) and TOKEN not in body:
                    errors.append("Do line has prices but no links")
                amounts[cat] = sum(_prices(body)) * (people or 1)
            else:
                prices = _prices(body)
                if prices:
                    if TOKEN not in body:
                        errors.append("%s line has a price but no link" % cat)
                    amounts[cat] = _line_amount(cat, body, prices, people, nights, warnings)
            continue
        m = re.match(r"^([\u2460-\u2464])\s*(.*)$", s)
        legacy = re.match(r"^(\d)[.)]\s+(.*)$", s)
        if legacy and not m and mode in ("plan", "anywhere"):
            errors.append('options must start with \u2460 \u2461 \u2462, not "%s." (a numbered list breaks the layout)' % legacy.group(1))
            m = legacy
        if m and mode in ("plan", "partial") and current:
            n = int(m.group(1)) if m.group(1) in "0123456789" else ord(m.group(1)) - 0x245F
            options[current] = max(options.get(current, 0), n)
            if TOKEN not in m.group(2):
                errors.append("%s option %d has no link" % (current, n))
            if current == "stay" and not shared_ok and re.search(r"\bdorm", m.group(2), re.I):
                errors.append("stay option %d is a dorm bed (allowed only if the traveler asked for a hostel or shared room: --shared-ok)" % n)
            if n == 1:
                option1[current] = m.group(2)
            continue
        if bare.startswith("Total"):
            total_line = s
            continue
        if bare.startswith("Checked "):
            has_checked = True
            continue
        if m or bare.startswith(("Assumed:", "Fix:", "Fits instead:", "Which one?", "Pick 1")) \
                or DAY_LINE.match(bare):
            continue
        prose_lines += 1

    for cat, n in options.items():
        if n > 3:
            errors.append("more than 3 %s options (%d)" % (cat, n))
    for cat, body in option1.items():
        if cat in amounts or cat in unpriced:
            continue
        if "check price" in body.lower():
            unpriced.append(cat)
            continue
        prices = _prices(body)
        if prices:
            amounts[cat] = _line_amount(cat, body, prices, people, nights, warnings)

    if prose_lines > 2:
        errors.append("too much prose: %d lines outside the template (max 2: one note, one question)" % prose_lines)

    computed = dict(amounts)
    stated = {}
    if budget is not None:
        stated["budget"] = budget

    if mode not in ("plan", "partial"):
        return _result(errors, warnings, mode, computed, stated)
    if partial:
        computed = {}   # changed lines only: nothing to re-add

    # ---- total line
    if not total_line:
        if not partial:
            errors.append("no Total line")
        return _result(errors, warnings, mode, computed, stated)

    tl = total_line.replace("*", "")
    if "check price" in tl.lower():
        if has_checked:
            warnings.append('"Checked" line present but nothing was priced')
        return _result(errors, warnings, mode, computed, stated)

    m = re.search(r"Total\s*≈\s*" + MONEY + r"(\s*\+\s*[A-Za-z ]+?)?\s*/\s*" + MONEY, tl)
    if not m:
        errors.append("Total line is not in the form: Total ≈ $sum / $budget")
        return _result(errors, warnings, mode, computed, stated)
    total, some_unpriced, line_budget = _num(m.group(1)), bool(m.group(2)), _num(m.group(3))
    stated.update(total=total, budget=line_budget)
    per_night_cap = bool(re.search(r"/\s*night", header))   # "just a hotel, under $90 a night"
    if budget is not None and not per_night_cap and abs(budget - line_budget) > 0.5:
        errors.append("budget in the header (%g) and on the Total line (%g) differ" % (budget, line_budget))

    over = total - line_budget
    says_over = re.search(r"\bover\b", tl, re.I)
    if over > 0.5 and not says_over:
        errors.append("over budget by %g but presented as fitting" % over)
    if over > 0.5 and says_over and not any(l.strip().startswith("Fix:") for l in stripped):
        errors.append('over budget without a "Fix:" line')
    if over <= 0.5 and says_over:
        errors.append('says "over" but the total is within the budget')

    if not partial and not unpriced and not some_unpriced:
        if "stay" in amounts and nights is None:
            warnings.append("could not read the nights from the header; arithmetic not checked (pass --nights)")
        else:
            computed_total = round(sum(amounts.values()), 2)
            computed["total"] = computed_total
            tolerance = max(5.0, 0.02 * total)
            if abs(computed_total - total) > tolerance:
                parts = ", ".join("%s %g" % (k, v) for k, v in amounts.items())
                errors.append("total does not add up: lines give %g (%s), answer says %g"
                              % (computed_total, parts, total))

    m = re.search(MONEY + r"\s+each\b", tl)
    if m and people and people >= 2 and abs(_num(m.group(1)) - total / people) > 1:
        errors.append("per-person share is wrong: %g each, expected %g" % (_num(m.group(1)), round(total / people)))
    if m and people == 1:
        warnings.append('"each" shown for one traveler')
    m = re.search(MONEY + r"\s+left for food", tl)
    if m and abs(_num(m.group(1)) - (line_budget - total)) > 1:
        errors.append("left for food is wrong: %g, expected %g" % (_num(m.group(1)), line_budget - total))
    if not m and over <= 0.5 and not some_unpriced and not partial:
        warnings.append('no "left for food" on the Total line (fine only if the budget excludes food)')

    if not partial and amounts and any(v > 0 for v in amounts.values()) and not has_checked:
        errors.append('priced answer without a "Checked {date}" line')
    return _result(errors, warnings, mode, computed, stated)


def _line_amount(cat, body, prices, people, nights, warnings):
    first = prices[0]
    low = body.lower()
    if cat == "stay":
        if re.search(MONEY + r"\s*/\s*night", body):
            return first * (nights or 0)
        return first
    if cat == "car":
        m = re.search(MONEY + r"\s+total", body)
        if m:
            return _num(m.group(1))
        if re.search(MONEY + r"\s*/\s*day", body):
            days = max(1, nights or 1)
            warnings.append("car priced per day; counted %d day(s). Show the trip total to be exact" % days)
            return first * days
        return first
    if cat == "transport" and re.search(MONEY + r"\s*(pp|per person|each)\b", low):
        return first * (people or 1)
    return first


def _result(errors, warnings, mode, computed, stated):
    return {"ok": not errors, "mode": mode, "errors": errors, "warnings": warnings,
            "computed": computed, "stated": stated}


def main(argv=None):
    p = argparse.ArgumentParser(prog="check_answer.py", description="Check a cheap-trip answer (JSON on stdout).")
    p.add_argument("file", nargs="?", default="-", help="draft answer file, or - for stdin")
    p.add_argument("--people", type=int)
    p.add_argument("--nights", type=int)
    p.add_argument("--budget", type=float)
    p.add_argument("--allow-example", action="store_true", help="accept example.com links (docs only)")
    p.add_argument("--shared-ok", action="store_true", help="the traveler asked for a hostel or shared room")
    p.add_argument("--partial", action="store_true",
                   help="a tweak or recheck reply (changed lines only): skip the header and re-adding")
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
                   allow_example=args.allow_example, partial=args.partial, shared_ok=args.shared_ok)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
