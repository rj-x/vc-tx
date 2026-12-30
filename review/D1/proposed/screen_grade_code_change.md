MEANT FOR: backtest/insights.py, backtest/per_market_watch.py, backtest/status_step.py, backtest/dashboard.py — a described change, not a patch. Not placed by D1. It goes with `engine_screen_grade.py` (→ engine/screen_grade.py) and `test_screen_grade.py` (→ tests/).

None of these changes moves an emitted number today: no SCREEN-grade artifact exists, so every filter returns its input unchanged. They change what can be emitted once the ORGAN SCREEN exists.

1. **backtest/insights.py — the router filter.** In `build()` (line 790 on), after `clearing_cells(...)` and `watch_entries(...)` return and before keys are taken for the delta and the ledger:
   `clearing, screen_a = screen_grade.route(clearing, ROOTS)` and `watch, screen_b = screen_grade.route(watch, ROOTS)`, with `ROOTS = (SB, reports/, ROOT)`. `screen_a + screen_b` go to a new artifact key `screen` and a new section of INSIGHTS.md headed "Screen (SCREEN-grade texture — routes nothing)", printed after section B. Their keys never enter `clearing` or `watch` in the ledger line, so they earn no age and cannot "cross" in the delta.
2. **backtest/insights.py — the ledger schema.** `write_ledger` (line 984) adds `"screen": [keys]` to each line. That is the `grade = SCREEN` of "the ledger schema" in v2.8 section 0.4: a key is SCREEN-grade exactly when it is listed there. (Alternative: a `grade` field per key; it would change the shape of `clearing` from a list of strings to a list of objects and break the readers of the fifteen lines already written.)
3. **backtest/per_market_watch.py — the WATCH page.** Where census clears and hand-offs are routed onto the page, pass the candidate entries through `screen_grade.route` and drop the screened ones, printing their count in the header.
4. **backtest/status_step.py — the pin on every campaign.** Beside the DEV refusal at line 110: `screen_grade.assert_no_screen_routed(insights.json, per_market_watch.json, ROOTS, "the status step")`. A campaign whose INSIGHTS or WATCH page holds a SCREEN cell then fails its closing step.
5. **The writer of a screen artifact** (Wave 1, `organ_screen`): calls `screen_grade.stamp(path)` on every file it writes. This is the only place the grade is set.
6. **backtest/dashboard.py — the map** (line 297 on), when the artifact exists: one row, text in `GLOSSARY_additions.md`.

Order of placement: the module and the test first (six of seven tests pass at once); then items 1 to 4 (the seventh passes); items 5 and 6 with the Wave-1 build.
