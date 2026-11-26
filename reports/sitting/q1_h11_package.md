# Q1-H11 row package — PREPARED, NOT ENACTED (register 143)

Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).

Engine `ca9b6632a`. Rows: `q1_h11_rows.csv` — every forward Overlap-session S0-H11 fire in reports/fires.csv (away legs from their validation dates, as the prediction requires: nas100 2026-08-25, ger40 and us30 2026-08-26), numbered per leg in time order, the 30th marked (`at_registered_bar`) so the grade can be read AT the registered n as well as at today's.

## The prediction, quoted (docs/hypothesis_register.md)

> - **Q1-H11** (registered 2026-08-22, register 58): PREDICTION — S0-H11's Overlap-session lift (+39.3pp conditioned, n=40 backtest, conditioning matrix) PERSISTS in forward accrual. GRADING: ≥30 forward Overlap-session fires (post-validation for away instruments); INITIATION convention; conditioned baseline; the weekly conditioning matrix (Part C) is the grading instrument. DISCOUNTS STATED: best-of-many (the cell was selected from a scanned matrix) and single-month backtest. STATUS: pending-conditions. No composite mints unless YES.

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

SHAPE AND DISCOUNTS (74-B/C): one cell's persistence, selected from a scanned matrix on a single backtest month — the prediction's own stated discounts. The backtest figure the prediction quotes (+39.3pp, n=40) reads +38.4pp on the current emission's backtest cell; the base moved with the matrix's later dimensions, and the shift is the sitting's to note.

FINDING FOR THE SITTING — TWO HIT DEFINITIONS, NOT ONE: the two tables above do not count the same thing, and they disagree by a wide margin on the same fires. The matrix (the registered grading instrument) counts a hit when ANY qualifying episode begins within 60 minutes of the fire, in either direction, and reads it against the same direction-blind rate over all bars in the state (conditioning_matrix.py: episode-begins-after-fire). The fire rows' `initiation_hit` is DIRECTIONAL — an episode in the signal's own direction. The prediction says "INITIATION convention; conditioned baseline; the weekly conditioning matrix … is the grading instrument" — so the matrix's definition is the registered one, and the founding +39.3pp was measured on it. Rows confirm (register 91) therefore needs the matrix's own per-fire hit flags, which no row file carries today; the rows here confirm WHICH fires and WHEN, not the matrix's hit column. Whether to grade on the matrix as registered, or to order a per-fire emission of its hit flag first, is the sitting's call.

## What the sitting decides

YES / NO / PARTIAL, once (schema v2). Not proposed here.
