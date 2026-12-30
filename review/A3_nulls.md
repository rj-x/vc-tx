# A3 — Nulls and floors

Stream A brief A3 (docs/PROGRAMME_PLAN.md; Order 02). Audit only: nothing is fixed and nothing is re-registered here.
Scripts: `tools/audit/a3_nulls.py` (journal side), `tools/audit/a3_books.py` and `tools/audit/a3_env.py` (random books). Fixtures: `review/A_fixtures/A3/` (hashes in `MANIFEST.json`). Manifest drafts: `review/A_fixtures/A3/manifests/`.
Journal read: `reports/trades.csv`, sha256 `782179fb17c5…`, 274,501 rows, 259,452 outside the lockbox span. Current clears: the 295 entries of `reports/scoreboard/insights.json` → `clearing` (emission dated 2026-12-28, engine `7cc2a863`). Every alternative construction uses audit seed 3003 and 1,000 draws; registered seeds are used only to reproduce what was published.

## 1. The answer

**Of the 295 current clears, 202 could be rebuilt and re-read; 93 could not.** The 202 are the WATCH page's 129, 52 event-clock cells, 16 census clears and register 130's 5. The 93 are listed by source in section 7 with the reason for each.

| construction | re-read | stand | fall | not computed |
|---|---|---|---|---|
| current null, as published | 295 | 295 | 0 | 0 |
| current null at 1,000 draws instead of 100 | 197 | 193 | 4 | 98 |
| distinct paths (co-fired copies travel together) | 164 | 157 | 7 | 131 |
| day-matched permutation | 202 | 196 | 6 | 93 |
| fire-level selection null, raw statistic | 145 | 18 | 127 | 150 |
| fire-level selection null, each cell against its own arm (WATCH only) | 129 | 19 | 110 | 166 |
| 20-session floor | 202 | 109 | 93 | 93 |

**The construction that matters most is the selection null of the WATCH page, and the reason is not fire-sharing.** The published null shuffles the whole label, variant included, across all rows of a leg and window. A fake cell is therefore filled from the pooled journal, which is mostly R-NEXIT and R-OP2 rows with a win rate near 0.4 and a median near zero. The scalp arms take profit at 0.5×ATR against a stop at 2.5×ATR, so their win rate is about 0.8 and their median is positive in every session, by construction of the exit. Of the 129 WATCH clears, 111 are scalp-arm cells, and in all 111 the arm's statistic over the whole leg and window, with no session or slot chosen, already beats the published threshold. When a row keeps its own variant in the shuffle, 4 of the 129 stand on the page's own statistic. Read against the cell's own arm, 19 stand; 13 of those are scalp medians in points in sessions where ATR at entry is 1.17 to 1.93 times the arm's, and 7 of the 19 hold 20 sessions.

**The 20-session floor is second.** 93 of the 202 re-read clears sit on fewer than 20 sessions: 67 of the 129 WATCH clears, 18 of the 52 event-clock cells, 8 of the 16 census clears.

**Day-matching and distinct paths change little** on the pages tested: 6 and 7 clears fall. On the event clock as many cells newly clear day-matched as fall.

**For the random-book floors**, measured on us30fut only: the books are uniform over the whole tape while the arms are not, an arm in a position skips most of a book's entries, and for arms whose median trade ends at a fixed ATR multiple the floor comparison is decided in the third decimal of an ATR. Of 61 arm × sentence cells, 16 clear the full member range now and 9 do when the books sit on the arm's own days. None of the 295 clears is a floor clearance of this kind that I could rebuild, so this does not enter the table above.

No WATCH clear stands under every construction computed. 44 clears stand under every construction computed for them: 31 event-clock cells, 8 census clears, register 130's 5 (which brief A2 shows reverse in ATR units).

## 2. The random book, from code

Terms: a **member** is one book of the 20 (seeds 60–79). **Offered** entries are the bars a member draws; **taken** entries are the trades that result.

### 2.1 How a member is drawn and replayed

| step | what the code does | where |
|---|---|---|
| eligible bars | every non-stub 1M bar of the leg's loaded tape, all hours. On us30fut 28% of bars are flagged cash hours in the store; asia is 32% of bars | `signal_points.py:70-73`, `recipes.py:656-665` |
| rate | k = n // 60 entries for a tape of n bars (us30fut: 155,668 bars, k = 2,594) | `signal_points.py:99` |
| draw | `RandomState(seed).choice(n, k, replace=False)`, sorted; then a direction per entry from the same generator, 50/50 | `signal_points.py:101-103` |
| sealed | entries inside an unspent sealed window are removed after the draw (none on this tape: both windows are spent) | `signal_points.py:85-88` |
| lockbox | entries inside the lockbox span are drawn and simulated; trades opening there are dropped afterwards. Seed 60 on us30fut has 219 such entries | `trade_layer.py:343-344` |
| replay | `simulate(member, env, recipe, spread)` with the same `env`, recipe object and spread constant as the signal rows | `trade_layer.py:338-343` |
| one position | an entry is skipped if the member's previous trade is still open (`ei <= open_until`) | `recipes.py:463`, `588` |
| entry, exit | entry at the next 1M open; stop and target distances from ATR(15M) at entry; exit at the native end of day if nothing else | `recipes.py:466`, `503`, `569` |
| cost | the leg's spread constant, subtracted once per trade (us30fut 2.6) | `recipes.py:580`, `619` |
| floor | per variant: the 20 member medians of points ÷ ATR(15M) at entry; an arm × sentence "clears" when its median exceeds the largest member | `trade_layer.py:345-347`, `388` |
| session floors | per variant × session: member median points (register 80) | `trade_layer.py:356-362` |
| which baseline | per sentence: B-TREND for S0-H10 and S0-H14, B-ALWAYS-LONG at a long share of 0.8 or more, else B-RANDOM | `trade_layer.py:371-373` |

Reproduction (`books_summary.json`): seed 60 redrawn here equals the production member; replayed under R-SCALP-H6 it equals the A0 fixture on all 1,215 rows; the S0-H6 fires replayed here equal the journal's 550 us30fut scalp rows; the 35 emitted us30fut session floors of seven arms and the 61 emitted grade floors rebuild exactly.

### 2.2 Is identical management identical?

**At the level of `simulate`, yes.** One function, one recipe object, one environment, one spread. In seed 60's scalp book all 1,024 target exits sit at 0.5×ATR and all 217 stop exits at 2.5×ATR of the entry's ATR; the same holds for the arm's 442 and 94 (`books_summary.json` → `identical_management.geometry_R-SCALP-H6`).

**Around `simulate`, no.** Every asymmetry found:

| # | asymmetry | evidence | size |
|---|---|---|---|
| a | The refined-entry arm (R-SCALP-H6-REF) and R-H1-CONFIRM change the entry of a signal row (`refine`, `confirm_transform`, `trade_layer.py:282-288`). The random book is not passed through either | emitted member medians are byte-identical between R-SCALP-H6 and R-SCALP-H6-REF in 20 of 20 leg × session cells, and between R-ARM15 and R-H1-CONFIRM in 20 of 20 | the two arms are compared with another arm's floor |
| b | The stream of opposing signal fires that ends an R-NEXIT trade leaves out the row's own sentence for a signal row (`trade_layer.py:289-290`) and leaves out nothing for a random book (`333-334`) | seed 60 under R-NEXIT-EARLY, us30fut: 1,769 trades and median −0.0724 ATR as the floor is built; 1,669 and −0.0670 as an S1-H11 row is managed; 1,767 and −0.0719 as an S0-H1 row is (`mgmt_narrative_stream.csv`) | small on one seed; grows with the sentence's share of all fires |
| c | Where the entries fall. The book is uniform over the tape; S0-H6's fires are 35% overlap and 47% london against 9% and 29% for the book | `fire_distribution_summary.csv`; section 2.3 | moves 7 of 16 clears |
| d | The one-position rule acts on 2,594 offered entries for the book and on the sentence's own fire count for the arm | `books_skip_rule.csv`; below | reshapes the hold arms' books |
| e | Direction: 50/50 for the book; the arms' long share runs 0.42 (S0-H1, S0-H17) to 0.56 | `fire_distribution_summary.csv` | not isolated |
| f | The re-fire de-duplication (`dedup_fires`) applies to signals only | code | none expected: random entries are rarely 10 bars apart |
| g | One book set per variant serves every sentence matched to B-RANDOM | `trade_layer.py:335-362` | the root of c |

The skip rule, seed 60 on us30fut (`books_skip_rule.csv`):

| arm | offered | taken | skipped | median hold (min) | dead-session share: offered → taken | asia share: offered → taken |
|---|---|---|---|---|---|---|
| R-OP2 | 2,594 | 2,198 | 15% | 6 | 0.106 → 0.101 | 0.344 → 0.343 |
| R-SCALP-H6 | 2,594 | 1,324 | 49% | 21 | 0.106 → 0.113 | 0.344 → 0.273 |
| R-H1-KNIFE | 2,594 | 1,224 | 53% | 28 | 0.106 → 0.139 | 0.344 → 0.293 |
| R-ARM15 | 2,594 | 595 | 77% | 147 | 0.106 → 0.192 | 0.344 → 0.170 |
| R-BE | 2,594 | 399 | 85% | 237 | 0.106 → 0.283 | 0.344 → 0.165 |
| R-H1-OWNCURVE | 2,594 | 304 | 88% | 329 | 0.106 → 0.372 | 0.344 → 0.171 |
| R-NOTRAIL | 2,594 | 279 | 89% | 371 | 0.106 → 0.405 | 0.344 → 0.147 |

For an arm that holds for hours, the book is no longer "uniform random timing": it is the first offered bar after the previous trade ends, which is mostly the first hours of the native day.

### 2.3 Books stratified to the arm's fires (us30fut)

**Slot** here means the UTC clock hour of the entry, inside the session; it is finer than the WATCH page's four slot tags. Distance is total variation: half the sum of absolute differences between two share vectors, 0 for identical, 1 for disjoint.

| fires of | n | distance to B-RANDOM over session × hour | over days | london | overlap | asia |
|---|---|---|---|---|---|---|
| B-RANDOM, 20 members | 51,880 | 0 | 0 | 0.288 | 0.089 | 0.324 |
| S0-H6 (scalp pair) | 708 | 0.453 | 0.297 | 0.466 | 0.353 | 0.107 |
| S0-H20 | 501 | 0.388 | 0.354 | 0.465 | 0.285 | 0.118 |
| S0-H1 (H1 arms) | 910 | 0.151 | 0.381 | 0.348 | 0.035 | 0.292 |
| S0-H16 | 115 | 0.892 | 0.045 | 0 | 0 | 0 |
| all sentences pooled | 24,486 | 0.028 | 0.151 | 0.302 | 0.094 | 0.312 |

28% of S0-H6's fires fall in the two UTC hours 13 and 14 of the overlap, which hold 5% of the book's entries (`fire_distribution_us30fut.csv`). S0-H16 fires only in ny_only. Pooled over sentences the fires look like the book; sentence by sentence they do not, and every sentence is unevenly spread over days (0.29 to 0.56 for the sentences with 100 fires or more, S0-H16 apart).

Four re-drawn books, 20 members each, same replay (labels defined in `a3_books.py`): **STRAT** keeps the book's entry count and allocates it to session × hour in proportion to the arm's fires; **DAYSTRAT** does the same over date × session × hour; **DAYSTRAT_N** draws one random bar in the same date × session × hour for each fire of the arm; **DAYSTRAT_DIR** is DAYSTRAT with the arm's long share.

R-SCALP-H6 on S0-H6, us30fut, all trades outside the lockbox (`stratified_floors.csv`). The arm: 506 trades on 103 days, median +0.4492 ATR (+22.95 points), win rate 0.808.

| book | member trades (median) | floor median (ATR) | member range (ATR) | floor median (points) | member win rate, median [range] | arm minus largest member (ATR) | clears |
|---|---|---|---|---|---|---|---|
| CURRENT | 1,265 | 0.4398 | 0.4377 … 0.4422 | 18.99 | 0.797 [0.783 … 0.814] | +0.0070 | yes |
| STRAT | 1,319 | 0.4447 | 0.4417 … 0.4458 | 20.87 | 0.815 [0.797 … 0.830] | +0.0034 | yes |
| DAYSTRAT | 887 | 0.4477 | 0.4442 … 0.4504 | 22.21 | 0.812 [0.791 … 0.829] | −0.0013 | no |
| DAYSTRAT_N | 513 | 0.4482 | 0.4466 … 0.4517 | 22.50 | 0.811 [0.782 … 0.858] | −0.0025 | no |
| DAYSTRAT_DIR | 886 | 0.4464 | 0.4431 … 0.4492 | 21.64 | 0.805 [0.781 … 0.840] | −0.0001 | no |

The scalp arm's win rate (0.808) is inside the member range under every book, the current one included. Its median exceeds the current floor by 0.007 ATR. A random entry under this management has a median of 0.44 ATR because the median trade reaches the 0.5×ATR target less the spread; the comparison is between spread-over-ATR at the arm's hours and at the book's hours. The same is true of R-NOTRAIL (member range −2.537 … −2.526 ATR: the median trade is stopped at 2.5×ATR) and R-H1-OWNCURVE (−2.271 … −2.261).

By session, in points (`stratified_session_floors_scalp.csv`): the arm's dead-session median (+29.96) is above the current member range (19.73 … 22.26) and inside the DAYSTRAT range (21.86 … 30.94); its ny_only median (+37.82) is above the current range (28.41 … 36.51) and inside DAYSTRAT's (28.06 … 51.04).

The grid: 61 arm × sentence cells on us30fut (R-SCALP-H6; four H1 arms; R-OP2, R-BE, R-ARM15, R-NOTRAIL on each of the 14 sentences matched to B-RANDOM with 100 fires or more).

| book | cells | clear the full member range: current | this book | fall | gained | member range width against current (median) |
|---|---|---|---|---|---|---|
| STRAT | 61 | 16 | 14 | 5 | 3 | 1.11× |
| DAYSTRAT | 61 | 16 | 9 | 7 | 0 | 1.51× |

Part of the wider range under DAYSTRAT is fewer trades per member (entries packed into the arm's hours collide more with the one-position rule), which is what a book on the arm's own days looks like, not an artefact to remove.

### 2.4 Book count

200 books under the current construction, seeds 60–259, five arms on us30fut (`ensemble_200.csv`). The first 20 are the registered members.

| arm | floor median, 20 → 200 (ATR) | largest member, 20 → 200 | the 20-book maximum's rank among 200 | largest member of ten disjoint blocks of 20 |
|---|---|---|---|---|
| R-SCALP-H6 | 0.4398 → 0.4402 | 0.4422 → 0.4447 | 95.5 | 0.4416 … 0.4447 |
| R-ARM15 | −0.3403 → −0.3437 | −0.2414 → −0.0846 | 92.0 | −0.2517 … −0.0846 |
| R-NOTRAIL | −2.5336 → −2.5335 | −2.5263 → −2.5252 | 99.0 | −2.5297 … −2.5252 |
| R-OP2 | −0.1958 → −0.2014 | −0.1852 → −0.1811 | 98.0 | −0.1932 … −0.1811 |
| R-H1-KNIFE | −0.2041 → −0.2073 | −0.1553 → −0.1553 | 99.5 | −0.1808 … −0.1553 |

The floor median is stable. "Above the largest member" is not one test: it is roughly a 95th-percentile test at 20 books and a 99.5th at 200, and for R-ARM15 the threshold depends on which 20 seeds were registered by 0.17 ATR.

## 3. Within-stratum against day-matched permutation

Null taken: the event-clock page's (`event_clock.luck`), which brief A2 did not cover. A cell is leg × arm × window × tag; its statistic is the hit-rate gap between rows inside and outside the tagged window; the registered null shuffles the in/out label across the cell's rows. **Day-matched** here means the label is shuffled only among rows opened on the same UTC day. Both nulls are drawn exactly (the in-side hit count is hypergeometric), 1,000 draws. The registered run is reproduced first: all 502 measurable cells match the published thresholds and flags, and the field count matches (170 observed, null median 90).

**Dev slice** (us30fut, opens 2026-09-01 to 09-14; `devslice_event_clock.csv`): 56 measurable cells. The in side sits on 2 to 10 days (median 7) of the 12 in the slice.

| | within-stratum | day-matched |
|---|---|---|
| cells clearing (gap ≥ 10 points and above the null's p95) | 9 | 9 (the same 9) |
| p95 of the null, day-matched ÷ within-stratum | — | median 1.00, range 0.69 to 1.16 |
| largest change in a cell's percentile | — | 4.5 points |

**Full journal** (`event_cells.csv`): the in side sits on 1 to 94 days (median 16); 71 of 502 cells have fewer than 5 days holding both sides.

| | cells |
|---|---|
| clear the published null (100 registered seeds) | 72 |
| clear the same construction at 1,000 draws | 80 |
| clear day-matched | 72 |
| published clears that fall day-matched | 7 |
| clear day-matched only | 7 |
| field count of qualifying cells: observed / day-matched null median / p95 | 170 / 95 / 106 |

The seven that fall include R-H1-DELAY3 × held-through-High on us30fut (gap +22.2, day-matched p95 22.2, 28 days holding both sides) and R-SCALP-H6 × held-through-High on uk100fut (−20.9 against 20.9, 14 days). For this page the day-matched null is about as wide as the registered one; the two disagree on individual marginal cells in both directions.

The same shuffle confined to the day, on the WATCH null (construction C in section 4): 128 of 129 clears stand. On the census selection null: 15 of 16. Register 130: 5 of 5 (brief A2's fixture).

## 4. Selection-aware null at the fire level

The WATCH page's null (`per_market_watch.selection_null`, lines 229–246) is reproduced on its 100 registered seeds: all eight leg × window thresholds and all 693 measurable cells match the published file (`watch_reproduction.csv`). Six constructions were then run beside it, 1,000 draws each, for all eight markets (not only us30fut forward).

A **fire** is leg × minute × direction: the entry itself for arms that enter at the next open; for the delayed, confirmed and refined arms the source fire as brief A5 rebuilt it (`a3_nulls.attach_fire`). A fire's location is the session and slot of its first row.

| label | what is shuffled |
|---|---|
| A | published: the (variant, session, slot) label of every row, across all rows of the market |
| B | A after each co-fired group inside an arm is collapsed to one row (brief A5's construction) |
| C | A confined to the UTC day |
| D0 | rows keep their variant; the (session, slot) label is shuffled inside the variant |
| D | fire level: each fire receives another fire's (session, slot); all its rows travel together and keep their variant |
| E | D confined to the UTC day |

us30fut forward (69,436 rows, 122 measurable cells), p95 of the best fake cell (`watch_null_thresholds.csv`):

| | published (100 seeds) | A | B | C | D0 | D | E |
|---|---|---|---|---|---|---|---|
| best win rate | 0.591 | 0.636 | 0.625 | 0.630 | 1.000 | 1.000 | 1.000 |
| best median (points) | 10.00 | 9.40 | 8.84 | 9.68 | 44.65 | 40.34 | 61.72 |
| rankable cells above it, win rate | 13 | 13 | 13 | 13 | 0 | 0 | 0 |
| rankable cells above it, median | 15 | 15 | 15 | 15 | 0 | 1 | 0 |

All eight markets, rankable cells above the threshold (`watch_clear_counts.csv`): win rate 56 published, 60 under A, 59 under B, 63 under C, 0 under D0, 2 under D, 2 under E; median 73 published, 78, 78, 79, 2, 2, 1.

What this shows:

- **A, B and C agree.** Collapsing duplicates or confining the shuffle to the day moves the threshold by less than the difference between the published 100 seeds and 1,000 draws. This confirms brief A5 (findings 5 and 6) with a standard error: at 100 seeds the p95 of the best win rate has a standard error of 0.012 to 0.037; at 1,000 draws 0.007 to 0.012.
- **The step from A to D0 is the whole effect**, and D0 does not involve fires. Once a row keeps its variant, a fake scalp cell is filled with scalp rows, and a ten-row cell from an arm that wins 80% to 87% of the time shows 100% in most draws. The best fake win rate's p95 is 1.000 in 7 of 8 markets under D0 and 5 of 8 under D.
- **Fire-sharing itself (D0 to D) changes little** on this statistic.
- **Under D the raw statistic is degenerate**, so the field was also read a second way, label **own-arm**: each cell's statistic is standardised by the mean and sd of the same cell (same arm, session, slot) over the fire-level draws, and the field's best fake is the largest standardised value in a draw (single-step max-T; `a3_nulls.max_t`). A cell stands at a selection-adjusted p below 0.05.

Own-arm reading, all eight markets, 490 rankable cells: 35 clear on win rate and 34 on median (58 distinct cells). 18 of the 58 are published clears; 40 are not on the published list (for example uk100fut forward R-NOTRAIL × london, 446 paths on 89 days, median −12.4 points against its own arm).

Of the 129 published WATCH clears (`watch_clears_vs_own_arm.csv`):

| | clears |
|---|---|
| scalp-arm cells | 111 |
| … where the arm's own statistic over the whole leg and window beats the published threshold | 111 |
| other arms' cells where it does | 0 of 18 |
| stand under D, raw statistic | 4 |
| stand under D, own-arm reading | 19 |
| … of which scalp median in points | 13 |
| … of which also hold 20 sessions | 7 |

The 13 scalp medians that stand are cells whose median ATR at entry is 1.17 to 1.93 times the arm's; in ATR units they read 0.39 to 0.47 against 0.37 to 0.46 for the arm. The seven that stand and hold 20 sessions: five scalp median cells (ger40fut london ×2, uk100fut london, us30fut overlap ×2) and uk100fut forward R-NEXIT-FULL × london × open15 on both statistics (172 paths on 74 days; win rate 0.558 against the arm's 0.327; +0.23 ATR against −0.12).

The census selection null (`per_market_watch.census_selection_null`), reproduced on all 16 clears, then with signals co-fired on one bar and direction sharing their outcome (14% to 19% of fired bars carry two or more signals; none has mixed outcomes): 14 of 16 stand; ger40fut backtest S0-H20 and S0-H6 fall (`census_cells.csv`).

## 5. Floors: rows, distinct paths, sessions

A **session** is leg × UTC date of the entry (the status page's definition). The WATCH track floor is 45 distinct paths (`TRACK_MIN_N`); the page's measurability floor is 10.

Every measurable WATCH cell, 693 (`watch_cells.csv`: rows, distinct paths, distinct fires, sessions per cell):

| | all | backtest | forward |
|---|---|---|---|
| measurable cells | 693 | 218 | 475 |
| hold 45 distinct paths | 438 | 97 | 341 |
| hold 45 distinct paths and fewer than 20 sessions | 119 | 97 | 22 |
| hold 20 sessions | 352 | 0 | 352 |

No backtest cell can hold 20 sessions: the window is 12 to 18 days per leg.

Current clears carrying a cell that could be rebuilt:

| source | clears | sessions computed | under 20 sessions | of those, 45 paths or more |
|---|---|---|---|---|
| per_market_watch | 129 | 129 | 67 | 3 |
| event_clock (smaller side) | 53 | 52 | 18 | — |
| census | 16 | 16 | 8 | 5 (46 to 74 fires on 5 to 11 days) |
| vol_regime (top bucket, from brief A2) | 5 | 5 | 0 | — |
| all others | 92 | 0 | — | — |

For the 93 clears not rebuilt, 88 carry an n in `insights.json` and none carries a session count; their rows are not in the journal or in any row file (section 7).

## 6. Effective n by session-block bootstrap

For each measurable WATCH cell, on its distinct paths: whole sessions resampled with replacement 2,000 times, the mean recomputed as total over count; **effective n** = n × (variance of the mean if paths were independent ÷ bootstrap variance of the mean). Done for mean points and for the win indicator. 668 of 693 cells have an estimate (the rest sit on one session).

| effective n ÷ n | p5 | p25 | median | p75 | p95 |
|---|---|---|---|---|---|
| mean points | 0.38 | 0.63 | 0.88 | 1.09 | 1.87 |
| win indicator | 0.45 | 0.74 | 0.93 | 1.11 | 1.89 |

- 95 cells have less than half their paths as effective n; 49 cells that hold 45 distinct paths have an effective n under 45.
- The ratio is above 1 in 36% of cells. With few sessions the estimate is noisy in both directions; it is a column to print, not yet a number to gate on.
- Among the 76 cells behind the WATCH clears the median ratio is 1.05: scalp trades within a day are close to independent in points. 42 of the 76 have an effective n under 45, mostly because they hold fewer than 45 paths to begin with.

## 7. The table

One row per current clear, all 295: `review/A_fixtures/A3/clears_table.csv` (columns: key, source, statistic, value, n, n_distinct, sessions, then one column per construction with `stands`, `falls` or `not computed (why)`, and a note). By source:

| source | clears | current at 1,000 draws | distinct paths | day-matched | fire level, raw | fire level, own arm | 20-session floor |
|---|---|---|---|---|---|---|---|
| per_market_watch | 129 | 127 / 2 | 127 / 2 | 128 / 1 | 4 / 125 | 19 / 110 | 62 / 67 |
| event_clock, cells | 52 | 50 / 2 | 25 / 5 (22 n.c.) | 48 / 4 | n.c. | n.c. | 34 / 18 |
| event_clock, field count | 1 | n.c. | n.c. | n.c. (see below) | n.c. | n.c. | n.c. |
| census clears | 16 | 16 / 0 | n.c. | 15 / 1 | 14 / 2 | n.c. | 8 / 8 |
| vol_regime | 5 | n.c. | 5 / 0 | 5 / 0 | n.c. | n.c. | 5 / 0 |
| narrative_survey | 59 | n.c. | n.c. | n.c. | n.c. | n.c. | n.c. |
| zone_anatomy | 11 | n.c. | n.c. | n.c. | n.c. | n.c. | n.c. |
| journal_survey | 10 | n.c. | n.c. | n.c. | n.c. | n.c. | n.c. |
| scalp_tp_ladder hand-offs | 7 | n.c. | n.c. | n.c. | n.c. | n.c. | n.c. |
| scalp_risk_grid | 4 | n.c. | n.c. | n.c. | n.c. | n.c. | n.c. |
| h6_refinement | 1 | n.c. | n.c. | n.c. | n.c. | n.c. | n.c. |
| **total** | **295** | **193 / 4** | **157 / 7** | **196 / 6** | **18 / 127** | **19 / 110** | **109 / 93** |

Cells read "stands / falls"; n.c. = not computed.

- **Not computed, 93 clears, and why.** narrative_survey (59): its rows are engine follow-through events, not in the journal or a row file. zone_anatomy (11): the unit is the 1M bar and needs the store and the zone registry. journal_survey (10): pooled-leg cells against member-median floors whose member books are not stored. Hand-offs (7) and risk grid (4): rows are per-fire re-simulations. h6_refinement (1) and the event-clock field count (1): field counts. For the event-clock field count the day-matched count null was computed and the count stands (170 against a p95 of 106), but it is not entered as a cell.
- **Distinct paths** for WATCH is construction B; for the event clock it is brief A5's fixture (22 held-through cells were not in A5's run); for register 130 it is brief A2's.
- **Fire level for the event clock and register 130** is not computed: each is one test per cell inside one arm, not a selection over arms. What the plan's fire-level wording would mean there is the cross-arm repetition of brief A5's findings 1 and 2, which no per-arm null sees.
- **The five register-130 clears stand in points and reverse in ATR units** (brief A2). That is a units finding, not a null finding, and is not a column here.

**The ≥ 3-of-4-legs grade when legs share days.** All five event-clock candidates are held-through-High cells. Their clearing legs' in-side days largely coincide (`event_candidates_shared_days.csv`): R-NOTRAIL 72 days common to three legs of 74 to 77 each; R-BE 63 of 67 to 72; R-NEXIT-EARLY 36 of 42 to 46; R-OP2 15 common to four legs of 29 to 35; R-SCALP-H6 3 of 10 to 14. A High release is one event for every leg. The joint null for "three legs clear with the same sign" was not computed.

**Programme-level luck budget**, arithmetic from the fixtures, not a new construction. Where a page prices selection per field, the expected number of fields showing any clear at 5% is fields × 0.05; where it tests per cell, cells × 0.05.

| page | unit | defined | expected false at 5% | observed |
|---|---|---|---|---|
| WATCH | field (leg × window × statistic) | 16 | 0.8 fields with a clear | 16 of 16 fields, 129 clears |
| census clears | field (leg × window) | 8 | 0.4 | 8 of 8 fields, 16 clears |
| event clock | cell | 502 | at most 25.1 | 72 |

A selection null that is beaten in every one of 16 fields is not pricing the selection it was built for; section 4 says why. The other sources' defined-cell counts were not rebuilt, so a programme total is not given.

## 8. Findings

Blast radius is not assigned here; the plan measures it by the per-fix delta.

1. **CONFIRMED — The WATCH selection null compares arms with different exit geometry on a raw statistic.** 111 of 129 WATCH clears are scalp-arm cells whose arm-wide win rate or median, with no session or slot selected, already beats the published field threshold. With the variant kept on the row, 4 of 129 stand on the raw statistic. Artifacts: `watch_clears_vs_own_arm.csv`, `watch_null_thresholds.csv`, `watch_clear_counts.csv`, `clears_table.csv`.
2. **CONFIRMED (the counts) / PLAUSIBLE (the cause) — Read against its own arm at the fire level, 19 of 129 stand, and 13 of those are scalp medians in points in high-ATR sessions.** *Verify:* run the own-arm reading on points ÷ ATR at entry; if the 13 fall, the cause is the unit (brief A2, E3). Artifacts: `watch_cells.csv` (`*_adjp_D_fire`, `median_atr_units`, `median_atr_at_entry`).
3. **CONFIRMED — B-RANDOM is uniform over every 1M bar of the tape, all hours; the arms are not.** S0-H6's fires are 0.45 from the book in total variation over session × hour; every sentence with 100 fires or more, S0-H16 apart, is 0.29 or more from it over days. Artifacts: `fire_distribution_summary.csv`, `fire_distribution_us30fut.csv`.
4. **CONFIRMED — The one-position rule discards 49% to 89% of a book's entries for every arm but R-OP2, and moves the hold arms' books into the first hours of the native day.** Artifact: `books_skip_rule.csv`.
5. **CONFIRMED — Management is identical inside `simulate` and not around it.** The refined-entry and confirm arms are compared with the floor of the unrefined arm (emitted member medians byte-identical in 20 of 20 cells each); the R-NEXIT arms' random book sees an opposing-fire stream no signal row sees. Artifacts: `books_summary.json`, `mgmt_narrative_stream.csv`.
6. **CONFIRMED, us30fut only — Floor clearances move when the book sits where the arm fires.** 16 of 61 cells clear the full member range now; 9 with books on the arm's days (7 fall, none gained); 14 with session × hour books. The scalp arm's clearance is +0.0070 ATR now and −0.0013 on its own days; its win rate is inside the member range under every book. Artifacts: `stratified_floors.csv`, `stratified_members.csv`, `stratified_session_floors_scalp.csv`. *Verify on the other three legs and the R-NEXIT arms.*
7. **CONFIRMED — For arms whose median trade ends at a fixed ATR multiple, median points per ATR does not separate an arm from a random book.** Member ranges: scalp 0.0045 ATR wide, R-NOTRAIL 0.011, R-H1-OWNCURVE 0.010. Artifact: `stratified_floors.csv`.
8. **CONFIRMED — "Above the largest member" changes meaning with the book count.** The registered 20-book maximum sits at the 92nd to 99.5th percentile of 200 books; for R-ARM15 the maximum of a block of 20 ranges over 0.17 ATR. Artifact: `ensemble_200.csv`.
9. **CONFIRMED — Day-matching changes little on the event-clock, WATCH and census nulls.** 6 of 202 re-read clears fall; on the event clock 7 cells fall and 7 others appear. On the dev slice the same 9 of 56 cells clear under both. Artifacts: `event_cells.csv`, `devslice_event_clock.csv`.
10. **CONFIRMED — 93 of 202 re-read clears sit on fewer than 20 sessions; 119 of 438 WATCH cells that hold 45 paths do, including every backtest cell.** Artifacts: `watch_cells.csv`, `event_cells.csv`, `census_cells.csv`, `clears_table.csv`.
11. **CONFIRMED — Effective n is under half of n in 95 of 668 WATCH cells and under 45 in 49 cells that hold 45 paths.** Artifact: `watch_cells.csv` (`neff_*`).
12. **CONFIRMED — At 100 seeds the published thresholds carry a standard error of 0.012 to 0.037 in win rate; 4 published clears (2 WATCH, 2 event clock) do not clear their own construction at 1,000 draws**; across all 502 event-clock cells, 4 published clears fall and 12 other cells would clear. Extends brief A5's finding 6. Artifacts: `watch_null_thresholds.csv`, `event_cells.csv`.
13. **CONFIRMED (the overlap) / PLAUSIBLE (the consequence) — The legs behind every event-clock "candidate" share most of their in-side days.** *Verify:* a null that moves the day's tag on all legs together, then counts legs clearing. Artifact: `event_candidates_shared_days.csv`.
14. **PLAUSIBLE — The census floors, the hand-off member bands and the journal-survey session floors inherit findings 3 to 8**, since they read the same books. Not rebuilt. *Verify:* re-emit those pages on re-drawn books (manifest A3-M1).

## 9. Manifest drafts

`review/A_fixtures/A3/manifests/`, one per construction; each names the module and function, the behaviour pin, the expected delta with the numbers above, and the choices left to the operator. Under the slip rule a statistical convention keeps its registered form until ruled.

| file | construction | the choice that matters |
|---|---|---|
| `stratified_books.yaml` (A3-M1) | books on the arm's days, sessions and hours | strata with or without the day; the floor statistic for fixed-geometry arms |
| `day_matched_permutation.yaml` (A3-M2) | day-matched null beside the registered one | beside or instead |
| `fire_level_selection_null.yaml` (A3-M3) | WATCH null at the fire level, own-arm reading, 1,000 draws | the ranking statistic; one field across legs and windows or eight |
| `session_floor_20.yaml` (A3-M4) | 20 sessions beside 45 rows | what the backtest window does, since it cannot reach 20 |
| `session_block_effective_n.yaml` (A3-M5) | effective n printed | whether anything gates on it |
| `ensemble_200_books.yaml` (A3-M6) | 200 books | maximum or a stated percentile |

## 10. Limits

- **One leg for everything that needs a replay.** Sections 2.1 to 2.4 are us30fut, full tape to the journal's last bar (2026-12-24 18:13), not the dev slice; the other three legs were not replayed. The three R-NEXIT arms are outside the stratified grid and the 200-book run (one book takes about 45 seconds); they appear only in the one-seed stream comparison.
- **Dev slice.** Only section 3's first table is cut to the dev slice. Everything else on the journal side is the full journal, all four legs.
- **Fires are rebuilt from the journal** for the WATCH constructions (brief A5's method, simplified: a confirmed or refined row is matched to the latest plain entry on its sentence and direction within 10 minutes). In D and E a fire's location is that of its first row, so a delayed row can be given a location a few minutes off its own.
- **The own-arm reading is mine**, built because the raw statistic is degenerate once the variant stays with the row. It is not registered and is offered as one option in A3-M3.
- **The plan's single null "spanning arms × legs × windows"** was not built; each leg × window is its own field, as on the page.
- **Session = leg × UTC date.** A leg's overnight trading splits across two dates.
- **Effective n** uses the mean and the win indicator, not the median, and is noisy for cells on few sessions.
- **Stratified books** use the UTC clock hour as the slot and keep the registered entry count except in DAYSTRAT_N; the session-floor comparison is shown for the scalp arm only.
- **The December roll** on tape past 2026-12-16 (Order 01 Found) is not removed, here or in the journal.
- **The repository head moved during the work** (`03ab1fa` to `cb7dec3`). The journal and the scoreboard files read are those hashed in `MANIFEST.json`; the replay reproduced the journal's scalp rows and the A0 book exactly. `reports/lab/journal_reads.json` was not touched.

## 11. Re-run

```
export A3_CACHE=/some/scratch/dir                      # replay and stage cache; default: the system temp dir
venv/bin/python tools/audit/a3_nulls.py                # journal side, all four legs, about 8 minutes, one process
venv/bin/python tools/audit/a3_env.py --leg us30fut    # one engine replay, about 3 minutes
venv/bin/python tools/audit/a3_books.py                # books, about 40 minutes, one process
venv/bin/python tools/audit/a3_books.py --sections 1,2 # construction and identical-management only, about 3 minutes
venv/bin/python tools/audit/a3_manifest.py             # hashes of inputs, code and outputs
```

Deterministic. Writes only under `review/A_fixtures/A3/` and the cache directory.
