# Changelog

## 0.2.0 — 2026-12-03

**Easier to use**
- One-click download: `cheap-trip.zip` on every release, ready to upload to the Claude app.
- One-word follow-ups: `cheaper`, `nicer`, `closer`, `+1 night`, `no car`, `swap 2`, `days`, `why 1`.
- "Anywhere" mode: no destination yet? It shows 3 places you can reach on the budget.
- Bare `/trip` now answers with a one-line example instead of a list of questions.

**Better advice**
- Fail fast: if transport alone eats the budget, it says so first with two priced ways out.
- Food money: the total line shows what is left for food.
- Getting around without a car (airport ride, transit pass) is priced and shown.
- Each answer says when prices were checked and what to book first.
- Unusually high prices trigger a holiday/event check and cheaper nearby dates.
- Bus and train links (Rome2Rio, Wanderu).

**Fixes**
- Google Flights, Google Hotels, Kayak cars and GetYourGuide links, after opening every link live.
- Dorm beds are no longer treated as rooms.
- URL templates for when Python cannot run (`references/links.md`).

## 0.1.0 — 2026-12-03

First version.
