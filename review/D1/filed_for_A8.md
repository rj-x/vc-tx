# D1 — filed for the A8 fix list

Three items of v2.8 section 12 can change an emitted number. By the plan (Stream D, D1; "Gates") they are filed here for A8 and not fixed. Each entry says what the item would change, which emitted numbers it can move, and what was established read-only.

## F1 — section 12.3, the `store.py` America/New_York fix: ALREADY LANDED; nothing to fix, one test to place

v2.8: "`store.py` America/New_York fix, asserted on 15M across the two prior misalignment windows (2025-10-26 → 2025-11-02 and 2026-03-08 → 2026-03-29) — this closes the Wave-0 gate for US-leg emissions. The 1M assertion across 2026-10-25 → 11-01 is a Wave-1 running check".

**The fix is in the code.** `scripts/store.py:76-84` (`SESSION_TZ`) puts `us30`, `us30fut`, `nas100`, `nas100fut`, `us500`, `gold`, `goldvar` and the two US March outrights in America/New_York, and `ger40` / `ger40fut` in Europe/Berlin. `scripts/store.py:108-114` (`_label`) judges `in_cash` in that zone. `DATA.md` (operational rule 4) dates it to commit `6115e8a`, which is 2026-08-13. So the docket's Wave-0 item describes work done three and a half months before the docket was filed.

**The assertion, run read-only** (`tools/audit/d1_store_tables.py`; `review/A_fixtures/D1/d1_ny_session_assertion.csv`): on `nas100fut`, `us30fut`, `nas100` and `us30`, the store's `in_cash` flag equals 09:30–16:00 New York on every bar of both 15M windows and of the 1M week of 2026-10-25 → 11-01 — 0 mismatches in 12 series-windows. The windows are real tests: against the old fixed London hours the flag differs on 38, 114 and 570 bars per series. Independently of the label, the 15 minutes from 09:30 New York carry 1.7 to 12 times the volume of the 15 minutes before, in every window.

**What is filed.** No number changes. The assertion does not exist as a standing test; proposed as `review/D1/proposed/test_store_ny_session.py` (meant for `tests/`).

**Two residues, not verified, for A4's clock fixtures:**
- `scripts/store.py:85-87`: 4h bars stay anchored to London wall time; for US series the anchor drifts an hour in the misalignment weeks. The file calls this accepted for a reference product. Emitted numbers it can move: anything read from a US `_4h.csv`; I did not look for readers.
- `backtest/loop.py:21-33` (`session_fns`) computes the founding engine's entry embargo and end-of-day cut-off from London wall time and `session_end_london`, and `config.yaml` defines instruments only for `uk100fut` and `uk100`. It is used by `backtest/loop.py`, `t3.py`, `t3b.py` and `engine/paper.py`. The journal's end-of-day flat is native (`backtest/recipes.py:45`, pinned by `tests/test_invariant_pins.py::test_p1_eod_flags_native_close_both_dst_regimes`, which passes). Whether any emitted artifact runs `session_fns` on a US or German leg I did not establish.

## F2 — section 12.6, pins: one FAILS; one standing pin PASSES; four cannot run before Wave 1

v2.8: "Pins: composed-vs-native 15M equality; derived-table keying; truncation fixtures pre-Aug-4 or post-Aug-14; the :45-fire anchor pin; superseded-swing fixture."

| pin | exists as a runnable check? | result |
|---|---|---|
| composed-vs-native 15M equality | not in `tests/`; run here from the store (`tools/audit/d1_pins.py`) | **FAIL** on all eight series |
| derived-table keying | no — the derived table (`reports/derived/`) does not exist | not run |
| truncation fixtures, pre-Aug-4 or post-Aug-14 | not for derived units. The register-136 standing pin (`tests/test_lookahead_truncation.py`) exists for journal fields | the standing pin **PASSES** (run read-only 2026-12-30; this week's sample of 25); it does not cover derived units and does not restrict its anchors to the dates the docket asks for |
| the :45-fire anchor pin | no — no consumer of clock units exists | not run. The case is live: 31 S0-H6 fires and 39 S0-H20 fires close at :45 (`d1_pin_fire_minute_distribution.csv`) |
| superseded-swing fixture | no | not run |

**The failing pin.** Section 0.2: "composed 15M OHLCV equals the native 15M store row (DATA.md); mismatch → `composition_mismatch`, unmeasurable." Over each series' whole 1M span, 1M bars composed by UTC quarter-hour against the 15M file (`review/A_fixtures/D1/d1_pin_composed_vs_native_15M.csv`, mismatching units in `..._mismatches.csv`):

| series | units compared | open differs | high / low / close differ | volume differs | largest price difference | verdict |
|---|---|---|---|---|---|---|
| uk100fut | 10,750 | 1 | 0 | 2 | 0.3 | FAIL |
| ger40fut | 10,292 | 0 | 0 | 3 | 0 | FAIL |
| nas100fut | 10,616 | 2 | 0 | 3 | 0.6 | FAIL |
| us30fut | 10,616 | 2 | 0 | 3 | 1.0 | FAIL |
| uk100 | 11,218 | 1 | 0 | 16 | 0.2 | FAIL |
| ger40 | 11,346 | 0 | 0 | 16 | 0 | FAIL |
| nas100 | 11,531 | 0 | 0 | 16 | 0 | FAIL |
| us30 | 11,531 | 0 | 0 | 16 | 0 | FAIL |

Every unit exists on both sides. 80 units differ: 16 on the futures, 64 on the cash CFDs. All have 15 constituents, so none is a missing-minute effect.

- **Volume**: three feed episodes — 2026-08-12 09:00–10:00Z, 2026-08-20 18:00–19:00Z, 2026-10-15 23:00 → 2026-10-16 01:00Z. On the cash CFDs the two feed products carry the volume at different scales there (for example `uk100` 2026-08-12 09:00: 1,916 composed against 481 native, a factor of 4; 2026-10-15 23:00: 562 against 2,240, the inverse). On the futures only the last unit of each episode differs, by 1 to 2,645 contracts.
- **Open**: six units, 0.2 to 1.0 points (`uk100fut` and `uk100` 2026-08-20 18:00; `nas100fut` 2026-09-14 11:00 and 2026-09-16 07:00; `us30fut` 2026-08-21 15:30 and 2026-09-18 17:00).
- **Where the difference sits**: in the feed. On the four units I opened, the clean 1M and 15M rows equal the raw minute and quarter rows under `data/`; the two feed products disagree with each other. This is not a store row differing from the feed.

**What the fix would be, and what it can move.** Two forms. (a) Record the 80 units as `composition_mismatch` in a committed list and make the pin "equal except on the list, and the list may not grow without a note": no emitted number moves; every Wave-1 derived unit on those 15M slots becomes unmeasurable, as section 0.2 already prescribes. (b) Choose one product as canonical for volume on those units: this moves every number that reads volume on the affected bars — relative volume, the loud class, signed volume, profiles — on 16 futures units for the engine (which reads the futures), and it moves cash-side volume nodes (4d) on 64. Form (a) is the docket's own rule; form (b) needs a ruling. `DATA.md`'s sentence "1M bars rebuild 15M bars exactly" needs the exception either way (`review/D1/proposed/DATA_md_additions.md`).

## F3 — section 12.9, register proposal: day-matched joint permutation

v2.8: "Register proposal: day-matched joint permutation printed beside per-leg nulls." Section 0.4 gives the reason: the house rule is replication on at least 3 of 4 legs, but the legs share same-day shocks, so per-leg nulls that permute each leg separately understate how often 3 of 4 clear together by chance. The proposal permutes labels by day, with the same permutation applied to all four legs, and counts how often at least 3 legs clear.

**Nothing is built and nothing is proposed to the register by this block**: the proposal is a registration, which is the operator's.

**What it would change.** A column printed beside each per-leg null in every artifact that applies the 3-of-4 rule, "until ruled". As a printed column it moves no existing number. If a ruling later makes it the test, it changes which multi-leg cells count as clearing.

**Emitted numbers it can then move** (sites that apply a 3-of-4 leg rule, found by search, not exhaustive): `backtest/h6_refinement.py:58` and `:325` (`CAND_MIN_LEGS`, `PROPOSAL_MIN_LEGS`), `backtest/scalp_risk_grid.py:61`, `backtest/scalp_tp_ladder.py` (rung candidates, read by `backtest/insights.py:47` and `:487`), `backtest/vol_regime.py` (candidate / glint), `backtest/zone_anatomy.py` (the "≥3-of-4 legs" anatomy shifts, 66 INSIGHTS entries today), `backtest/sealed_read.py:86` (`CANDIDATE_LEGS`), `backtest/event_clock.py`. Downstream: the candidate and glint labels in those artifacts, INSIGHTS section A (295 clearing entries on the current emission) and section B, the sealed-read package's candidate lines.

**Dependencies.** The permutation needs per-session random streams (`docs/B_A_DESIGN.md`, `engine/rng.py`) to satisfy A4's append-invariance pin; A5's inventory of null sites (`review/A_fixtures/A5/null_sites.csv`, 22 sites) is the list to extend. It belongs after B-A's random-stream move, inside A's serial fixes.
