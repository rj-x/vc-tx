# D1 section 12.8 — SCREEN-grade enforcement

v2.8 section 12.8: "SCREEN-grade enforcement: `grade = SCREEN` enum, router filter, pin; glossary entries (unit, constituent, episode kinds, ORGAN SCREEN, SCREEN-grade, CLV-split, S1-H15, refusal episode, information-driven unit, surrogate null, unit type); artifact paths and dashboard-map rows." No separate "done when". Section 0.4 says what the three code parts are: "SCREEN-grade is a code property: `grade = SCREEN` in the ledger schema, a router filter, and a pin asserting no SCREEN cell appears in INSIGHTS 'clears' or on the WATCH page (built in Wave 0, §12.8)."

## What SCREEN grade is in v2.8

A grade for the output of a screen: the statistic class of section 0.4 that splits organ fields above and below a trailing median and prices them by permutation. The ORGAN SCREEN (`reports/organ_screen.md|.json`, section 1.6) is the one artifact named. A SCREEN-grade cell is texture. INSIGHTS may list it in "a separate Screen section that routes nothing" (section 1.6); it may not appear among the cells that clear a null, nor on the WATCH page; and the docket's contribution to a sealed read is "SCREEN-grade texture only, stated 'not graded'" (section 10).

## Where it is carried today

Nowhere. `tools/audit/d1_screen_check.py` (output `review/A_fixtures/D1/d1_screen_check.json`):

- No file under `reports/` carries a SCREEN marker, and no `organ_screen` artifact exists (it is a Wave-1 build).
- No Python file under `engine/`, `backtest/`, `scripts/` or `tests/` names the grade.
- The INSIGHTS ledger (`reports/lab/insights_ledger.jsonl`, 15 emissions) has no `grade` field at all. Its lines hold a date, an engine commit and lists of keys.
- The words "SCREEN-grade" occur once in the register and in the docket and plan; not in the backlog, the hypothesis register, `status/ideas.yaml`, INSIGHTS or the dashboard.

The repository has two neighbouring things that are not this. A file-level grade, `grade: DEV`, with a stamp, a scan and a refusal pin (`engine/dev_slice.py:30`, `:181-232`; `tests/test_dev_slice.py`). And a cell-level field called `grade` with values candidate / glint / none in five scoreboard modules (for example `backtest/vol_regime.py:310`), which is a ranking label, not an evidence grade.

## Can anything cite a SCREEN-grade artifact as evidence today?

Nothing does, because nothing carries the grade: 0 violations in 295 INSIGHTS clearing entries, 220 WATCH entries and the WATCH page's own artifact; all twelve source artifacts INSIGHTS names resolve to files and none is SCREEN.

Nothing would stop it either. INSIGHTS builds section A from named collectors (`backtest/insights.py:212` on) and has no notion of a source's grade; a collector added for the organ screen would put its cells among the clears. The register-108 routing sends census clears to the WATCH page by code (`backtest/per_market_watch.py`), again with no grade check. The protection today is that the artifact does not exist.

## What is proposed

Enforcement is code and a test, which this block may not place. Three files under `review/D1/proposed/`:

| file | meant for | what it is |
|---|---|---|
| `engine_screen_grade.py` | `engine/screen_grade.py` (new) | the enum (`GRADES`), the marker (`stamp`, `carries_screen`, on the DEV precedent), the router filter (`route`) and the pin (`assert_no_screen_routed`) |
| `test_screen_grade.py` | `tests/test_screen_grade.py` (new) | seven tests: the enum; stamping each file kind; the filter on planted entries; the pin firing on a planted SCREEN cell in clears, in WATCH and inside the WATCH artifact; the pin on the current reports; every INSIGHTS source resolving to a file; the two modules and the status step calling the filter and the pin |
| `screen_grade_code_change.md` | `backtest/insights.py`, `backtest/per_market_watch.py`, `backtest/status_step.py`, `backtest/dashboard.py` | the call sites, described, not written |

Dry run, read-only, with the proposed module loaded from where it sits: six tests pass; the seventh fails, as it should until the call sites are placed ("backtest/insights.py does not call the SCREEN router filter").

`GLOSSARY_additions.md` holds the eleven glossary entries section 12.8 lists, each written from the docket's own definition. None of the eleven is in `docs/GLOSSARY.md` today. It also holds the dashboard-map row and artifact paths for the ORGAN SCREEN.

## Current violations

None (`review/A_fixtures/D1/d1_screen_check.json`, key `violations`). The result is vacuous in the sense above: there is no SCREEN artifact to misroute. The check is worth re-running at the first ORGAN SCREEN emission.

## Limits

- The filter decides by the source artifact's marker, by a `screen:` key prefix, or by an explicit `grade` on the entry. An entry that names no file would pass; the sixth test exists to catch that.
- "Cited as evidence" in the register or the hypothesis register is prose. The proposed pin does not parse prose; the check here only counts mentions of the artifact's path.
- The `GRADES` tuple proposed (EVIDENCE, SCREEN, TRIAL, DEV) names two grades the code already uses in other forms (`grade: DEV`; trial runs "graded non-evidence" by `backtest/run.py`). Unifying them is not proposed here.
