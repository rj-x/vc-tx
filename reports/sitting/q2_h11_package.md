# Q2-H11 row package — sitting prep (registers 143, 149); nothing enacts before the sitting

Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).

Engine `baf005b7b`. Rows: `q2_h11_rows.csv` — every ger40fut S0-H11 × R-NEXIT-EARLY × London journal trade opened on or after the mint (2026-08-28), in time order with a running net, the 30th marked (`at_registered_bar`). Fill model: the journal's PESSIMISTIC rows.

## The prediction and mechanism, quoted (docs/hypothesis_register.md)

> - **Q2-H11** (registered 2026-08-28, the sitting, register 88; prereg_Q2-H11 counted): PREDICTION — the ger40fut S0-H11 × R-NEXIT-EARLY × London cell RETAINS POSITIVE NET and floor clearance at ≥30 FURTHER forward London trades (accrual from mint). Founding cell verified at mint: forward net +158.6 pts, n=43, median +1.5. MECHANISM SENTENCE (operator ruling 2026-08-28, register 89 — REWORDED to the minimum the data supports; prediction, clock, and conditions unchanged): "H11 map-events carry their edge in ger40's home session, where story-exits protect young trades." [Superseded original, kept per the append-only convention: map-events fire most meaningfully in ger40's home session, and story-exits protect young trades where the four-window calendar chops holds.] PROVENANCE: two-lens convergence (register-84 separator survivors + net-ledger forward-positive top cell); post-hoc discovery discounts apply. Census conventions; ex-lockbox (register 85); NO recipe until graded. STATUS: pending-conditions; clock on the dashboard.

## Rows, counted from the slice

| cut | trades | net pts | median | win rate | through |
|---|---|---|---|---|---|
| first 30 from mint (the registered n) | 30 | +43.0 | -6.00 | 33.3% | 2026-09-04 |
| all from mint (today's n) | 202 | -693.7 | -3.80 | 39.1% | 2026-11-13 |

## The London-only B-RANDOM floor band (operator ruling 2026-11-28 item 6b; register 149)

20 B-RANDOM members replayed under R-NEXIT-EARLY on ger40fut by the trade layer itself (identical management, ex-lockbox, sealed days never drawn), kept to London-session entries from the mint (2026-08-28) through each cut's last trade date. Floor clearance is the registered doctrine form: the cell's median per trade in ATR units beyond the member band's MAXIMUM (trade_layer: the full member range).

**NO GRADE — the band does not exist on this emission** (journal_baselines.json carries no member rows for the cell, or the cell is short of the registered n).

SHAPE AND DISCOUNTS (74-B/C): single-cell retention after a post-hoc, two-lens discovery — the prediction's own stated discounts apply.

## What the sitting decides

Whether to enact the grade above (schema v2), once.
