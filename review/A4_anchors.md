# A4 — Anchors, ordering, provenance, clocks, rolls

Run 2026-12-30. Worktrees at commit `cb7dec3`; static checks on the main tree's store (1M bars to 2026-12-30 11:20Z) and journal (274,501 rows, tape to 2026-12-24). Nothing was fixed.

## The answer

**The table has 41 rows. 25 reader fields are clean. 10 have a confirmed look-ahead. None is left at plausible. 4 rows are not readers and 2 are not built.**

**Ten reader fields meet rule 2's DATA-INTEGRITY test (ii) as written** — each reads an input that closes at or after the open of the unit it scores. They must be escalated. They are not fixed here.

| # | reader field | what it reads too early | how far ahead | size |
|---|---|---|---|---|
| 1 | `stress` day state (conditioning matrix dimension; scalp split) | the whole UTC day's 1h bars and last close, joined to fires and trades inside that day | up to 24 hours | state at 12:00 UTC differs from the artifact's on 41 of 122 covered days; 51,262 journal rows open before noon on those days |
| 2 | zone membership, `zone_census` (v2) | a zone goes live at the open stamp of the H4 bar whose high or low confirms it, and is retired at the open stamp of the H4 bar whose close breaks it | up to 4 hours | 1,736 journal rows change their in-zone flag at the two rungs measured |
| 3 | zone membership, `zone_census_v3` (also `zone_anatomy`, `dwell_census`) | a zone is retired at the open stamp of the bar whose close breaks it | up to 4 hours (H4), about 22 hours (D1) | 1,905 journal rows change flag over the four rungs |
| 4 | `vwap_band`, `vwap_signed` | the VWAP z of the entry bar, which closes one minute after the fill | 1 minute | all 274,501 rows carry the entry bar's reading; it differs from the fire bar's on 20,109 |
| 5 | `atr_entry` | the 15M bar that closes on the entry stamp, one minute after the fill | 1 minute | 16,065 rows are stamped on a quarter-hour (5.5–6.1% per leg); A7 F4 measured the value change |
| 6 | `spread_x_atr` | inherits 5; its cost constant is also a median over the whole store file | 1 minute; whole tape | constant numerically unmoved (A1 finding 6) |
| 7 | `atr_pctl` | inherits 5, and its own reference window takes the same late bar | 1 minute | as 5 |
| 8 | `atr_pctl_tod` | as 7 | 1 minute | as 5 |
| 9 | volatility bucket and gates (`vol_regime` bucket, `vol_pause`, `vol_floor`, Q-BEVOL qualifier) | built on 7 and 8 | 1 minute | not re-graded |
| 10 | S0-H16 firing condition | the fire is placed 30 minutes before the last cash-flagged bar of the session, not before the scheduled close | 165–220 minutes on short sessions | 9 leg-dates, 63 journal rows |

**The truncation pin failed.** In closed mode (24 cuts) the look-ahead failures are the stress state on 11 cuts and v2 zones on 5. In strict mode (10 cuts) they are ATR and its percentiles on 5 cuts, VWAP on 2, v2 zones on 3 and stress on 1. Every other difference is a tape-end effect: the full tape's value is causal, and it is the truncated tape's value that moves. No difference is unexplained.

**The append-invariance pin passed on reader fields and failed on three other things.** Across five row-level artifacts and 21,203 rows at or before session D, no reader cell differs and no row appears or disappears. What does move: the grading columns of 12 earlier fires in `fires.csv`; every B-RANDOM book (redrawn by construction); and, on a dev run, seven artifacts that read the store past the dev tape's end.

**The unmasked December roll is an A4 finding for A8 by rule.** It contaminates reader fields, not only outcomes (section 5).

Terms used below. **Entry stamp**: the journal's `open_ts`, which is the close of the entry bar. **Fill minute**: the open of that bar, one minute earlier; this is when the scored unit opens. **Tape-end effect**: a value that depends on which bar happens to be last on the tape, so it changes at the next append without any earlier value having read ahead. **Choke point**: the loader's `VC_PERIOD_FROM` / `VC_PERIOD_TO` limit in `engine/store_loader.py`.

## 1. The reader-field table

Evidence paths are under `review/A_fixtures/A4/`. "Pin" means the truncation pin, `truncation/result.json` and `truncation/differences.csv`. Bars are open-stamped in the store; the engine restamps them at their close (`engine/resample.py`).

| # | field | computed in | inputs and anchor | class | verdict | evidence |
|---|---|---|---|---|---|---|
| 1 | `session` (journal) | `recipes.simulate` → `sessions.session_of` | the entry stamp only; no tape | none | CLEAN | pin, 0 of 120,820 rows; `clocks/session_label_skew.csv` |
| 2 | `atr_entry` | `trade_layer.run_instrument` `atr_of` → `recipes.Env.atr_at` | engine 15M bars (partial bars dropped) closed at or before the entry stamp | ATR normaliser including the trade's own bars | LOOK-AHEAD CONFIRMED | pin strict, 16 cells on 3 cuts; `static/atr_quarter_hour_rows.csv`; A7 F4 |
| 3 | `spread_x_atr` | same; constant from `recipes._spread_median` | row 2, and a median of cash-hours spreads over the whole store file | ATR normaliser; pooled constant not trailing | LOOK-AHEAD CONFIRMED | pin strict, 6 cells; A1 finding 6 |
| 4 | `with_trend` | `trade_layer._TagRecorder` | engine trend at the fire bar's close | none | CLEAN | pin, 0 differences |
| 5 | `new_hh`, `new_hl`, `new_lh`, `new_ll` | same | confirmed swings at the fire bar's close | none | CLEAN | pin, 0 differences |
| 6 | `retest_level` | same | nearest level and ATR at the fire bar's close | none | CLEAN | pin, 0 differences |
| 7 | entry existence (which fires become rows, entry price, direction) | `trade_layer.run_instrument`, `recipes.simulate` | fires; one position per sentence; open of the entry bar | none | CLEAN | pin: rows differ only through row 37 |
| 8 | `dow`, `hour_utc` | `trade_forensics.enrich_rows` | the entry stamp | none | CLEAN | pin, 0 differences |
| 9 | `quadrant` (enrichment) | `enrich_rows`, `_context_arrays` | engine `rel_spread_pct`, `rel_volume` of the bar before the entry bar; baselines hold prior bars only | pooled percentile, trailing | CLEAN | pin, 0 differences |
| 10 | `mtf` (enrichment) | same | 1M and 15M trend at the bar before the entry bar | none | CLEAN | pin, 0 differences |
| 11 | `h11` | same, `location_census._Profile` | volume profile of prior sessions | pooled percentile, trailing | CLEAN | pin, 0 differences |
| 12 | `phase` | same | 1M trend at the bar before the entry bar | none | CLEAN | pin, 0 differences |
| 13 | `vwap_band`, `vwap_signed` | `enrich_rows`: `A["vmap"].get(ts[fi] + 1 min)` | session VWAP z of the entry bar. `ts[fi]` is already a close stamp, so adding a minute steps onto the entry bar | the trade's own bar | LOOK-AHEAD CONFIRMED | `static/vwap_anchor_counts.csv`, `static/vwap_anchor_sample_rows.csv`; pin strict, 9 cells |
| 14 | `sequel_class` | `enrich_rows` | a fixed map from the sentence id | none | CLEAN | code |
| 15 | `in_lockbox_span` | `enrich_rows` | the entry stamp against `lockbox.json` | none | CLEAN | pin, 0 differences |
| 16 | `atr_pctl` | `vol_regime.atr_pctl_fn` | row 2 against the store's 15M ATR values (partial bars kept) of bars closed at or before the entry stamp, over the last 20 London dates. Trailing: yes. Strictly before the fill: no | pooled percentile; ATR normaliser | LOOK-AHEAD CONFIRMED | pin strict, 16 cells on 3 cuts; A7 F4, F5 |
| 17 | `atr_pctl_tod` | `vol_regime.atr_pctl_tod_fn` | as 16, same native half-hour slot | pooled percentile; ATR normaliser | LOOK-AHEAD CONFIRMED | pin strict, 18 cells on 4 cuts |
| 18 | volatility bucket and gates | `vol_regime.bucket_of`, `vol_pause.pause_cell`, `vol_floor.gated`, `vol_floor.bevol_qualifies` | rows 16 and 17 (and row 1) | pooled percentile | LOOK-AHEAD CONFIRMED | inherits 16, 17 |
| 19 | news tags `news15`, `news30` (native, cross) | `event_clock.tag_row`, `news_tag` | SCHEDULED release times in `data/macro_releases.csv` against the entry stamp. No actuals, no tape | realised-vs-scheduled | CLEAN | code; no tape input |
| 20 | auction tags `open15/30`, `close15/30` and the WATCH `slot` | `event_clock.auction_slot`, `auction_tag` | the regular native open and close on the wall clock, against the entry stamp | realised-vs-scheduled | CLEAN | code; `clocks/clock_fixtures.csv` |
| 21 | open-window percentile, stratum and gate | `open_pause.day_open_pctl` | ATR of the last 15M bar closed at native open − 30 min, against strictly prior bars | pooled percentile, trailing | CLEAN | pin, 0 of 11,171 day comparisons |
| 22 | `stress` day state | `stress_organ.fields_by_day`, `day_state`; joined in `conditioning_matrix.run_instrument` and `stress_organ.scalp_split` | the UTC day's own 1h returns (std, correlation) and last close; only the percentile rank is against prior days | intraday join of an ex-post label | LOOK-AHEAD CONFIRMED | pin, 1,436 cells on 12 cuts; `static/stress_state_at_noon.csv` |
| 23 | matrix `mtf` | `conditioning_matrix.run_instrument` | trends at the fire bar's close | none | CLEAN | pin: 2 cells, both tape-end (finding 13) |
| 24 | matrix `quadrant`, `h11`, `phase` | same | as rows 9, 11, 12, at the fire bar | pooled percentile, trailing | CLEAN | pin, 0 differences |
| 25 | matrix `coil` | same | 30-bar range sum against the p20 of the 480 prior values (`shift(1)`) | pooled percentile, trailing | CLEAN | pin, 0 differences |
| 26 | matrix `va` | same, `_VATracker` | value area of the five prior sessions | pooled percentile, trailing | CLEAN | pin, 0 differences |
| 27 | matrix `session` | same | the fire stamp | none | CLEAN | pin, 0 differences |
| 28 | matrix `sv` | `signed_volume.sv_session` | running signed volume to the fire bar | none | CLEAN | pin, 0 differences |
| 29 | zone membership v2 | `zone_census.build_zones`, `tag_bars` | H4 store bars. `active_from = ts[act]` and `invalidated_at = ts[j]` are OPEN stamps of bars whose high, low or close decides | intraday join of an ex-post label | LOOK-AHEAD CONFIRMED | pin, 106 cells on 8 cuts; `static/zone_anchor_counts.csv`, `static/zone_anchor_v2_last_zones.csv` |
| 30 | zone membership v3 | `zone_census_v3.departure_bases`, `tag_bars_v3` | D1 and H4 store bars. Activation is the next bar's stamp (clean). `inval = ts[q]` is the OPEN stamp of the bar whose close trades through | intraday join of an ex-post label | LOOK-AHEAD CONFIRMED | `static/zone_anchor_counts.csv`, `static/zone_anchor_v3_invalidations.csv` |
| 31 | signal fires other than S0-H16 | `engine/signal_watch.SignalWatch`; `scoreboard.h5_fires`, `h9_fires` | engine state at the fire bar's close | none | CLEAN | pin, 0 of 297,615 fire comparisons |
| 32 | S0-H6 / S0-H20 wide-bar p90 | `signal_watch._SH6`, `_SH20` | the last 480 1M ranges including the fire bar's own | pooled percentile, trailing | CLEAN | pin (within row 31) |
| 33 | `in_class` (`fires.csv`) | `scoreboard._wide_bar_mask` | range against the p90 of the 480 prior bars (`shift(1)`) | pooled percentile, trailing | CLEAN | append pin, 0 of 2,860 rows |
| 34 | `atr15_at_fire` | `bar_persistence.persistence` | 15M ATR at the fire bar's close, partial bars kept | ATR normaliser | CLEAN | append pin, 0 of 2,497 rows; A7 F3 |
| 35 | `session`, window (`fires.csv`, `bar_persistence_fires.csv`) | `scoreboard.fire_ledger` | the fire stamp | none | CLEAN | append pin |
| 36 | `slot_relabelled` | `enrich_rows` | an audit marker from row 17 and the clock | — | NOT A READER | no verdict reads it |
| 37 | S0-H16 firing condition | `scoreboard.h16_fires` | `g.index[-1]`, the last cash-flagged bar of the native day, read from the store file directly | realised-vs-scheduled | LOOK-AHEAD CONFIRMED | `static/h16_fire_anchor.csv`; pin, 120 cells on 15 cuts |
| 38 | `spans_high_event` | `event_clock.spans_high` | the hold window, which ends at the exit | — | NOT A READER (outcome field) | append pin: moves with the exit |
| 39 | outcome columns (`points`, `exit_reason`, `close_ts`, `duration_min`, MAE/MFE, continuation, `r_multiple`, `outcome`, `stop_fill_*`; hit and capture columns of fires) | `recipes.simulate`, `enrich_rows`, `scoreboard.score` | bars after the entry | — | NOT A READER (outcome field) | — |
| 40 | roll detector | `scripts/roll_detect.detect` | trailing window `v[i-window:i]`, strictly prior (clean). A declaration needs the next 60 common bars; `declared_at` is printed as hop + 1 minute | roll detector window | NOT A READER (nothing reads it; see finding 9) | `static/roll_detector_truncation.csv`; D2 |
| 41 | R1 tertiles; R6 `BAND_Q` | — | — | pooled percentile | not built | `last_hour_cut.py` waits for R1; `BAND_Q` appears only in the plan |

Counts: rows 1, 4–12, 14, 15, 19–21, 23–28, 31–35 are clean (25). Rows 2, 3, 13, 16–18, 22, 29, 30, 37 are confirmed (10). Rows 36, 38, 39, 40 are not readers (4). Row 41 stands for two unbuilt fields.

For each trailing percentile: `atr_pctl`, `atr_pctl_tod` — trailing, but anchored on the entry stamp, so not strictly prior to the fill. `open_pctl`, `coil`, `in_class`, the engine's `rel_spread_pct`, `h11`, `va` — strictly prior. S0-H6 / S0-H20 — trailing and includes the fire bar itself, which is closed at the fire. Stress — the rank is against prior days; the value ranked is not prior.

For each event tag: news tags use the scheduled time in the calendar file; auction tags use the regular native open and close. Neither reads realised behaviour.

## 2. Truncation pin

```
venv/bin/python tools/audit/a4_truncation.py run
```

Leg us30fut, dev-slice environment (tape 2026-07-13 → 2026-09-14, scored 2026-09-01 → 09-14), audit seed 20261230. 35 bundles, about 100 seconds each, 57 CPU-minutes, about 22 minutes on three processes.

**Method.** The store is not touched. Each worker replaces `pandas.read_csv` so that every frame read from `clean_finsa/` loses the bars that close after the cut time T. This reaches readers that bypass the loader. The reference bundle uses the end of the dev tape.

Computed through the modules' own functions, not through the campaign: `SignalWatch` fires and `event_derived_fires`; `trade_layer.run_instrument`; `trade_forensics.enrich_rows` with `vol_regime`'s two percentile functions; `conditioning_matrix.run_instrument`; `stress_organ.fields_by_day`; `open_pause.day_open_pctl`; `zone_census.build_zones` (8 rungs); `zone_census_v3.departure_bases` (4 rungs). The B-RANDOM and B-TREND floor ensembles were switched off inside the trade layer: they write no journal row.

The harness was checked against the campaign. Its full-tape bundle equals the D1 run's `trades_enriched.csv` on all 7,759 rows and every column it computes, and equals `conditioning_matrix_rows.csv` on all 2,876 rows.

**Two modes.**

- **Closed** (24 cuts): the tape holds bars closed at or before T. For each of the ten weekdays of the scored span, one minute inside the cash session and one outside; four free draws. Compared: fires stamped ≤ T, journal rows with entry stamp ≤ T, matrix rows stamped ≤ T.
- **Strict** (10 cuts): as closed, plus the one 1M bar that opens at T, flattened to its open price with zero volume. T is the fill minute of a sampled journal row; five are forced onto a quarter-hour entry stamp. The 49 rows that fill at the ten cuts all form in the truncated run, so their reader fields can be compared. A difference here is a field that reads the entry bar or a higher-timeframe bar closing after the fill.

**Covered:** journal fields `status`, `is_composite`, `open_price`, `session`, `atr_entry`, `spread_x_atr`, the six context tags; enrichment fields `dow`, `hour_utc`, `quadrant`, `mtf`, `h11`, `phase`, `vwap_band`, `vwap_signed`, `sequel_class`, `in_lockbox_span`, `atr_pctl`, `atr_pctl_tod`, `slot_relabelled`; the nine matrix dimensions; all fires; the stress state; the open-window percentile; the zone lists of twelve rungs.

**Not covered:** the other three legs; `atr15_at_fire`, `in_class` and the fire ledger's own columns (append pin only); the in-zone tag of individual rows (static check only); the cells of `vol_pause`, `vol_floor` and `open_pause` (their input fields are covered); event tags (no tape input); `stop_fill_*`; anything before 2026-09-01.

**Result.**

| | closed | strict |
|---|---|---|
| cuts | 24 | 10 |
| fire comparisons | 211,607 | 86,008 |
| journal row comparisons | 89,079 | 31,741 |
| matrix row comparisons | 32,768 | 11,499 |
| cuts with any difference | 20 | 7 |

Differences by cause (`truncation/result.json`, key `by_cause`):

| cause | kind | cells | cuts |
|---|---|---|---|
| stress day state is computed from the whole UTC day | look-ahead | 1,436 | 12 |
| v2 zone activated or retired at the open stamp of the H4 bar that confirms or breaks it | look-ahead | 106 | 8 |
| ATR(15M) lookup keyed on the entry stamp takes a 15M bar that closes after the fill (`atr_entry`, `spread_x_atr`, `atr_pctl`, `atr_pctl_tod`) | look-ahead | 56 | 5, strict only |
| VWAP z is the entry bar's own | look-ahead | 9 | 2, strict only |
| S0-H16 is placed 30 minutes before the last cash bar on the tape | tape-end effect | 120 | 15 |
| another sentence's row moved by that S0-H16 row | tape-end effect | 9 | 3 |
| 15M trend read from the partial 15M bar the resampler closes at the tape's last minute | tape-end effect | 2 | 2 |
| v3 zone needs the stamp of the bar after the departure bar | tape-end effect | 2 | 2 |

Fields with no difference in either mode: `session`, the six context tags, `quadrant`, `mtf` (enrichment), `h11`, `phase`, `dow`, `hour_utc`, the matrix's `quadrant`, `h11`, `coil`, `va`, `phase`, `session`, `sv`, every fire other than S0-H16, the open-window percentile, the stress state of every day before the cut's day (1,374 day comparisons).

One example per look-ahead:

- Stress, cut 2026-09-10 11:10Z: full tape `calm`, truncated `mixed`; 2026-09-01 11:05Z: `calm` against `mixed`.
- v2 zone, cut 2026-09-03 02:52Z: the full tape holds a zone at 52,720.6 active from 01:00Z. Its confirming H4 bar opens 01:00Z and closes 05:00Z. The truncated tape has no such zone.
- v2 retirement, cut 2026-09-01 11:05Z: the full tape retires the zone at 53,210.6 at 09:00Z, the open of the bar that closes 13:00Z. On the truncated tape it is still live.
- ATR, fill 2026-09-01 05:44Z: `atr_entry` 23.22 on the full tape, 22.58 on the truncated; `atr_pctl` 24.9 against 23.4; `atr_pctl_tod` 88.2 against 84.8.

## 3. Append-invariance pin

```
venv/bin/python tools/audit/a4_append.py run D --cut "2026-09-11 23:59:59"
venv/bin/python tools/audit/a4_append.py run D1 --cut "2026-09-14 23:59:59"
venv/bin/python tools/audit/a4_append.py run WHOLE
venv/bin/python tools/audit/a4_append_compare.py
```

Three worktrees at `cb7dec3`, the dev campaign's 40 steps run in plan order with an identical environment in all three; about 14 minutes each, run side by side. Only the store differs:

- **D**: every store file physically ends at 2026-09-11 23:59:59 (Friday).
- **D1**: ends at 2026-09-14 23:59:59 (Monday; the append is Sunday evening plus Monday).
- **WHOLE**: the store as committed; only the loader's period limit applies.

All 120 steps exited 0. Each run wrote 88 files.

**Rows at or before D, D against D1** (`append/compare.json`):

| artifact | rows ≤ D | rows only on one side | reader cells differing | outcome cells differing |
|---|---|---|---|---|
| `trades.csv` | 6,679 | 0 | 0 | 18 rows |
| `trades_enriched.csv` | 6,679 | 0 | 0 | the same 18 rows |
| `fires.csv` | 2,860 | 0 | 0 | 12 rows |
| `bar_persistence_fires.csv` | 2,497 | 0 | 0 | 0 |
| `conditioning_matrix_rows.csv` | 2,488 | 0 | 0 | 0 |
| `weekly_summary.csv`, weeks 36 and 37 | 273 | — | — | week 36: 0 rows; week 37: 79 rows |

- **The 18 journal rows** are trades entered 20:06–20:13Z on Friday and still open when tape D ends. D closes them `end_of_data`; D1 gives their real exits. Expected. `append/rows_D_D1_trades.csv`.
- **Week 37** ends on Sunday 2026-09-13, after D. Its 79 differing rows are the 69 variant-sentence pairs with a Sunday-evening entry plus the pairs of the 18 trades above; the union is exactly 79. Expected.
- **The 12 fires** are dated 2026-09-04 to 09-10, up to a week before D ends. Their `participation_hit`, `participation_capture_pts` or `matched_episode_start` change when Monday is appended. This is a genuine dependence on later bars, in grading columns (finding 11). `append/rows_D_D1_fires.csv`.

**Whole artifacts, D against D1.** Two are identical (`READING_GUIDE.md`, `event_clock_slot_relabelled.csv`). The other 79 differ. They are aggregates over a scored span that is one session longer, and none carries per-day or per-week leaves that could be compared row by row (the script looked for dated paths and found none differing). The pin cannot say, from an aggregate alone, how much of a change is the added session and how much is something else. Two causes were separated directly:

- **Randomised by construction, verified.** A B-RANDOM book is `RandomState(seed).choice(n, k)` over all n bars of the tape (`signal_points.baseline_fires`), so both n and k move. Re-making the draw at the two tape lengths for the five dev seeds: of about 911 entries per book at or before D, 53 to 65 fall on the same bar in both, and 22 to 36 of those keep their direction. Every floor built on these books therefore moves when a session is appended. `append/random_books.csv`. Permutation nulls permute a label vector whose length is the row count, so they are redrawn the same way; this was read from the code, not run.
- **Not randomised.** B-ALWAYS-LONG and B-TREND sit on a grid counted from the tape's first bar. They do not move on an append. They would move if the tape's start moved.

**Choke-point check, D1 against WHOLE.** 76 files identical, 12 differ (7 artifacts). `append/d1_vs_whole.txt`.

| artifact | what differs | cause |
|---|---|---|
| `efficiency` | `n_bars` 56,162 → 159,169; `eff15_store_median` 0.217 → 0.225 | reads `clean_finsa` directly |
| `signed_volume` | `n_bars` 56,162 → 159,169 | same |
| `hypothesis_performance` | S0-H16 companion: 22 sessions, 50.0% → 97 sessions, 54.6% | `h16_fires` reads the store directly; the companion applies no sealed mask |
| `open_pause` | day count 335 → 426 | `vol_regime.frame15` |
| `stress_state` | 485 covered days → 561; the table prints December | `stress_organ._feed_frame` |
| `zone_census` | H4 store 3,195 bars → 3,647; zone counts | `h4_frame` |
| `zone_census_v3` | D1 1,343 → 1,418 bars; zone counts | `source_frame` |

Journal, fires and matrix rows are identical between D1 and WHOLE.

## 4. Clock fixtures

```
venv/bin/python tools/audit/a4_clocks.py
```

`clocks/clock_fixtures.csv`: 40 rows, four legs by ten dates. Summer 2026-07-22, winter 2026-12-09, misalignment week 2026-10-28, half-day 2026-11-27, UK holiday 2026-08-31 are on 1M bars. The year boundary uses 15M bars of 2025-12-31, 2026-01-01 and 2026-01-02, because 1M history starts in July 2026 and the 2026/27 boundary is not on tape yet. Two dates were added to the plan's list: Labor Day 2026-09-07 (inside the dev slice) and Thanksgiving 2026-11-26. Closures and early closes are DATA.md's where it records them and general knowledge otherwise (marked `gk`); the repository holds no exchange calendar.

On the regular dates (summer, winter, misalignment week) all four legs match: `in_cash` starts and ends on the expected UTC minute with 510 or 390 bars, and `ldate` is the London date. For the US legs `ltime` of the cash open is 14.5 in summer and winter and 13.5 in the misalignment week. That is correct: `ltime` is London wall time.

**Mismatches.**

| date | leg | expected | store and journal say |
|---|---|---|---|
| 2026-11-27 half-day | nas100fut, us30fut | cash 14:30–18:00Z, 210 minutes | `in_cash` true on 225 bars, to 18:14Z: 15 bars after the cash close |
| 2026-09-07 Labor Day | nas100fut, us30fut | cash closed | `in_cash` true on 210 bars (13:30–17:00Z); 363 and 493 journal rows that day, 44 and 43 labelled `overlap`; S0-H16 fires at 16:30Z |
| 2026-11-26 Thanksgiving | nas100fut, us30fut | cash closed | `in_cash` true on 210 bars; 431 and 343 journal rows |
| 2025-12-31 (15M) | uk100fut | half-day, close 12:30 London (gk) | `in_cash` true on 2 bars after 12:30 |
| 2026-08-31 UK holiday | uk100fut | closed | no bars at all; no mismatch |
| 2026-08-31 UK holiday | ger40fut, nas100fut, us30fut | normal | store matches. 148, 88 and 213 journal rows carry the label `london` on a day London was shut |
| 2026-11-27, 2026-09-07, 2026-11-26 | US legs | — | `close15`/`close30` tags and the `ny_only` label run to 16:00 New York on days the cash market closed at 13:00 or never opened |

The session label and the auction tags are clock partitions. They take no account of holidays or early closes.

**Session label, one-minute skew.** `session` is computed on the entry stamp, not the fill minute. 1,144 of 274,501 journal rows (0.42%) carry the label of the session that begins the minute after they were filled; for example 105 us30fut rows filled at 09:29 New York are labelled `overlap`, which Q-BEVOL excludes. `clocks/session_label_skew.csv`. The same one-minute shift applies to `hour_utc`, the news tags and the auction tags.

**Provider-day boundary.** `clocks/provider_day_boundary.csv`. The store's 1d bar equals the 1M bars from 22:00Z the evening before its label to 21:00Z on its label day in July and in the misalignment week, and from 23:00Z to 22:00Z in December. It follows 17:00 New York, not a fixed UTC hour. DATA.md states "~22:00 → ~21:00 UTC", which is the summer reading only. The bar never equals the UTC calendar day of its label. A daily bar is therefore complete only 21 to 22 hours after its stamp. Three different "days" are in use: the London date (`ldate`, changes at London midnight), the engine's trading day (changes at 21:30 London) and the provider day.

**Engine time-of-day bin.** `clocks/tod_bin_cash_open.csv`. The engine's bin is minutes since 21:30 London, for every leg. The UK and German cash opens sit at bin 630 on every date. The US cash open sits at bin 1,020 in summer and winter and at bin 960 in the misalignment week. The session-time baselines (`features.baseline_mode: session_time`, 20 sessions) therefore compare the US open against the bin an hour away for that week and the three March weeks. The arithmetic is confirmed; the effect on `quadrant` for those weeks was not measured.

**Emission clock key.** `clocks/emission_clock_key.csv`. The key (`insights.sessions_stamp`) is a hash of the distinct UTC dates of journal entry stamps, pooled over the four legs. It holds 141 dates, 23 of them Sundays. A Sunday carries a median of 180 journal rows against 2,122 on a weekday. So a sync that adds only a Sunday-evening reopen changes the key and counts as an emission with new tape. Because the dates are pooled, a date on which one leg has no row (3 to 7 dates per leg) still advances that leg's artifacts. Tape added inside an already-keyed UTC date does not change the key.

**Row export.** `sealed_read.VERDICT_FIELDS` names `atr_entry`, `atr_pctl`, `atr_pctl_tod`, `exit_reason`, `session`, `slot`. The A0 fixture `tests/fixtures/A0/row_export_us30fut_2026W50.csv` carries all six on its 905 rows; the empty cells (14 `atr_pctl_tod` on item 3, the percentiles on item 6, `slot` on items 3 and 8) are fields the item's verdict does not read or warm-up rows. The export does not carry the fill minute or the fire stamp, so the one-minute anchor of its fields cannot be checked from the export alone.

## 5. The roll

**By the plan's rule the unmasked December 2026 hop is an A4 finding for A8** (plan A4 and D2; Appendix 3 item 4). The numbers, from DATA.md's December 2026 section and `review/D2_rolls.md`:

| leg | first bar on the March contract | step in the basis | journal rows open across it | their recorded points include |
|---|---|---|---|---|
| uk100fut | 2026-12-16 21:30Z | +21.0 | 44 | −203.5 |
| ger40fut | 2026-12-16 21:30Z | +204.2 | 44 | −5,774.7 |
| nas100fut | 2026-12-16 23:00Z | +262.8 | 14 | +10,385.6 |
| us30fut | 2026-12-16 23:00Z | +371.3 | 26 | +8,216.7 |

128 rows and +12,624.1 points in all. The row counts were reproduced from the journal on disk (`static/roll_reader_fields.csv`). D2 found the basis detector at its provisional constants is not enough to place a mask: it misses uk100fut in December and declares as many non-rolls as rolls.

**Reader fields the hop contaminates** (`venv/bin/python tools/audit/a4_static.py rollfields`):

- **ATR(15M) and everything normalised by it.** The true range of the first post-hop 15M bar includes the step. On us30fut the store's 14-bar ATR goes from 87.8 to 110.5 on that bar and falls from 86.3 to 58.0 when the bar leaves the window at 02:30Z (`static/roll_15m_bars_at_hop.csv`). 204 journal rows were entered while the window held the hop bar (46 uk100fut, 63 ger40fut, 31 nas100fut, 64 us30fut). Their `atr_entry`, `spread_x_atr`, initial stop distance, `r_multiple` and ATR-scaled targets are sized on an inflated ATR.
- **`atr_pctl`, `atr_pctl_tod`, the open-window percentile.** Those 14 inflated values sit in every trailing 20-date reference window that spans 2026-12-16, that is, for every entry from the hop until about mid-January: 9,574 journal rows so far. None of the 204 rows above reached the ≥ 95 bucket, and no R-BE row in the window met the Q-BEVOL qualifier.
- **Levels and zones.** Every level formed before the hop is in the old contract's prices: the engine's swing registry (`new_*`, `retest_level`), S0-H6's session extremes, the `h11` profile and `va` value area (five prior sessions), and every v2 and v3 zone still live across the hop, displaced by the step. H4 and D1 ATR, which set zone thresholds, hold the step for 14 bars. Read from code; not counted.
- **S0-H16.** Its first-window return runs from the prior cash close to 30 minutes after the next open, across the hop. On 2026-12-17 it reads +911.9 on us30fut of which 371.3 is the step, +1,047.0 on nas100fut (262.8), +544.1 on ger40fut (204.2), +37.3 on uk100fut (21.0). The direction did not flip on any leg this time.
- **Basis-derived fields.** No verdict field is derived from the basis today. The roll detector is the only basis reader and nothing reads it.
- **Session VWAP** is anchored inside the cash session; the hop falls in the evening pause and does not enter it.

## 6. Findings

A finding is CONFIRMED where a file under `review/A_fixtures/A4/` reproduces it, PLAUSIBLE otherwise.

**Findings 1 to 6 are confirmed look-aheads in reader fields. Each meets rule 2's DATA-INTEGRITY test (ii) as written and must be escalated. None was fixed.**

**1. The stress day state is joined to fires and trades inside the day it is computed from. CONFIRMED.** `stress_organ.fields_by_day` ranks the day's realised 1h volatility and correlation against prior days, and takes momentum from the day's last close. The rank is trailing; the value is the whole day's. The matrix and the scalp split key it on the UTC date of the fire or entry. Computed from bars closed by 12:00 UTC, the state differs from the artifact's on 41 of 122 covered days; 51,262 journal rows opened before noon on those days. `static/stress_state_at_noon.csv`; pin.

**2. v2 zones are stamped at bar opens. CONFIRMED.** `zone_census.build_zones` sets `active_from = ts[act]` where bar `act` is the one whose high or low completes the opposite swing, and `invalidated_at = ts[j]` where bar `j` is the one whose close breaks the level. Both stamps are the H4 bar's open. Moving both to the bar's close changes the in-zone flag of 233, 253, 292 and 757 journal rows (uk100fut, ger40fut, nas100fut, us30fut) at rung x1.5/any, and 201 more at x3/any. `static/zone_anchor_counts.csv`, `static/zone_anchor_v2_last_zones.csv`; pin.

**3. v3 zones are retired at bar opens. CONFIRMED.** `zone_census_v3.departure_bases` sets `inval = ts[q]` on the bar whose close trades through. On D1 that stamp is midnight of a bar that closes about 22 hours later. 1,905 journal rows change flag across the four rungs, all in one direction: coded as out of zone while the zone was still unbroken. `static/zone_anchor_v3_invalidations.csv` lists zones with the stamp, the bar's close price and the time it closes. Activation is clean. `zone_anatomy` and `dwell_census` use the same function. The daily close was taken as label + 22 hours.

**4. `vwap_band` and `vwap_signed` are the entry bar's. CONFIRMED.** `enrich_rows` looks up `ts[fi] + 1 minute` in a map keyed by close stamp; `ts[fi]` is already the fire bar's close stamp. The comment beside it says the row is "open-stamped store time + 1min". All 274,501 journal rows carry the entry bar's reading. Where the two readings differ (20,109 rows; band on 17,583, sign on 4,331), the journal carries the entry bar's every time. `static/vwap_anchor_counts.csv`. The VWAP census itself reads the fire bar and is clean.

**5. ATR at entry, and the percentiles and gates built on it, read a 15M bar that closes a minute after the fill. CONFIRMED.** A7 F4 for `atr_entry`. Added here: `atr_pctl` and `atr_pctl_tod` take the same late bar a second time, in their reference window; `spread_x_atr` inherits it; 16,065 journal rows (5.5–6.1% per leg) are stamped on a quarter-hour and exposed. `vol_pause`'s docstring says the fire "sits one minute inside the same 15M ATR bar as the entry stamp, so the field re-anchors nothing". On these rows that is not so, and a gate decided at the fire could not have had the value. Pin, strict mode. The cost constant in `spread_x_atr` is a median over the whole store file (A1 finding 6): the same test, numerically nil.

**6. S0-H16 is placed from the session's last bar. CONFIRMED.** `scoreboard.h16_fires` fires at `g.index[-1] − 30 min`. On a full regular session that is the scheduled close minus 30 minutes. On a short session the code learns the early close from bars that come after the fire: 180 minutes early on Labor Day and Thanksgiving (when the cash market was shut all day), 165 on 2026-11-27 and 2026-12-24 for the US legs, 220 on 2026-12-24 for uk100fut. 9 leg-dates, 63 journal rows. An early close is on the exchange calendar, but the code has no calendar. `static/h16_fire_anchor.csv`.

**7. The same anchor makes S0-H16 a tape-end effect on any tape that ends inside a cash session. CONFIRMED.** The fire lands 30 minutes before the last bar present. In the pin, each of the 15 cuts that fell inside the US cash session produced an S0-H16 fire and seven journal rows that the full tape does not have (15 fires, 105 rows). It also moved 9 rows of other sentences on the narrative-exit arms. The cause is inferred (an opposing fire closes those arms' positions); one case was traced by hand: on the cut of 2026-09-07 14:29Z two positions exit at 14:00Z on the truncated tape, on the S0-H16 event, and re-enter at 14:02Z. The store on disk ends at 2026-12-30 11:20Z, inside the UK and German sessions: `h16_fires` gives uk100fut and ger40fut a fire at 10:49Z today that will not be there after the next sync.

**8. The unmasked December roll. CONFIRMED; an A4 finding for A8 by rule.** Section 5.

**9. The roll detector's `declared_at` is 60 common bars earlier than the detector can know. CONFIRMED; not a reader today.** The trailing window is strictly prior and clean. A declaration needs the next 60 common bars. With the basis cut 59 minutes after the hop the detector declares nothing on nas100fut and us30fut; at 60 minutes it does. On ger40fut 120 minutes of clock time hold only 58 common bars. The module says so ("a descriptive detector, not a reader"). If a `roll_detected` column is built from it and read intraday, the stamp to use is the 61st bar's close. `static/roll_detector_truncation.csv`.

**10. Readers that bypass the loader's period limit. CONFIRMED.** Seven artifacts of a dev run carry numbers computed from store bars after the dev tape's end (section 3). The loader's comment says `--from/--to` scope "ALL campaign modes" through one choke point; that is not true of `efficiency`, `signed_volume`, `stress_organ`, `vol_regime.frame15` (and so `open_pause`), `zone_census`, `zone_census_v3`, `scoreboard.h16_fires`, `recipes._spread_median`, `vwap_census`, `drift_census` and `stop_fill`, which open the store files themselves. On a production run no limit is set and nothing moves. This is not test (ii).
  **PLAUSIBLE, same root:** the S0-H16 companion aggregate drops the lockbox span but applies no sealed mask, and `atr_pctl`'s reference window for trades after go-live takes 15M bars from the Aug 4–14 lockbox span. Both would be test (iii) questions. Verify: count the companion's sessions inside the next unspent sealed window once one exists; rule whether a percentile's reference window is an "aggregate".

**11. Grading columns of earlier fires move when a session is appended. CONFIRMED as rows; cause PLAUSIBLE.** 12 fires from 2026-09-04 to 09-10 change `participation_hit`, `participation_capture_pts` or `matched_episode_start` between D and D1. These are outcome fields, so this is not test (ii). The likely cause, read from the code: `scoreboard.build_moves` subtracts a per-segment `drift` that is the mean 60-minute change over the whole tape, so every qualifying-move threshold shifts slightly with each append. Verify: recompute the episodes with the drift frozen at D's value.

**12. B-RANDOM books are redrawn on every append. CONFIRMED; by construction, not a look-ahead.** Section 3. It matters for append-invariance as the plan words it ("appending one session changes no prior row of any artifact"): no floor built on these books can pass. `engine/rng.py` exists for this and no site has moved to it yet.

**13. The last minute of any tape reads a partial 15M bar. CONFIRMED; minor.** The resampler closes a trailing partial 15M block at the tape's last 1M bar and the engine evaluates it. A fire stamped on the tape's final minute can read a 15M trend from that stub: 2 matrix `mtf` cells in the pin (`counter-15M` on the full tape, `no-15M-trend` on the truncated). It corrects itself at the next append.

**14. v3 zones appear one bar late at the tape end. CONFIRMED; minor.** A zone whose departure bar is the last complete bar on the tape is not formed until the next bar's stamp exists. 2 cells in the pin. The full tape's value is causal.

**15. Clock mismatches. CONFIRMED** as listed in section 4: `in_cash` true on US cash holidays and after early closes; the session label, `hour_utc` and slot tags computed one minute after the fill (1,144 rows change session); labels and auction tags blind to holidays and half-days; the provider day moving with New York time against DATA.md's fixed hours; the US cash open in a different time-of-day bin during the misalignment weeks; the emission clock keyed on pooled UTC dates including Sunday stubs.
  **PLAUSIBLE:** the bin shift degrades `quadrant` for the US legs in those weeks. Verify: recompute `rel_volume` at the US open for 2026-10-26 → 10-30 with the bin keyed on New York time.

**16. A journal row's zone tag is read at the entry bar's close. PLAUSIBLE.** `zone_census.run_instrument` tags a journal row at the bar whose close stamp equals `open_ts`, using that bar's close price. The fill is that bar's open. Read from the code; not measured. Verify: retag at the fire bar and count the rows that change.

**17. `spans_high_event` depends on the exit. PLAUSIBLE as a risk.** It is true when a High release falls between entry and exit, so a longer hold is more likely to be tagged. Any cell that splits outcomes by it is partly splitting by hold length. Verify: check which register items stratify on it.

Carried from other briefs, not redone: A7 F3 (two ATR(15M) definitions: the harvest drops partial 15M bars, the census and `atr_pctl`'s reference keep them — so `atr_pctl` compares an ATR of one definition against a distribution of the other), A7 F5 (the "20 sessions" are London dates with Sunday stubs; the same holds for `atr_pctl_tod`, `open_pctl` and the v2 significance ladder, which all use `ldate`), A1 finding 4 (EOD exit one bar early).

## 7. Limits

- **Sealed-span ablation was not run.** It is handled separately. December 1–14 was spent on 2026-12-22 (register 155), so P0 holds no unspent sealed span; the ablation as the plan words it has nothing unspent to remove.
- **One leg, two weeks.** Both pins ran on us30fut over the dev slice. The 21:30 London anchor, the Berlin and London sessions and the other legs' holidays were exercised only by the static checks and the clock fixtures.
- **34 cuts is a sample.** A reader that looks ahead only under a condition the cuts did not hit would pass. v3's early retirement is such a case: no sampled cut fell between a retiring bar's open and close, and it was found by reading the code.
- **Strict mode invents a bar.** The flat, zero-volume bar at T is this audit's construction of "only the open is known". Its differences are attributed only to fields whose code confirms the read.
- **The harness is not the campaign.** It calls the modules' functions directly and switches the floor ensembles off. It reproduces the campaign's journal and matrix rows exactly on the full tape; it does not exercise the campaign's file handoffs.
- **Aggregates were not decomposed.** For the 79 artifacts that differ between D and D1 the pin shows that the rows beneath them did not move in their reader fields, and that the random books did. It does not apportion each number's change.
- **Sizes are counts of rows whose field changes, not changes in any verdict.** Nothing was re-graded. Whether a clear survives any of findings 1 to 6 is for the per-fix deltas in A8.
- **Exchange calendars are general knowledge** where DATA.md is silent. The year-boundary rows are 15M bars of 2025/26.
- **Noon is an arbitrary cut** for the stress check; an earlier cut would differ on more days.
- **Not examined:** the live path (`engine/paper.py`, replay parity H0), the sealed-read generator's own arithmetic, `sitting_package`, the account lens, and the engine's higher-timeframe context bars beyond what the pins exercised.
- The main tree's journal was built on tape to 2026-12-24; the store has since been synced to 2026-12-30.

## 8. Files

Scripts: `tools/audit/a4_truncation.py`, `a4_append.py`, `a4_append_compare.py`, `a4_clocks.py`, `a4_static.py`.

Fixtures under `review/A_fixtures/A4/`:

- `truncation/` — `plan.json` (the 34 cut times), `result.json`, `differences.csv` (1,740 differing cells, each with its cause).
- `append/` — `D_steps.json`, `D1_steps.json`, `WHOLE_steps.json`, `compare.json`, `rows_D_D1_*.csv`, `random_books.csv`, `d1_vs_whole.txt`.
- `clocks/` — `clock_fixtures.csv`, `provider_day_boundary.csv`, `tod_bin_cash_open.csv`, `session_label_skew.csv`, `session_label_skew_sample.csv`, `emission_clock_key.csv`.
- `static/` — `vwap_anchor_*.csv`, `zone_anchor_*.csv`, `stress_state_at_noon.csv`, `h16_fire_anchor.csv`, `atr_quarter_hour_rows.csv`, `roll_detector_truncation.csv`, `roll_reader_fields.csv`, `roll_15m_bars_at_hop.csv`.

To re-run everything:

```
venv/bin/python tools/audit/a4_truncation.py run          # 22 min on 3 processes; bundles under runs/audit_a4/trunc/ (about 350 MB, delete after)
venv/bin/python tools/audit/a4_append.py run D --cut "2026-09-11 23:59:59"      # 14 min each; may run side by side
venv/bin/python tools/audit/a4_append.py run D1 --cut "2026-09-14 23:59:59"
venv/bin/python tools/audit/a4_append.py run WHOLE
venv/bin/python tools/audit/a4_append_compare.py
venv/bin/python tools/audit/a4_append.py remove D     # and D1, WHOLE
venv/bin/python tools/audit/a4_clocks.py               # 15 s
venv/bin/python tools/audit/a4_static.py               # 5 min
```

The audit's three worktrees under `runs/audit_a4/` were removed.
