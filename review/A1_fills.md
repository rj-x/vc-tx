# A1 — Fills and costs

Instrument audit brief A1 (Programme Plan, Stream A). Produced by `tools/audit/a1_fills.py`; every number below is in a file under `review/A_fixtures/A1/`. Nothing here changes a registered number, and no fill is proposed. Points are index points; "net" is the sum of per-trade points after cost.

## The answer

In code, the registered fill is this (`backtest/recipes.py`, `simulate()`): a trade enters at the **open of the next one-minute bar** after the fire; a stop fills **at the stop level** when the bar's range touches it, or at the bar's open when the bar opens beyond it (`stop_gap`); an end-of-day flat exit, a narrative exit and an end-of-data exit fill at the **bar's close**. All of these prices are **mid** prices (the store's bars are built from the feed's mid side). The only cost is **one constant per leg, subtracted once per trade**: the median of the store's `spread` column over cash-session bars (`recipes._spread_median`) — 1.3 points on uk100fut, 1.5 on ger40fut, 1.8 on nas100fut, 2.6 on us30fut. There is no slippage term, no release-minute rule and no overnight charge.

On the 604 forward stop exits of the A0 fixture the registered net is **−25,068.6**. The stop-fill bracket moves it far more than anything else: filled at the stop bar's adverse extreme the net is **−46,989.8** (−21,921.2), and at the stop bar's close **−21,485.8** (+3,582.8; the close is kinder than the level on 329 of the 604). The cost conventions move it by hundreds, not thousands: the cost multiplier bracket spans −24,475.6 (0.5×) to −26,254.6 (2×), and charging each trade its own bars' spread instead of the constant gives −25,624.5 (−555.8). All 604 stops sit on a scheduled release minute, so pricing release-minute stops at the adverse extreme is the same −46,989.8.

Outside the 604, the larger exposure is the cost constant, not the stop fill: on the whole forward journal the constant charges 442,910.5 points where the bars' own spreads sum to 789,715.0, a difference of 346,804.5 points against a registered net of −165,857.6 (finding 2).

## The table: 604 forward stop exits, per convention and leg

Source: `review/A_fixtures/A1/a1_summary_table.csv` (aggregates) and `a1_trades_by_convention.csv` (one row per trade, one column per convention). Each convention changes one thing and holds the rest at the registered behaviour. "Δ" is net minus registered net. Win rate is the share of trades with net above zero. The worst week is the ISO week of the trade's `open_ts` with the lowest net, the journal's own weekly key.

The conventions:

- **registered** — the journal's `points`.
- **stop_level** — stop filled at the stop level. Identical to registered: the 588 `stop` rows already fill at the level, and the 16 `stop_gap` rows keep their gapped open because the journal does not record the level they gapped through.
- **stop_close** — stop filled at the close of the stop bar.
- **stop_extreme** — stop filled at the stop bar's adverse extreme (low for a long, high for a short).
- **wrong_side_own** — entry and exit both on the wrong side of the spread, using each bar's own `spread`: the constant is replaced by half the entry bar's spread plus half the stop bar's spread. Because the bars are mid, this is buying at the ask and selling at the bid.
- **wrong_side_added** — the same two half-spreads charged on top of the registered constant. This double-charges and is an upper bound, shown in case a reader takes the registered prices as already traded prices.
- **release_slip_any** — adverse extreme where the stop bar opens on the UTC minute of a High row in `data/macro_releases.csv`, any currency (the rule the side columns use); otherwise registered. All 604 match.
- **release_slip_home** — the same, but only where the release's currency is in the leg's "home set", a label coined here: USD for the US legs, USD and GBP for uk100fut, USD and EUR for ger40fut; the calendar's "All" row counts everywhere. 473 of the 604 match.
- **cost_x0.5 … cost_x2** — the registered constant multiplied by 0.5, 1, 1.5, 2.

| convention | leg | n | net | Δ | median | win rate | worst ISO week (net) |
|---|---|---|---|---|---|---|---|
| registered | uk100fut | 111 | -1044.9 | +0.0 | -5.68 | 26.1% | 2026-W51 (-473.7) |
| registered | ger40fut | 107 | -322.1 | +0.0 | -6.25 | 33.6% | 2026-W36 (-607.0) |
| registered | nas100fut | 153 | -7253.1 | +0.0 | -37.64 | 23.5% | 2026-W50 (-2808.0) |
| registered | us30fut | 233 | -16448.5 | +0.0 | -60.72 | 12.9% | 2026-W50 (-4694.5) |
| registered | ALL | 604 | -25068.6 | +0.0 | -21.42 | 21.7% | 2026-W50 (-7527.0) |
| stop_level | uk100fut | 111 | -1044.9 | +0.0 | -5.68 | 26.1% | 2026-W51 (-473.7) |
| stop_level | ger40fut | 107 | -322.1 | +0.0 | -6.25 | 33.6% | 2026-W36 (-607.0) |
| stop_level | nas100fut | 153 | -7253.1 | +0.0 | -37.64 | 23.5% | 2026-W50 (-2808.0) |
| stop_level | us30fut | 233 | -16448.5 | +0.0 | -60.72 | 12.9% | 2026-W50 (-4694.5) |
| stop_level | ALL | 604 | -25068.6 | +0.0 | -21.42 | 21.7% | 2026-W50 (-7527.0) |
| stop_close | uk100fut | 111 | -729.8 | +315.1 | -3.00 | 33.3% | 2026-W51 (-494.2) |
| stop_close | ger40fut | 107 | +978.3 | +1300.4 | +1.90 | 52.3% | 2026-W44 (-268.6) |
| stop_close | nas100fut | 153 | -7703.5 | -450.4 | -55.30 | 30.7% | 2026-W42 (-2924.5) |
| stop_close | us30fut | 233 | -14030.8 | +2417.7 | -60.20 | 22.8% | 2026-W40 (-4236.9) |
| stop_close | ALL | 604 | -21485.8 | +3582.8 | -19.15 | 31.9% | 2026-W40 (-5177.5) |
| stop_extreme | uk100fut | 111 | -1622.5 | -577.6 | -10.90 | 19.8% | 2026-W51 (-632.4) |
| stop_extreme | ger40fut | 107 | -1508.0 | -1185.9 | -14.70 | 23.4% | 2026-W36 (-1035.3) |
| stop_extreme | nas100fut | 153 | -12793.5 | -5540.4 | -94.30 | 18.3% | 2026-W42 (-3273.1) |
| stop_extreme | us30fut | 233 | -31065.8 | -14617.3 | -133.20 | 6.0% | 2026-W40 (-7018.4) |
| stop_extreme | ALL | 604 | -46989.8 | -21921.2 | -46.65 | 14.7% | 2026-W50 (-9810.8) |
| wrong_side_own | uk100fut | 111 | -1146.7 | -101.8 | -6.69 | 26.1% | 2026-W51 (-482.2) |
| wrong_side_own | ger40fut | 107 | -471.6 | -149.5 | -8.32 | 31.8% | 2026-W36 (-612.5) |
| wrong_side_own | nas100fut | 153 | -7314.8 | -61.7 | -38.04 | 23.5% | 2026-W50 (-2811.7) |
| wrong_side_own | us30fut | 233 | -16691.3 | -242.9 | -61.60 | 12.0% | 2026-W50 (-4737.4) |
| wrong_side_own | ALL | 604 | -25624.5 | -555.8 | -21.94 | 21.0% | 2026-W50 (-7573.6) |
| wrong_side_added | uk100fut | 111 | -1291.0 | -246.1 | -7.99 | 25.2% | 2026-W51 (-503.1) |
| wrong_side_added | ger40fut | 107 | -632.1 | -310.0 | -9.82 | 30.8% | 2026-W36 (-633.5) |
| wrong_side_added | nas100fut | 153 | -7590.2 | -337.1 | -39.84 | 20.3% | 2026-W50 (-2835.1) |
| wrong_side_added | us30fut | 233 | -17297.1 | -848.7 | -64.20 | 10.7% | 2026-W50 (-4823.2) |
| wrong_side_added | ALL | 604 | -26810.5 | -1741.9 | -24.49 | 19.4% | 2026-W50 (-7688.2) |
| release_slip_any | uk100fut | 111 | -1622.5 | -577.6 | -10.90 | 19.8% | 2026-W51 (-632.4) |
| release_slip_any | ger40fut | 107 | -1508.0 | -1185.9 | -14.70 | 23.4% | 2026-W36 (-1035.3) |
| release_slip_any | nas100fut | 153 | -12793.5 | -5540.4 | -94.30 | 18.3% | 2026-W42 (-3273.1) |
| release_slip_any | us30fut | 233 | -31065.8 | -14617.3 | -133.20 | 6.0% | 2026-W40 (-7018.4) |
| release_slip_any | ALL | 604 | -46989.8 | -21921.2 | -46.65 | 14.7% | 2026-W50 (-9810.8) |
| release_slip_home | uk100fut | 111 | -1593.4 | -548.5 | -10.90 | 19.8% | 2026-W51 (-631.6) |
| release_slip_home | ger40fut | 107 | -1413.9 | -1091.7 | -13.79 | 25.2% | 2026-W36 (-1034.0) |
| release_slip_home | nas100fut | 153 | -12441.0 | -5187.8 | -87.19 | 18.3% | 2026-W42 (-3273.1) |
| release_slip_home | us30fut | 233 | -30748.9 | -14300.4 | -133.20 | 6.4% | 2026-W40 (-7003.5) |
| release_slip_home | ALL | 604 | -46197.2 | -21128.5 | -45.80 | 15.2% | 2026-W50 (-9810.8) |
| cost_x0.5 | uk100fut | 111 | -972.7 | +72.2 | -5.03 | 27.0% | 2026-W51 (-463.3) |
| cost_x0.5 | ger40fut | 107 | -241.9 | +80.3 | -5.50 | 34.6% | 2026-W36 (-596.5) |
| cost_x0.5 | nas100fut | 153 | -7115.4 | +137.7 | -36.74 | 24.2% | 2026-W50 (-2796.3) |
| cost_x0.5 | us30fut | 233 | -16145.6 | +302.9 | -59.42 | 13.3% | 2026-W50 (-4651.6) |
| cost_x0.5 | ALL | 604 | -24475.6 | +593.0 | -20.37 | 22.4% | 2026-W50 (-7469.7) |
| cost_x1 | uk100fut | 111 | -1044.9 | +0.0 | -5.68 | 26.1% | 2026-W51 (-473.7) |
| cost_x1 | ger40fut | 107 | -322.1 | +0.0 | -6.25 | 33.6% | 2026-W36 (-607.0) |
| cost_x1 | nas100fut | 153 | -7253.1 | +0.0 | -37.64 | 23.5% | 2026-W50 (-2808.0) |
| cost_x1 | us30fut | 233 | -16448.5 | +0.0 | -60.72 | 12.9% | 2026-W50 (-4694.5) |
| cost_x1 | ALL | 604 | -25068.6 | +0.0 | -21.42 | 21.7% | 2026-W50 (-7527.0) |
| cost_x1.5 | uk100fut | 111 | -1117.0 | -72.1 | -6.33 | 26.1% | 2026-W51 (-484.1) |
| cost_x1.5 | ger40fut | 107 | -402.4 | -80.2 | -7.00 | 31.8% | 2026-W36 (-617.5) |
| cost_x1.5 | nas100fut | 153 | -7390.8 | -137.7 | -38.54 | 22.9% | 2026-W50 (-2819.7) |
| cost_x1.5 | us30fut | 233 | -16751.4 | -302.9 | -62.02 | 12.0% | 2026-W50 (-4737.4) |
| cost_x1.5 | ALL | 604 | -25661.6 | -593.0 | -22.52 | 20.9% | 2026-W50 (-7584.3) |
| cost_x2 | uk100fut | 111 | -1189.2 | -144.3 | -6.98 | 25.2% | 2026-W51 (-494.5) |
| cost_x2 | ger40fut | 107 | -482.6 | -160.5 | -7.75 | 30.8% | 2026-W36 (-628.0) |
| cost_x2 | nas100fut | 153 | -7528.5 | -275.4 | -39.44 | 20.3% | 2026-W50 (-2831.4) |
| cost_x2 | us30fut | 233 | -17054.3 | -605.8 | -63.32 | 11.2% | 2026-W50 (-4780.3) |
| cost_x2 | ALL | 604 | -26254.6 | -1186.0 | -23.73 | 19.5% | 2026-W50 (-7641.6) |

Reading notes for the table:

- The 604 rows are not 604 independent events. They are 125 distinct leg × stop-bar pairs and 365 distinct paths (leg, entry bar, stop bar, direction); the same path repeats across sentences and arms. Two US CPI bars carry 131 of the rows (`a1_604_by_release.csv`).
- Only 175 of the 604 enter inside cash hours and 204 stop inside them, which is why the own-spread cost exceeds the constant on 429 rows.
- **EOD-flat fills: none of the 604 is an EOD exit** (588 `stop`, 16 `stop_gap`), so there is no EOD column. The EOD convention is quantified on the whole forward journal in finding 4, without re-pricing.
- The fixture reconciles: every one of the 604 entries equals the store's open of the entry bar; every `stop` level lies inside its stop bar's range; every `stop_gap` fill equals the stop bar's open; the fixture's `bar_*` columns equal the store as it stands today; the two side columns equal the bar close and the adverse extreme (`a1_checks.json`, key `fixture`).

## Findings

A finding is CONFIRMED where a file under `review/A_fixtures/A1/` reproduces it, PLAUSIBLE otherwise. Blast radius lines are guesses and are labelled so; the plan measures blast radius by the per-fix delta, which this brief does not run.

**1. The registered stop fill is the level, and on release-minute stop bars the level is the kind end of a wide bracket. CONFIRMED.**
Artifacts: `a1_trades_by_convention.csv`, `a1_summary_table.csv`, `a1_604_by_release.csv`.
The plan's A1 text says the registered fill defaults to the adverse extreme on release-minute stop bars; the code fills at the level. On the 604 the bracket [level, extreme] is [−25,068.6, −46,989.8]. The median stop bar is 11 to 55 times as wide as its own quoted spread, depending on the leg (`a1_spread_at_fills_604.csv`). us30fut carries two thirds of the gap (−14,617.3).
Blast radius (guess): every arm × leg cell with stop exits on release minutes, 42 of 56 forward cells by the existing census; the total is the −21.9k already printed in `reports/scoreboard/stop_fill.md`. Verdicts that sit near zero on us30fut and nas100fut are the ones likely to move.

**2. The cost is a cash-hours constant charged at every hour; two thirds of forward trades enter outside cash hours, where the quoted spread is 1.2 to 4.7 times the constant. CONFIRMED.**
Artifacts: `a1_forward_cost_by_session.csv`, `a1_forward_cost_bracket_by_arm.csv`, `a1_forward_overnight_and_cost_census.csv`, `a1_spread_time_of_day.csv`, `a1_checks.json` (key `cost_constant`).
The constant implied by every journal row (exit minus entry, signed, minus `points`) is exactly 1.3 / 1.5 / 1.8 / 2.6 on all 274,501 rows, and equals the cash-hours median of the store. Of 239,567 forward trades, 160,035 enter outside cash hours. Summed over the forward journal, half the entry bar's spread plus half the exit bar's spread is 789,715.0 points; the journal charged 442,910.5. The difference, 346,804.5 points, is about twice the forward journal's registered net of −165,857.6. It sits almost entirely in the `asia` and `dead` session labels on uk100fut, ger40fut and us30fut, where the quoted spread is 6.0 to 7.0 points. At own-bar spread, 6 of the 56 forward arm × leg cells change the sign of their net; inside the {0.5, 2} cost multiplier bracket, 10 do.
`DATA.md` ("Cost model uses measured per-bar spreads") and the header of `scripts/store.py` ("costs are exact per trade rather than a constant") describe a model the trade layer does not run.
Blast radius (guess): every journal-derived net, median and win rate for trades outside cash hours; cash-hours cells (`overlap`, and `london` on the European legs, `ny_only` on the US legs) are untouched because the own-bar spread equals the constant there. Baseline books replayed under the same constant move with the signal rows, so clearance against a baseline may move much less than the nets do.

**3. The store's `spread` column is a three-step tariff by clock band, not a market measurement; it does not widen on release minutes. CONFIRMED.**
Artifacts: `a1_checks.json` (`distinct_spread_values_ex_lockbox`), `a1_spread_time_of_day.csv`, `a1_spread_on_release_minutes.csv`.
Each leg's `spread` takes exactly three values across the whole store (for example us30fut: 2.6 in cash hours, 3.5 in the European morning, 6.0 overnight). On the 107 to 113 High-release minute bars per leg the spread never exceeds the band value for that hour, while the median bar range doubles against the minute before. So no convention built on the `spread` column, constant or per-bar, carries release-minute execution cost. That cost can only enter through the fill convention (finding 1).
This is also the check of the per-bar spread model against a time-of-day table. D1 §12.5's table does not exist in the repository yet; `a1_spread_time_of_day.csv` is a table built here from the store, per leg and local hour.
Blast radius (guess): none on registered numbers by itself; it limits what any spread-based cost fix can claim.

**4. EOD-flat exits fill at the mid close of the bar that ends one minute before the session close; the last cash minute is never held. CONFIRMED (the pricing and the minute); the cause is a reading of the code.**
Artifacts: `a1_eod_census.csv`, `a1_eod_exit_minute.csv`, `a1_forward_fill_conformance.csv`.
The forward journal has 14,232 `eod` exits (5.9% of trades), and all of them equal the store's close of the exit bar, less the same constant. On 368 of the 377 leg-days with an EOD exit, the exit bar opens two minutes before the session close, so the position is flat at the close minus one minute (15:59 New York, 16:29 London, 17:29 Berlin). The other 9 leg-days are short sessions (2026-09-07, 11-26, 11-27, 12-24), where the exit is the last bar before the gap. Reading of the cause: `recipes._eod_flags` compares bar stamps with the session close using `>=`, and the simulation's time axis stamps bars by their close, so the bar that closes exactly at the session close is treated as outside the session.
These exits matter out of proportion to their count: they carry +1,389,746.3 points of registered net, against −165,857.6 for the forward journal as a whole. The quoted spread on every EOD exit bar equals the constant, so the cost side is consistent there.
Blast radius (guess): small in points per trade (one minute of price movement, either sign) but on the rows that hold all of the journal's profit; a closing-auction or last-minute effect is excluded by construction.

**5. The journal already holds positions through market closures, and charges them nothing for it. CONFIRMED.**
Artifacts: `a1_forward_overnight_and_cost_census.csv`, `a1_forward_overnight_holds_by_arm.csv`.
The EOD flag is raised only on a bar before the session close whose successor is past it or on another date. A trade entered after the close is therefore not flattened until the next session's close. In the forward journal 68,425 trades enter after their leg's session close. 9,039 are held through a gap of more than 30 minutes between consecutive store bars (a daily break or longer), with a registered net of +154,706.3; 1,668 of those are held through a gap of more than 40 hours (a weekend), net +23,405.2. Counted by local calendar date instead, 12,522 trades exit on a later date than they entered, net +372,953.1. The longest hold is 5,751 minutes. `docs/VARIANTS.md` states "flat at end of day if still open (every variant)", which holds only for trades entered before the close.
Blast radius (guess): the roughly 9,000 closure-crossing forward trades and any cell whose net leans on them (ger40fut and nas100fut most); they are also the rows the December roll contamination note applies to when the hold spans 2026-12-16.

**6. The cost constant is computed from every cash-hours bar in the store file, including bars inside the lockbox span and bars later than the trades it prices. CONFIRMED as a read; numerically nil today.**
Artifact: `a1_checks.json` (key `cost_constant`).
`recipes._spread_median` reads `clean_finsa/<leg>_1min.csv` directly, not through the zone-fenced loader. 3,215 to 4,565 cash-hours bars per leg lie between the lockbox boundary and go-live. The median computed here without them is the same value the journal used, because the cash-hours spread is one number per leg. Whether this meets operating rule 2 (iii) as worded ("a bar inside the Aug 4–14 lockbox contributes to any aggregate") is for adjudication; this brief only records the read. A side effect of the same construction: the constant is recomputed from the whole store on every run, so a change in the provider's cash-hours tariff would re-price every historical trade.
Blast radius (guess): none on current numbers.

**7. Five forward `target` exits on the scalp arms fill at a price the exit bar never traded. CONFIRMED; minor.**
Artifact: `a1_forward_fill_nonconforming_rows.csv`.
All five are fills at the target level on a bar that opened past it by less than the 0.5-point haircut; each is on the trader's adverse side of the bar, by under half a point. Every other forward row conforms: all 239,567 entries equal the store's open of the entry bar; every `eod`, `narrative` and `end_of_data` exit equals the bar close; every `stop_gap` and `target_gap` exit equals the bar open; every `stop` level is inside its bar (`a1_forward_fill_conformance.csv`).
Blast radius (guess): none.

**8. The A0 fixture was cut from a different journal file than the one now on disk. CONFIRMED; minor.**
Artifacts: `a1_journal_rows_not_in_fixture.csv`, `a1_checks.json` (`fixture_vs_journal_on_disk`, `journal_sha256_*`).
`tests/fixtures/A0/MANIFEST.json` records journal hash `b88ea5e2…`; `reports/trades.csv` now hashes `782179fb…`. The journal on disk has 606 forward stop exits with side columns; the fixture has 604. The 604 are all present in the journal with identical points. The two extra rows are R-OP2 stops on the 2026-12-23 13:30 UTC bar (nas100fut and uk100fut).
Blast radius (guess): none on this table beyond two rows worth −8.3 points registered.

**9. Stops one and two minutes after a release are outside any minute-of-release rule. CONFIRMED as a count.**
Artifact: `a1_forward_stops_near_release.csv`.
In the forward journal, 153 stop exits fall on the bar one minute after a High-release minute and 139 on the bar two minutes after. Priced at the adverse extreme they would move by −1,307.7 and −1,136.8 points. A rule keyed to the scheduled minute alone leaves them at the level.
Blast radius (guess): about a tenth of finding 1's.

**10. Stops trigger on the mid price, not on the side that would trigger a resting order. PLAUSIBLE.**
A long's stop is a sell order and would trigger when the bid reaches the level, which is half a spread earlier than the mid. The simulation tests the mid bar's low against the level. Some trades the journal carries past a near miss would have been stopped. Verify: re-simulate one leg with the stop test shifted by half the bar's own spread and count trades whose exit changes. Not run here, because it needs the simulation and this brief re-prices rows only.

## What an overnight cost model needs from fills

- **A decision on what "EOD flat" means for trades entered after the close.** Today they are held to the next session's close (finding 5). The overnight model either prices those holds or the fill rule removes them; it cannot be silent.
- **Per trade, the closures it was open through.** The journal has entry stamp and duration only. The model needs the count of daily breaks and weekends crossed, and the count of provider financing cut-offs crossed. Both can be derived from the store's bar gaps, as `a1_fills.py` does for the census.
- **A cost by time band at entry and at exit**, replacing the cash-hours constant (finding 2). The store's three-value tariff is enough for this.
- **The spread paid at the reopen** for a stop that gaps over a closure. Honest-fill rule 2 already fills it at the open, but at mid and with the cash-hours constant; the reopen bands are 6.0 to 7.0 points on three legs.
- **The values in `constants/overnight.yaml`**, all still null: overnight spread, financing rate, and the roll gap per leg. Without them the model prints "unmeasurable".
- **The stop level in the journal.** A `stop_gap` row records only the gapped open. Gap fills at the open cannot be bracketed against the level they jumped (this table could not do it for 16 rows).
- **The roll mask** (A4) for any hold that spans a contract hop; overnight holds are exactly the trades that carry it.

## Limits

- No tick or order-book data exists in the store. Whether a stop was obtainable at its level inside a release bar is not established by anything here; the table only brackets it.
- The `spread` column is a quoted tariff taken at each bar's close. It is not a measured executable spread, and the own-spread conventions inherit that.
- Nothing was re-simulated. Each convention re-prices the exit or the cost of an existing row. A different fill would not change which trades exist in this simulation (stops and costs do not feed back into entries, except through the one-position-at-a-time rule, which a later exit time could affect; the conventions here do not change exit times).
- The `stop_level` convention equals the registered fill by construction; the level behind the 16 `stop_gap` rows is not recorded.
- The calendar file holds High-impact rows only (200 rows, 121 distinct minutes, 2026-07-14 to 2026-12-30), all on whole minutes. Speeches and press conferences are in it with their start time; they are scheduled events but not point releases. No other impact tier could be tested.
- D1 §12.5's time-of-day spread table has not been produced, so the comparison was made against a table built here from the same store, which is not an independent source.
- The journal is on tape through 2026-12-24; the store has since been synced through 2026-12-30. The extra bars are read only by the time-of-day and release-minute spread tables.
- Store aggregates here exclude the lockbox span (2026-08-04 to go-live). Both sealed windows on the tape (2026-09 and 2026-12) are spent and are read as ordinary tape.
- The item's "done when" asks for the fix list to name one registered fill with its manifest, and for the table and fixtures to be committed. This brief names no fill and commits nothing; both are left to adjudication and to the operator.

## Fixture hashes

Re-run: `venv/bin/python tools/audit/a1_fills.py` (about six seconds; two runs produce identical output hashes). The same hashes are in `review/A_fixtures/A1/MANIFEST.json`, with the script's own hash.

Inputs (sha256):

| file | sha256 |
|---|---|
| `tests/fixtures/A0/stop_trades_forward.csv` | `65c9b8352123c6e10effe6c02e748cac705c6b4b8bf504fa7d7fbf35cec186ff` |
| `tests/fixtures/A0/MANIFEST.json` | `d11fec8169a95dbcb06ecd2ac8301a37373f05d97da7bab75ff27dc0bbfd5b00` |
| `reports/trades.csv` | `782179fb17c5b6ddca224905004f73dd440e17e68df6e540c238c85add21a218` |
| `data/macro_releases.csv` | `960aef0a24e783d3646c4513d2378237cbe72f609ac6b780dc69b388f64ee993` |
| `lockbox.json` | `e51cc42198cc5ada7b1ce55c8e42d044df425240f4861cf828273dc930112da3` |
| `clean_finsa/uk100fut_1min.csv` | `02032180dfb895e51d68d392df2907ff8677e8856ec9b26f44977cd021e0ede6` |
| `clean_finsa/ger40fut_1min.csv` | `8874c1383c49823343d3bb7e409a2cf0f59c5a56f137b5fc85db3675f446a921` |
| `clean_finsa/nas100fut_1min.csv` | `53f5e851ffbeb83e2f1a9576df3c58ba5afa8f457394020fba7a706c36837b4d` |
| `clean_finsa/us30fut_1min.csv` | `e2db2fdf84384d0e90690fcf355c1ed5ed79a74203dd25083bf9a0e9dd6965a1` |

Outputs under `review/A_fixtures/A1/` (sha256):

| file | what it holds | sha256 |
|---|---|---|
| `a1_trades_by_convention.csv` | the 604 trades, one column per convention | `cb32312de43ce8378b5f9ae715f65f0280a00fc0425feb09839709d5ff123f55` |
| `a1_summary_table.csv` | the table above | `0d63bab7c64b3674e9f168baae3e2d31b82b04094720a996db8ed83bf1f16c59` |
| `a1_checks.json` | reconciliation counts, cost constant, calendar facts | `af77680936dce688e8e91aee74b637e421ff096b6b229a8a79c3b2c6f1490124` |
| `a1_604_by_release.csv` | the 604 grouped by release | `81eb72fac4fe12f71c74dba81fd3e3eef5f7f207801b01ab9a7aeb2fc66a2657` |
| `a1_spread_at_fills_604.csv` | spread at entry and stop bars of the 604, per leg | `cfbf4cd6e1ce26fc2d79da1a24a231829eeb3d96888e133a3f1e61c0661d164d` |
| `a1_fixture_vs_store_mismatches.csv` | fixture rows that disagree with the store (empty) | `25720a9b1eb5b9370d2d1904c1f8a0cf26d1a06ee12bb1070b97791db820174e` |
| `a1_journal_rows_not_in_fixture.csv` | the two journal rows missing from the fixture | `5ef08b4f256bb4aff8792c2ee4cbc11e76b8542e5f152dcd91364f217b527ea1` |
| `a1_spread_time_of_day.csv` | spread per leg and local hour against the constant | `4d0be9c1bcd0bb20856fdec670a0c80954775e7de1798d93a9ccdd4dc2a28de7` |
| `a1_spread_on_release_minutes.csv` | spread and range on release minutes and neighbours | `aee0b2ad73f46c26118928ad5b84c0274224e3521f3a019b6886173b3cec82a5` |
| `a1_forward_fill_conformance.csv` | forward journal: fill price against the bar, per leg and exit reason | `e11122088a74c0e71ebcdedb5d260ed28ca73041330e2ee71f3c4e2edaea6e51` |
| `a1_forward_fill_nonconforming_rows.csv` | the five rows of finding 7 | `4ac59b72a9d4a4486a78ad8ed36bccf9bb2796590a51fb485ae27df744d10da1` |
| `a1_eod_census.csv` | EOD exits per leg | `0c566b3d9fff2c58cff9eee87ed9f9a7f2687ce41db9d0aee496764523218e90` |
| `a1_eod_exit_minute.csv` | EOD exit bar, minutes before session close | `652b9395cc8e70a76da952233e00ce4aafee51580d080b108dda10ac2dfb7e63` |
| `a1_forward_overnight_and_cost_census.csv` | closure-crossing holds and cost sums per leg | `1526fabca3038f5aab854f12b2d666a8df887b34297f0a794b88da4f2d2f6d6f` |
| `a1_forward_overnight_holds_by_arm.csv` | date-crossing holds per leg, arm and exit reason | `8f93279a56e88ec3997952b61b430280e8b5accbcee03a6647a2e7d15665dc74` |
| `a1_forward_cost_by_session.csv` | constant against own-bar spread, per leg and session label | `8abd509286078ffb1baa7fcda691e078aafb007be8b366a14dae9619e31e74c2` |
| `a1_forward_cost_bracket_by_arm.csv` | cost multiplier bracket per arm and leg, forward journal | `f8b17f03e894a9d87763039adf9a80b36f6c5cfc61f34dc4857e9c0916716441` |
| `a1_forward_stops_near_release.csv` | stop exits 0, 1 and 2 minutes after a release | `b028578cf3aa92b122005c29a763754f97d876a8361e861e404f9e6219bb5513` |
