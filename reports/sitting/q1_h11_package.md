# Q1-H11 row package — sitting prep (registers 143, 149); nothing enacts before the sitting

Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).

Engine `5d7597d83`. Rows: `q1_h11_rows.csv` — every forward Overlap-session S0-H11 fire in reports/fires.csv (away legs from their validation dates, as the prediction requires: nas100 2026-08-25, ger40 and us30 2026-08-26), numbered per leg in time order, the 30th marked (`at_registered_bar`) so the grade can be read AT the registered n as well as at today's.

## The prediction, quoted (docs/hypothesis_register.md)

> - **Q1-H11** (registered 2026-08-22, register 58): PREDICTION — S0-H11's Overlap-session lift (+39.3pp conditioned, n=40 backtest, conditioning matrix) PERSISTS in forward accrual. GRADING: ≥30 forward Overlap-session fires (post-validation for away instruments); INITIATION convention; conditioned baseline; the weekly conditioning matrix (Part C) is the grading instrument. DISCOUNTS STATED: best-of-many (the cell was selected from a scanned matrix) and single-month backtest. STATUS: pending-conditions. No composite mints unless YES. **GRADED: NOT CONFIRMED (the sitting, operator + reviewer, 2026-12-21; register 152).** Graded on the registered instrument — the conditioning matrix, whose hit is NON-DIRECTIONAL (an episode in either direction begins in the fire's forward hour; registers 52/53, quoted in reports/sitting/q1_h11_package.md). Home leg, Overlap, forward: 54 hits of 179 fires, 30.2% against a state-conditioned base of 30.4% — lift −0.2pp against the backtest cell's +38.4pp (n=40). The lift did not persist. Descriptive, not graded: 17 of 179 (9.5%) were followed by an episode in the fire's own direction. INSTRUMENT DEFECT, a finding of the same sitting: the matrix emitted cell totals only, so no row file could reproduce its hit column; repaired — the matrix now emits both hit columns and its own row file, and every cell is pinned reproducible (tests/test_conditioning_matrix_rows.py). No composite mints. S0-H11's rows accrue unchanged.

## The pre-registration's hit definition, verbatim (operator ruling 2026-11-28 item 6a)

The counted entry `prereg_Q1-H11` (reports/lab/trial_log.jsonl), yardsticks and note in full:

> conditioning matrix conventions (register 52: state-conditioned bases, episode-start hits) | initiation convention (register 53) | small-n convention (registry)
>
> PREDICTION: S0-H11 Overlap lift (+39.3pp conditioned, n=40 bt) persists forward. Grade: >=30 forward Overlap fires (post-validation away), initiation, conditioned base; weekly matrix = instrument. Discounts stated: best-of-many + single-month. No mint unless YES.

The two conventions it cites, verbatim from the register: register 52 — "episode-start-forward hits, EVERY cell lifted against its OWN state-conditioned base"; register 53 — "INITIATION (a qualifying episode BEGINS in the fire's forward window".

READING: NON-DIRECTIONAL. Neither the entry nor either cited convention names the fire's direction; the hit is an episode beginning in the forward window, lifted against the state's own base. The matrix is built as registered.

## Current-emission bases (conditioning_matrix.json — the registered grading instrument; initiation convention, conditioned base)

| leg | window | n | hits | hit rate | conditioned base | lift |
|---|---|---|---|---|---|---|
| uk100fut | backtest | 40 | 28 | 70.0% | 31.6% | +38.4pp |
| uk100fut | forward | 179 | 54 | 30.2% | 30.4% | -0.2pp |
| ger40fut | backtest | 16 | 3 | 18.8% | 27.7% | -8.9pp |
| ger40fut | forward | 244 | 52 | 21.3% | 32.7% | -11.4pp |
| nas100fut | backtest | 20 | 0 | 0.0% | 16.1% | -16.1pp |
| nas100fut | forward | 381 | 83 | 21.8% | 20.3% | +1.5pp |
| us30fut | backtest | 26 | 3 | 11.5% | 18.6% | -7.1pp |
| us30fut | forward | 275 | 58 | 21.1% | 19.2% | +1.9pp |

## Rows, counted from the slice (the fire rows' DIRECTIONAL initiation flag — see the finding below)

| leg | fires | hits | hit rate | first 30: hits | date of fire 30 |
|---|---|---|---|---|---|
| uk100fut | 178 | 17 | 9.6% | 3 | 2026-09-01 |
| ger40fut | 230 | 23 | 10.0% | 0 | 2026-09-04 |
| nas100fut | 359 | 30 | 8.4% | 6 | 2026-08-31 |
| us30fut | 243 | 19 | 7.8% | 0 | 2026-09-02 |

## Grade on the matrix (operator ruling 2026-11-28 item 6a: the definition is non-directional, so the registered instrument grades)

**NOT CONFIRMED** — home leg (uk100fut), Overlap session: forward lift -0.2pp on n=179 against the backtest cell's +38.4pp (n=40). The ruling quoted −6.2pp against +38.4pp on the 2026-11-17 emission; the figures here are this emission's. The hypothesis register's status line is the sitting's to change; this page does not edit it.

DESCRIPTIVE ONLY — the directional row statistic beside it: the table above counts hits in the fire's OWN direction from the fire rows; it has no matched base and grades nothing.

INSTRUMENT DEFECT, REGISTERED AS A FINDING (register 149): the grading instrument and the row file do not count the same hit. The matrix counts an episode beginning in EITHER direction and emits cell totals only; the fire rows carry a DIRECTIONAL flag. Rows-confirm (register 91) therefore cannot reproduce the matrix's hit column from any row file today. Repair, not done here: the matrix emits its per-fire hit flag.

SHAPE AND DISCOUNTS (74-B/C): one cell's persistence, selected from a scanned matrix on a single backtest month — the prediction's own stated discounts. The backtest figure the prediction quotes (+39.3pp, n=40) reads +38.4pp on the current emission's backtest cell; the base moved with the matrix's later dimensions, and the shift is the sitting's to note.

## What the sitting decides

Whether to enact the grade above (schema v2: NO), and whether to order the per-fire hit flag.
