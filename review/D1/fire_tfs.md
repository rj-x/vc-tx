# D1 section 12.4 — fire timeframes, from signal code

v2.8 section 12.4: "Fire TFs of S0-H6 and S0-H20 from signal code (contingency in §1.4); H15's unit TF and composition rule." No separate "done when"; section 1.4 states what hangs on it: if S0-H6 or S0-H20 fires on the 15M pipe, customer (c)'s or (d)'s rolling claim is withdrawn.

Everything below is read from code. Prose (the hypothesis register, the docket) is used only in the last section, to compare.

## How a fire gets its timeframe

1. `config.yaml:128-132` sets the stack: context `1h`, signal `15min`, execution `1min`. Neither file under `definitions/` overrides it.
2. `engine/pipeline.py:159` builds `exec_pipe` on `cfg.mtf.execution_tf`.
3. `engine/signal_watch.py:705-724` (`SignalWatch.attach`) wraps `engine.exec_pipe.on_close`. Every entry of `FIRING_CONDITIONS` (`:672-693`) is called once per settled, non-stub execution bar (`:712-721`) and a fire is stamped with that bar's `ts` (`:720`). The module's header says the same: "evaluated per 1M exec bar" (`:15`).
4. Bars are close-stamped in the engine (`backtest/loop.py:95`, the index is `b.ts - delta`). So a fire's `ts` is a 1M close.
5. The arguments a condition can read: `bar` (the 1M bar), `ectx` = `engine.exec_pipe.ctx` (the 1M pipe's own context: phase, trend, swing levels, ATR, range), `sctx` = `signal_ctx` = `signal_pipe.ctx` (the 15M pipe's context), `feats`/`cores`/`structural`/`qualified` (the 1M bar's classification).
6. Order inside one clock step: `engine/pipeline.py:181-185` closes the 15M bar before `:198-200` closes the 1M bar. At a 1M close that is also a 15M close (:00, :15, :30, :45) the 15M context already includes the 15M bar that closed at that instant; at any other minute it is the last 15M bar closed before. No condition reads a 15M bar that has not closed.

The remaining rows are built after the run from the event stream, in `backtest/scoreboard.py`.

## Table

"Fires at" is the bar whose close stamps the fire. "Reads" lists every timeframe the condition's inputs come from.

| row | fires at | reads | evidence |
|---|---|---|---|
| S0-H1 | 1M close | 1M structural label | `engine/signal_watch.py:102-104` |
| S1-H1 | 1M close | 1M qualified label | `:160-166` |
| S0-H2 | 1M close | 1M structural label | `:107-109` |
| S1-H2 | 1M close | 1M qualified label | `:169-173` |
| S0-H3 | 1M close | 1M absorption core; 1M swing levels and 1M ATR (`ectx`) | `:112-137` |
| S0-H4 | 1M close | 1M qualified label | `:140-144` |
| S0-H5 | 15M close | 15M structural label, 15M closes (SMA 20), 15M ATR | `backtest/scoreboard.py:235-260`; label filter `e.get("tf") == cfg.mtf.signal_tf` at `:254` |
| S0-H6 | 1M close | 1M bar range against the trailing 480 1M ranges; 1M close position and wick; session extremes built from 1M bars; proximity band = 0.25 × **15M ATR** (`sctx.atr`) | `engine/signal_watch.py:186-229`; the 15M read is `:212` and `:218` |
| S0-H7 | 1M close | 1M structural label, this bar and the previous one | `:147-157` |
| S0-H8 | 1M close | a copy of S0-H2's fires, graded differently | `engine/signal_watch.py:66`; `backtest/scoreboard.py:711` |
| S0-H9, S1-H9 | close of a ladder bar of 5M or coarser | labels on the ladder 1M, 3M, 5M, 15M, 30M, 1H: a parent-bar label with at least two same-direction child labels inside it, chained over at least two rungs | `backtest/scoreboard.py:318` on; `backtest/migration.py:24`, `:41-56` |
| S0-H10 | 1M close | 1M structural label; 1M trend and trend age (`ectx`) | `engine/signal_watch.py:176-183` |
| S0-H11 | 1M close | 1M close and volume into a trailing five-session volume profile built from 1M bars | `:282-325` |
| S1-H11 | 1M close | as S0-H11 (node entry) | `:553-576` |
| S0-H12 | 1M close | 1M swing levels and 1M ATR (`ectx`); band = 0.25 × **15M ATR** (`sctx.atr`) | `:328-406`; the 15M read is `:342-345` |
| S0-H13 | 1M close | 1M close, volume, 1M relative volume; trailing profile from 1M bars | `:409-479` |
| S0-H14 | 1M close | 1M structural label; 1M trend | `:488-497` |
| S0-H15 | 1M close | 1M high, low, close; the 1M phase tracker's phase and range (`ectx.phase`, `ectx.range_hi/lo`); a 30-minute clock limit; trailing profile from 1M bars | `:500-550` |
| S0-H16 | 1M close, once per native session, 30 minutes before the store's cash-session end | 1M closes of the store's cash session (`in_cash`), read straight from `clean_finsa/<leg>_1min.csv` | `backtest/scoreboard.py:263-304` |
| S0-H17, S0-H18, S0-H19 | 1M close | anchor row (S0-H1, S0-H11, S0-H2) plus a 1M sequel within 5 1M bars | `engine/signal_watch.py:589-669` |
| S0-H20 | 1M close | 1M bar range against the trailing 480 1M ranges; 1M close against session extremes built from 1M bars. It requires `sctx.atr` to exist (`:267`) but does not use its value | `:232-279` |

## The three questions section 12.4 asks

**S0-H6 fires at a 1M close.** The docket's belief is right. The first contingency of section 1.4 does not apply: customer (c) keeps both views. The one 15M input is the proximity band.

**S0-H20 fires at a 1M close.** The inference is right. The second contingency does not apply.

**S0-H15 has no unit timeframe above 1M and no composition rule.** The sweep is a 1M bar's high or low beyond the 1M phase tracker's range boundary; the reclaim is a 1M close beyond the opposite boundary within 30 minutes of clock time (`H15_SPEED_LIMIT_MIN`, `:42`, `:532`); the fire is that 1M close. Nothing in the condition composes 1M bars into a larger unit. Section 6.1 (iv) defines S1-H15's reclaim as "within `SWEEP_RECLAIM` ∈ {1, 2} units of H15's registered TF" and says "the reclaim close is composed up to H15's unit TF (composition rule verified in §12.4)". There is no such TF and no such rule to verify. As written, "units" would be 1M bars; the registration has to say so or define a unit.

## How often a 1M fire lands on a 15M boundary

Section 1.4 pins the clock-unit anchor rule "on a :45 fire". From the conditioning matrix's row file (`reports/scoreboard/conditioning_matrix_rows.csv`; `review/A_fixtures/D1/d1_pin_fire_minute_distribution.csv`): 158 of 2,772 S0-H6 fires (5.7%) and 160 of 2,676 S0-H20 fires (6.0%) close on a 15M boundary; 31 and 39 of them at :45. The expected share for a fire spread evenly over minutes is 6.7%. The case the pin is written for occurs.

## Documented timeframe against code

| row | documented | code | differs? |
|---|---|---|---|
| S0-H6 | docket section 1.4: "believed to fire at a 1M close"; `docs/hypothesis_register.md:187`: band 0.25×ATR(15M), trailing 480-bar window | 1M close; 15M ATR band; 480 1M bars | no |
| S0-H20 | docket: "inferred 1M" | 1M close | no |
| S0-H5 | `docs/hypothesis_register.md:170`: "read on the SIGNAL TF (15M)" | 15M | no |
| S0-H12 | `docs/hypothesis_register.md:499`: 1M swing level ± 0.25×ATR(15M) | the same | no |
| S0-H15 | docket section 6.1 and 12.4: a "registered TF", a "unit TF" and a "composition rule" | none exists; 1M bars and a 30-minute clock | **yes** — the docket assumes an object the code does not have |
| S0-H15 | `engine/signal_watch.py:508` docstring: parameters "ratification pending" | constant comment at `:42` and register 57: ratified 2026-08-22 | stale docstring (not a timeframe) |

I compared the rows above, which are the ones the docket depends on, and the lines of `docs/hypothesis_register.md` that state a timeframe (found by searching for "1M", "15M", "signal TF"). I did not read every row's full register text against its condition.

## Two things seen on the way

- `backtest/scoreboard.py:263` (`h16_fires`) reads `clean_finsa/<leg>_1min.csv` whole, not through the zone-fenced loader. Fires are filtered for sealed spans by the callers (for example `backtest/conditioning_matrix.py:266-267`), and the conditioning matrix does not include S0-H16 at all. I did not trace every caller.
- No S0-H15 fire exists on any leg in the conditioning matrix's row file, and S0-H12 has one fire in total (`review/D1/matrix_baseline.md`).
