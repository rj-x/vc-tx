# D1 — Wave 0 of the Exploration Program (v2.8 section 12): the implementer items

Order 02's text: "D1 implementer items (v2.8 §12). §12.1 backlog refresh and citation check; §12.2 per-leg table (no roll columns); §12.4 fire TFs from signal code; §12.5 cash-series checks and the time-of-day spread table (A1 reads it); §12.7 matrix baseline; §12.8 SCREEN-grade enforcement. Number-changing items (§12.3, §12.6 failures, §12.9) are filed into the A8 list, not fixed. Done when: each deliverable named in v2.8 exists or is filed."

Run on 2026-12-30 against the tree at commit 03ab1fa and the store as synced that morning (1M tape to about 11:20Z). Nothing under `engine/`, `backtest/`, `scripts/`, `tests/`, `docs/`, `reports/`, `runs/` or the stores was written. No campaign was started. Where a deliverable belongs in one of those places it is a file under `review/D1/proposed/` whose first line says where it is meant to go.

## Status

"EXISTS" means the deliverable is a finished file. "PROPOSED" means the content is written and waits to be placed by the operator. "FILED" means entered in `review/D1/filed_for_A8.md`.

| item | deliverable | status | result |
|---|---|---|---|
| §12.1 | citation check; refreshed backlog rows; DATA.md series map | check EXISTS at `review/D1/citation_check.md`; text PROPOSED at `proposed/backlog_status_refresh.md`, `proposed/DATA_md_additions.md`, `proposed/EXPLORATION_PROGRAM_errata.md` | 295 citations checked for existence. One number dangles (register 71), cited in four places. Four docket statements do not match the register. Eighteen backlog rows are stale or mismatched |
| §12.2 | per-leg table, no roll columns | EXISTS at `review/D1/per_leg_table.md` and `review/A_fixtures/D1/d1_per_leg_table.csv` | eight series; the three away futures have 11 pre-lockbox sessions, not 16; the nightly pause follows New York time; cash CFD volume is no longer a fixed multiple of the future's |
| §12.3 | `store.py` New York fix | FILED (F1) — nothing to fix | already in the code since 2026-08-13; the 15M and 1M assertions pass read-only; a standing test is PROPOSED at `proposed/test_store_ny_session.py` |
| §12.4 | fire timeframes from signal code | EXISTS at `review/D1/fire_tfs.md` | S0-H6 and S0-H20 fire at a 1M close, so neither contingency of §1.4 applies. S0-H15 has no unit timeframe and no composition rule for §6.1 to build on |
| §12.5 | cash-series checks; time-of-day spread table | EXISTS at `review/D1/cash_series_checks.md`, `review/D1/spread_time_of_day.md` and CSVs under `review/A_fixtures/D1/` | cash 1M covers the futures span; bid and ask exist for every minute; the join loses 3 and 2 cash-hours minutes on the two European pairs, none on the US pairs. Spread table agrees with A1 on the futures; the cash CFDs changed on 2026-12-15 |
| §12.6 | five pins | FILED (F2) | composed-vs-native 15M equality FAILS on 80 units across all eight series; the register-136 truncation pin passes; four pins cannot run before Wave 1 builds |
| §12.7 | matrix baseline | number EXISTS at `review/D1/matrix_baseline.md`; persistence PROPOSED at `proposed/WAVE_BASELINE_matrix.md` | proposed `WAVE_BASELINE_matrix` = 6,336 defined cells; beside it 4,091 populated and 2,994 measurable |
| §12.8 | SCREEN-grade enforcement; glossary entries; map row | findings EXIST at `review/D1/screen_grade.md`; module, test, call sites and glossary PROPOSED at `proposed/engine_screen_grade.py`, `proposed/test_screen_grade.py`, `proposed/screen_grade_code_change.md`, `proposed/GLOSSARY_additions.md` | the grade is carried nowhere today; 0 violations, because no SCREEN artifact exists; nothing would stop one being routed |
| §12.9 | register proposal, day-matched joint permutation | FILED (F3) | nothing built; sites it could move are listed |
| §12.10 | thin-tape probe evening | not in this block — the operator's | — |
| §12.11 | values deferred to registration | not in this block — deferred by design | left |
| §12.12 | feed-skew probe | not in this block — optional | not run |
| §12.13 | volume provenance | not in this block — the operator's | two findings below bear on it |

## Data-integrity questions, answered first

Three classes were asked about by name.

- **A reader field using future information.** None found. Every firing condition is evaluated at a 1M close on closed bars; the 15M context it may read is closed at or before that instant (`engine/pipeline.py:181-200`). The register-136 truncation pin passes on this week's sample.
- **A store row differing from the feed.** None found on the rows opened: clean rows equal raw rows on four units checked. What was found is the feed disagreeing with itself. The minute and quarter products carry different volume, or a different open, on 80 fifteen-minute units (16 on the futures). That fails the §12.6 composed-vs-native pin and is filed as F2.
- **Lockbox or unspent sealed bars entering an aggregate.** None found in what this block read. The store holds no bar in an unspent sealed window. Every aggregate this block computed excludes the lockbox span.

Two findings are not in those classes but change what the cash series can be used for:

1. **All four cash CFDs changed at 2026-12-15 02:00Z.** Until that hour every 1M volume was a multiple of 4 (3 on `us30`), seven isolated hours apart, and each series quoted two spread values inside one clock band, alternating minute to minute. From that hour the multiple is gone and one of the two spread values is gone. Nothing in `DATA.md` or the register records it.
2. **Cash CFD volume is not "futures volume ×4".** The ratio of cash to futures volume in cash hours fell through the autumn on every pair (`uk100`: 4.2 in September, 1.3 in December). §4d builds volume nodes on the cash series, and §12.13 asks what the volume counts.

## §12.1 — citation check and backlog refresh

Deliverable in v2.8: "Backlog refresh through the latest register; re-verify every register citation in this docket ...; map docket tags to backlog statuses; add backlog rows; update DATA.md's registry with the away-futures rows and the series map."

`review/D1/citation_check.md` has the full list. In short:

- **Dangling.** The register has no entry 71. The docket cites it three times (§3a, §8, §12.1) and the backlog once, for the sequel census. Four register entries and the parameter registry cite it too. The backlog's own note that "nothing cites 71" is wrong.
- **The worst mismatch.** The docket gates S1-H15 on "H15 parameter ratification" and says the backlog has the parameters flagged. Register 57 ratified them on 2026-08-22, and the backlog's hypothesis row says so. Two rows of the backlog's Exploration Program table repeat the docket and contradict that row. The gate appears to have been met before the docket was filed.
- **Other docket mismatches.** The series map names `ustech100`; the slug has been `nas100` since register 40. `DATA.md`'s registry already has the away futures. The register-131 passage puts the entry at "the 13:56 open"; register 131 says the fill bar opens 13:55.
- **Stale backlog rows.** The December docket still reads "awaiting sign-off" (signed and spent, register 155). The R-OP2 clock reads 2 of 6 (3 of 6 since register 156). Two organ rows describe organs #2, #4 and #5 as unbuilt (built 2026-08-31). The baseline cadence row and the v0 recipe row still await ratifications that were given. The co-fire re-read is listed as ordered (executed 2026-08-28). Q-BEVOL omits its amendment (register 147). Four Found rows of 2026-12-27/28 were resolved since and still read as open.
- **Docket tags against backlog statuses.** Every item of the docket's closure table has a backlog row. No row is missing.
- **Four rows** I could not settle from the register and left flagged.

Proposed text for every affected row is in `proposed/backlog_status_refresh.md`. The docket errata are in `proposed/EXPLORATION_PROGRAM_errata.md`, for the operator or reviewer. The DATA.md series map and per-leg table are in `proposed/DATA_md_additions.md`.

## §12.2 — per-leg table

Deliverable: "Per-leg table: roll timestamps/steps (...), nightly pause, volume type, usable 1M range, tick, cash-hours spread, median ATR15." Roll columns are D2's and are left out; D2's `roll_scheduled` and `roll_detected` are appended as a separate table labelled "D2 columns", copied from `review/A_fixtures/D2/roll_table.csv`.

The table is in `review/D1/per_leg_table.md` for all eight series. Points a reader would not guess:

- **Usable 1M range.** `uk100fut` from 2026-07-12; the three away futures from 2026-07-19. Native sessions before the lockbox boundary: 16 and 11. The docket's §0.5 gives 16 for all.
- **Nightly pause.** One main pause per night, 60 to 65 minutes, starting at 17:00 New York on every series, European ones included. In UTC it is 20:59→22:00–22:05 until 2026-10-29 and 21:59→23:00–23:05 from 2026-11-02. The two European futures have a further 15-minute gap at 16:15 New York, and `ger40fut` one at 23:59→00:15 UTC every night.
- **Tick.** The repository records a tick for `uk100fut` (0.5) and `uk100` (0.1) only. The stored mid prices step by 0.1 on all eight. The table says so; it does not supply exchange ticks.
- **Cash-hours spread.** One value per future: 1.3, 1.5, 1.8, 2.6. As a share of the median cash-hours ATR15: 8.8%, 3.6%, 2.5%, 3.1%.
- **Median ATR15, cash hours.** 14.8, 41.2, 71.6, 84.8 points.
- **Volume type.** Futures: contract counts, quantum 1, no zero-volume minute in cash hours, as `DATA.md` says. Cash CFDs: see finding 2 above; the verdict is §12.13's.

## §12.3 — the New York fix (filed, F1)

It landed on 2026-08-13 (`scripts/store.py:76-84`, `:108-114`). Read-only, the store's cash-hours flag on the four US series equals 09:30–16:00 New York on every bar of both 15M windows and of the 1M week: 0 mismatches. The volume step at 09:30 New York confirms it without using the flag. No number changes. Two residues are noted in the filing for A4's clock fixtures, neither verified: the 4h bars' London anchor, and the founding engine's London-time session functions.

## §12.4 — fire timeframes

Deliverable: "Fire TFs of S0-H6 and S0-H20 from signal code (contingency in §1.4); H15's unit TF and composition rule."

`review/D1/fire_tfs.md` gives every signal row with file and line.

- All 19 conditions in the signal module fire at a 1M close. Of those, S0-H6 and S0-H12 read one 15M quantity, the 15M ATR, for a proximity band.
- S0-H5 fires at a 15M close. S0-H9 and S1-H9 fire at the close of a 5M or coarser ladder bar. S0-H16 fires once a session at a 1M close. S0-H8 is a copy of S0-H2.
- **S0-H6: 1M. S0-H20: 1M.** The docket's belief and inference hold. Customers (c) and (d) keep their rolling views.
- **S0-H15 has no unit timeframe above 1M and no composition rule.** §6.1 defines S1-H15's reclaim in "units of H15's registered TF". There is none. The registration must name the unit.
- About 6% of S0-H6 and S0-H20 fires close on a 15M boundary (31 and 39 at :45), so the case the ":45-fire anchor pin" is written for occurs.
- S0-H15 has no fire on any leg in the conditioning matrix's row file.

## §12.5 — cash-series checks and the spread table

Deliverable: "Cash series checks: 1M coverage per pair (fallback: cash 15M); bid/ask availability per cash leg (for §6); exact-`open_ts` join behaviour." The plan adds the time-of-day spread table.

**Coverage and join** (`review/D1/cash_series_checks.md`). Each cash series starts before its future and ends with it. Over the common span, inside the store's cash hours, the pairs match on all but 3 minutes (`uk100`), 2 minutes (`ger40`) and 0 minutes (both US pairs). §4a's pin (i), "cash 1M coverage equals the futures span per pair", is met to those five minutes; the 15M fallback is not needed. Outside cash hours the `ger40` pair differs on about 3,100 minutes, mostly minutes the cash CFD prints inside the future's short nightly gaps; that does not touch cash-hours interaction. No series has a duplicate stamp.

**Bid and ask.** Every cash leg has a 1M bid and a 1M ask row for every mid minute; the ask close is never below the bid close; mid equals their average. §6.1's `BREACH_SIDE` on cash bid/ask is available on all four legs. One caution: on `nas100` in cash hours the quoted width alternated between 0.9 and 1.8 from minute to minute until 2026-12-14, so a breach judged on bid or ask carries that flicker.

**Spread table** (`review/D1/spread_time_of_day.md`; `d1_spread_time_of_day.csv` has one row per series and native half-hour with median, p95 and share of bars).

- It agrees with A1's finding 3 on the four futures: three values each, set by clock band, the lowest in cash hours. It does not contradict A1.
- It adds which clock. On the two European futures the bands are exact functions of London time. On the two US futures the cash band follows New York time, and the morning band starts at 07:00 London: in the week of 2026-10-25, when the two clocks were an hour closer, it started at 03:00 New York instead of 02:00.
- It adds the cash CFDs, which A1 did not cover. They are not three-valued. Until 2026-12-15 each had a band in which two values alternated: `nas100` in cash hours, the other three overnight. Median and p95 differ in those half-hours for that reason.
- Outside cash hours a position on a future pays 1.2 to 4.7 times the cash-hours spread, as A1 said; the half-hour table gives the multiple for any entry or exit time.

## §12.6 — pins (filed, F2)

One of the five pins can run today: composed-vs-native 15M equality. It fails on every series, on 80 units in all; 16 are on the futures. Three feed episodes account for the volume differences and six units for the open differences. The standing truncation pin of register 136 passes. The other pins need Wave-1 objects that do not exist. Only the failing pin is filed as a fix; the filing gives the two forms a fix can take and what each moves.

## §12.7 — matrix baseline

Deliverable: "Matrix baseline restated from the latest emission; `WAVE_BASELINE_*` persisted."

`review/D1/matrix_baseline.md`. The docket says the baseline counts "defined" cells; the emission prints populated ones. Both are given, with the measurable count:

| | defined | populated | measurable (n ≥ 10) |
|---|---|---|---|
| per leg | 1,584 | 999 to 1,033 | 727 to 772 |
| four legs | 6,336 | 4,091 | 2,994 |

The proposed baseline is 6,336 (22 signal rows × 2 windows × 36 state values × 4 legs). Every populated cell reproduces from the matrix's row file. It is not persisted: the home named by the adjudication is the parameter registry, which this block may not edit.

## §12.8 — SCREEN-grade enforcement

Deliverable: "`grade = SCREEN` enum, router filter, pin; glossary entries (...); artifact paths and dashboard-map rows."

`review/D1/screen_grade.md`. SCREEN grade is the docket's label for a screen's output: texture that may be printed but routes nothing. Today no file, no ledger line and no code carries it. Nothing cites a SCREEN artifact as evidence, because none exists; nothing in INSIGHTS or the WATCH page would refuse one. The proposed module follows the DEV-grade precedent. Of the proposed test's seven cases, six pass against the proposed module and today's reports; the seventh fails until the call sites are placed, by design. The eleven glossary entries the item lists are drafted; none is in the glossary now.

## §12.9 — day-matched joint permutation (filed, F3)

A registration, not a build. As a column printed beside the per-leg nulls it moves nothing. If ruled to be the test, it changes which cells count as clearing on 3 of 4 legs in seven modules; the filing lists them.

## Limits

- **Citation claims.** Existence is checked for every citation. Content was read for every docket citation and about 45 backlog citations; the rest rest on a title match. Four backlog rows are flagged unsettled.
- **Documented timeframes.** Compared for the rows the docket depends on and for lines of the hypothesis register that state a timeframe. Not every row's full text.
- **Tick.** Not established for six of eight series; the repository does not hold it.
- **Volume type of the cash CFDs.** Described, not explained. The cause of the 2026-12-15 change is unknown.
- **Raw against clean.** Compared on four 15M units only. The store was not diffed against the raw files as a whole.
- **Latest emission.** The matrix was read from the tracked `reports/scoreboard/`. The promoted run under `runs/` was not opened, by instruction. A production campaign was halted on 2026-12-30 (register 161), so the tape in the reports ends 2026-12-24 while the store runs to 2026-12-30; the per-leg and spread tables are on the newer tape.
- **Pins not run.** Derived-table keying, derived-unit truncation fixtures, the :45 anchor pin and the superseded-swing fixture need Wave-1 code.
- **The SCREEN check is vacuous today.** It finds no violation because no SCREEN artifact exists.
- **Proposed tests.** `test_screen_grade.py` was run in a scratch directory with the proposed module loaded by path. `test_store_ny_session.py` was not run as a test; the same comparison was run in `tools/audit/d1_store_tables.py`.
- **Median ATR15** is computed in this block's script on the engine's formula, over the usable 1M range excluding the lockbox span. It is not an emitted number.
- `tests/fixtures/A0/conditioning_matrix_rows.csv.gz` is an earlier emission than the row file on disk and was not used for the baseline.

## Files

Write-up and deliverables, `review/D1/`: `D1_wave0.md`, `citation_check.md`, `per_leg_table.md`, `fire_tfs.md`, `cash_series_checks.md`, `spread_time_of_day.md`, `matrix_baseline.md`, `screen_grade.md`, `filed_for_A8.md`.

Proposed, `review/D1/proposed/`, each with its destination on the first line:

| file | meant for |
|---|---|
| `backlog_status_refresh.md` | `docs/backlog_status.md` |
| `EXPLORATION_PROGRAM_errata.md` | an amendment note in `docs/EXPLORATION_PROGRAM.md`, by the operator or reviewer |
| `DATA_md_additions.md` | `DATA.md` |
| `GLOSSARY_additions.md` | `docs/GLOSSARY.md`; the dashboard map and `docs/ARTIFACT_GRAPH.yaml` at the Wave-1 build |
| `WAVE_BASELINE_matrix.md` | `scripts/param_registry.py` |
| `engine_screen_grade.py` | `engine/screen_grade.py` |
| `test_screen_grade.py` | `tests/test_screen_grade.py` |
| `screen_grade_code_change.md` | `backtest/insights.py`, `per_market_watch.py`, `status_step.py`, `dashboard.py` |
| `test_store_ny_session.py` | `tests/test_store_ny_session.py` |

Data, `review/A_fixtures/D1/`: 25 CSV and JSON files, listed with hashes in `MANIFEST.json`.

Scripts, `tools/audit/`: `d1_store_tables.py`, `d1_citations.py`, `d1_matrix_baseline.py`, `d1_pins.py`, `d1_screen_check.py`, `d1_render.py`.

## To re-run

```
cd /Users/r.john/git/vc-tx2
export PYTHONDONTWRITEBYTECODE=1
venv/bin/python tools/audit/d1_store_tables.py     # §12.2, §12.3, §12.5 data (about a minute)
venv/bin/python tools/audit/d1_citations.py        # §12.1
venv/bin/python tools/audit/d1_matrix_baseline.py  # §12.7
venv/bin/python tools/audit/d1_pins.py             # §12.6 composed-vs-native, fire minutes
venv/bin/python tools/audit/d1_screen_check.py     # §12.8
venv/bin/python tools/audit/d1_render.py           # the three generated markdown tables
venv/bin/python -m pytest -q -p no:cacheprovider tests/test_lookahead_truncation.py tests/test_invariant_pins.py tests/test_conditioning_matrix_rows.py
```

None of these opens the journal through `backtest.journal_io`; `reports/lab/journal_reads.json` was not touched.
