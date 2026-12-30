# A2 — Units and statistics: register 130 re-read under "nulls, not units"

Stream A brief A2 (docs/PROGRAMME_PLAN.md). Audit only: nothing is fixed and nothing is registered here.
Script: `tools/audit/a2_units.py`. Row file and outputs: `review/A_fixtures/A2/`. Terms: `docs/GLOSSARY.md`.
Journal read: `reports/trades.csv`, sha256 `782179fb17c5…`, opens 2026-07-14 to 2026-12-24, 259,452 rows used (221,846 distinct paths, 111 strata).

## 1. The answer

**Reading each bucket against its own day-matched null does not change register 130's reading. Changing the unit reverses it.**

- **The rebuild is exact.** The script rebuilds every stratum from the journal and matches the emitted `vol_regime.json` on all 2,498 checks (cell counts, medians, win rates, nets, gaps, null 95th percentiles, clear flags), with no mismatch.
- **R-OP2, the register's candidate, stands in points under every null.** The points gap (the rest's median minus the top bucket's) exceeds the 95th percentile of the emitted null, of the same null on distinct paths, and of the day-matched null, on all four forward legs.
- **In ATR-at-entry units the same gap is negative on all four legs and clears under no null.** Read per bucket, the top bucket's ATR-unit median sits at the 99th to 100th percentile of its own day-matched null on all four legs, where its points median sits at 0. The two units give opposite verdicts, and both are extreme.
- **The top bucket's win rate, which has no unit, is unremarkable.** It sits at the 75th, 38th, 71st and 53rd percentile of its day-matched null (uk100, ger40, nas100, us30).
- **So the unit does not cancel for this cut.** The bucket is defined on ATR at entry, and ATR at entry varies inside a day. A within-day shuffle therefore still compares high-ATR rows with low-ATR rows of the same day. In points the losses of a high-ATR row are larger because the stop is ATR-scaled. In ATR units the fixed per-trade spread is a smaller share of a high ATR (table T5).
- **The scalp arms, the mechanism's named subject, are now measurable forward and show no top-bucket degradation in either unit.** The gap is negative on all eight forward strata in both units and clears under no null. The top bucket holds 21 to 39 distinct paths on 13 to 21 days.
- **Across the whole grid**, 52 forward strata are measurable. The gap's sign differs between the units in 15 of them. In points 6 strata clear the emitted null (the four R-OP2 forward legs, R-OP2 us30fut backtest, R-H1-DELAY10 ger40fut forward). In ATR units none clears under any null.

Register 130 names no unit. Whether R-OP2's reading stands depends on which unit its registration names, and that is the operator's ruling under E3.

## 2. What was rebuilt

Exactly `backtest/vol_regime.py`'s construction:

- **Legs:** uk100fut, ger40fut, nas100fut, us30fut.
- **Arms:** every variant in the journal (14).
- **Row filters:** rows opening in the lockbox span are dropped (15,049 rows). Rows need an `atr_entry`. No row lacks a percentile.
- **Windows:** backtest (open before 2026-08-04 00:00 UTC) and forward (open at or after go-live, 2026-08-14 15:04 UTC). Spent sealed windows (September, December) are ordinary tape, as in the module.
- **Field:** `atr_pctl` from the module's own function; buckets <50 / 50–80 / 80–95 / ≥95.
- **Stratum:** (arm, leg, window).
- **Distinct paths:** register 113, key `open_ts|direction|points`, first occurrence kept.

The journal is read with a plain reader, not through `open_journal`, because that door writes under `reports/`.

Statistics, each in points and in ATR-at-entry units (points ÷ the row's own `atr_entry`):

- **median** and **win rate** (share above zero);
- **expectancy term** = win% × median win − loss% × median loss, where a zero-point trade is neither;
- **worst week** = the lowest ISO-week sum among weeks holding a path;
- **tail-carry, winning side** = largest win ÷ gross win; **tail-carry, losing side** = largest loss ÷ gross loss.

Nulls, all 1,000 draws on distinct paths, audit seed 1302 (not a registered seed):

- **day null** — bucket labels shuffled within each UTC day of the stratum. A bucket's statistic under this null is what the days it sits on give.
- **stratum null** — labels shuffled across the whole stratum (register 130's construction, on paths).
- **emitted null** — register 130's own: labels shuffled across rows with the registered seeds 0–99. Used to check the emission.
- **day-matched gap** — the gap with the rest restricted to days that hold a top-bucket path, labels shuffled within the day. This is `backtest/row_review.py`'s `day_matched` / `day_null`.

"pct" is the share of null draws strictly below the observed value. A bucket is measurable at 10 or more distinct paths.

## 3. Side by side

### Register 130's own statistic

| arm | leg | top paths (days) | gap pts | emitted p95 | clears | gap xATR | row-null p95 | clears | day-matched gap pts | p95 | clears | day-matched gap xATR | p95 | clears |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-SCALP-H6 | uk100fut | 21 (13) | -3.64 | +1.26 | no | -0.055 | +0.042 | no | -3.05 | +1.64 | no | -0.034 | +0.035 | no |
| R-SCALP-H6 | ger40fut | 33 (19) | -12.25 | +2.07 | no | -0.029 | +0.010 | no | -14.29 | +6.23 | no | -0.040 | +0.027 | no |
| R-SCALP-H6 | nas100fut | 23 (14) | -26.99 | +6.05 | no | -0.024 | +0.016 | no | -25.93 | +8.95 | no | -0.022 | +0.016 | no |
| R-SCALP-H6 | us30fut | 31 (19) | -35.10 | +6.56 | no | -0.031 | +0.017 | no | -32.84 | +1.34 | no | -0.026 | +0.002 | no |
| R-SCALP-H6-REF | uk100fut | 24 (14) | -4.46 | +1.11 | no | -0.063 | +0.036 | no | -4.61 | +1.79 | no | -0.067 | +0.036 | no |
| R-SCALP-H6-REF | ger40fut | 39 (20) | -13.23 | +2.67 | no | -0.031 | +0.014 | no | -14.26 | +4.54 | no | -0.036 | +0.019 | no |
| R-SCALP-H6-REF | nas100fut | 27 (17) | -25.71 | +4.48 | no | -0.024 | +0.011 | no | -21.95 | +5.02 | no | -0.017 | +0.007 | no |
| R-SCALP-H6-REF | us30fut | 31 (21) | -31.19 | +4.43 | no | -0.029 | +0.010 | no | -28.69 | +4.77 | no | -0.024 | +0.011 | no |
| R-OP2 | uk100fut | 922 (41) | +1.09 | +0.18 | YES | -0.101 | +0.017 | no | +1.09 | +0.34 | YES | -0.080 | -0.002 | no |
| R-OP2 | ger40fut | 1115 (46) | +2.63 | +0.63 | YES | -0.059 | +0.024 | no | +2.66 | +0.85 | YES | -0.056 | +0.011 | no |
| R-OP2 | nas100fut | 1001 (45) | +7.71 | +0.92 | YES | -0.052 | +0.021 | no | +7.23 | +2.37 | YES | -0.044 | +0.000 | no |
| R-OP2 | us30fut | 1052 (49) | +8.77 | +0.83 | YES | -0.070 | +0.017 | no | +8.86 | +1.80 | YES | -0.062 | +0.004 | no |

The "row-null p95" for the ATR unit is the emitted construction recomputed in that unit on the registered seeds.

### Each bucket against its own day-matched null

pct = percentile of the observed value in the bucket's own within-day permutation null (share of draws strictly below).

| arm | leg | bucket | rows / paths / days | median pts | xATR | pct pts | pct xATR | win | pct | exp pts | xATR | pct pts | pct xATR | worst week pts | xATR | tail-carry win pts | xATR | tail-carry loss pts | xATR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-SCALP-H6 | uk100fut | <50 | 215 / 215 / 77 | +2.41 | +0.329 | 0.0 | 0.0 | 85.6% | 22.9 | -0.82 | -0.093 | 15.4 | 9.5 | -55.3 (2026-W41) | -7.27 (2026-W41) | 0.009 | 0.007 | 0.043 | 0.033 |
| R-SCALP-H6 | uk100fut | 50-80 | 144 / 144 / 79 | +4.86 | +0.395 | 100.0 | 100.0 | 86.8% | 76.3 | -0.41 | +0.004 | 62.1 | 84.5 | -47.2 (2026-W51) | -3.18 (2026-W51) | 0.016 | 0.016 | 0.066 | 0.059 |
| R-SCALP-H6 | uk100fut | 80-95 | 53 / 53 / 33 | +6.85 | +0.420 | 100.0 | 100.0 | 83.0% | 67.1 | -1.29 | -0.085 | 57.0 | 80.9 | -71.5 (2026-W50) | -3.87 (2026-W50) | 0.164 | 0.144 | 0.138 | 0.125 |
| R-SCALP-H6 | uk100fut | >=95 | 21 / 21 / 13 | +7.25 | +0.424 | 99.7 | 99.7 | 66.7% | 2.5 | -5.47 | -0.321 | 8.5 | 22.6 | -81.8 (2026-W38) | -3.95 (2026-W38) | 0.094 | 0.074 | 0.231 | 0.211 |
| R-SCALP-H6 | ger40fut | <50 | 220 / 220 / 83 | +8.28 | +0.423 | 0.0 | 0.0 | 82.3% | 45.1 | -0.64 | -0.101 | 30.7 | 39.2 | -147.9 (2026-W34) | -8.94 (2026-W34) | 0.018 | 0.022 | 0.044 | 0.026 |
| R-SCALP-H6 | ger40fut | 50-80 | 141 / 141 / 70 | +15.32 | +0.455 | 100.0 | 100.0 | 82.3% | 36.6 | -3.30 | -0.074 | 24.8 | 48.3 | -303.3 (2026-W47) | -6.87 (2026-W47) | 0.014 | 0.009 | 0.056 | 0.045 |
| R-SCALP-H6 | ger40fut | 80-95 | 66 / 66 / 44 | +21.59 | +0.468 | 100.0 | 100.0 | 72.7% | 20.9 | -15.30 | -0.348 | 17.2 | 33.2 | -308.1 (2026-W47) | -5.67 (2026-W47) | 0.030 | 0.033 | 0.081 | 0.071 |
| R-SCALP-H6 | ger40fut | >=95 | 33 / 33 / 19 | +23.55 | +0.470 | 100.0 | 100.0 | 78.8% | 81.1 | -13.47 | -0.162 | 68.5 | 92.2 | -479.1 (2026-W47) | -7.09 (2026-W47) | 0.068 | 0.073 | 0.165 | 0.143 |
| R-SCALP-H6 | nas100fut | <50 | 155 / 155 / 63 | +13.09 | +0.440 | 0.0 | 0.0 | 80.0% | 33.7 | -5.92 | -0.153 | 23.0 | 33.7 | -329.0 (2026-W48) | -7.23 (2026-W39) | 0.017 | 0.009 | 0.067 | 0.034 |
| R-SCALP-H6 | nas100fut | 50-80 | 157 / 157 / 70 | +21.05 | +0.461 | 56.4 | 56.4 | 81.5% | 28.2 | -2.10 | -0.090 | 36.6 | 29.3 | -620.5 (2026-W39) | -16.47 (2026-W39) | 0.014 | 0.008 | 0.061 | 0.036 |
| R-SCALP-H6 | nas100fut | 80-95 | 67 / 67 / 43 | +28.65 | +0.471 | 100.0 | 100.0 | 79.1% | 64.0 | -16.19 | -0.154 | 51.3 | 76.5 | -439.7 (2026-W45) | -5.04 (2026-W45) | 0.038 | 0.019 | 0.133 | 0.072 |
| R-SCALP-H6 | nas100fut | >=95 | 23 / 23 / 14 | +46.09 | +0.481 | 99.9 | 99.9 | 69.6% | 54.8 | -42.89 | -0.427 | 76.5 | 75.9 | -1140.8 (2026-W45) | -7.63 (2026-W45) | 0.296 | 0.241 | 0.245 | 0.166 |
| R-SCALP-H6 | us30fut | <50 | 152 / 152 / 68 | +13.84 | +0.421 | 0.0 | 0.0 | 81.6% | 14.1 | -2.43 | -0.127 | 45.2 | 12.7 | -247.6 (2026-W45) | -7.19 (2026-W37) | 0.015 | 0.009 | 0.056 | 0.038 |
| R-SCALP-H6 | us30fut | 50-80 | 197 / 197 / 79 | +25.35 | +0.454 | 96.5 | 96.5 | 81.2% | 40.8 | -6.73 | -0.106 | 29.5 | 48.9 | -686.5 (2026-W51) | -12.75 (2026-W37) | 0.010 | 0.006 | 0.044 | 0.027 |
| R-SCALP-H6 | us30fut | 80-95 | 95 / 95 / 56 | +35.89 | +0.466 | 100.0 | 100.0 | 81.1% | 63.0 | -6.27 | -0.099 | 48.7 | 73.2 | -339.5 (2026-W36) | -4.88 (2026-W36) | 0.027 | 0.014 | 0.097 | 0.059 |
| R-SCALP-H6 | us30fut | >=95 | 31 / 31 / 19 | +57.33 | +0.478 | 100.0 | 100.0 | 87.1% | 74.7 | +15.89 | +0.154 | 84.1 | 89.5 | -404.0 (2026-W50) | -2.03 (2026-W50) | 0.163 | 0.114 | 0.383 | 0.319 |
| R-SCALP-H6-REF | uk100fut | <50 | 208 / 208 / 77 | +2.40 | +0.326 | 0.0 | 0.0 | 83.7% | 33.9 | -0.93 | -0.154 | 41.0 | 16.7 | -67.0 (2026-W41) | -9.70 (2026-W41) | 0.009 | 0.007 | 0.041 | 0.031 |
| R-SCALP-H6-REF | uk100fut | 50-80 | 141 / 141 / 76 | +4.84 | +0.394 | 100.0 | 100.0 | 82.3% | 41.8 | -2.08 | -0.132 | 22.4 | 53.8 | -96.2 (2026-W51) | -6.58 (2026-W51) | 0.016 | 0.016 | 0.051 | 0.045 |
| R-SCALP-H6-REF | uk100fut | 80-95 | 52 / 52 / 36 | +6.96 | +0.421 | 100.0 | 100.0 | 86.5% | 96.6 | +0.12 | +0.020 | 90.5 | 98.4 | -44.6 (2026-W42) | -2.58 (2026-W42) | 0.029 | 0.023 | 0.179 | 0.162 |
| R-SCALP-H6-REF | uk100fut | >=95 | 24 / 24 / 14 | +8.05 | +0.430 | 100.0 | 100.0 | 62.5% | 0.4 | -9.04 | -0.682 | 2.5 | 2.7 | -79.4 (2026-W38) | -4.30 (2026-W36) | 0.084 | 0.069 | 0.179 | 0.148 |
| R-SCALP-H6-REF | ger40fut | <50 | 218 / 218 / 82 | +8.39 | +0.424 | 0.0 | 0.0 | 83.0% | 66.2 | -1.53 | -0.076 | 30.4 | 66.1 | -225.2 (2026-W52) | -9.87 (2026-W52) | 0.019 | 0.023 | 0.043 | 0.027 |
| R-SCALP-H6-REF | ger40fut | 50-80 | 132 / 132 / 66 | +15.49 | +0.456 | 100.0 | 100.0 | 80.3% | 60.1 | -3.90 | -0.132 | 37.8 | 71.5 | -474.8 (2026-W51) | -10.06 (2026-W51) | 0.013 | 0.010 | 0.110 | 0.089 |
| R-SCALP-H6-REF | ger40fut | 80-95 | 63 / 63 / 44 | +18.62 | +0.463 | 100.0 | 100.0 | 66.7% | 0.3 | -24.43 | -0.530 | 0.7 | 1.3 | -378.1 (2026-W47) | -7.11 (2026-W47) | 0.035 | 0.029 | 0.067 | 0.061 |
| R-SCALP-H6-REF | ger40fut | >=95 | 39 / 39 / 20 | +24.22 | +0.471 | 100.0 | 100.0 | 84.6% | 88.5 | -3.42 | +0.013 | 93.5 | 95.7 | -239.1 (2026-W47) | -3.61 (2026-W47) | 0.055 | 0.061 | 0.195 | 0.167 |
| R-SCALP-H6-REF | nas100fut | <50 | 151 / 151 / 63 | +13.64 | +0.442 | 0.0 | 0.0 | 82.1% | 95.9 | -1.96 | -0.088 | 96.8 | 95.9 | -182.3 (2026-W38) | -6.39 (2026-W38) | 0.017 | 0.009 | 0.077 | 0.039 |
| R-SCALP-H6-REF | nas100fut | 50-80 | 151 / 151 / 70 | +20.65 | +0.460 | 44.9 | 44.9 | 75.5% | 1.7 | -16.80 | -0.271 | 3.1 | 2.1 | -693.0 (2026-W49) | -13.00 (2026-W39) | 0.017 | 0.009 | 0.044 | 0.028 |
| R-SCALP-H6-REF | nas100fut | 80-95 | 68 / 68 / 43 | +29.13 | +0.471 | 100.0 | 100.0 | 80.9% | 52.3 | -14.04 | -0.100 | 33.9 | 69.4 | -446.1 (2026-W48) | -3.57 (2026-W48) | 0.040 | 0.019 | 0.134 | 0.082 |
| R-SCALP-H6-REF | nas100fut | >=95 | 27 / 27 / 17 | +44.78 | +0.481 | 99.8 | 99.8 | 74.1% | 38.0 | -58.90 | -0.294 | 34.3 | 64.0 | -1169.2 (2026-W45) | -7.63 (2026-W45) | 0.230 | 0.177 | 0.219 | 0.143 |
| R-SCALP-H6-REF | us30fut | <50 | 148 / 148 / 67 | +13.87 | +0.421 | 0.0 | 0.0 | 85.1% | 26.8 | +0.06 | -0.021 | 45.6 | 24.7 | -160.4 (2026-W37) | -4.20 (2026-W37) | 0.015 | 0.009 | 0.070 | 0.046 |
| R-SCALP-H6-REF | us30fut | 50-80 | 191 / 191 / 81 | +25.00 | +0.453 | 92.0 | 92.6 | 82.7% | 67.3 | -4.72 | -0.061 | 60.9 | 71.1 | -598.9 (2026-W51) | -9.10 (2026-W42) | 0.011 | 0.007 | 0.049 | 0.031 |
| R-SCALP-H6-REF | us30fut | 80-95 | 96 / 96 / 56 | +36.11 | +0.466 | 100.0 | 100.0 | 85.4% | 77.4 | -1.94 | +0.031 | 56.5 | 85.9 | -254.6 (2026-W37) | -4.45 (2026-W37) | 0.025 | 0.013 | 0.119 | 0.076 |
| R-SCALP-H6-REF | us30fut | >=95 | 31 / 31 / 21 | +53.63 | +0.477 | 100.0 | 100.0 | 67.7% | 1.5 | -45.28 | -0.486 | 8.4 | 5.4 | -612.4 (2026-W47) | -3.95 (2026-W47) | 0.169 | 0.121 | 0.180 | 0.128 |
| R-OP2 | uk100fut | <50 | 5217 / 4521 / 110 | -2.45 | -0.326 | 100.0 | 0.0 | 23.5% | 0.0 | -1.52 | -0.206 | 79.4 | 0.0 | -488.6 (2026-W34) | -85.09 (2026-W34) | 0.008 | 0.008 | 0.002 | 0.002 |
| R-OP2 | uk100fut | 50-80 | 3471 / 3033 / 96 | -3.11 | -0.236 | 0.0 | 100.0 | 28.2% | 100.0 | -1.82 | -0.144 | 0.1 | 99.4 | -526.6 (2026-W43) | -39.31 (2026-W43) | 0.009 | 0.009 | 0.003 | 0.004 |
| R-OP2 | uk100fut | 80-95 | 1843 / 1519 / 76 | -3.59 | -0.206 | 0.0 | 100.0 | 27.4% | 78.6 | -2.10 | -0.124 | 0.0 | 98.4 | -393.4 (2026-W39) | -22.42 (2026-W39) | 0.016 | 0.014 | 0.012 | 0.010 |
| R-OP2 | uk100fut | >=95 | 1153 / 922 / 41 | -3.80 | -0.171 | 0.0 | 100.0 | 28.4% | 75.3 | -1.95 | -0.081 | 0.4 | 99.6 | -271.2 (2026-W40) | -11.37 (2026-W40) | 0.032 | 0.035 | 0.016 | 0.018 |
| R-OP2 | ger40fut | <50 | 5619 / 4941 / 110 | -4.39 | -0.228 | 100.0 | 0.0 | 29.5% | 0.0 | -2.07 | -0.117 | 51.3 | 0.0 | -826.0 (2026-W42) | -36.91 (2026-W42) | 0.006 | 0.005 | 0.003 | 0.003 |
| R-OP2 | ger40fut | 50-80 | 3233 / 2844 / 94 | -6.56 | -0.178 | 0.0 | 98.3 | 32.5% | 98.2 | -2.63 | -0.074 | 3.6 | 99.8 | -593.0 (2026-W34) | -18.09 (2026-W34) | 0.008 | 0.008 | 0.003 | 0.003 |
| R-OP2 | ger40fut | 80-95 | 2032 / 1734 / 80 | -7.62 | -0.162 | 0.0 | 99.4 | 32.2% | 93.3 | -3.32 | -0.077 | 0.3 | 87.4 | -589.4 (2026-W46) | -11.32 (2026-W46) | 0.012 | 0.012 | 0.011 | 0.008 |
| R-OP2 | ger40fut | >=95 | 1372 / 1115 / 46 | -7.73 | -0.140 | 0.0 | 100.0 | 30.8% | 37.8 | -4.78 | -0.078 | 0.0 | 70.8 | -1335.7 (2026-W45) | -20.74 (2026-W45) | 0.023 | 0.028 | 0.015 | 0.019 |
| R-OP2 | nas100fut | <50 | 5395 / 4962 / 102 | -7.20 | -0.215 | 100.0 | 0.0 | 30.4% | 14.9 | -3.47 | -0.109 | 35.8 | 0.0 | -1394.3 (2026-W34) | -52.06 (2026-W41) | 0.011 | 0.017 | 0.002 | 0.002 |
| R-OP2 | nas100fut | 50-80 | 4458 / 3856 / 104 | -9.46 | -0.177 | 15.3 | 89.9 | 31.9% | 81.9 | -3.65 | -0.079 | 75.1 | 91.1 | -841.0 (2026-W48) | -10.41 (2026-W36) | 0.012 | 0.013 | 0.002 | 0.002 |
| R-OP2 | nas100fut | 80-95 | 2244 / 1892 / 88 | -11.91 | -0.166 | 0.0 | 96.7 | 30.7% | 33.7 | -4.92 | -0.080 | 1.2 | 58.5 | -1020.3 (2026-W46) | -11.06 (2026-W40) | 0.014 | 0.010 | 0.010 | 0.007 |
| R-OP2 | nas100fut | >=95 | 1252 / 1001 / 45 | -16.14 | -0.142 | 0.0 | 99.0 | 32.0% | 70.6 | -4.09 | -0.037 | 9.1 | 96.8 | -1012.2 (2026-W45) | -5.15 (2026-W45) | 0.021 | 0.026 | 0.006 | 0.005 |
| R-OP2 | us30fut | <50 | 6379 / 5746 / 100 | -7.17 | -0.230 | 100.0 | 0.0 | 29.5% | 9.7 | -3.62 | -0.121 | 96.2 | 0.0 | -1937.8 (2026-W49) | -49.50 (2026-W34) | 0.007 | 0.005 | 0.002 | 0.001 |
| R-OP2 | us30fut | 50-80 | 5047 / 4346 / 108 | -11.20 | -0.190 | 0.0 | 65.4 | 31.2% | 59.1 | -4.27 | -0.074 | 0.7 | 97.7 | -1645.0 (2026-W51) | -26.14 (2026-W36) | 0.009 | 0.007 | 0.004 | 0.003 |
| R-OP2 | us30fut | 80-95 | 2325 / 2006 / 91 | -15.37 | -0.175 | 0.0 | 97.9 | 32.4% | 90.3 | -5.92 | -0.081 | 0.0 | 69.2 | -1474.5 (2026-W49) | -15.29 (2026-W37) | 0.015 | 0.013 | 0.003 | 0.004 |
| R-OP2 | us30fut | >=95 | 1282 / 1052 / 49 | -17.52 | -0.134 | 0.0 | 100.0 | 33.4% | 53.4 | -4.80 | -0.040 | 0.3 | 91.0 | -1040.6 (2026-W40) | -9.10 (2026-W40) | 0.022 | 0.022 | 0.006 | 0.006 |

What the table shows:

- **Median.** For R-OP2 the two units point opposite ways in the lowest and the top bucket on every leg (percentile 100 against 0, and 0 against 99–100). For the scalp arms the median rises with the bucket in both units, because the target is 0.5 × ATR less a fixed 1.3 to 2.6 points (T5). There the median is reading the bracket.
- **Win rate.** The scalp top bucket is below its day null's 5th percentile on three of eight strata (uk100fut on both arms, us30fut on the refined arm) and unremarkable on the other five.
- **Expectancy term.** It is negative in points in seven of the eight scalp top-bucket cells, all of which have a positive median and a win rate of 62% to 85%. Against the day null it is below the 5th percentile in one of the eight.
- **Worst week.** The worst week is a different week in the two units in 70 of 339 measurable cells across the grid.
- **Tail-carry.** The scalp top buckets carry 17% to 38% of gross loss in one trade (us30fut R-SCALP-H6: 38%), while the winning side stays under the 25% cap in seven of eight.

### What each unit still carries

| arm | leg | bucket | paths | median ATR at entry | median spread / ATR | target exits | median 0.5xATR minus points on target exits |
|---|---|---|---|---|---|---|---|
| R-OP2 | ger40fut | <50 | 4941 | 20.51 | 0.073 | 0 | — |
| R-OP2 | ger40fut | 50-80 | 2844 | 37.49 | 0.040 | 0 | — |
| R-OP2 | ger40fut | 80-95 | 1734 | 48.11 | 0.031 | 0 | — |
| R-OP2 | ger40fut | >=95 | 1115 | 59.33 | 0.025 | 0 | — |
| R-OP2 | nas100fut | <50 | 4962 | 36.58 | 0.049 | 0 | — |
| R-OP2 | nas100fut | 50-80 | 3856 | 52.53 | 0.034 | 0 | — |
| R-OP2 | nas100fut | 80-95 | 1892 | 71.86 | 0.025 | 0 | — |
| R-OP2 | nas100fut | >=95 | 1001 | 109.76 | 0.016 | 0 | — |
| R-OP2 | uk100fut | <50 | 4521 | 7.59 | 0.171 | 0 | — |
| R-OP2 | uk100fut | 50-80 | 3033 | 13.21 | 0.098 | 0 | — |
| R-OP2 | uk100fut | 80-95 | 1519 | 17.29 | 0.075 | 0 | — |
| R-OP2 | uk100fut | >=95 | 922 | 22.42 | 0.058 | 0 | — |
| R-OP2 | us30fut | <50 | 5746 | 34.71 | 0.075 | 0 | — |
| R-OP2 | us30fut | 50-80 | 4346 | 61.25 | 0.042 | 0 | — |
| R-OP2 | us30fut | 80-95 | 2006 | 88.89 | 0.029 | 0 | — |
| R-OP2 | us30fut | >=95 | 1052 | 126.25 | 0.021 | 0 | — |
| R-SCALP-H6 | ger40fut | <50 | 220 | 22.09 | 0.068 | 180 | 1.50 |
| R-SCALP-H6 | ger40fut | 50-80 | 141 | 36.13 | 0.042 | 116 | 1.50 |
| R-SCALP-H6 | ger40fut | 80-95 | 66 | 49.01 | 0.031 | 47 | 1.50 |
| R-SCALP-H6 | ger40fut | >=95 | 33 | 56.73 | 0.026 | 25 | 1.50 |
| R-SCALP-H6 | nas100fut | <50 | 155 | 33.80 | 0.053 | 124 | 1.80 |
| R-SCALP-H6 | nas100fut | 50-80 | 157 | 49.09 | 0.037 | 128 | 1.80 |
| R-SCALP-H6 | nas100fut | 80-95 | 67 | 66.87 | 0.027 | 53 | 1.80 |
| R-SCALP-H6 | nas100fut | >=95 | 23 | 110.79 | 0.016 | 15 | 1.80 |
| R-SCALP-H6 | uk100fut | <50 | 215 | 7.96 | 0.163 | 179 | 1.30 |
| R-SCALP-H6 | uk100fut | 50-80 | 144 | 12.84 | 0.101 | 121 | 1.30 |
| R-SCALP-H6 | uk100fut | 80-95 | 53 | 16.94 | 0.077 | 43 | 1.30 |
| R-SCALP-H6 | uk100fut | >=95 | 21 | 21.10 | 0.062 | 14 | 1.30 |
| R-SCALP-H6 | us30fut | <50 | 152 | 34.64 | 0.075 | 124 | 2.60 |
| R-SCALP-H6 | us30fut | 50-80 | 197 | 61.35 | 0.042 | 160 | 2.60 |
| R-SCALP-H6 | us30fut | 80-95 | 95 | 85.81 | 0.030 | 76 | 2.60 |
| R-SCALP-H6 | us30fut | >=95 | 31 | 136.38 | 0.019 | 26 | 2.60 |
| R-SCALP-H6-REF | ger40fut | <50 | 218 | 22.14 | 0.068 | 180 | 1.50 |
| R-SCALP-H6-REF | ger40fut | 50-80 | 132 | 36.59 | 0.041 | 106 | 1.50 |
| R-SCALP-H6-REF | ger40fut | 80-95 | 63 | 49.16 | 0.031 | 41 | 1.50 |
| R-SCALP-H6-REF | ger40fut | >=95 | 39 | 56.73 | 0.026 | 30 | 1.50 |
| R-SCALP-H6-REF | nas100fut | <50 | 151 | 35.06 | 0.051 | 124 | 1.80 |
| R-SCALP-H6-REF | nas100fut | 50-80 | 151 | 48.69 | 0.037 | 114 | 1.80 |
| R-SCALP-H6-REF | nas100fut | 80-95 | 68 | 66.98 | 0.027 | 55 | 1.80 |
| R-SCALP-H6-REF | nas100fut | >=95 | 27 | 110.79 | 0.016 | 19 | 1.80 |
| R-SCALP-H6-REF | uk100fut | <50 | 208 | 7.98 | 0.163 | 171 | 1.30 |
| R-SCALP-H6-REF | uk100fut | 50-80 | 141 | 12.98 | 0.100 | 114 | 1.30 |
| R-SCALP-H6-REF | uk100fut | 80-95 | 52 | 17.04 | 0.076 | 45 | 1.30 |
| R-SCALP-H6-REF | uk100fut | >=95 | 24 | 21.01 | 0.062 | 15 | 1.30 |
| R-SCALP-H6-REF | us30fut | <50 | 148 | 34.36 | 0.076 | 123 | 2.60 |
| R-SCALP-H6-REF | us30fut | 50-80 | 191 | 61.04 | 0.043 | 158 | 2.60 |
| R-SCALP-H6-REF | us30fut | 80-95 | 96 | 83.00 | 0.032 | 81 | 2.60 |
| R-SCALP-H6-REF | us30fut | >=95 | 31 | 131.19 | 0.020 | 20 | 2.60 |

### The random book beside the arm

| book | n | median | win | exp | worst week | tail-carry win | tail-carry loss |
|---|---|---|---|---|---|---|---|
| B-RANDOM seed 60 (A0 fixture), R-SCALP-H6 management, us30fut, forward | 1108 | +18.38 | 79.0% | -7.42 | -1145.7 | 0.017 | 0.018 |
| R-SCALP-H6, us30fut, forward, all buckets | 475 | +22.86 | 81.7% | -2.73 | -810.6 | 0.027 | 0.038 |
| R-SCALP-H6-REF, us30fut, forward, all buckets | 466 | +22.72 | 83.0% | -4.40 | -793.2 | 0.024 | 0.038 |

A random-entry book under the scalp management has a median of +18.38 points and a 79.0% win rate. The arm's +22.86 and 81.7% are mostly the management. The fixture book carries no ATR at entry, so this comparison is in points only.

## 4. The two nulls, in numbers

| arm | leg | bucket | paths | days | days shared with another bucket | paths on shared days | median pts | stratum null p05..p95 | day null p05..p95 | median xATR | stratum null p05..p95 | day null p05..p95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-SCALP-H6 | uk100fut | <50 | 215 | 77 | 63 | 170 | +2.41 | +3.34..+3.88 | +2.98..+3.34 | +0.329 | +0.363..+0.377 | +0.350..+0.363 |
| R-SCALP-H6 | uk100fut | 50-80 | 144 | 79 | 73 | 136 | +4.86 | +3.22..+4.04 | +3.60..+4.22 | +0.395 | +0.358..+0.379 | +0.368..+0.383 |
| R-SCALP-H6 | uk100fut | 80-95 | 53 | 33 | 33 | 53 | +6.85 | +2.90..+4.23 | +4.20..+6.07 | +0.420 | +0.350..+0.383 | +0.383..+0.412 |
| R-SCALP-H6 | uk100fut | >=95 | 21 | 13 | 13 | 21 | +7.25 | +2.41..+4.58 | +3.61..+6.49 | +0.424 | +0.325..+0.390 | +0.368..+0.417 |
| R-SCALP-H6 | ger40fut | <50 | 220 | 83 | 70 | 185 | +8.28 | +10.99..+12.74 | +10.28..+11.10 | +0.423 | +0.440..+0.447 | +0.436..+0.441 |
| R-SCALP-H6 | ger40fut | 50-80 | 141 | 70 | 67 | 131 | +15.32 | +10.54..+13.09 | +12.49..+13.80 | +0.455 | +0.438..+0.449 | +0.447..+0.451 |
| R-SCALP-H6 | ger40fut | 80-95 | 66 | 44 | 42 | 63 | +21.59 | +10.11..+13.70 | +11.41..+16.09 | +0.468 | +0.435..+0.451 | +0.442..+0.457 |
| R-SCALP-H6 | ger40fut | >=95 | 33 | 19 | 18 | 30 | +23.55 | +8.94..+14.94 | +8.45..+18.76 | +0.470 | +0.428..+0.455 | +0.425..+0.463 |
| R-SCALP-H6 | nas100fut | <50 | 155 | 63 | 51 | 121 | +13.09 | +18.17..+20.86 | +15.10..+17.30 | +0.440 | +0.455..+0.460 | +0.447..+0.453 |
| R-SCALP-H6 | nas100fut | 50-80 | 157 | 70 | 64 | 142 | +21.05 | +18.16..+21.00 | +20.15..+22.11 | +0.461 | +0.455..+0.460 | +0.459..+0.462 |
| R-SCALP-H6 | nas100fut | 80-95 | 67 | 43 | 40 | 64 | +28.65 | +16.91..+22.36 | +21.54..+25.49 | +0.471 | +0.452..+0.463 | +0.461..+0.467 |
| R-SCALP-H6 | nas100fut | >=95 | 23 | 14 | 14 | 23 | +46.09 | +13.85..+24.87 | +17.09..+36.70 | +0.481 | +0.442..+0.466 | +0.452..+0.477 |
| R-SCALP-H6 | us30fut | <50 | 152 | 68 | 61 | 134 | +13.84 | +20.83..+25.05 | +17.20..+19.94 | +0.421 | +0.444..+0.453 | +0.434..+0.442 |
| R-SCALP-H6 | us30fut | 50-80 | 197 | 79 | 74 | 191 | +25.35 | +21.10..+24.96 | +22.61..+25.08 | +0.454 | +0.445..+0.453 | +0.449..+0.453 |
| R-SCALP-H6 | us30fut | 80-95 | 95 | 56 | 52 | 91 | +35.89 | +19.73..+26.47 | +25.21..+29.80 | +0.466 | +0.442..+0.455 | +0.453..+0.460 |
| R-SCALP-H6 | us30fut | >=95 | 31 | 19 | 19 | 31 | +57.33 | +17.42..+28.65 | +27.62..+39.96 | +0.478 | +0.435..+0.458 | +0.457..+0.469 |
| R-SCALP-H6-REF | uk100fut | <50 | 208 | 77 | 65 | 174 | +2.40 | +3.27..+3.92 | +2.92..+3.33 | +0.326 | +0.359..+0.375 | +0.348..+0.361 |
| R-SCALP-H6-REF | uk100fut | 50-80 | 141 | 76 | 69 | 132 | +4.84 | +3.19..+4.03 | +3.59..+4.25 | +0.394 | +0.355..+0.378 | +0.368..+0.383 |
| R-SCALP-H6-REF | uk100fut | 80-95 | 52 | 36 | 35 | 51 | +6.96 | +2.86..+4.23 | +4.02..+6.00 | +0.421 | +0.346..+0.382 | +0.378..+0.411 |
| R-SCALP-H6-REF | uk100fut | >=95 | 24 | 14 | 14 | 24 | +8.05 | +2.42..+4.54 | +3.29..+6.57 | +0.430 | +0.325..+0.388 | +0.357..+0.417 |
| R-SCALP-H6-REF | ger40fut | <50 | 218 | 82 | 69 | 182 | +8.39 | +10.71..+12.61 | +10.04..+10.99 | +0.424 | +0.439..+0.447 | +0.435..+0.440 |
| R-SCALP-H6-REF | ger40fut | 50-80 | 132 | 66 | 62 | 121 | +15.49 | +10.28..+12.91 | +12.11..+13.66 | +0.456 | +0.436..+0.448 | +0.445..+0.450 |
| R-SCALP-H6-REF | ger40fut | 80-95 | 63 | 44 | 43 | 61 | +18.62 | +9.61..+13.47 | +10.59..+16.10 | +0.463 | +0.432..+0.450 | +0.438..+0.457 |
| R-SCALP-H6-REF | ger40fut | >=95 | 39 | 20 | 19 | 36 | +24.22 | +8.94..+14.41 | +10.15..+18.86 | +0.471 | +0.428..+0.453 | +0.436..+0.463 |
| R-SCALP-H6-REF | nas100fut | <50 | 151 | 63 | 53 | 123 | +13.64 | +18.16..+21.05 | +15.32..+17.54 | +0.442 | +0.455..+0.461 | +0.447..+0.453 |
| R-SCALP-H6-REF | nas100fut | 50-80 | 151 | 70 | 63 | 136 | +20.65 | +18.12..+20.86 | +19.94..+21.37 | +0.460 | +0.455..+0.460 | +0.458..+0.461 |
| R-SCALP-H6-REF | nas100fut | 80-95 | 68 | 43 | 39 | 61 | +29.13 | +16.98..+21.95 | +22.02..+25.93 | +0.471 | +0.452..+0.462 | +0.462..+0.468 |
| R-SCALP-H6-REF | nas100fut | >=95 | 27 | 17 | 17 | 27 | +44.78 | +15.04..+24.69 | +20.07..+37.96 | +0.481 | +0.447..+0.466 | +0.459..+0.477 |
| R-SCALP-H6-REF | us30fut | <50 | 148 | 67 | 60 | 130 | +13.87 | +20.72..+24.96 | +17.41..+20.08 | +0.421 | +0.444..+0.453 | +0.435..+0.443 |
| R-SCALP-H6-REF | us30fut | 50-80 | 191 | 81 | 76 | 186 | +25.00 | +21.05..+24.58 | +22.56..+25.06 | +0.453 | +0.445..+0.452 | +0.448..+0.453 |
| R-SCALP-H6-REF | us30fut | 80-95 | 96 | 56 | 52 | 91 | +36.11 | +19.67..+25.54 | +24.91..+29.50 | +0.466 | +0.442..+0.454 | +0.453..+0.459 |
| R-SCALP-H6-REF | us30fut | >=95 | 31 | 21 | 21 | 31 | +53.63 | +17.35..+28.40 | +22.99..+35.89 | +0.477 | +0.435..+0.458 | +0.449..+0.466 |
| R-OP2 | uk100fut | <50 | 4521 | 110 | 96 | 4355 | -2.45 | -2.80..-2.69 | -2.74..-2.64 | -0.326 | -0.268..-0.254 | -0.284..-0.271 |
| R-OP2 | uk100fut | 50-80 | 3033 | 96 | 96 | 3033 | -3.11 | -2.82..-2.66 | -2.84..-2.69 | -0.236 | -0.270..-0.250 | -0.271..-0.255 |
| R-OP2 | uk100fut | 80-95 | 1519 | 76 | 76 | 1519 | -3.59 | -2.87..-2.61 | -2.91..-2.64 | -0.206 | -0.275..-0.250 | -0.255..-0.228 |
| R-OP2 | uk100fut | >=95 | 922 | 41 | 41 | 922 | -3.80 | -2.92..-2.56 | -3.09..-2.74 | -0.171 | -0.281..-0.240 | -0.233..-0.203 |
| R-OP2 | ger40fut | <50 | 4941 | 110 | 92 | 4839 | -4.39 | -5.43..-5.08 | -5.19..-4.89 | -0.228 | -0.198..-0.185 | -0.202..-0.191 |
| R-OP2 | ger40fut | 50-80 | 2844 | 94 | 93 | 2841 | -6.56 | -5.51..-4.99 | -5.52..-4.99 | -0.178 | -0.202..-0.181 | -0.201..-0.182 |
| R-OP2 | ger40fut | 80-95 | 1734 | 80 | 80 | 1734 | -7.62 | -5.59..-4.87 | -5.96..-5.28 | -0.162 | -0.206..-0.177 | -0.198..-0.170 |
| R-OP2 | ger40fut | >=95 | 1115 | 46 | 46 | 1115 | -7.73 | -5.68..-4.80 | -6.11..-5.27 | -0.140 | -0.211..-0.172 | -0.192..-0.161 |
| R-OP2 | nas100fut | <50 | 4962 | 102 | 95 | 4857 | -7.20 | -8.99..-8.45 | -8.24..-7.74 | -0.215 | -0.195..-0.179 | -0.203..-0.192 |
| R-OP2 | nas100fut | 50-80 | 3856 | 104 | 102 | 3836 | -9.46 | -9.11..-8.34 | -9.66..-8.81 | -0.177 | -0.196..-0.176 | -0.193..-0.175 |
| R-OP2 | nas100fut | 80-95 | 1892 | 88 | 87 | 1888 | -11.91 | -9.29..-8.17 | -10.00..-8.78 | -0.166 | -0.200..-0.173 | -0.195..-0.168 |
| R-OP2 | nas100fut | >=95 | 1001 | 45 | 44 | 992 | -16.14 | -9.50..-7.80 | -11.54..-9.54 | -0.142 | -0.205..-0.167 | -0.177..-0.147 |
| R-OP2 | us30fut | <50 | 5746 | 100 | 97 | 5719 | -7.17 | -9.34..-8.68 | -9.00..-8.51 | -0.230 | -0.204..-0.190 | -0.214..-0.202 |
| R-OP2 | us30fut | 50-80 | 4346 | 108 | 100 | 4245 | -11.20 | -9.45..-8.63 | -9.55..-8.76 | -0.190 | -0.206..-0.189 | -0.200..-0.184 |
| R-OP2 | us30fut | 80-95 | 2006 | 91 | 89 | 1989 | -15.37 | -9.70..-8.38 | -9.90..-8.61 | -0.175 | -0.211..-0.182 | -0.204..-0.179 |
| R-OP2 | us30fut | >=95 | 1052 | 49 | 48 | 1043 | -17.52 | -9.97..-8.04 | -10.79..-8.62 | -0.134 | -0.216..-0.177 | -0.189..-0.155 |

- **Days.** The top bucket sits on 13 to 21 days for the scalp arms (of 90 to 97 days in the stratum) and 41 to 49 days for R-OP2 (of 111 to 114). Across the 52 measurable forward top-bucket cells the median is 37.5 days, and 9 sit on fewer than 20.
- **Shared days.** Only 2.1% of paths sit on a day that holds a single bucket, so nearly every row takes part in the within-day shuffle.
- **Where the day null sits.** It is centred nearer the observed value than the stratum null, because high-ATR days are different days. Scalp us30fut top bucket, points median +57.33: stratum null 5th–95th percentile +17.42..+28.65, day null +27.62..+39.96.
- **R-OP2's bar.** The day-matched 95th percentile for the points gap is 1.3 to 2.6 times the emitted one (0.34 against 0.18; 0.85 against 0.63; 2.37 against 0.92; 1.80 against 0.83). The gaps exceed both.
- **Verdict changes on the gap.** Two strata change, both marginal. R-H1-KNIFE us30fut forward does not clear the emitted null (+6.75 against 8.02) and clears day-matched (+9.18 against 8.45). R-OP2 nas100fut backtest clears the path-level stratum null (+2.89 against 2.88) and not the emitted or day-matched ones.
- **Verdict changes per bucket** (339 measurable cells; a "verdict" is above the null's 95th or below its 5th percentile):

| statistic | points: above-95th differs | points: below-5th differs | ATR: above-95th differs | ATR: below-5th differs |
|---|---|---|---|---|
| median | 13 | 17 | 19 | 12 |
| win rate | 15 | 10 | 15 | 10 |
| expectancy term | 22 | 37 | 34 | 12 |
| worst week | 22 | 43 | 25 | 30 |
| tail-carry, winning side | 13 | 36 | 17 | 33 |
| tail-carry, losing side | 12 | 47 | 13 | 17 |

  Worst week moves most: the stratum null marks 67 cells as below its 5th percentile in points, the day null 30.

## 5. Consistency definition for E3 — options, no pick

Each option assumes the registration names one unit from the arm's sizing rule, as the plan states.

**Option A — the current form, with the book printed beside.**
Keep median, win rate and the winning-side tail-carry cap as registered. Print the random book's median and win rate next to them, and print the other unit.
- Implies: no verdict moves. R-OP2's top-bucket candidate stays as emitted.
- Costs: almost nothing to build. The median and win rate still read the management (T4), and a cell with a positive median and a negative expectancy term still passes (47 of the 71 measurable positive-median cells in points).

**Option B — null-relative terms in the named unit.**
A cell is consistent when its expectancy term is above its own day-matched null's 95th percentile, its worst week is not below that null's 5th percentile, and tail-carry is at or under 25% on both sides. Median and win rate are printed, not gated. The other unit is printed and never overturns.
- Implies: the verdict for any volatility-conditioned cut depends on the unit named. R-OP2's top bucket fails in points (expectancy at the 0th to 9th percentile) and passes or nearly passes in ATR units (71st to 100th).
- Costs: 1,000 within-day shuffles per stratum (about three minutes for the whole grid, single process). Cells on few days get wide nulls. The unit question is moved to the registration, not removed.

**Option C — unit-agreement required.**
As B, but a cell is consistent only when both units agree on the sign of the expectancy term and on clearing. Where they disagree the cell is labelled "unit-dependent" (coined here: the two units give different verdicts on the same rows) and cannot be a candidate. Win rate against the day null and against the random book is the tie-free check.
- Implies: R-OP2's top-bucket candidate becomes unit-dependent. On this grid the gap's sign differs between units in 15 of 52 forward strata, and the expectancy term's sign in 17 of 339 cells.
- Costs: contradicts "the other unit is never used to overturn", so the plan's rule would need amending. Conservative: a real effect that exists in one unit only is not reported as a candidate.

**Option D — book-relative.**
The statistic is the arm minus the random book under identical management, matched on leg and day: the difference in expectancy term and in worst week, with tail-carry on both sides of the arm.
- Implies: the management and most of the unit drop out of the comparison, since arm and book share the bracket and the days. This is the plan's "median and win rate measure the management unless the random book is printed beside" taken to its end.
- Costs: depends on A3 (books stratified to the arm's leg, session and slot; the 200-book floor). Book rows need ATR at entry, which the fixture book lacks. The heaviest compute of the four.

## 6. Findings

A finding is CONFIRMED when a file under `review/A_fixtures/A2/` reproduces it.

1. **CONFIRMED — the unit does not cancel under a day-matched null when the bucket is cut on volatility.** R-OP2 forward, all four legs: top-bucket median at percentile 0 in points and 99–100 in ATR units, same rows, same shuffles. `a2_bucket_stats.csv` (columns `median_day_pct`), `a2_unit_disagreements.csv`, table T2.
2. **CONFIRMED — register 130's R-OP2 candidate is a points reading.** It clears 4 of 4 forward legs in points under every null and 0 of 4 in ATR units, where the gap is negative. The top bucket's win rate is unremarkable. `a2_gap.csv`, table T1. This agrees with `reports/sitting/dec_review_item3.md`.
3. **CONFIRMED — neither unit is neutral.** Points carry the ATR scale of the bracket. ATR units carry the fixed spread as a share of ATR, which falls from 0.17 to 0.06 across buckets on uk100fut. In ATR units R-OP2's lowest bucket reads at percentile 0 on all four legs. `a2_cost_share.csv`, table T5.
4. **CONFIRMED — median and win rate read the management.** Scalp target exits pay 0.5 × ATR less a fixed amount in every bucket. The random book under the same management has median +18.38 and win rate 79.0% against the arm's +22.86 and 81.7%. `a2_random_book.csv`, `a2_cost_share.csv`.
5. **CONFIRMED — a positive median hides a negative expectancy term.** 47 of 71 measurable cells with a positive points median have a negative expectancy term. `a2_bucket_stats.csv` (columns `median`, `exp`).
6. **CONFIRMED — a winning-side tail-carry cap misses loss-side concentration.** 13 measurable cells pass the 25% winning-side cap while one trade carries more than 25% of gross loss. The unit changes the winning-side cap verdict in 16 of 339 cells. `a2_bucket_stats.csv` (columns `tc_win`, `tc_loss`).
7. **CONFIRMED — the within-stratum and day-matched nulls give different verdicts**, in the counts of section 4, most for worst week. `a2_bucket_stats.csv` (columns `*_day_*`, `*_strat_*`), `a2_gap.csv`.
8. **CONFIRMED — the scalp arms' top bucket is measurable forward and shows no degradation on the registered statistic in either unit.** `a2_gap.csv`, `a2_reproduction.csv`. Register 130's text ("unmeasurable forward") describes the first emission, not the current one.
9. **PLAUSIBLE — the emitted null shuffles rows, not distinct paths**, so co-fired duplicates can land in different fake buckets. One marginal verdict differs (R-OP2 nas100fut backtest), but that comparison also differs in draw count (100 against 1,000). *Verify:* rerun the path-level null on the 100 registered seeds. Belongs with A5.
10. **PLAUSIBLE — the one-unit rule cannot be applied mechanically yet.** Register 130 names no unit, and I found no sizing rule per arm in `docs/VARIANTS.md` from which to choose one. *Verify:* A8 lists each arm's sizing rule beside its registrations.
11. **PLAUSIBLE — a within-day shuffle is still not a fair draw inside the day.** ATR percentile tracks time of day (the register already carries `atr_pctl_tod` for this). *Verify:* shuffle within day and half-hour slot and compare.

## 7. Limits

- **Tape.** The journal as it stood on 2026-12-28, opens through 2026-12-24. Artifacts past 2026-12-16 carry the roll-contamination note. The day-matched gap restricted to opens before 2026-12-16 gives the same verdicts on every headline stratum (`a2_gap.csv`, columns `dm_cut_*`); the per-bucket tables were not recomputed on that cut.
- **Not verified here.** That `atr_entry` is strictly prior (A4). The fill and cost conventions (A1): "after cost" means the journal's points as recorded.
- **Multiple comparisons.** 339 cells by six statistics by two units by two tails are read without correction. About 5% per tail is expected by chance.
- **Draws.** Percentiles come from 1,000 draws, so a percentile of 0 or 100 means "outside 1,000 draws".
- **Day.** The UTC date of the open, as in `row_review.py`, not the native session.
- **Shared fires.** Arms share fires, so strata are not independent of each other.
- **The expectancy term uses medians**, so it is itself blind to the size of the largest losses; the losing-side tail-carry is what shows those.
- **The random book** is one seed, one leg, one management, points only.
- **Tables** in this file are copied from the generated `review/A_fixtures/A2/a2_tables.md`; the CSVs carry the full grid, including backtest strata and the other eleven arms.

Re-run: `venv/bin/python tools/audit/a2_units.py` (about three minutes, one process; outputs are byte-identical across runs, checked against `MANIFEST.json`).
