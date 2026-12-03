# Contributing

Small, useful fixes are welcome. The three most helpful:

1. **A search link broke.** Travel sites change their URLs. Open a "Broken link" issue, or fix the pattern in `skills/cheap-trip/scripts/links.py` and the matching row in `skills/cheap-trip/references/links.md`.
2. **A real run.** Add a file to `examples/` with what you asked, what came back, and the date. Bad runs are as useful as good ones.
3. **A city.** Add a row to the starter table in `skills/cheap-trip/references/where-to-stay.md`.

## Rules

- No invented prices anywhere, including examples. Mark made-up data as example data.
- The skill never books, pays, signs in, or gets past a bot check. Keep it that way.
- Keep the answer format short. New lines in the output need a strong reason.
- Scripts stay standard-library Python, no network calls.

## Test

```bash
python3 -m unittest discover -s tests
```

Changed how the skill answers? Run the test trips in `evals/` before and after, and say what moved in the pull request.

Open the link you changed in a browser and confirm it lands on a pre-filled search before sending the pull request.
