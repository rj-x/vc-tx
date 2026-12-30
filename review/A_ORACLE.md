# A6 — Oracle and synthetic tape: dev-slice stage

Stream A brief A6 (docs/PROGRAMME_PLAN.md). Audit only: nothing in the engine is changed and nothing is registered here.
Scripts: `tools/oracle/`. Fixtures: `review/A_fixtures/A6/`. Tapes: `runs/oracle_tapes/<name>/` (not committed; hashes in `tapes.json`).
Stage covered: the tapes, the plant, and the oracle on the **dev slice**. The production-scale runs are not started; section 7 holds the commands.
Store read: `clean_finsa/` with last 1M bar 2026-12-30 11:20Z (us30fut). Engine source tree hash of every oracle run: `88c875eb22…`.

**The dev slice is one leg (us30fut), two scored weeks (2026-09-01 to 2026-09-14), five random-book seeds and ten null seeds.** Its counts are small and its percentiles coarse. Section 1.3 says what it can and cannot establish.

## 1. The answer

### 1.1 Counts

Each entry is **measurable cells / clearing cells**. "real" is the identity control: the real prices passed through this brief's tape writer and `--tape-dir`; it reproduces the existing real-tape dev run exactly (section 3). Null types are defined in section 5; the full table (28 types, 8 runs) is `counts.json`.

| null type | read against | real | (a) walk | (b) planted 0.25 | (b) planted 1.0 | (c1) sign-flipped | (c2) reversed | expected on the walk: nominal 5% / at ten null seeds 12% |
|---|---|---|---|---|---|---|---|---|
| WATCH cell, win rate | best-of-field selection null | 37 / 4 | 33 / 1 | 32 / 2 | 31 / 0 | 36 / 4 | 29 / 5 | 1 field: 0.05 / 0.12 fields with any clear; observed 1 of 1 |
| WATCH cell, median | best-of-field selection null | 37 / 4 | 33 / 2 | 32 / 2 | 31 / 0 | 36 / 4 | 29 / 6 | 1 field: 0.05 / 0.12; observed 1 of 1 |
| signal census, floor band | maximum of the random-book members | 14 / 4 | 15 / 10 | 15 / 10 | 14 / 8 | 14 / 5 | 14 / 9 | 3.8 if each signal were a random book of its own size; 2.5 at 1 in 6 |
| signal census, selection | signal-label selection null | 4 / 3 | 10 / 0 | 10 / 1 | 8 / 1 | 5 / 3 | 9 / 3 | 1 field: 0.05 / 0.12; observed 0 of 1 |
| event-clock cell | own permutation p95 and gap ≥ 10pp | 56 / 13 | 36 / 3 | 34 / 5 | 41 / 14 | 55 / 13 | 35 / 5 | 1.8 [0–5] / 4.3 [1–8] |
| event-clock field count | field null p95 | 1 / 1 | 1 / 1 | 1 / 0 | 1 / 1 | 1 / 1 | 1 / 0 | 0.05 / 0.12 |
| volatility gate | own permutation p95 | 7 / 4 | 7 / 0 | 7 / 0 | 7 / 1 | 8 / 3 | 7 / 1 | 0.35 [0–2] / 0.8 [0–3] |
| H6 split | own permutation p95 and split ≥ 10pp | 17 / 1 | 3 / 0 | 3 / 1 | 2 / 0 | 17 / 1 | 18 / 3 | 0.15 / 0.4 |
| zone anatomy cell | two-sided in/out permutation p95 | 11 / 7 | 0 / 0 | 0 / 0 | 0 / 0 | 11 / 7 | 22 / 14 | not measurable on the walk |
| narrative survey cell | extremity / consistency rule | 90 / 4 | 72 / 0 | 74 / 0 | 71 / 1 | 94 / 1 | 79 / 2 | no single rate |
| journal survey candidate | floor band and session floors | 79 / 1 | 56 / 5 | 51 / 5 | 52 / 5 | 82 / 0 | 59 / 5 | no single rate |
| journal survey concentration | field null p95 | 1 / 0 | 1 / 0 | 1 / 1 | 1 / 0 | 1 / 0 | 1 / 1 | 0.05 / 0.12 |
| capture study field, gate | field null p95; gate rule | 2 / 0 | 2 / 0 | 2 / 0 | 2 / 0 | 2 / 0 | 2 / 0 | 0.05 / 0.12 per field |
| scalp risk grid | random-book member band | 18 / 3 | 18 / 0 | 18 / 0 | 18 / 1 | 18 / 10 | 18 / 8 | 3 at 1 in 6 |
| trade forensics separator | own permutation p95 and split ≥ 10pp | 2040 / 174 | 1635 / 110 | 1522 / 128 | 1483 / 85 | 1997 / 171 | 1412 / 124 | 82 [65–99] / 196 [171–222], both upper bounds |
| **INSIGHTS page, clearing entries** | all of the above that the page lists | **37** | **13** | **19** | **29** | **39** | **38** | — |

Brackets are central 95% binomial intervals. The 12% figure is the measured size of "above `numpy.percentile(ten null draws, 95)`" (finding 4). It is an upper bound where the rule also demands a minimum gap.

### 1.2 One sentence each

- **Base rate (a).** On a driftless random walk the per-cell permutation nulls behave (event-clock 3 of 36, volatility gate 0 of 7, forensics 110 of 1,635, all inside what ten null seeds allow), but three readings clear on it for reasons that are not in the tape: the signal census against its random-book band (10 of 15 measurable signals), the scalp arms on the WATCH page (the one measurable scalp cell clears both statistics), and the held-through-news tag (R-NOTRAIL, +38pp against a null of 13.4).
- **Detection (b).** The primary plant (0.25 × ATR over 5 bars after each S0-H1 fire) was **not detected**: S0-H1's census reading rose from 17.2% to 23.3% and stayed under its selection null (28.5); the larger pre-recorded point (1.0 × ATR) **was detected** (75.0% against 31.2), and at that size 11 further event-clock cells, 4 further scalp-ladder hand-offs and one volatility gate cleared that the plant was not aimed at.
- **Symmetry (c).** Under an exact mirror of the tape (linear reflection) every one of 3,342 fires and 7,759 trades reappears with the opposite direction and the same exit, so the engine is long/short symmetric apart from one short-only signal (S0-H5); the log reflection the order names breaks 548 fires because one signal family uses a fixed 4-point price grid; and the time-reversed tape produces as many clearing entries as the real tape (38 against 37), with the same three census signals and the same scalp cells clearing.

### 1.3 What the dev stage can and cannot establish

It can establish:

- that every module runs on every synthetic tape (it does: 40 of 40 modules, all pins pass, on all seven tapes);
- row-level mirroring under sign flip, which does not depend on sample size;
- clears that arise from a construction and not from chance, where the same cell clears on every tape that makes it measurable (findings 1 to 3);
- that an effect of a stated size is or is not seen by one named reading on this slice.

It cannot establish:

- **a false-clear rate.** With ten null seeds the "95th percentile" is an interpolation between the two largest of ten draws; a cell with no effect exceeds it 12% of the time, not 5%. Most null types have 1 to 36 measurable cells here.
- **anything about selection nulls beyond one field.** One leg and one window give one field per page. "5% of fields" is a statement about 8 or more fields.
- **anything about cross-leg rules.** A ≥ 3-of-4-legs candidate cannot form on one leg; the anatomy claims, the event-clock candidates and the H6 candidates are all empty by construction.
- **power.** Two plant sizes on 29 fires are two points. No H1 arm reaches a measurable WATCH cell in a fortnight, so arm-level detection is unread.
- **the random-book bands at their registered size.** The dev slice uses 5 books; the scalp-grid count moved from 3 to 10 of 18 between two tapes whose journals are exact mirrors (finding 7).

The production-scale runs are needed for the realised false-clear rate (four legs, the full tape, 100 null seeds, 20 books), for the cross-leg rules, and for power on a plant across several hundred fires.

## 2. The tapes

Generator: `tools/oracle/make_tapes.py`, seed **20270106** (printed on every run). Each tape directory holds 40 files: the five timeframe files (1min, 15min, 1h, 4h, 1d) of the four futures legs and of their cash twins. Only open, high, low, close and the derived `extreme` flag change. Every other column is copied from the real file as text. `extreme` is recomputed with `scripts/store.py`'s own rule on the tape's closes.

**Which files the campaign reads.** The engine builds its 15min, 1h and other bars by aggregating 1M bars (`backtest/loop.py: build_bars`). Coarser files are read directly by a few modules: `vol_regime` (15min), `zone_census`, `zone_census_v3`, `zone_anatomy` and `dwell_census` (1d, 4h), `stress_organ` (1h of gold, eurusd, us500). The dev run's traces show us30fut 1min, 15min, 4h and 1d being read, never us30fut 1h and never a cash twin. The tapes replace all five files anyway, for the production runs.

**How the store's timeframes relate** (measured on the real files): a 15min and a 1h bar equal the aggregate of the 1M bars of their UTC bin; a 1d bar equals the 1M bars from 22:00 UTC of the previous day to 22:00 UTC, on every leg; a 4h bar is built by the store from 1h bars. The tapes follow the same rules: wherever a finer file has bars, the coarser bar is their aggregate (15min from 1min, 1h from 15min, 4h and 1d from 1h). History older than the finer feed is built at the coarser timeframe and shifted in log price so the level is continuous into the aggregated stretch.

| tape | construction |
|---|---|
| `walk` | Per futures leg, independent legs. Each bar moves open to close by σ × z, z standard normal, σ the real tape's root-mean-square 1M log return over that London date (`ldate`), counting only returns between consecutive minutes; z is rescaled within the date so the match is exact. No drift. A bar that follows a time gap opens at the previous close times the **real** gap step, so pauses, weekends and contract rolls stay where the calendar has them. Wicks are exponential draws scaled so each date's mean (high − low)/close equals the real one. Daily-only history uses a centred 21-bar volatility. Cash twin: synthetic future minus the real future-minus-cash difference, field by field. |
| `walk_planted`, `walk_planted_x1` | The same walk, same seed, plus the plant of section 4 on us30fut 1M bars; all timeframes and the us30 cash twin re-derived. The other three legs are byte-identical to `walk`. |
| `signflip` | p′ = K² / p on every file as it stands; highs and lows swap. K per pair = median real 1M close of the future (us30fut 52,228.6). |
| `reversed` | The order of bar returns is reversed **inside each provider day** (22:00 to 22:00 UTC), signs kept: the day's log-price path is point-reflected about its midpoint, so bar j takes real bar n+1−j with open′ = A/close, close′ = A/open, high′ = A/low, low′ = A/high, A = (previous day's real close) × (this day's real close). Clock, calendar, volume and spread do not move. |
| `signflip_linear` (diagnostic, not in the order) | p′ = 2K − p, K a multiple of 4 points (us30fut 52,228). Point distances and a 4-point price grid map onto themselves. |
| `identity` (control) | Real prices through the same writer. |

**Why reversal inside the provider day and not of the whole tape.** The timeframes have different history spans and the clock stays fixed, so a whole-tape reversal cannot be made consistent across files. The provider day is the window of the store's daily bar: each day starts and ends on the real level, the days chain without a seam, daily opens equal the previous real close on 99.8% of bars, and each day's volatility stays on its own date. The real opening gap of a day reappears at that day's end, inside the same pause.

### Validation

`tapes.json` holds per-file sha256, row counts and these numbers for every leg; `walk_session_vol_<leg>.csv` holds the per-session table.

| walk, 1M | sessions | synthetic / real volatility per session: min, median, max | synthetic / real mean range: min, median, max | lag-1 autocorrelation, synthetic (2σ band) | real |
|---|---|---|---|---|---|
| uk100fut | 143 | 0.995, 1.000, 1.040 | 0.982, 1.000, 1.007 | +0.0009 (±0.0050) | −0.0031 |
| ger40fut | 139 (137 matched) | 0.992, 1.000, 1.009 | 0.991, 1.000, 1.005 | +0.0049 (±0.0051) | +0.0051 |
| nas100fut | 141 | 0.999, 1.000, 1.002 | 0.999, 1.000, 1.001 | −0.0013 (±0.0050) | −0.0006 |
| us30fut | 141 | 0.999, 1.000, 1.001 | 0.998, 1.000, 1.001 | +0.0029 (±0.0050) | +0.0078 |

Departures from 1.000 are the 0.1-point price rounding on thin Sunday sessions. Two ger40fut dates have fewer than five consecutive-minute returns and take the previous date's volatility. us30fut in the scored fortnight: every session's ratio is between 0.9998 and 1.0010.

- **Consistency**, all walk and reversed files: every coarse bar that has finer bars equals their aggregate exactly (us30fut: 10,617 of 10,617 15min bars, 8,054 of 8,054 1h, 3,647 of 3,647 4h, 611 of 611 1d). Every bar is a legal bar. Cash basis at 1M closes equals the real basis to 0.0 points.
- **Sign flip**: ln p′ + ln p = 2 ln K to within 1 × 10⁻⁶ on us30fut (half a tick).
- **Reversed**: each provider day's 1M open-to-close returns are the real ones in reverse order to within one tick (2.1 × 10⁻⁶ in log on us30fut).
- **Identity**: all 40 files parse equal to the real files.
- Each run's manifest records the hashes of the files it laid; all equal `tapes.json`.

## 3. The runs

Command for each: `venv/bin/python -m backtest.run dev --tape-dir runs/oracle_tapes/<name> --label <label> --wait`. Details in `runs.json`.

| label | tape | run id | state |
|---|---|---|---|
| `oracle-walk-dev` | walk | `20261230T162033Z-90ee2c3` | COMPLETE |
| `oracle-planted-dev` | walk_planted (X = 0.25) | `20261230T170410Z-30c2b17` | COMPLETE |
| `oracle-planted-x1-dev` | walk_planted_x1 (X = 1.0) | `20261230T175121Z-3f8a313` | COMPLETE |
| `oracle-signflip-dev` | signflip | `20261230T181012Z-9516a14` | COMPLETE |
| `oracle-reversed-dev` | reversed | `20261230T181417Z-e9cb1cc` | COMPLETE |
| `oracle-identity-dev` | identity (control) | `20261230T181820Z-7cea916` | COMPLETE |
| `oracle-signflip-linear-dev` | signflip_linear (diagnostic) | `20261230T183334Z-702ea21` | COMPLETE |
| (none) | the store itself | `20261230T110537Z-2ef14d2` | COMPLETE; the real-tape reference found on disk |

No module failed on any tape. Every run: 40 of 40 modules done, graph check, no-foreign-reads and tape-cutoff pins pass, tree recorded UNCOMMITTED (this brief's own files under `tools/` and `review/`).

**The control.** The reference run predates five commits and a store sync. The identity run, on the current tree and store, reproduces it: 3,342 of 3,342 fires and 7,759 of 7,759 journal rows on the same bars with the same direction, and every count in `counts.json` equal (`identity_vs_reference.json`). The "real" column above is therefore both.

## 4. The plant, as recorded before the run

`PLANT.json`, written by `tools/oracle/register_plant.py`, which refuses to overwrite an entry. Both entries were written at **2026-12-30 17:02:39Z and 17:02:40Z**; the first planted run started at 17:04:15Z, the second at 17:51:26Z. Neither size was changed afterwards.

| | primary (`plant`) | power-curve point (`plant_power_point`) |
|---|---|---|
| leg, signal | us30fut, S0-H1 | same |
| arm named | R-H1-KNIFE (enters at the next 1M open; the plant sits on the signal's fires, so every arm trading S0-H1 is exposed) | same |
| X | 0.25 × ATR(15min) at the fire, mean 14.4 points | 1.0 × ATR, mean 57.8 points |
| N | 5 one-minute bars, starting with the entry bar; the entry bar's open is not moved | same |
| fires | all 29 S0-H1 fires of the walk run's ledger, 2026-09-01 to 09-14 | same |
| direction | the fire's own | same |

Recorded expectation, primary: S0-H1's census reading (net reach of 0.5 × ATR within 5 bars) rises from 17.2% to roughly 30–45% and passes the census selection null, "likely, not certain"; no WATCH cell moves; R-H1-DELAY10, which enters after the plant is complete, gains nothing; nothing else newly clears except signals that co-fire. Recorded expectation, power point: census reading above 80% and selection percentile 100; R-H1-KNIFE's win rate rises visibly; a WATCH cell may clear; nothing unrelated clears.

### Result (`plant_detection_x0.25.json`, `plant_detection_x1.0.json`)

| reading | walk | planted 0.25 | planted 1.0 |
|---|---|---|---|
| S0-H1 fires (of the 29 planted, still fires) | 29 | 30 (29) | 32 (29) |
| S0-H1 census net reach; selection null p95; selection percentile | 17.2%; 24.1; 20 | 23.3%; 28.5; 80 | 75.0%; 31.2; 100 |
| S0-H1 passes the selection null | no | **no** | **yes** |
| R-H1-KNIFE rows, mean points, win rate | 24, +18.9, 0.46 | 25, +27.3, 0.48 | 21, +63.5, 0.62 |
| R-H1-OWNCURVE rows, mean points | 11, +27.7 | 11, +27.0 | 11, +62.6 |
| R-H1-DELAY3 rows, mean points | 20, +3.9 | 20, +10.5 | 20, +19.7 |
| R-H1-DELAY10 (control) rows, mean points | 19, −24.8 | 20, −23.4 | 21, −15.7 |
| measurable H1 cells on the WATCH page | 0 | 0 | 0 |

- **Primary: not detected.** The census reading moved in the planted direction by 6 points, less than the 13 to 28 the recorded expectation named. The expectation was too high.
- **Power point: detected** by the census selection null, as expected. The arms that enter on the entry bar gained about +45 points per trade (57.8 planted); the control gained 9.
- **Arm-level detection could not be read.** No H1 arm has ten distinct paths in one session × slot in a fortnight, so no H1 cell exists on the WATCH page of any of the three runs.
- **What else cleared at 0.25.** S0-H17 passed the census selection null (30.8% against 28.5, n = 26) where S0-H1 itself did not. S0-H17 is a composite that follows S0-H1: all 26 of its fires on the walk fall within five minutes after an S0-H1 fire. That is the leakage by co-firing the record anticipated, but the plant was "found" on the follower and not on the planted signal. Also new: one WATCH cell (R-NOTRAIL × ny_only, both statistics), one H6 split, four event-clock cells (two of the walk's three no longer clear), two scalp-ladder hand-offs, the journal-survey concentration field. None can be tied to the plant on this sample.
- **What else cleared at 1.0.** Event-clock cells 3 → 14 (nine close-window cells, three held-through cells and two news-window cells, across six arms), scalp-ladder hand-offs 1 → 5 of 6, one volatility gate (R-NOTRAIL), one scalp-grid cell, one narrative-survey cell. The scalp arms trade S0-H6, which was not planted. PLAUSIBLE reading: the planted fires sit where the real volume column is high, so trades tagged by clock window contain a planted share that differs in and out of the window; a real effect on one signal then prints as clock-window and ladder clears under other mechanism names. Not verified.

## 5. Null types and what a clear is

`tools/oracle/count_clears.py: count(run_dir)` returns, per null type, the cells defined, measurable and clearing, with the clearing cells named. It reads the pristine artifacts under `<run>/_run/ckpt/reports/`. The definitions follow `backtest/insights.py: clearing_cells` and the emitting modules.

| null type | artifact | measurable | clear |
|---|---|---|---|
| `watch_win`, `watch_median` | `per_market_watch.json` markets.cells | cell with ≥ 10 distinct paths, not tail-carried | cell's win rate / median above the 95th percentile of the best fake cell under label shuffles |
| `census_floor` | `bar_persistence.json` matched | signal with n ≥ 25 | net reach above the maximum of the floor book's members (5 on the dev slice) |
| `census_selection` | `per_market_watch.json` census_watch | floor-clearing signal with n ≥ 25 | net reach above the signal-label selection null p95 |
| `event_cell`, `event_field` | `event_clock.json` | both sides ≥ 10 rows | abs(hit-rate gap) ≥ 10pp and above its null p95; field: count of qualifying cells above its null p95 |
| `vol_gate` | `vol_regime.json` gates | top and rest buckets ≥ 10 distinct paths | median gap above its null p95 |
| `h6_split`, `h6_field` | `h6_refinement.json` | both sides ≥ 10 | abs(split) ≥ 10pp and above its null p95 |
| `anatomy_cell`, `anatomy_selection` | `zone_anatomy.json`, WATCH anatomy rows | cell flagged measurable | shift beyond the two-sided permutation p95; above the leg's whole-field selection null |
| `narrative_cell`, `narrative_field` | `narrative_survey.json` | n ≥ 15 (the survey's own consistency floor) | flagged notable; field significant |
| `journal_candidate`, `journal_field` | `journal_survey.json` | measurable cells by variant | question candidate; concentration above its null p95 |
| `capture_field`, `capture_gate`, `capture_gate_cell` | `capture_study.json` | per instrument; cell flagged measurable | field percentile > 95; gate PASS; above the member band |
| `scalp_grid`, `tp_ladder`, `watch_handoff` | `scalp_risk_grid.json`, `scalp_tp_ladder.json`, WATCH hand-offs | every listed leg / rung | outside the member band; above the members' best-over-rungs |
| `stress_split`, `open_pause_gap`, `zone_v3_*`, `underwater_field`, `forensics_*` | the modules' own files | as flagged | as flagged |

`open_pause` has no measurable cell on any tape, real included. The anatomy claims and all "candidate" grades need three of four legs and are empty on one leg.

## 6. Findings

CONFIRMED means a reproducing artifact is saved under `review/A_fixtures/A6/`. A mechanism is CONFIRMED only where stated; otherwise the observation is confirmed and the mechanism is PLAUSIBLE.

**0. No module fails on a synthetic tape. Two readings cannot be exercised by the walk.** CONFIRMED (`runs.json`, `counts.json`). The walk produces 5 four-hour zones where the real tape has 74 and none is touched in the scored fortnight, so the zone anatomy and the zone census v3 have no measurable cell on the walk family. A Gaussian walk with one volatility per date has no impulsive four-hour bars. The zone pages are tested only by the sign-flipped and reversed tapes.

**1. The scalp arms clear the WATCH selection null on every tape, including the random walk and the time-reversed tape.** CONFIRMED (`findings.json: scalp_watch_cells`).

| tape | measurable scalp cells | clearing on win rate | clearing on median | journal win rate, scalp rows | all other rows |
|---|---|---|---|---|---|
| real | 4 | 4 | 4 | 0.714 | 0.341 |
| walk | 1 | 1 | 1 | 0.827 | 0.398 |
| planted 0.25 | 1 | 1 | 1 | 0.843 | 0.409 |
| planted 1.0 | 0 | — | — | 0.816 | 0.415 |
| sign-flipped | 4 | 4 | 4 | 0.704 | 0.334 |
| reversed | 4 | 4 | 4 | 0.807 | 0.336 |

All eight WATCH clears on the real tape are these four cells. The scalp arms exit at a target 0.5 × ATR away with a stop 2.5 × ATR away; on a driftless walk that geometry alone wins 83% of the time. The selection null shuffles (variant, session, slot) labels over journal rows, so a fake cell is a mixture of all arms and wins about 40%. The null therefore compares an arm's exit geometry with the pooled journal, and the scalp arms pass it on any tape. Mechanism CONFIRMED by the walk (no information in the tape, cell clears at win rate 0.90 against a null of 0.632).

**2. The signal census clears its random-book band on the walk, and its three real-tape clears come back on the time-reversed tape.** CONFIRMED (`findings.json: census_forward`, `counts.json`).

- Walk: 10 of 15 measurable signals print a net reach above the maximum of the five B-RANDOM members (band 9.8–12.1%). If each signal were a random book of its own size, 3.8 would. On the real tape it is 4 of 14 (0.6 expected the same way).
- The band is the spread of five large books; a signal with 26 to 438 fires is compared with it without allowance for its own sampling error. That accounts for part of the excess. The signals with several hundred fires (S0-H11 14.8% on n = 438, S1-H11 13.2% on n = 372) sit above the band's median of 10.6% by more than their sampling error, so there is also a shift.
- On the walk no signal passes the second gate, the selection null (0 of 10).
- Real tape: S0-H1, S0-H6 and S0-H20 pass the selection null (30.7%, 27.0%, 30.1% against 26.9). Time-reversed tape: the same three pass it (36.7%, 30.9%, 40.3% against 30.0), on fires that share almost no bars with the real ones (189 of 3,342). Sign-flipped: the same three (30.5%, 27.6%, 30.1%).
- Mechanism PLAUSIBLE: reaching 0.5 × ATR within five bars is a statement about volatility at the fire relative to the trailing ATR. These signals fire on loud bars, volatility clusters, and clustering survives time reversal. The census does not separate that from direction. Verify by adding the reach against the fire's direction beside the reach with it.

**3. The held-through-news tag clears on the random walk.** CONFIRMED (`findings.json: held_high_cells`). On the walk R-NOTRAIL's `held:high` cell reads: in the tag 79 rows, hit rate 0.66; out 162 rows, hit rate 0.28; gap +38.0pp against a null p95 of 13.4. It clears on both planted tapes too (+29.0, +32.4), which share the same walk and are not independent evidence. R-BE clears on both planted tapes and misses on the walk by equality (7.9 against 7.9). On the real tape six of seven measurable arms clear this tag; on the reversed tape three do. The tag is computed from the trade's own hold window (`event_clock.py`, `spans_high(open_ts, close_ts, …)`), so a trade that is stopped early cannot carry it; for the arms that hold for hours (R-NOTRAIL median 421 minutes on the walk) "held through" selects survivors. Mechanism PLAUSIBLE, strongly: the label is a function of the outcome. This is a look-ahead class by A4's definition (a conditioning field read from the trade's close).

**4. Above the "95th percentile" of ten null draws is a 12% test.** CONFIRMED (`findings.json: size_of_p95_test_at_10_null_seeds`, one million simulated cells: 0.121 one-sided, 0.120 on absolute values). It concerns the dev slice only: every dev-slice clear count for a p95 null, in this brief and in the parity and delta reports of the fix series, should be read against 12%. At 100 seeds the size is close to nominal.

**5. S0-H5 is one-sided.** CONFIRMED (`symmetry_signflip_linear.json`). Under the linear mirror every signal's fires reappear with opposite direction, except S0-H5: 0 fires on the real tape, 5 on the mirror, all short. `engine/hypotheses.py` adds an H5 hypothesis only on a potential buying climax, short; a selling climax adds none. Whether that is the registered definition is for the adjudication; the mirror shows it is the only directional asymmetry in fires or journal on this slice. It adds 35 journal rows on the mirrored tape.

**6. The log reflection cannot mirror the H11 family, because the family uses a fixed 4-point grid on absolute price.** CONFIRMED (`symmetry_signflip.json`). Under p′ = K²/p: S0-H11 178 of 371 fires mirrored, S1-H11 231 of 525, S0-H18 (a composite anchored on S0-H11) 40 of 66; the other signals 97–100%; overall 2,794 of 3,342 fires and 6,352 of 7,759 journal rows. Under p′ = 2K − p with K a multiple of 4: 3,342 of 3,342 and 7,759 of 7,759. `engine/signal_watch.py` buckets the close by `round(close / H11_BUCKET_PTS) * H11_BUCKET_PTS` with `H11_BUCKET_PTS = 4.0`. This is a property of the tape construction meeting that grid, not a long/short asymmetry. For the production symmetry reading the linear reflection is the informative tape (section 7).

**7. With mirrored journals, the clear counts still move; the member-band readings move most.** CONFIRMED (`counts.json`, identity against signflip_linear). The two journals are exact mirrors apart from S0-H5's 35 rows, yet: scalp risk grid 3 → 10 of 18, capture-gate cells 8 → 12 of 80, event-clock cells 13 → 10 of 56, zone v3 median 2 → 4 of 5, forensics separators 174 → 164, INSIGHTS entries 37 → 40. One cell shows it plainly: R-NEXIT-EARLY's held-through cell has the same gap on both tapes, +21.8pp, and clears on one. Two things differ between the runs: the random books take the same seeded entries and directions on a mirrored tape, so they are different books; and 35 added rows change the length of the arrays the permutations are drawn over, which changes every draw (docs/B_A_DESIGN.md section 1). This is the noise of the dev slice in clears, measured: a band of five books decides 7 of 18 scalp-grid cells differently on the same trades. PLAUSIBLE that 20 books narrow it; the production runs measure that.

**8. The zone anatomy clears as often on the reversed tape as on the real one.** CONFIRMED as a count (`counts.json`): real 7 of 11 measurable cells and 5 of 7 watch rows above the selection null; reversed 14 of 22 and 13 of 14. On the reversed tape the price path is mirrored inside each day and volume and spread are not, so which bars lie in a zone has no relation to the volume and spread on those bars beyond the time of day. Mechanism PLAUSIBLE: the in/out permutation treats 1M bars as exchangeable within a session, while in-zone bars come in contiguous runs. Under the sign flip the page mirrors as it should: the real tape's seven supply-zone cells become the same seven demand-zone cells with equal shifts, signed volume with opposite sign.

**9. The event-clock field count clears on the walk.** PLAUSIBLE. 15 of 36 cells reach a 10pp gap against a null median of 10 and p95 of 12.65. One field, and a 12% test; the held-through cells of finding 3 contribute to the observed count and not to the null.

**10. Journal-survey question candidates are more numerous on the walk than on the real tape.** CONFIRMED as a count (5 of 56 on the walk, on both planted tapes and on the reversed tape; 1 of 79 real). Each is a positive-median cell above the maximum of its floor book's members. Same band construction as finding 2; not examined further.

### Symmetry, artifact by artifact

What the sign flip should show, and what the linear mirror shows:

| artifact | should show | linear mirror | log mirror |
|---|---|---|---|
| fires ledger | same bar, same signal, opposite direction | 3,342 of 3,342; plus 5 S0-H5 | 2,794 of 3,342 (finding 6) |
| journal | same arm, sentence and entry minute, opposite direction, same exit | 7,759 of 7,759, all with the same close minute, exit reason and outcome sign; plus 35 rows | 6,352 of 7,759; of those 6,249 with the same outcome sign |
| long and short win rates per arm | swap | swap (R-NOTRAIL long 0.210 / short 0.393 becomes 0.393 / 0.209, with S0-H5's added rows) | swap approximately (0.416 / 0.237) |
| WATCH scalp cells | same cells clear | 4 of 4 | 4 of 4 |
| census selection clears | same signals | S0-H1, S0-H6, S0-H20 | S0-H1, S0-H6, S0-H20 |
| zone anatomy | supply and demand swap, shifts equal, signed volume flips | 7 of 11, as described | 7 of 11, as described |
| volatility gates | same arms | 3 of 7 (real 4 of 7; R-BE lost) | 3 of 8 |
| member-band pages | same cells if the books mirrored; they do not | scalp grid 10 of 18 against 3 (finding 7) | 10 of 18 |

The time-reversed tape has no exact symmetry to show. What it shows: 2,408 fires and 5,902 journal rows against 3,342 and 7,759; 189 fires on a bar and signal the real tape also has; 38 INSIGHTS entries against 37, of which 8 are the same entries (three census signals, three held-through cells, one scalp-grid cell, one volatility gate). A reading that predicts direction after a signal should not survive reversal as the same entry; a reading of volatility, exit geometry or outcome-dependent labels can. The eight that survive are of the second kind (findings 1 to 3).

## 7. Production-scale runs

Not started. Queue one at a time; a production trial holds the lock.

```
venv/bin/python -m backtest.run start --tape-dir runs/oracle_tapes/walk --label oracle-walk
venv/bin/python -m backtest.run start --tape-dir runs/oracle_tapes/walk_planted --label oracle-walk_planted
venv/bin/python -m backtest.run start --tape-dir runs/oracle_tapes/signflip --label oracle-signflip
venv/bin/python -m backtest.run start --tape-dir runs/oracle_tapes/reversed --label oracle-reversed
```

| label | run id | state |
|---|---|---|
| oracle-walk | to be filled | |
| oracle-walk_planted | to be filled | |
| oracle-signflip | to be filled | |
| oracle-reversed | to be filled | |

Three things to settle before queueing:

1. **The planted tape on disk carries the plant only on the 29 fires of the dev fortnight.** The fires of a walk depend on the tape and are known only after a run on it. For a production-scale plant, run `oracle-walk` first, then register and build from its ledger, then queue:
   ```
   venv/bin/python tools/oracle/register_plant.py --walk-run runs/trial/<oracle-walk run id> --key plant_production --x 0.25 --n 5 --expect "<the expectation, written now>"
   venv/bin/python tools/oracle/make_tapes.py --out runs/oracle_tapes --only walk_planted --plant review/A_fixtures/A6/PLANT.json --plant-key plant_production
   ```
   The size is the operator's to fix before that registration. The dev stage says 0.25 × ATR is below what 29 fires can show and 1.0 × ATR is far above it; a production run has several hundred S0-H1 fires on us30fut. The registrar takes us30fut and S0-H1 only.
2. **The tapes are built from the store as it stood at 2026-12-30 11:20Z.** A sync adds rows to the store that the tape files lack; the overlay replaces the files whole, so the run is consistent, but its tape ends earlier than the store. Rebuild the tapes after any sync (`make_tapes.py` is deterministic for a given store) and check the new hashes into `tapes.json`.
3. **A fifth run is worth its slot**: `venv/bin/python -m backtest.run start --tape-dir runs/oracle_tapes/signflip_linear --label oracle-signflip_linear`. It is the tape on which symmetry can be read row by row (finding 6).

After each run: `venv/bin/python tools/oracle/count_clears.py <label>=runs/trial/<run id> … --json <file>` and, for the mirrors, `tools/oracle/symmetry.py <real run> <mirror run>`. The real-tape reference at production scale is the trial running now or an `identity` run.

## 8. Limits

- **One walk.** The walk, both planted tapes and their clears share one draw of the random numbers. A second seed was not run. Findings 1 to 3 rest on the walk agreeing with the reversed and sign-flipped tapes, not on repetition.
- **The walk's volatility is constant within a London date.** Intraday volatility pattern is absent while the real volume column keeps its own, so relative volume and price range are decoupled on the walk. Signals that need both fire less (S0-H1: 29 fires against 140). `ldate` is the London calendar date, not a trading session; volatility steps at London midnight.
- **The walk is Gaussian.** No fat tails, hence almost no zones (finding 0).
- **Legs are independent walks.** The real legs move together. On production the ≥ 3-of-4-legs rules will face independent legs, which understates their false-clear rate on correlated legs.
- **Gaps are real.** Where the calendar has a gap, the walk keeps the real open-over-previous-close step, direction included. That is real information in a "random" tape, about 120 bars of 159,000 on us30fut; it keeps contract rolls in the future and out of the cash twin. In the daily-only history (before 2024-08) there are no gaps, the roll steps are lost from the future and appear inverted in the cash twin.
- **Planted tapes round.** The cumulative plant is not a multiple of 0.1 point, so bars after a plant differ from the walk's by at most one tick beyond the constant shift.
- **Only the eight leg and cash-twin slugs are replaced.** gold, eurusd, us500 and the dated contracts stay real; the stress page's day states are therefore real on every tape.
- **The reversed tape keeps real opening gaps at the day's end** and reverses each timeframe's own bars where no finer feed exists.
- **Not examined**: why the primary plant moved the census by 6 points and not the 13 or more expected; which of the planted runs' extra clears are caused by the plant; the conditioning matrix, cofire, VWAP, drift, dwell, gap and excursion pages, which carry "unmeasurable" flags but no clear rule this brief could count.
- **Expectation for band nulls** assumes a cell is exchangeable with a member book. Finding 2 shows it is not; the "1 in 6" figures are a reference point, not a claim.

## 9. Re-run

```
venv/bin/python tools/oracle/make_tapes.py --out runs/oracle_tapes
venv/bin/python tools/oracle/make_tapes.py --out runs/oracle_tapes --only identity,signflip_linear
venv/bin/python -m backtest.run dev --tape-dir runs/oracle_tapes/walk --label oracle-walk-dev --wait
venv/bin/python tools/oracle/make_tapes.py --out runs/oracle_tapes --only walk_planted --plant review/A_fixtures/A6/PLANT.json --plant-key plant
venv/bin/python tools/oracle/make_tapes.py --out runs/oracle_tapes --only walk_planted --plant review/A_fixtures/A6/PLANT.json --plant-key plant_power_point --name walk_planted_x1
venv/bin/python -m backtest.run dev --tape-dir runs/oracle_tapes/<name> --label oracle-<name>-dev --wait      # one at a time
venv/bin/python tools/oracle/count_clears.py real=runs/dev/<id> walk=runs/dev/<id> … --json review/A_fixtures/A6/counts.json
venv/bin/python tools/oracle/symmetry.py runs/dev/<identity id> runs/dev/<mirror id> --json review/A_fixtures/A6/symmetry_<name>.json
venv/bin/python tools/oracle/findings.py
```

`PLANT.json` is kept as written; `register_plant.py` is run again only under a new key. Fixture files: `tapes.json`, `PLANT.json`, `runs.json`, `counts.json`, `findings.json`, `plant_detection_x0.25.json`, `plant_detection_x1.0.json`, `symmetry_signflip.json`, `symmetry_signflip_linear.json`, `symmetry_reversed.json`, `symmetry_identity_self.json`, `identity_vs_reference.json`, `walk_session_vol_<leg>.csv`.
