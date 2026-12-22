# Q2-H11 row package — sitting prep (registers 143, 149); nothing enacts before the sitting

Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).

Engine `5d7597d83`. Rows: `q2_h11_rows.csv` — every ger40fut S0-H11 × R-NEXIT-EARLY × London journal trade opened on or after the mint (2026-08-28), in time order with a running net, the 30th marked (`at_registered_bar`). Fill model: the journal's PESSIMISTIC rows.

## The prediction and mechanism, quoted (docs/hypothesis_register.md)

> - **Q2-H11** (registered 2026-08-28, the sitting, register 88; prereg_Q2-H11 counted): PREDICTION — the ger40fut S0-H11 × R-NEXIT-EARLY × London cell RETAINS POSITIVE NET and floor clearance at ≥30 FURTHER forward London trades (accrual from mint). Founding cell verified at mint: forward net +158.6 pts, n=43, median +1.5. MECHANISM SENTENCE (operator ruling 2026-08-28, register 89 — REWORDED to the minimum the data supports; prediction, clock, and conditions unchanged): "H11 map-events carry their edge in ger40's home session, where story-exits protect young trades." [Superseded original, kept per the append-only convention: map-events fire most meaningfully in ger40's home session, and story-exits protect young trades where the four-window calendar chops holds.] PROVENANCE: two-lens convergence (register-84 separator survivors + net-ledger forward-positive top cell); post-hoc discovery discounts apply. Census conventions; ex-lockbox (register 85); NO recipe until graded. STATUS: pending-conditions; clock on the dashboard. **GRADED: NOT CONFIRMED, CLOSED (the sitting, operator + reviewer, 2026-12-21; register 152).** At the registered 30th further London trade (2026-09-04): net +43.0 points — positive — but median −6.00 (−0.168 ATR) against a London-only B-RANDOM member maximum of −0.028 ATR (20 members, identical management): floor clearance −0.139 ATR. The prediction needed both; it kept the net and lost the floor. THE FORWARD READ, trades 31–244 (through 2026-12-18), recorded and never part of the grade: 214 trades, net −481.9, median −3.75, win rate 40.2%. No recipe.

## Rows, counted from the slice

| cut | trades | net pts | median | win rate | through |
|---|---|---|---|---|---|
| first 30 from mint (the registered n) | 30 | +43.0 | -6.00 | 33.3% | 2026-09-04 |
| all from mint (today's n) | 244 | -438.9 | -3.85 | 39.3% | 2026-12-18 |

## The London-only B-RANDOM floor band (operator ruling 2026-11-28 item 6b; register 149)

20 B-RANDOM members replayed under R-NEXIT-EARLY on ger40fut by the trade layer itself (identical management, ex-lockbox, sealed days never drawn), kept to London-session entries from the mint (2026-08-28) through each cut's last trade date. Floor clearance is the registered doctrine form: the cell's median per trade in ATR units beyond the member band's MAXIMUM (trade_layer: the full member range).

| cut | tape | cell n | cell net | cell median | cell median (×ATR) | cell win rate | member n [min/med/max] | member net [min/med/max] | member median ×ATR [min/med/max] | member win rate [min/med/max] | clearance (×ATR) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| trade 30 (the registered n) | 2026-08-28 → 2026-09-04 | 30 | +43.0 | -6.00 | -0.168 | 33.3% | 22/29/47 | -314.0/-96.3/+39.9 | -0.313/-0.111/-0.028 | 24%/37%/48% | -0.139 |
| trade 244 (today) | 2026-08-28 → 2026-12-18 | 244 | -438.9 | -3.85 | -0.081 | 39.3% | 286/311/336 | -1395.9/-34.4/+1448.5 | -0.144/-0.085/-0.043 | 36%/40%/45% | -0.038 |
| trades 31–244 (the forward read) | 2026-08-28 → 2026-12-18 | 214 | -481.9 | -3.75 | -0.080 | 40.2% | 286/311/336 | -1395.9/-34.4/+1448.5 | -0.144/-0.085/-0.043 | 36%/40%/45% | -0.037 |

**GRADE AT THE REGISTERED 30th TRADE — NOT CONFIRMED**: net +43.0 (positive); floor clearance -0.139×ATR (does not clear the member maximum). The prediction needs both. Rows-confirm: the sitting enacts; the hypothesis register's status line is not edited here.

Trades 31–244 are the FORWARD READ after the registered bar — recorded above, never part of the grade.

SHAPE AND DISCOUNTS (74-B/C): single-cell retention after a post-hoc, two-lens discovery — the prediction's own stated discounts apply.

## What the sitting decides

Whether to enact the grade above (schema v2), once.
