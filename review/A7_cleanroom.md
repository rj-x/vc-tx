# A7 — Clean-room re-derivation

Run 2026-12-30 against the published artifacts on disk (tape through 2026-12-24). Nothing was fixed.

## Verdicts

| # | item | verdict | published | re-derived |
|---|---|---|---|---|
| 1 | Harvest row: R-BE × us30fut × ISO week 2026-W50 | **MATCH** | 202 trades, net +1,716.9, median −2.60, win rate 19.3% | 202 trades, net +1,716.9, median −2.60, win rate 19.3% |
| 2 | Census cell: bar-persistence census, us30fut × S0-H6 × forward × whole, reach of 0.5×ATR(15M) within 5 bars | **MATCH** | n 721, gross 37.0%, net 34.0% | n 721, gross 37.0%, net 34.0% |
| 3 | Matrix cell: register 130 top bucket, us30fut × R-BE × forward × `atr_pctl` ≥ 95 | **MATCH** | n 298 (265 distinct), stop rate 0.313, net +2,207.6, median −2.60, win rate 0.430 | identical on all six fields |

All three match exactly, with no differing quantity on any row.

One limit applies to items 1 and 2: the signal logic was not re-derived. Fire timestamps, names and directions were taken from the engine's fire ledger. Everything after the fire is from 1M bars.

The engine computes what its code says. The re-derivation only matched once four conventions were copied from the source that the documents either do not state or state differently. Each is measured below as a finding.

| # | finding | tag | size |
|---|---|---|---|
| F1 | EOD flat exits at 15:59 New York, one bar before the native close | CONFIRMED | week net −487.0 if moved to 16:00; whole tape −1,844.1 of +37,188.0 |
| F2 | The harvest is charged a flat 2.6 points; DATA.md says per-bar spreads | CONFIRMED | whole tape −4,621.1 (12% of net) with the bars' own spread; median −2.60 → −4.75 |
| F3 | Two ATR(15M) definitions: the harvest drops partial 15M bars, the census keeps them | CONFIRMED | harvest whole-tape net +2,064.5 if it used the census's ATR; census cell unchanged |
| F4 | ATR-at-entry reads a 15M bar that closes one minute after the fill | CONFIRMED | 238 of 4,072 entries; whole-tape net −37.0; no matrix membership change |
| F5 | Register 130's "20 sessions" are London calendar dates, Sundays included | CONFIRMED | 23 of 137 dates are Sundays of about four 15M bars |
| F6 | Register 130's median statistic is flat for R-BE | CONFIRMED | median −2.60 in all four buckets; gap 0.0 against a null p95 of 0.0 |

The reproducing artifact for every finding is the script's output, `tools/cleanroom/output/rederive.txt` and `rederive.json`. Which convention is right is a ruling for A1, A2 and A4; this brief only measures them.

## How to re-run

```
venv/bin/python tools/cleanroom/rederive.py
```

It takes about four seconds, prints the report, and writes `tools/cleanroom/output/rederive.txt` and `rederive.json`. Two consecutive runs gave byte-identical files.

The script drops 1M bars after open stamp 2026-12-24 18:13Z, the last bar the published artifacts saw (`tests/fixtures/A0/MANIFEST.json`). The store has grown since. After the next emission the published side moves and that constant must move with it.

## 1. Harvest row — R-BE × us30fut × 2026-W50

**Named row.** Entry stamps from 2026-12-07 00:00Z to 2026-12-14 00:00Z exclusive, all 19 sentences that traded. This is the week of the A0 row export, and it ends before the 2026-12-16 roll.

**Re-derived from 1M bars** (`clean_finsa/us30fut_1min.csv`): which fires become trades, entry price, ATR at entry, initial stop, the bar from which the stop sits at entry, exit time, exit price, exit reason, session label and net points.

**Taken from the engine:** fire timestamps, names and directions, from `reports/scoreboard/bar_persistence_fires.csv` (33,547 us30fut fires). This file is written by the census, not by the trade layer, so the journal under test did not supply its own fires.

| rule | source |
|---|---|
| Timestamps are bar-close stamps; the fill is the open of the bar that closes at `open_ts` | `docs/VARIANTS.md` header (register 131) |
| Re-fire: same sentence and direction within 5 minutes of the last kept fire is dropped | `backtest/trade_layer.py` `dedup_fires`; the 5 is `engine/signal_watch.py` `H17_SEQUEL_WINDOW` |
| Entry at the next 1M open after the fire | `docs/VARIANTS.md` R-BE |
| Stop 2.5×ATR(15M), fixed at entry | `docs/VARIANTS.md` R-BE |
| Stop moves to entry once settled favourable excursion reaches 1.5×ATR; applies from the next bar | `docs/VARIANTS.md` R-BE; bar order from `backtest/recipes.py` `simulate` |
| Open through the stop fills at the open; a touch fills at the stop level; stop is checked before EOD | `backtest/recipes.py` honest-fill rules 1–2 and `simulate` |
| One position per sentence; a fire at or before the previous exit bar is skipped | `backtest/recipes.py` `simulate` (not in VARIANTS.md) |
| EOD flat at the native close, 16:00 New York | `backtest/recipes.py` rule 4, `scripts/store.py` `SESSIONS`; the bar actually used is F1 |
| ATR(15M): mean of the last 14 true ranges over full 15M bars | `config.yaml` `context.atr_period`; `backtest/scoreboard.py` `_atr15`; `backtest/recipes.py` `_rung_data` |
| Cost: one flat spread, the median of in-cash per-bar spreads (2.6) | `backtest/recipes.py` `_spread_median` |
| Session label | `backtest/sessions.py` docstring (register 37) |

**Comparison, the week.**

| | journal | re-derived |
|---|---|---|
| trades | 202 | 202 |
| matched / missing / extra | | 202 / 0 / 0 |
| matched trades with any differing quantity | | 0 |
| exits | 154 stop, 46 eod, 2 stop_gap | 154 stop, 46 eod, 2 stop_gap |
| net points | +1,716.9 | +1,716.9 |
| `weekly_summary.csv` rows (trades, winners, losers, net) | 19 | 19 of 19 match |

The quantities compared per trade are entry price, exit stamp, exit price, exit reason, net points, ATR at entry (2dp) and session. The journal does not print the stop or the break-even move; the script prints both per trade in `rederive.json`. The stop moved to entry on 108 of the 202 trades.

**Texture, the whole tape.** The same script reproduces all 4,072 R-BE us30fut rows of the journal: 0 missing, 0 extra, 0 with a differing quantity, net +37,188.0 on both sides.

### F1 — EOD flat exits at 15:59, not 16:00 (CONFIRMED)

`backtest/recipes.py` `_eod_flags` tests each bar's clock time against 16:00 New York, but the time it tests is the bar's close stamp. The flagged bar therefore opens 15:58 and closes 15:59, and the trade exits at that close. All 46 EOD exits in the week leave at 15:59 New York. The 15:59–16:00 bar is never used.

Honest-fill rule 4 says "EOD flat at each instrument's NATIVE session close". Moving the exit to the close of the 15:59 bar:

| | as coded | exit at 16:00 | change |
|---|---|---|---|
| week net | +1,716.9 | +1,229.9 | −487.0 (45 rows changed, 3 dropped, 4 new) |
| whole-tape net | +37,188.0 | +35,343.9 | −1,844.1 |

The dropped and new rows come from the one-position rule: a later exit blocks or frees a later fire. This belongs to A1 (EOD flat fills).

### F2 — flat 2.6 against per-bar spreads (CONFIRMED)

DATA.md says "Cost model uses measured per-bar spreads either way". The harvest charges every trade 2.6 points, the median spread of in-cash bars. Of 4,072 trades, 2,854 (70%) enter outside cash hours. Per-bar spread on this tape runs from 2.6 to 6.0, with a median of 3.5 over all bars.

Charging half the entry bar's spread plus half the exit bar's:

| | flat 2.6 | per-bar | change |
|---|---|---|---|
| week net | +1,716.9 | +1,497.8 | −219.2 |
| whole-tape net | +37,188.0 | +32,566.9 | −4,621.1 |
| median per trade | −2.60 | −4.75 | |

The half-and-half split is my assumption; the document does not say how a per-bar spread would be applied. This belongs to A1 (the per-bar spread model).

### F3 — two ATR(15M) definitions (CONFIRMED)

The harvest builds its ATR over full 15M bars only (`_rung_data` drops stubs). The census and the scoreboard pass every 15M bar, partial ones included, to the same function. The tape has 71 partial 15M bars out of 10,384.

- The journal's `atr_entry` matches on all 4,072 rows only with partial bars excluded.
- The census's `atr15_at_fire` matches on all 721 fires only with partial bars included; with them excluded, 3 fires differ.

Running the harvest on the census's ATR changes 4 rows in the week (net +19.5) and moves whole-tape net by +2,064.5 (4,068 trades instead of 4,072). The census cell does not move. This belongs to A4 (ATR normalisers).

### F4 — ATR at entry reads past the fill by one minute (CONFIRMED)

The ATR lookup is keyed on the entry bar's close stamp, but the fill is at its open. When the entry bar is the last minute of a 15M bar, that 15M bar is in the ATR. This happens on 238 of 4,072 entries (22 of 202 in the week). One example from the week: entry 2026-12-10 14:45Z, ATR 127.71 as coded against 104.96 at the fill.

Using only bars closed at the fill moves whole-tape net by −37.0 and week net by −8.5. Small, but it is a reader field with `close_ts` after the scored unit's open, which is the plan's rule 2 (ii) wording. A4.

## 2. Census cell — us30fut × S0-H6 × forward × whole, 0.5×ATR within 5 bars

**Why this cell.** It is the census's headline cell (register 108), and the census writes a per-fire file, so a mismatch could have been traced to single fires. `gap_census` and `vwap_census` have no per-row file. The cell lives in `reports/scoreboard/bar_persistence.json`, not in `hypothesis_performance.json`.

**Re-derived from 1M bars:** entry price, ATR(15M) at the fire, the favourable extreme over the entry bar and the next four, and both reach flags. **Taken from the engine:** the 721 fire timestamps and directions (`bar_persistence_fires.csv`).

| rule | source |
|---|---|
| Entry = open of the bar after the fire bar | `backtest/bar_persistence.py` docstring and `persistence` |
| ATR at the fire bar's close stamp, partial 15M bars included | `persistence`, `run_instrument` |
| Gross reach: extreme ≥ 0.5×ATR; net reach: extreme ≥ 0.5×ATR + 2.6 | `persistence` |
| Forward = fire stamp at or after go-live | `lockbox.json`, `run_instrument` |
| No sealed fires dropped: both sealed windows on this tape are spent | `engine/store_loader.py` `SPENT_SEALED` |

| | published | re-derived |
|---|---|---|
| n | 721 | 721 |
| gross reach | 37.0% | 37.0% |
| net reach | 34.0% | 34.0% |
| fires with a different reach flag | | 0 |
| fires with a different ATR (4dp) | | 0 |

The cell's verdict in the artifact (clears its B-RANDOM floor, range 12.8–15.7) was not re-derived. The floor needs the random books, which is A3's subject.

## 3. Matrix cell — register 130 top bucket, us30fut × R-BE × forward × ≥ 95

**Why this stratum.** R-BE is the arm re-derived in item 1, so the cell can be rebuilt twice: once from the journal's entry stamps, and once from this script's own trades with no journal input.

The cell is in `reports/scoreboard/vol_regime.json`. The conditioning-matrix row file named in the brief has no `atr_pctl` column, so it was not used.

**Re-derived from 1M bars:** ATR at each entry; the 15M bar series; the trailing 15M ATR distribution; each trade's percentile and bucket. In the second rebuild, the trades, points and exit reasons too.

| rule | source |
|---|---|
| Percentile of ATR-at-entry among 15M ATR values of the trailing 20 sessions; at least 50 values | register 130; `backtest/vol_regime.py` `atr_pctl_fn` |
| The 15M series is clock-aligned and keeps partial bars | `atr_pctl_fn` reads `clean_finsa/us30fut_15min.csv`; rebuilt here from 1M |
| A session is a London calendar date | `atr_pctl_fn` uses the store's `ldate` |
| A 15M bar counts when its close is at or before the entry stamp | `atr_pctl_fn` |
| ATR-at-entry is compared at 2dp | `journal_rows` reads the journal's printed `atr_entry` |
| Forward, ex-lockbox; distinct paths by entry stamp, direction and points | `journal_rows`, `cell`; register 113 |
| Gap = median(rest) − median(top); null = labels permuted within the stratum, seeds 0–99 | `degradation`, `stratum_null`; `backtest/per_market_watch.py` `NULL_SHUFFLES` |

| | n | distinct | stop rate | net | median | win rate |
|---|---|---|---|---|---|---|
| published | 298 | 265 | 0.313 | +2,207.6 | −2.60 | 0.430 |
| membership from 1M bars, journal points | 298 | 265 | 0.313 | +2,207.6 | −2.60 | 0.430 |
| fully re-derived (own trades) | 298 | 265 | 0.313 | +2,207.6 | −2.60 | 0.430 |

The stratum's gate also matches: median gap 0.0, stop-rate gap −0.444, 265 top against 2,997 rest, null p95 0.0, does not clear.

Two supporting checks:

- The 871 rows of the A0 row export that carry `atr_pctl` (us30fut, W50, R-OP2 and R-BE) were recomputed from 1M bars. Largest difference 0.0; no bucket change.
- The 15M series rebuilt from 1M bars equals the provider's 15M file on all 10,382 common bars (high, low, close), with none missing on either side.

### F5 — a "session" is a London date, Sundays included (CONFIRMED)

Register 130 and the module's docstring say the instrument's own trailing-20-session distribution, in "native sessions". The code counts distinct London calendar dates. The tape has 137 such dates, of which 23 are Sundays holding a median of four 15M bars (the reopen hour) against 92 on a weekday. A 20-date window is therefore about 17 trading days plus three Sunday stubs, and for a New York instrument the date changes at London midnight, mid-evening in New York. The effect on membership was not measured, because the documents do not define the native session well enough to build the alternative. A4.

### F6 — the median cannot see R-BE (CONFIRMED)

The cell's median is −2.60 in all four buckets, forward and in three of four backtest buckets: more than half of R-BE trades end at the break-even stop, so the median is minus the spread everywhere. The stratum's gap is 0.0 against a null p95 of 0.0. For this arm the registered statistic carries no information; the stop-rate gap (−0.444) and the net do. A2.

### Two alternatives that did not matter

- Counting only 15M bars closed at the fill (F4's look-ahead, on the percentile side) changes the percentile on 79 of 3,573 rows and the top bucket on none.
- Comparing the unrounded ATR instead of the journal's 2dp value adds one row to the top bucket (n 299, net +2,174.5).

## Limits

- **Fires are the engine's.** The script does not re-derive when a signal fires. The labels, context, hypotheses and composite sentences behind a fire are most of `engine/`, and re-implementing them was too large for this brief. "Match" in items 1 and 2 therefore means: given these fires, the entries, management, exits, costs and reach are right. A wrong fire would not be caught here.
- **Matrix cell, first rebuild.** Entry stamps, directions, points and exit reasons are the journal's. The second rebuild removes that, back to the fire ledger.
- **One leg.** Everything is us30fut. The 21:30 London block anchor, the New York close and the flat spread were only exercised on this leg.
- **No roll exposure.** W50 ends before the 2026-12-16 hop. The whole-tape texture includes trades across it and matches the journal, which means only that both sides read the step as price.
- **Not re-derived:** the census cell's floor, R-BE's vs-baseline line, `atr_pctl_tod`, and the journal's context tags.
- **Convention copying.** F1, F3 and F4 were found by reading the source after a first reading of the documents; the script carries each as a switch and its primary run uses the coded convention. An exact match is evidence the code does what the code says, not that the documents describe it.

## Import pin

```
$ grep -nE "^\s*(from|import)\s" tools/cleanroom/*.py
33:import csv
34:import json
35:import os
36:import sys
38:import numpy as np
39:import pandas as pd

$ grep -nE "(from|import)\s+(engine|backtest|scripts)\b|sys\.path|importlib|__import__" tools/cleanroom/rederive.py
16:IMPORTS: standard library, numpy, pandas only. Nothing from engine/,
264:    rules and bar loop order from backtest/recipes.py):
```

The two hits of the second grep are docstring text. `tools/cleanroom/` holds one module, `rederive.py`.
