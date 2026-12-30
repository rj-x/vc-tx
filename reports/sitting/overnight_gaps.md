# Overnight gaps and the close/open spread, per leg

Programme Plan D3 (tail stress), register 160. Read-only; not registered; no arm is graded here. Printed beside any hold arm's 1M statistics once one exists.

**Gap** = next cash session's first 15M bar open minus this session's last 15M bar close (native cash hours). Absolute values; points and percent of the prior close. Weekends and holidays are included (the `>1 night` columns count them).

**Roll nights are not removed from the futures legs** (the roll mask is on the A8 list). The three largest nights per leg are dated so a roll night can be recognised.

## Gap distribution, 15M history

| leg | series | sessions | from | to | median | p95 | p99 | max | p99 % | max % | gaps over >1 night | three largest (date to, points) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| uk100fut | future | 349 | 2025-08-11 | 2026-12-24 | 24.7 | 95.6 | 135.1 | 288.7 | 1.33 | 2.79 | 72 | 2026-04-08 +288.7; 2026-04-01 +158.9; 2026-12-11 -141.2 |
| ger40fut | future | 343 | 2025-08-19 | 2026-12-23 | 77.1 | 357.3 | 556.8 | 1202.0 | 2.34 | 5.20 | 71 | 2026-04-08 +1202.0; 2026-04-01 +665.0; 2026-03-02 -607.5 |
| nas100fut | future | 349 | 2025-08-19 | 2026-12-24 | 131.6 | 482.5 | 798.6 | 1760.1 | 2.98 | 7.00 | 72 | 2026-11-23 +1760.1; 2026-06-23 -931.2; 2026-11-25 -877.4 |
| us30fut | future | 349 | 2025-08-19 | 2026-12-24 | 141.0 | 563.2 | 930.7 | 1307.5 | 1.85 | 2.79 | 72 | 2026-04-08 +1307.5; 2026-11-23 +1305.5; 2026-11-04 +1076.5 |
| uk100 | cash | 354 | 2025-08-04 | 2026-12-24 | 24.2 | 89.7 | 132.8 | 289.6 | 1.31 | 2.80 | 73 | 2026-04-08 +289.6; 2026-04-01 +161.4; 2026-03-23 -140.0 |
| ger40 | cash | 353 | 2025-08-05 | 2026-12-23 | 75.9 | 351.9 | 540.5 | 1202.3 | 2.33 | 5.24 | 73 | 2026-04-08 +1202.3; 2026-04-01 +662.4; 2026-03-02 -607.5 |
| nas100 | cash | 360 | 2025-08-04 | 2026-12-24 | 127.9 | 470.9 | 788.2 | 1738.0 | 2.78 | 6.93 | 74 | 2026-11-23 +1738.0; 2026-06-23 -932.6; 2026-11-25 -868.6 |
| us30 | cash | 360 | 2025-08-04 | 2026-12-24 | 142.2 | 534.7 | 831.4 | 1318.5 | 1.77 | 2.83 | 74 | 2026-04-08 +1318.5; 2026-11-23 +1311.4; 2026-11-04 +1093.9 |

## Concurrent four-leg gap (futures legs)

Nights on which all four futures legs have a gap: 339. Per night: the sum of the four absolute percent gaps.

- p99 of the four-leg sum: **6.56%**; max: **14.18%** (night to 2026-04-08)
- Nights with two or more legs beyond their own p99: 3; with all four: 1

| night to | four-leg sum % | uk100fut | ger40fut | nas100fut | us30fut | legs beyond own p99 |
|---|---|---|---|---|---|---|
| 2026-04-08 | 14.18 | +2.79 | +5.20 | +3.40 | +2.79 | 4 |
| 2026-11-23 | 10.23 | -0.10 | +0.42 | +7.00 | +2.71 | 2 |
| 2026-03-23 | 6.88 | -1.42 | -2.25 | +1.58 | +1.63 | 1 |
| 2026-12-17 | 6.58 | +0.42 | +2.00 | +2.92 | +1.24 | 0 |
| 2026-09-17 | 6.53 | +0.93 | +1.17 | +2.61 | +1.83 | 0 |

## Close/open spread from the store (recipe FLAGGED, provisional)

Median per-bar spread (ask close - bid close) over the last 5 and the first 5 one-minute bars of each native cash session; then the median and p95 of those per-session values. Points. `engine/overnight.py: close_open_spread`.

| leg | sessions | close: median | close: p95 | open: median | open: p95 | whole-session median |
|---|---|---|---|---|---|---|
| uk100fut | 118 | 1.30 | 1.30 | 1.30 | 1.30 | 1.30 |
| ger40fut | 113 | 1.50 | 1.50 | 1.50 | 1.50 | 1.50 |
| nas100fut | 114 | 1.80 | 1.80 | 1.80 | 1.80 | 1.80 |
| us30fut | 114 | 2.60 | 2.60 | 2.60 | 2.60 | 2.60 |
| uk100 | 123 | 0.80 | 0.80 | 0.80 | 0.80 | 0.80 |
| ger40 | 123 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| nas100 | 124 | 0.90 | 1.80 | 0.90 | 1.80 | 0.90 |
| us30 | 124 | 1.90 | 1.90 | 1.90 | 1.90 | 1.90 |

## What is still missing

Every value in `constants/overnight.yaml` is empty until the operator supplies it (roll gap, overnight spread and financing per future; funding benchmark, mark-up and ex-dividend calendar per cash series, ger40 exempt). Until then a hold arm's overnight cells read unmeasurable.
