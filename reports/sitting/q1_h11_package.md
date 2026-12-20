# Q1-H11 row package — sitting prep (registers 143, 149); nothing enacts before the sitting

Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).

Engine `baf005b7b`. Rows: `q1_h11_rows.csv` — every forward Overlap-session S0-H11 fire in reports/fires.csv (away legs from their validation dates, as the prediction requires: nas100 2026-08-25, ger40 and us30 2026-08-26), numbered per leg in time order, the 30th marked (`at_registered_bar`) so the grade can be read AT the registered n as well as at today's.

## The prediction, quoted (docs/hypothesis_register.md)

> - **Q1-H11** (registered 2026-08-22, register 58): PREDICTION — S0-H11's Overlap-session lift (+39.3pp conditioned, n=40 backtest, conditioning matrix) PERSISTS in forward accrual. GRADING: ≥30 forward Overlap-session fires (post-validation for away instruments); INITIATION convention; conditioned baseline; the weekly conditioning matrix (Part C) is the grading instrument. DISCOUNTS STATED: best-of-many (the cell was selected from a scanned matrix) and single-month backtest. STATUS: pending-conditions. No composite mints unless YES.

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
| uk100fut | forward | 126 | 28 | 22.2% | 28.4% | -6.2pp |
| ger40fut | backtest | 16 | 0 | 0.0% | 22.7% | -22.7pp |
| ger40fut | forward | 216 | 52 | 24.1% | 33.3% | -9.2pp |
| nas100fut | backtest | 20 | 0 | 0.0% | 16.1% | -16.1pp |
| nas100fut | forward | 280 | 51 | 18.2% | 20.3% | -2.1pp |
| us30fut | backtest | 26 | 3 | 11.5% | 18.9% | -7.4pp |
| us30fut | forward | 228 | 63 | 27.6% | 21.5% | +6.1pp |

## Rows, counted from the slice (the fire rows' DIRECTIONAL initiation flag — see the finding below)

| leg | fires | hits | hit rate | first 30: hits | date of fire 30 |
|---|---|---|---|---|---|
| uk100fut | 125 | 9 | 7.2% | 3 | 2026-09-01 |
| ger40fut | 202 | 24 | 11.9% | 0 | 2026-09-04 |
| nas100fut | 258 | 21 | 8.1% | 6 | 2026-08-31 |
| us30fut | 196 | 16 | 8.2% | 2 | 2026-09-02 |

## Grade on the matrix (operator ruling 2026-11-28 item 6a: the definition is non-directional, so the registered instrument grades)

**NOT CONFIRMED** — home leg (uk100fut), Overlap session: forward lift -6.2pp on n=126 against the backtest cell's +38.4pp (n=40). The ruling quoted −6.2pp against +38.4pp on the 2026-11-17 emission; the figures here are this emission's. The hypothesis register's status line is the sitting's to change; this page does not edit it.

DESCRIPTIVE ONLY — the directional row statistic beside it: the table above counts hits in the fire's OWN direction from the fire rows; it has no matched base and grades nothing.

INSTRUMENT DEFECT, REGISTERED AS A FINDING (register 149): the grading instrument and the row file do not count the same hit. The matrix counts an episode beginning in EITHER direction and emits cell totals only; the fire rows carry a DIRECTIONAL flag. Rows-confirm (register 91) therefore cannot reproduce the matrix's hit column from any row file today. Repair, not done here: the matrix emits its per-fire hit flag.

SHAPE AND DISCOUNTS (74-B/C): one cell's persistence, selected from a scanned matrix on a single backtest month — the prediction's own stated discounts. The backtest figure the prediction quotes (+39.3pp, n=40) reads +38.4pp on the current emission's backtest cell; the base moved with the matrix's later dimensions, and the shift is the sitting's to note.

## What the sitting decides

Whether to enact the grade above (schema v2: NO), and whether to order the per-fire hit flag.
