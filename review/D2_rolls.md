# D2 — Roll detector validation

Programme Plan Stream D, item D2 (docket 4c). Store synced through 2026-12-30.
Audit only: no constant was tuned, nothing was fixed, nothing outside `review/` and `tools/audit/` was written.

Re-run: `venv/bin/python tools/audit/d2_rolls.py > review/A_fixtures/D2/console.txt` (about 25 s, one process; `--to 2026-12-30` is the default and pins the result).
Fixtures: `review/A_fixtures/D2/`.

## The answer

**At its provisional constants the basis detector is not sufficient on its own to drive a roll mask.** It finds almost every roll when it is given a trailing window of about three sessions, but it declares about as many non-rolls as rolls, and the one roll it misses is on the primary instrument.

Rolls found, per leg, by each way of running the unchanged detector (`BASIS_WINDOW` 3000, `ROLL_STEP` 8.0, `PERSIST` 60, all imported, none set):

| reading | uk100fut | ger40fut | nas100fut | us30fut | all | false positives |
|---|---|---|---|---|---|---|
| 1M bars, as designed (rolls of 2026-09 and 2026-12; the 1M history starts 2026-07) | 1 of 2 | 2 of 2 | 2 of 2 | 2 of 2 | **7 of 8** | 7 (uk 3, ger 0, nas 1, us30 3) |
| 15M bars, same clock span (window 200 bars, persistence 4 bars) | 5 of 6 | 6 of 6 | 6 of 6 | 6 of 6 | **23 of 24** | 21 (uk 7, ger 3, nas 5, us30 6) |
| 15M bars, same bar counts (window 3000 bars, persistence 60 bars) | 0 of 5 | 0 of 5 | 0 of 5 | 5 of 5 | **5 of 20** | 0 |

- The single miss in the first two readings is the same roll: **uk100fut, December 2026**. The outright settles it (hop at 2026-12-16 21:30Z).
- In the third reading the September 2025 roll cannot be evaluated on any leg (1,927 to 2,428 common bars exist before it; the window needs 3,000).
- The seven 1M false positives are all among the twenty-one 15M ones, so there are 21 distinct false declarations in 16.5 months against 24 real rolls.

**What it would take for a roll mask to be trusted** (evidence, not constants):

1. **Calendar first.** Every one of the 24 hops in the history falls in the expiry week, one to three days before the third Friday. A scheduled calendar bounds *which week*; it cannot give the bar, because the hop's time of day is not stable (uk100fut alone: 20:30Z, 23:00Z, 22:00Z, 20:30Z, 22:00Z, 21:30Z).
2. **The outright fixes the bar where one is on file.** Six leg-rolls have an outright; on all six the rolling future and the outright agree or part company at the same bar the basis steps on. This is the only evidence that needs no threshold.
3. **The detector as confirmation inside the scheduled week, not as the source.** Restricted to expiry weeks the detector has no false positives in this history and misses one roll of 24 (clock-span reading). Used alone across the whole tape it would mask 21 bars that are not rolls and leave the December 2026 uk100fut hop unmasked.
4. **A roll with neither outright nor detection needs a named fallback.** That case occurred once (it would have been uk100fut December 2026 had the March outrights not been registered three days before the hop).

So: "scheduled calendar, bar located by the outright, detector as cross-check" is supported by this history. "Detector alone" is not.

## How the detector was applied

`scripts/roll_detect.py:detect` was called unchanged. Basis = futures close minus cash close on bars both series hold.

- **1M**: window 3,000 common bars, persistence 60 bars. Scanned over the whole 1M history (2026-07-12 onward), and D0.2's own command (`run("2026-12-10", "2026-12-23")`) was run verbatim.
- **15M, same clock span**: the detector's 3,000 minutes and 60 minutes expressed in 15M bars: window 200 bars, persistence 4 bars. `ROLL_STEP` unchanged.
- **15M, same bar counts**: window 3,000 bars (about 31 sessions, six and a half weeks), persistence 60 bars (15 trading hours). `ROLL_STEP` unchanged.

Both 15M readings are reported. Neither window was chosen to make the detector fire; they are the two literal translations of the 1M constants.

A declaration counts as a roll only if its bar lies in a scheduled roll's expiry week (Monday 00:00Z to Saturday 00:00Z). Everything else is a false positive.

The **reference hop** (where the splice is, independent of the detector's threshold) is the largest single bar-to-bar change of the basis inside the expiry week. Step, SD and persistence below are the detector's own statistics evaluated at that bar, whether or not it fired.

## Scheduled rolls

`roll_scheduled` is the **third Friday of the contract month**: 2025-09-19, 2025-12-19, 2026-03-20, 2026-06-19, 2026-09-18, 2026-12-18.

- This is the exchange expiry convention for FTSE 100, DAX, Nasdaq-100 and Dow index futures, **assumed from general knowledge**. No file in the repository states an exchange calendar; `DATA.md` says only "~17th–18th" and "third Friday". Nothing was looked up.
- The provider's own hop date is not documented anywhere in the repository. Observed here it precedes the third Friday by 2 days on 16 leg-rolls, 3 days on 4 (all four legs, June 2026) and 1 day on 4 (ger40fut, nas100fut, us30fut in March 2026; ger40fut's is 00:15Z Thursday, i.e. Wednesday night's session).
- **Which four the order means.** Six quarterly rolls sit in the 15M history. The 1M history starts in July 2026, so exactly four rolls are visible *only* at 15M: **2025-09, 2025-12, 2026-03, 2026-06**. That is the most plausible reading of "the four 15M-history rolls"; 2026-09 (also in the 1M history) and 2026-12 (D0.2's span) are covered too.

## The table

One row per leg and scheduled roll; full file `review/A_fixtures/D2/roll_table.csv` (the required columns first, then the per-reading results). Times are bar opens, UTC. Step, SD and persistence come from the 1M reading where the 1M history covers the roll, otherwise from the 15M clock-span reading (`stats_from` in the file). `persisted_bars` counts bars after the hop bar that stay beyond the threshold without a break, capped at 1,999.

| leg | contract | roll_scheduled | roll_detected | detected_by | step (pts) | step (SD) | basis SD | persisted bars | 15M bar-count reading |
|---|---|---|---|---|---|---|---|---|---|
| uk100fut | 2025-09 | 2025-09-19 | 2025-09-17 20:30Z | basis-15M | 50.45 | 55.7 | 0.906 | ≥1999 | not evaluable |
| uk100fut | 2025-12 | 2025-12-19 | 2025-12-17 23:00Z | basis-15M | 24.00 | 17.9 | 1.338 | 778 | missed (0.9 SD) |
| uk100fut | 2026-03 | 2026-03-20 | 2026-03-18 22:00Z | basis-15M | 18.60 | 12.9 | 1.443 | 287 | missed (3.9 SD) |
| uk100fut | 2026-06 | 2026-06-19 | 2026-06-16 20:30Z | basis-15M + outright | 32.20 | 33.5 | 0.962 | 1402 | missed (4.6 SD) |
| uk100fut | 2026-09 | 2026-09-18 | 2026-09-16 22:05Z | basis-1M + basis-15M + outright | 60.10 | 63.0 | 0.955 | ≥1999 | missed (4.1 SD) |
| **uk100fut** | **2026-12** | 2026-12-18 | **2026-12-16 21:30Z** | **outright only** | 21.00 | 12.6 | 1.669 | **48** | missed (0.9 SD) |
| ger40fut | 2025-09 | 2025-09-19 | 2025-09-17 20:30Z | basis-15M | 129.60 | 63.6 | 2.037 | ≥1999 | not evaluable |
| ger40fut | 2025-12 | 2025-12-19 | 2025-12-17 23:00Z | basis-15M | 174.00 | 100.9 | 1.724 | ≥1999 | missed (6.1 SD) |
| ger40fut | 2026-03 | 2026-03-20 | 2026-03-19 00:15Z | basis-15M | 208.60 | 77.2 | 2.702 | ≥1999 | missed (5.9 SD) |
| ger40fut | 2026-06 | 2026-06-19 | 2026-06-16 20:30Z | basis-15M | 154.00 | 55.0 | 2.800 | ≥1999 | missed (4.6 SD) |
| ger40fut | 2026-09 | 2026-09-18 | 2026-09-16 22:02Z | basis-1M + basis-15M | 172.90 | 52.8 | 3.273 | ≥1999 | missed (5.3 SD) |
| ger40fut | 2026-12 | 2026-12-18 | 2026-12-16 21:30Z | basis-1M + basis-15M + outright | 204.20 | 51.8 | 3.943 | ≥1999 | missed (5.5 SD) |
| nas100fut | 2025-09 | 2025-09-19 | 2025-09-17 22:00Z | basis-15M | 235.25 | 75.5 | 3.115 | ≥1999 | not evaluable |
| nas100fut | 2025-12 | 2025-12-19 | 2025-12-17 23:00Z | basis-15M | 220.00 | 74.7 | 2.943 | ≥1999 | missed (4.6 SD) |
| nas100fut | 2026-03 | 2026-03-20 | 2026-03-19 22:00Z | basis-15M | 210.25 | 88.6 | 2.374 | ≥1999 | missed (5.2 SD) |
| nas100fut | 2026-06 | 2026-06-19 | 2026-06-16 22:00Z | basis-15M | 309.90 | 65.5 | 4.728 | ≥1999 | missed (7.7 SD) |
| nas100fut | 2026-09 | 2026-09-18 | 2026-09-16 22:00Z | basis-1M + basis-15M | 284.70 | 67.5 | 4.215 | ≥1999 | missed (6.4 SD) |
| nas100fut | 2026-12 | 2026-12-18 | 2026-12-16 23:00Z | basis-1M + basis-15M + outright | 262.80 | 71.7 | 3.665 | ≥1999 | missed (6.3 SD) |
| us30fut | 2025-09 | 2025-09-19 | 2025-09-17 22:00Z | basis-15M | 333.90 | 84.6 | 3.948 | ≥1999 | not evaluable |
| us30fut | 2025-12 | 2025-12-19 | 2025-12-17 23:00Z | basis-15M | 327.50 | 82.3 | 3.977 | ≥1999 | detected (8.9 SD) |
| us30fut | 2026-03 | 2026-03-20 | 2026-03-19 22:00Z | basis-15M | 276.00 | 35.9 | 7.686 | ≥1999 | detected (9.6 SD) |
| us30fut | 2026-06 | 2026-06-19 | 2026-06-16 22:00Z | basis-15M | 400.10 | 38.9 | 10.296 | ≥1999 | detected (13.3 SD) |
| us30fut | 2026-09 | 2026-09-18 | 2026-09-16 22:00Z | basis-1M + basis-15M | 404.90 | 62.5 | 6.482 | ≥1999 | detected (9.9 SD) |
| us30fut | 2026-12 | 2026-12-18 | 2026-12-16 23:00Z | basis-1M + basis-15M + outright | 371.30 | 86.8 | 4.275 | ≥1999 | detected (10.1 SD) |

**D0.2 reproduced exactly** (`d02_reproduction.json`): uk100fut not detectable; ger40fut declared 21:31Z, +204.2 = 51.8 SD; nas100fut 23:01Z, +262.8 = 71.7 SD; us30fut 23:01Z, +371.3 = 86.8 SD; outright coincidence from 21:30Z / 21:30Z / 23:00Z / 23:00Z with pre-hop spreads −24.7 / −217.3 / −273.0 / −395.0.

**Outright evidence** (six leg-rolls):

| leg, roll | series | result |
|---|---|---|
| uk100fut, 2026-06 | uk100sep26, 15M (listed 2026-06-11) | future minus outright −31.3 (median, 281 bars) before; within 1.0 from 2026-06-16 20:30Z. Same bar as the basis step. |
| uk100fut, 2026-09 | uk100sep26, 1M | within 1.0 on 100.00% of 62,926 bars before; +65.5 (median) on the 1,310 bars from 2026-09-16 22:05Z to the outright's last bar. Same bar as the 1M declaration. |
| all four, 2026-12 | *mar27, 1M | as D0.2: 21:30Z, 21:30Z, 23:00Z, 23:00Z. |

The September 2026 hop is the mirror case (the future leaves the outright), which `outright_hop` does not test; the mirror is written in the audit script, not in the detector.

## Why uk100fut was missed in December 2026

Fixture: `dec2026_hop_1min.csv` (every common 1M bar from 30 before the hop to 240 after, all four legs).

The step was large enough to start a declaration and too small to survive one hour of ordinary movement in the basis.

- Trailing 3,000 bars before the hop: median basis 6.9, SD 1.669, so the threshold is 8 × 1.669 = **13.35 points** from the median.
- Hop bar, 21:30Z: basis 30.8, **23.9 points (14.3 SD)** from the median. Beyond the threshold.
- The step the detector would have recorded (median of the hop bar and the next 60, minus the trailing median) is **+21.0 points = 12.6 SD**, 1.57 times the threshold. Headroom above the threshold: 7.65 points, or 4.6 SD.
- Bars +1 to +29 (21:31Z to 21:59Z): basis 30.6 to 31.4. All beyond.
- No common bar from 22:00Z to 23:04Z (the pause). The 60-bar persistence window therefore spans 125 clock minutes, 21:30Z to 23:35Z.
- Bars +30 to +48 (23:05Z to 23:23Z): basis between 27.9 and 20.5, falling. Still beyond.
- **Bars +49 to +57 (23:24Z to 23:32Z): basis 19.2 to 20.2, which is 12.3 to 13.3 points from the median — under the 13.35 threshold by 0.05 to 1.05 points for nine bars.**
- From bar +58 (23:33Z) the basis is back beyond the threshold and stays there for every bar through +240.
- Result: 52 of the 61 bars qualify; the rule needs all 61. Persistence 48 bars. No later bar is declared either, because post-hop bars now sit inside the trailing window.

The same hop on 15M bars with the clock-span reading: threshold 13.89, hop bar 24.0 (13.8 SD), held 2 of the 4 following bars, lowest 13.10. Missed for the same reason.

On the same evening the other three legs' steps were 6.5, 9.0 and 10.9 times their thresholds (ger40fut 204.2 against 31.5; nas100fut 262.8 against 29.3; us30fut 371.3 against 34.2).

**Is uk100fut also missed on the earlier rolls?** No in the clock-span readings, yes in the bar-count reading.

| uk100fut roll | step (pts) | step, bp of index | trailing SD | threshold | step ÷ threshold | lowest excursion in the persistence window | outcome |
|---|---|---|---|---|---|---|---|
| 2025-09 | 50.45 | 54.5 | 0.906 | 7.25 | 7.0 | 49.65 | detected |
| 2025-12 | 24.00 | 24.5 | 1.338 | 10.71 | 2.2 | 24.00 | detected |
| 2026-03 | 18.60 | 18.2 | 1.443 | 11.55 | 1.6 | 18.60 | detected |
| 2026-06 | 32.20 | 30.7 | 0.962 | 7.70 | 4.2 | 32.10 | detected |
| 2026-09 | 60.10 | 55.9 | 0.955 | 7.64 | 7.9 | 60.00 | detected |
| 2026-12 | 21.00 | 19.9 | 1.669 | 13.35 | 1.6 | 12.30 | **missed** |

- December 2026 is not an outlier in size: March 2026 had a smaller step (18.6) and the same step-to-threshold ratio. March was detected because the basis happened to sit still afterwards (lowest excursion 18.6); December was missed because it moved 12 points within the window. Three of six uk100fut rolls have a step under 2.3 times the threshold.
- **The FTSE step is small in points and in proportion.** uk100fut's six steps are 18 to 56 bp of the index. The other legs' eighteen are 55 to 102 bp (ger40fut 55–89, nas100fut 85–102, us30fut 60–78). The trailing SD does not shrink to match: uk100fut's is 0.9 to 1.7 points against 1.7 to 10.3 for the others, so uk100fut's step is 13 to 63 SD and the others' 36 to 101 SD.
- That the small spread is the dividend yield offsetting the interest rate is the standard explanation and is consistent with the three smallest steps being the December and March rolls; this audit shows the sizes, not the cause.
- In the 15M bar-count reading uk100fut is missed on all five evaluable rolls (0.9 to 4.6 SD). The cause is the window, not the leg: see finding 3.

## False positives

Whole history scanned in each reading; full list with before/after medians in `detections_all.csv`. The bar-count reading declares none. The clock-span 15M list (21) contains all seven 1M ones (marked 1M).

| leg | bar open (UTC) | day | basis step | step (SD) | future / cash change across the bar | note |
|---|---|---|---|---|---|---|
| uk100fut | 2025-08-13 22:00 | Wed | +27.90 | 40.3 | −2.5 / −29.9 | reopening bar |
| uk100fut | 2026-02-18 23:00 | Wed | +24.70 | 39.2 | +8.0 / −17.0 | reopening bar |
| uk100fut | 2026-03-11 22:00 | Wed | +19.00 | 12.6 | −12.5 / −35.1 | reopening bar; one week before the March roll |
| uk100fut | 2026-05-13 22:00 | Wed | +15.80 | 19.4 | 0.0 / −16.9 | reopening bar |
| uk100fut | 2026-08-05 22:00 | Wed | +23.30 | 22.7 | −3.2 / −25.7 | 1M (22:05Z); future = Sep outright throughout |
| uk100fut | 2026-08-12 22:00 | Wed | +29.80 | 37.0 | +4.9 / −26.5 | 1M (22:05Z); future = Sep outright throughout |
| uk100fut | 2026-11-11 16:30 | Wed | +17.20 | 9.1 | 1M: +3.5 / −14.7 in one minute | 1M; London close |
| ger40fut | 2026-03-08 22:45 | Sun | +88.65 | 32.0 | −316.7 / −365.8 | weekend reopen; basis back to ~10 at 00:15Z |
| ger40fut | 2026-03-23 11:15 | Mon | +384.15 | 20.5 | −79.8 / −302.4 | in session; basis 330–668 from 11:00Z to 13:30Z, back to 200 at 14:00Z |
| ger40fut | 2026-03-29 22:00 | Sun | +101.35 | 17.0 | −65.1 / −131.8 | weekend reopen; basis back to 188 at 00:15Z |
| nas100fut | 2026-05-03 22:00 | Sun | −6.10 | −11.6 | +66.3 / +72.5 | weekend reopen |
| nas100fut | 2026-05-10 22:00 | Sun | −6.10 | −10.5 | −70.7 / −63.3 | weekend reopen |
| nas100fut | 2026-05-17 22:00 | Sun | −11.40 | −9.5 | +74.8 / +84.0 | weekend reopen |
| nas100fut | 2026-06-23 22:00 | Tue | −12.70 | −20.2 | +35.1 / +43.5 | reopening bar |
| nas100fut | 2026-09-06 22:00 | Sun | −13.00 | −15.5 | +46.8 / +59.7 | 1M (22:01Z); weekend reopen |
| us30fut | 2025-11-25 23:00 | Tue | −15.20 | −8.8 | +10.5 / +24.1 | reopening bar |
| us30fut | 2026-02-01 23:00 | Sun | −24.40 | −10.8 | −122.1 / −99.0 | weekend reopen |
| us30fut | 2026-06-11 22:00 | Thu | −20.20 | −11.2 | +57.0 / +75.4 | reopening bar; three sessions before the June roll |
| us30fut | 2026-08-26 22:00 | Wed | −10.45 | −13.3 | +16.5 / +21.8 | 1M; reopening bar |
| us30fut | 2026-09-23 14:00 | Wed | −30.60 | −9.8 | +117.0 / +152.4 | 1M (14:05Z); in session |
| us30fut | 2026-10-28 22:00 | Wed | −15.40 | −9.6 | −49.5 / −36.5 | 1M; reopening bar |

The future/cash split across a reopening bar includes whatever the market did during the pause, so it shows which side moved only when the other side is near zero.

- 18 of the 21 are the first bar after a pause or a weekend, the same place every real hop lands.
- uk100fut's false steps (15.8 to 29.8 points) overlap its real ones (18.6 to 60.1). ger40fut's (88.7 to 384.2) overlap its real ones (129.6 to 208.6). Step size alone does not separate them on those two legs.
- The US legs' false steps are all negative and small (6 to 31 points) against real steps of +210 to +405; sign and size separate them.

## Findings

1. **CONFIRMED — at 1M the detector finds 7 of 8 rolls and D0.2 reproduces to the digit.** `d02_reproduction.json`, `roll_table.csv`.
2. **CONFIRMED — uk100fut December 2026 fails persistence by nine bars and at most 1.05 points.** Step 21.0 = 12.6 SD against a threshold of 8 SD; 52 of 61 bars qualify. `dec2026_hop_1min.csv`.
3. **CONFIRMED — the 15M bar-count reading is not usable: 5 of 20, only us30fut.** Over 3,000 15M bars the basis drifts with time to expiry (last sixth minus first sixth of the window: 61 to 110 points on ger40fut, nas100fut and us30fut), which puts the trailing SD at 21 to 37 points against 1.7 to 10.3 over 200 bars. The same step then reads 4.6 to 7.7 SD on ger40fut and nas100fut. `basis_noise_at_hop.csv`, `roll_detail_by_mode.csv`.
4. **CONFIRMED — the 15M clock-span reading finds 23 of 24 with 21 false positives.** `detections_all.csv`.
5. **CONFIRMED — the detector declares as many non-rolls as rolls over the whole tape** (1M: 7 and 7; 15M clock-span: 21 and 23), and on uk100fut and ger40fut the false steps are the size of real ones. `detections_all.csv`.
6. **CONFIRMED — the uk100fut steps of 2026-08-05 and 2026-08-12 are not contract changes.** The rolling future minus the September outright is 0.0 on every bar either side. `uk100fut_false_positive_outright_check.csv`.
   **PLAUSIBLE — they, and the other Wednesday-night uk100fut steps, are ex-dividend adjustments on the cash side.** Six of uk100fut's seven false positives are the Wednesday-night reopening bar with the basis rising 16 to 30 points and the cash leg carrying the move. Not checked against a dividend calendar (none in the repository).
7. **CONFIRMED — every hop lands one to three days before the third Friday, on the first common bar after a pause, at a time of day that varies by roll.** `roll_table.csv` (`reference_hop_bar_open`, `days_before_scheduled`). The hop bar is confirmed independently by an outright on six leg-rolls. On the other eighteen it is the largest basis step of the expiry week: unambiguous for the fifteen non-uk ones (129 points or more), weaker for uk100fut 2025-09, 2025-12 and 2026-03.
8. **PLAUSIBLE — uk100fut's March 2026 hop is 2026-03-18 22:00Z.** There are two Wednesday-night steps of the same size a week apart (+19.0 on 03-11, +18.6 on 03-18). The later one is taken as the roll because it is in the expiry week and matches the other legs' dates; the basis cannot tell them apart and no outright is on file.
9. **CONFIRMED (mechanism), PLAUSIBLE (risk) — a declaration blinds the detector for the next `BASIS_WINDOW` bars.** `detect` skips a full window after each declaration, so a false positive shortly before a roll would hide it. No roll was hidden in this history. The nearest: us30fut's false declaration on 2026-06-11 skipped to 06-16 02:30Z, 19.5 hours before the real hop.
10. **CONFIRMED — `declared_at` is the bar open plus one minute whatever the bar length.** Correct on 1M, wrong on 15M. This audit reports bar opens throughout.
11. **CONFIRMED — ger40fut carries three unexplained basis excursions in March 2026.** About +90 to +100 on the Sunday-evening sessions of 03-08 and 03-29 until 00:15Z, and 330 to 668 against roughly 200 on 03-23 from 11:00Z to 13:30Z, with the 13:45Z futures bar absent. Cause not established; not investigated beyond the bars. `ger40fut_mar2026_anomalies_15min.csv`. A candidate for the backlog's Found rows.
12. **PLAUSIBLE — the June 2026 hop came a day early (Tuesday, all four legs) because 2026-06-19 is a US holiday.** General knowledge; nothing in the repository states it.
13. **PLAUSIBLE — the US legs' small negative steps at weekend reopens are carry accruing over the closed days.** Sign and size fit; not established.

## Limits

- **The scheduled dates rest on an assumed convention** (third Friday, all four contracts). If an exchange moved an expiry for a holiday, `roll_scheduled` is wrong by a day or two for that row; June 2026 is the candidate. The classification of a declaration as roll or false positive uses the expiry week, so it inherits the assumption.
- **The "one to three days before expiry" pattern is read off this data**, six rolls per leg. The provider documents no hop rule.
- **Only six of 24 leg-rolls have independent (outright) confirmation of the hop bar**: uk100fut June, September and December 2026, and the other three legs in December 2026.
- **The 1M reading rests on two rolls per leg.** Retention removed the rest.
- **Persistence on 15M with the clock-span reading is four bars.** It is the literal translation of 60 minutes, and a weaker test than 60 bars.
- **Not done:** no roll mask was built and no constants are proposed (both by brief). The `roll_scheduled` / `roll_detected` columns exist in the fixture CSV only, not in any engine table. The full test suite was not run.
