# A5 — Distinct paths and counting

Stream A brief A5 (docs/PROGRAMME_PLAN.md). Audit only: nothing is fixed and nothing is registered here.
Script: `tools/audit/a5_counting.py`. Fixtures: `review/A_fixtures/A5/` (30 files, hashes in `MANIFEST.json`). Terms: `docs/GLOSSARY.md`.
Journal read: `reports/trades.csv`, sha256 `782179fb17c5…`, opens 2026-07-14 to 2026-12-24. 274,501 rows, 15,049 in the lockbox span dropped with `engine.store_loader.in_lockbox_span`, 259,452 used (19,885 backtest, 239,567 forward). Repository head at the final run: `f615f76`.

## 1. The answer

**Rows, distinct paths and distinct sessions are far apart, and register 113's rule closes only the smallest of the gaps.**

Forward window, legs pooled:

| family | rows | distinct paths as the readers count them | distinct fires | distinct sessions (leg-days) |
|---|---|---|---|---|
| five H1 arms | 4,385 | 4,385 | 1,764 | 367 |
| scalp pair | 3,510 | 3,510 | 1,883 | 377 |
| R-NEXIT trio | 140,853 | 116,785 | 47,640 | 452 |
| R-OP2 / BE / ARM15 / NOTRAIL | 90,819 | 80,359 | 47,308 | 452 |

- **Register 113 removes 0% of the H1 and scalp rows, 17% of the R-NEXIT rows and 12% of the R-OP2-set rows.** Every reader applies the rule inside one arm. Each H1 arm and each scalp arm trades a single sentence, so inside one arm there is nothing to collapse.
- **Sibling arms repeat one another and the rule does not look across arms.** 85% of H1 rows and 93% of scalp rows sit on a fire that a sibling arm also traded. 75% of R-NEXIT rows have a byte-identical path (same leg, entry minute, direction and points) in a sibling arm, and 94% of R-NEXIT-EARLY's forward rows are the identical path in R-NEXIT-FULL. In the R-OP2 set the figure is 19%.
- **"Ten fires × five managements" is not what the journal holds.** A traded S0-H1 fire is taken by 2.5 of the five arms on average. Of 1,764 forward fires, 68 are traded by all five arms and 655 by exactly one. Three of the five arms change the entry, not the management, and each arm takes a different subset of fires because an arm in a position skips the next fire.
- **Sessions are two orders of magnitude fewer than rows for the large arms.** The R-NEXIT trio prints 312 rows per leg-day. The whole backtest window is 54 leg-days (12 to 18 per leg). All 56 backtest arm × leg cells sit under 20 distinct sessions, and 29 of them hold 45 or more distinct paths.

**Yes, current nulls and one current floor count the same price path more than once.**

- **The event-clock page counts raw rows throughout**: hit rates, its 10-row floor, and its null. Letting co-fired duplicates travel together widens its null by a factor of 1.17 for the R-NEXIT arms and 1.11 for the R-OP2 set (1.00 for H1 and scalp, which have no duplicates). On the tags tested, clears fall from 23 to 16 and from 15 to 13. One cell that clears on the published page has 12 rows that are 8 paths, under the page's own floor of 10.
- **Every null that shuffles labels over journal rows splits co-fired duplicates across labels.** In the WATCH selection null 96.5% of co-fired groups are split in a draw, and the fake field holds about 14% more distinct observations than the real one. In register 130's null the path-level version has a standard deviation 1.16 times the emitted one.
- **No verdict that matters moved in the two nulls I could re-run on their registered seeds.** Register 130: the four forward R-OP2 legs clear either way, and two marginal backtest strata flip. WATCH: the difference in the 95th percentile is inside its own Monte-Carlo error at 1,000 seeds.
- **The zone-census null admits a fake cell on its raw row count while the observed cell is admitted on its distinct count.** Reproduced on planted rows; not measured on the real artifact.
- **Two permutations use the day as the unit and split nothing**: `open_pause` and `stress_organ`.

A separate thing the WATCH re-run showed: at 100 seeds the page's best-of-field threshold moves by 0.06 to 0.12 in win rate from one block of 100 seeds to the next. That is larger than any counting effect found here (finding 6).

## 2. The four families

Fixed from `backtest/trade_layer.py` (`VARIANTS`, `H1_VARIANTS`, `SCALP_VARIANTS`) and `docs/VARIANTS.md`. The 14 journal variants fall into the four families with none left over.

| family (label used here) | journal variants | sentences | entry |
|---|---|---|---|
| H1 | R-H1-DELAY3, R-H1-DELAY10, R-H1-CONFIRM, R-H1-OWNCURVE, R-H1-KNIFE | S0-H1 only | DELAY3 and DELAY10 enter 3 and 10 bars late; CONFIRM enters on a confirming print within 10 bars or not at all; OWNCURVE and KNIFE enter at the next 1M open |
| SCALP | R-SCALP-H6, R-SCALP-H6-REF | S0-H6 only | plain: next open; REF: 1 to 10 bars later through the refinement loop |
| NEXIT | R-NEXIT-EARLY, R-NEXIT-FULL, R-NEXIT-SENT | every registered sentence (22 in the journal) | next open |
| OP2SET | R-OP2, R-BE, R-ARM15, R-NOTRAIL | every registered sentence (21 or 22 in the journal) | next open |

**How "the five H1 arms = ten fires × five managements" was resolved.** I read it as the five `H1_VARIANTS`. The phrase does not describe the code in three ways, all visible in the fixtures:

1. **Not five managements.** DELAY3, DELAY10 and CONFIRM carry R-ARM15's management with a different entry. Only OWNCURVE (own stop, plain hold) and KNIFE (early flip exit) differ in management.
2. **Not the same fires.** `recipes.simulate` holds one position per arm, sentence and leg, so an arm in a trade skips later fires. Forward rows per arm: KNIFE 1,587, DELAY3 995, DELAY10 986, OWNCURVE 640, CONFIRM 177.
3. **Not only five.** S0-H1 is also traded by the seven arms of the other two families. The alternative reading is "every arm on S0-H1": 12 arms, 15,137 forward rows on 4,625 distinct entries and 368 leg-days (`h1_sentence_all_arms.csv`).

**How the scalp pair, the trio and the set were resolved.** No ambiguity: the names in the order are the variant names.

## 3. What is counted

Labels used in this report and in the fixture columns:

- **row**: one journal line.
- **K1**: register 113's key, `open_ts|direction|points`. **Distinct paths as counted** means K1 applied inside one arm and one leg, which is what the readers do (section 4). Session and slot are functions of leg and entry minute, so the finer cells of the WATCH page add up to the same count.
- **K2**: `backtest/last_hour_cut.py`'s key, `(open_ts, close_ts, direction)`.
- **family scope**: K1 applied across all arms of a family on one leg. No reader does this. It is shown to size the overlap the rule does not see.
- **entry**: leg × entry minute × direction, whatever the exit. This is the fire as the journal can see it for arms that enter at the next open.
- **fire**: for H1 and SCALP, whose entries are delayed, confirmed or refined, the source fire rebuilt from the journal: the entry minute of any next-open arm on the same sentence, moved back one bar. DELAY3 and DELAY10 rows are matched at 4 and 11 minutes after the fire, CONFIRM rows to a fire 2 to 11 minutes earlier, REF rows likewise. Match quality is in `source_fire_match_quality.csv`: 4,671 of 4,699 H1 rows and 3,687 of 3,751 scalp rows match exactly; 28 delay rows and 2 REF rows match across a bar gap; 61 REF rows had two candidate fires; 1 REF row is unmatched. For NEXIT and OP2SET fire = entry.
- **session**: leg × UTC date of the entry. The status page calls the same thing "sessions" (`program_status.py`).
- **sibling share**: the share of an arm's rows for which another arm of the same family has a row with the same entry / the identical K1 path / the same fire.

### 3.1 Per arm, legs pooled

| window | arm | rows | paths (K1, as counted) | entries | fires | sessions | duplicate rows inside the arm | sibling: same entry | sibling: identical path | sibling: same fire |
|---|---|---|---|---|---|---|---|---|---|---|
| backtest | R-H1-DELAY3 | 71 | 71 | 71 | 71 | 23 | 0% | 1% | 1% | 99% |
| backtest | R-H1-DELAY10 | 70 | 70 | 70 | 70 | 23 | 0% | 3% | 3% | 97% |
| backtest | R-H1-CONFIRM | 16 | 16 | 16 | 16 | 10 | 0% | 19% | 19% | 75% |
| backtest | R-H1-OWNCURVE | 42 | 42 | 42 | 42 | 21 | 0% | 95% | 2% | 100% |
| backtest | R-H1-KNIFE | 115 | 115 | 115 | 115 | 23 | 0% | 35% | 1% | 66% |
| backtest | **H1 family** | 314 | 314 (310 at family scope) | 271 | 125 | 23 | 0% | 27% | 3% | 85% |
| forward | R-H1-DELAY3 | 995 | 995 | 995 | 995 | 355 | 0% | 1% | 1% | 98% |
| forward | R-H1-DELAY10 | 986 | 986 | 986 | 986 | 351 | 0% | 2% | 2% | 96% |
| forward | R-H1-CONFIRM | 177 | 177 | 177 | 177 | 143 | 0% | 11% | 11% | 77% |
| forward | R-H1-OWNCURVE | 640 | 640 | 640 | 640 | 331 | 0% | 92% | 2% | 95% |
| forward | R-H1-KNIFE | 1,587 | 1,587 | 1,587 | 1,587 | 367 | 0% | 37% | 1% | 67% |
| forward | **H1 family** | 4,385 | 4,385 (4,348) | 3,770 | 1,764 | 367 | 0% | 28% | 2% | 85% |
| backtest | R-SCALP-H6 | 122 | 122 | 122 | 122 | 30 | 0% | 0% | 0% | 88% |
| backtest | R-SCALP-H6-REF | 119 | 119 | 119 | 119 | 30 | 0% | 0% | 0% | 90% |
| backtest | **SCALP family** | 241 | 241 (241) | 241 | 134 | 30 | 0% | 0% | 0% | 89% |
| forward | R-SCALP-H6 | 1,770 | 1,770 | 1,770 | 1,770 | 376 | 0% | 0.3% | 0.3% | 92% |
| forward | R-SCALP-H6-REF | 1,740 | 1,740 | 1,740 | 1,740 | 377 | 0% | 0.3% | 0.3% | 93% |
| forward | **SCALP family** | 3,510 | 3,510 (3,505) | 3,505 | 1,883 | 377 | 0% | 0.3% | 0.3% | 93% |
| backtest | R-NEXIT-EARLY | 4,463 | 3,660 | 3,650 | 3,650 | 54 | 18% | 99.8% | 96% | — |
| backtest | R-NEXIT-FULL | 4,774 | 3,940 | 3,927 | 3,927 | 54 | 17% | 95% | 90% | — |
| backtest | R-NEXIT-SENT | 2,726 | 2,234 | 2,234 | 2,234 | 54 | 18% | 99% | 16% | — |
| backtest | **NEXIT family** | 11,963 | 9,834 (6,060) | 3,976 | 3,976 | 54 | 18% | 98% | 75% | — |
| forward | R-NEXIT-EARLY | 52,318 | 43,289 | 43,170 | 43,170 | 450 | 17% | 99.7% | 96% | — |
| forward | R-NEXIT-FULL | 56,451 | 47,100 | 46,950 | 46,950 | 452 | 17% | 94% | 88% | — |
| forward | R-NEXIT-SENT | 32,084 | 26,396 | 26,396 | 26,396 | 446 | 18% | 99% | 18% | — |
| forward | **NEXIT family** | 140,853 | 116,785 (72,251) | 47,640 | 47,640 | 452 | 17% | 97% | 75% | — |
| backtest | R-OP2 | 4,186 | 3,569 | 3,569 | 3,569 | 54 | 15% | 34% | 0.3% | — |
| backtest | R-BE | 1,047 | 938 | 938 | 938 | 53 | 10% | 98% | 49% | — |
| backtest | R-ARM15 | 1,335 | 1,193 | 1,193 | 1,193 | 54 | 11% | 95% | 28% | — |
| backtest | R-NOTRAIL | 799 | 718 | 718 | 718 | 53 | 10% | 99% | 54% | — |
| backtest | **OP2SET family** | 7,367 | 6,418 (5,691) | 3,733 | 3,733 | 54 | 13% | 61% | 18% | — |
| forward | R-OP2 | 52,322 | 45,490 | 45,490 | 45,490 | 452 | 13% | 32% | 0.2% | — |
| forward | R-BE | 12,784 | 11,603 | 11,603 | 11,603 | 443 | 9% | 98% | 51% | — |
| forward | R-ARM15 | 16,076 | 14,488 | 14,488 | 14,488 | 445 | 10% | 97% | 30% | — |
| forward | R-NOTRAIL | 9,637 | 8,778 | 8,778 | 8,778 | 443 | 9% | 99% | 57% | — |
| forward | **OP2SET family** | 90,819 | 80,359 (71,000) | 47,308 | 47,308 | 452 | 12% | 60% | 19% | — |

Family rows: "paths" is the sum of the arms' counts, which is what the readers produce; the figure in brackets is K1 at family scope. "—" in the last column: for these families fire = entry.

Per leg × window × arm: `recount_H1.csv`, `recount_SCALP.csv`, `recount_NEXIT.csv`, `recount_OP2SET.csv` (also in `tables.md`). Arm-to-arm overlap: `pairwise_<family>.csv`.

Whole journal: 259,452 rows; 221,846 distinct paths as counted (brief A2 reports the same number); 154,831 if K1 were applied across all arms of a leg; 63,664 distinct entries; 506 leg-days.

### 3.2 Things the table shows

- **K1 and K2 agree** except for two K1 groups in each of R-NEXIT-EARLY and R-NEXIT-FULL (forward), where rows with the same entry, direction and points close in different minutes. Four rows in 259,452.
- **In the R-NEXIT arms the same entry can end two ways.** 292 arm × leg × entry groups carry more than one points value, all in R-NEXIT-EARLY and R-NEXIT-FULL. Their exit rule ("any other registered signal fires against the position") leaves out the row's own sentence, so two sentences co-firing on one bar can exit differently. That is why their path count exceeds their entry count (43,289 against 43,170). In every other arm paths = entries.
- **R-NEXIT-EARLY and R-NEXIT-FULL are close to one book.** Forward: 49,132 of R-NEXIT-EARLY's 52,318 rows have the identical path in R-NEXIT-FULL (`pairwise_NEXIT.csv`).
- **R-OP2 shares entries but almost never paths with its siblings** (0.2%): its tight trail exits early. R-BE, R-ARM15 and R-NOTRAIL share 30% to 57% of their paths with a sibling, mostly trades stopped at the common 2.5×ATR stop before any arming.
- **A session floor and a row floor measure different things.** Arm × leg cells, backtest: sessions range 0 to 18; all 56 cells are under 20; 29 hold at least 45 distinct paths (all 12 R-NEXIT cells, all 16 R-OP2-set cells, one scalp cell). Forward: the four R-H1-CONFIRM cells have 23 to 48 sessions; every other cell has 78 or more. The status page's "sessions" for an arm is leg-days pooled over four legs that share calendar days: 452 leg-days is 107 to 114 days per leg, depending on the arm.

### 3.3 The H1 structure, one leg-week

us30fut, ISO week 2026-W50 (7 to 13 December). `h1_fire_matrix_us30fut_2026-W50.csv` has one line per S0-H1 fire and one column per arm.

- 39 S0-H1 fires are visible in the journal that week (some next-open arm of some family traded each).
- 22 of them were traded by at least one H1 arm; 17 by none of the five.
- Of the 22: 7 by four arms, 4 by three, 1 by two, 10 by one. None by all five (R-H1-CONFIRM has no us30fut row that week).
- 50 H1 rows open in the week. No row collapses under register 113, alone or at family scope. 40 of the 50 share their fire with a sibling arm (`legweek_H1_us30fut_2026-W50.csv`).

Five of the fires, as the matrix prints them (entry time, points, exit):

| fire (UTC) | dir | DELAY3 | DELAY10 | CONFIRM | OWNCURVE | KNIFE |
|---|---|---|---|---|---|---|
| 12-09 12:39 | −1 | 12:43 −103.56 stop | 12:50 −45.16 stop | | 12:40 −92.66 stop | 12:40 −31.0 narrative |
| 12-09 21:33 | −1 | 21:37 193.35 stop | 21:44 164.75 stop | | 21:34 1590.8 eod | 21:34 194.25 stop |
| 12-10 16:37 | 1 | 16:41 −466.5 eod | 16:48 −399.5 eod | | | 16:38 −227.09 stop |
| 12-10 18:44 | −1 | | | | | 18:45 −26.1 narrative |
| 12-10 23:16 | 1 | 23:20 −231.72 stop | 23:27 −231.72 stop | | 23:17 −206.98 stop | 23:17 −8.2 narrative |

Each line is one market event counted as up to four observations. On 12-10 23:16 DELAY3 and DELAY10 print the same points from different entry minutes; K1 keeps both because the entry minute differs.

Over the whole journal (`h1_arms_per_fire.csv`), forward: 1,764 traded fires; 655 traded by one arm, 211 by two, 352 by three, 478 by four, 68 by five; mean 2.49 arms per fire. Backtest: 125 fires; 46 / 13 / 26 / 36 / 4; mean 2.51.

The other three leg-week files (`legweek_SCALP_…`, `legweek_NEXIT_…`, `legweek_OP2SET_…`) mark each row `kept` or `COLLAPSED` under K1 inside its arm, under K2, and at family scope. us30fut 2026-W50: scalp 44 rows, 0 collapse; R-NEXIT 2,555 rows, 532 collapse inside their arm and 1,313 would at family scope; R-OP2 set 1,446 rows, 200 and 348.

## 4. The rule in each reader

Register 113 (ratified as implemented by register 116): co-fired identical price paths, the same open timestamp, direction and points reached through different sentences, count once for evidence. The register states that the selection nulls are "unchanged in method": the permutation shuffles labels over the same rows, then the statistics dedup.

| reader | key | scope the key is applied in |
|---|---|---|
| `per_market_watch.distinct_paths` (via `cell_stats`) | `open_ts\|direction\|points` | the list passed in: leg × window × variant × session × slot |
| `row_review.path_key` | same string | variant × leg (× tape span) |
| `vol_regime.cell`, `vol_pause`, `open_pause._cellstats`, `vol_floor.bevol_cell`, `stress_organ` (through `cell_stats`) | same string, through `distinct_paths` | variant × leg × window × bucket / stratum / state |
| `zone_census_v3` | same string | leg × window × rung × variant × in/out |
| `sealed_read.h1_cells`, `fund_stop_census.journal` | `(cell, open_ts, direction, points)` | variant × leg (× window) |
| `fund_stop_replay` | `(entry_ts, dir, pts)` | one replayed book |
| `program_status` (status page n) | `instrument\|open_ts\|direction\|points` | variant × window, legs pooled with the leg in the key |
| `last_hour_cut.cut` | `(open_ts, close_ts, direction)`, first row's points kept | window × variant × leg × bucket |
| `insights` | none of its own: prints the `n_distinct` its sources give | — |

Readers of journal rows that apply no dedup: `event_clock`, `journal_survey`, `trade_forensics`, `capture_study` and `underwater_census` (both on the R-NOTRAIL slice), `trade_layer`'s own grades (one sentence per cell, so nothing to collapse).

Every implementation is inside one variant. None looks across arms.

## 5. The permutation nulls

`null_sites.csv` lists every `RandomState` call under `backtest/` at head `f615f76`: 22 calls in 17 modules. "Split" means a co-fired group's rows can receive different labels in a draw.

| # | module : function | what is shuffled, over what | dedup | duplicates split? | effect on the null's width |
|---|---|---|---|---|---|
| 1 | `per_market_watch` : `selection_null` | (variant, session, slot) labels over the rows of one leg × window, all 14 arms | inside each fake cell | yes: 96.5% of groups per draw | not resolved at 1,000 seeds (section 5.2) |
| 2 | `zone_census_v3` : `journal_null` | in/out label over the rows of one leg × window × rung | inside each fake cell; fake cells admitted on raw n | yes | not measured; floor mismatch reproduced (finding 4) |
| 3 | `vol_regime` : `stratum_null` | volatility bucket over the rows of one arm × leg × window | inside fake top and rest | yes | emitted null narrower: path-level sd is 1.16× (section 5.3) |
| 4 | `row_review` : `stratum_null` | same construction as 3, R-OP2 forward rows | same | yes | as 3, not re-run |
| 5 | `row_review` : `day_null` | bucket labels within each UTC day | same | yes, within the day | as 3, not re-run |
| 6 | `event_clock` : `luck` | in/out tag over the rows of one leg × arm × window | none, observed or null | yes | emitted null narrower by 1.17 (R-NEXIT) and 1.11 (R-OP2 set), measured (section 5.1) |
| 7 | `journal_survey` : `null_concentration` | variant labels within sentence × session, legs pooled | none | twins across variants can land in one fake cell | not measured; 56% of rows have an identical path under another variant of the same sentence |
| 8 | `capture_study` : `regime_gate` (regime gap) | regime labels within session, R-NOTRAIL slice of a leg | none | yes | not measured; mechanism as 6; 9.0% of the rows are duplicates |
| 9 | `capture_study` : `diff_statistic` | tape-class labels within sentence family × session, R-NOTRAIL | none | yes | not measured; 7.6% duplicates inside the strata |
| 10 | `underwater_census` : `label_nulls` | win/loss labels within sentence family × session, R-NOTRAIL | none | yes | not measured; as 9 |
| 11 | `trade_forensics` : `separators` | win labels within sentence × arm (per leg) | none | no duplicates inside a stratum; 28% of rows have their path in another sentence's stratum of the same arm | field count treats strata as independent; not measured |
| 12 | `open_pause` : `day_perm_null` | the day → percentile map over days | inside cells | no: rows follow their day | none from splitting; the unit is the day |
| 13 | `stress_organ` : `scalp_split` | the day → state map over days, scalp arms | inside cells | no | none; scalp arms have no duplicates |
| 14 | `per_market_watch` : `census_selection_null` | signal labels over census fires of a leg × window | none | fires of different signals on one bar can be split | not measured; not journal rows |
| 15, 16 | `narrative_survey` : `survey_nulls` (two loops) | follow-through class within anchor × window | none | not journal rows | not examined |
| 17 | `h6_refinement` : `luck` | touch labels over one signal's census fires | none | one signal, fires unique | none expected |
| 18 | `cofire_reread` : `null_counts` | signs of cell lifts | — | no rows involved | n/a |
| 19 | `zone_anatomy` : `perm_null` | in/out over 1M bars within session | — | bars, not trades | n/a |
| 20 | `vol_floor` : `bevol_pooled_bar` | bootstrap of pooled random-book trades at the cell's distinct n | observed n is distinct paths | not a permutation | n/a |
| 21 | `underwater_census` : `main` | random direction per campaign | — | not a permutation of rows | n/a |
| 22 | `signal_points` : `baseline_fires` | draws the B-RANDOM books | — | not a permutation | n/a (A3) |

How each family's rows enter: nulls 1, 2, 3, 6, 7, 11 and 12 take every arm, so all four families. Nulls 4 and 5 take R-OP2 forward rows only. Nulls 8, 9 and 10 take R-NOTRAIL only. Null 13 takes the scalp pair only. For H1 and scalp rows, splitting cannot arise inside an arm (no duplicates); what applies to them is the cross-arm repetition of section 3, which no null preserves: every label shuffle treats the five H1 rows on one fire as five independent draws.

### 5.1 Why splitting narrows a null that counts rows, and the measurement

The argument. A co-fired group is one trade written several times. In the real data its rows always carry the same label (the tag, bucket or regime is a property of the entry bar) and the same outcome. A shuffle over rows gives each copy its own label, so the null behaves as if it had more independent observations than exist. For a mean over w copies per path the variance is understated by Σw²/Σw, so the null's standard deviation is too small by the square root of that.

The measurement (`demo_split_width_event_clock.csv`, 432 cells, 2,000 draws each, own random stream). Same statistic as the event-clock page (in-minus-out hit-rate gap on rows), two shuffles: **SPLIT** over rows, as the page does; **TOGETHER** over distinct paths with every copy following its path.

| family | cells | median duplicate share | predicted sd ratio | measured sd ratio TOGETHER / SPLIT | measured p95 ratio | cells clearing: SPLIT | TOGETHER |
|---|---|---|---|---|---|---|---|
| H1 | 30 | 0% | 1.00 | 1.00 | 1.00 | 1 | 1 |
| SCALP | 38 | 0% | 1.00 | 1.00 | 1.00 | 0 | 0 |
| NEXIT | 175 | 17.6% | 1.17 | 1.17 | 1.17 | 23 | 16 |
| OP2SET | 189 | 10.1% | 1.10 | 1.12 | 1.11 | 15 | 13 |

"Clearing" is the page's rule: |gap| ≥ 10 points and above the null's 95th percentile. Nine cells clear only under SPLIT; none clears only under TOGETHER. The two families without duplicates are the control and show no change. The `held:high` tag is not in this run.

The page itself, reproduced exactly with its own functions (`demo_event_clock_luck.json`: 502 measurable cells, 170 qualifying, null median 90, 72 clearing cells, the same five candidates and 27 glints as `reports/scoreboard/event_clock.json`). Re-run on rows with duplicates removed first: 498 measurable, 156 qualifying, 56 clearing cells, four candidates. That second run also changes the random stream, so its cell-by-cell differences mix the counting effect with seed noise: 24 cells change their clear, and 3 of those have identical rows in both runs. The table above is the clean comparison.

### 5.2 The WATCH selection null

`per_market_watch.selection_null`, the production function, called on (A) the journal rows as the page does and (B) the same rows with each co-fired group collapsed to one row first. A at the page's 100 seeds reproduces the published `per_market_watch.json` on all eight markets (null 95th percentiles and the counts of cells beating them).

- In a draw, 96.5% of co-fired groups are split across fake cells (range 96.4% to 97.3% over the eight markets).
- The fake field holds more distinct observations than the real one: us30fut forward 67,753 against 59,609; ger40fut forward 54,574 against 47,916.
- At 1,000 seeds (`demo_watch_selection_null_deep.csv`) the 95th percentile of the best win rate differs between A and B by −0.022 to +0.014 and of the best median by −0.92 to +0.34 points. All 16 differences are within 2 standard errors and the sign is not consistent.

So duplicates are counted in more than one fake cell, and it does not move this null's threshold by an amount I can resolve. Two effects pull against each other: fake cells are less noisy than real ones of the same row count, and more of them reach the 10-path floor.

### 5.3 Register 130's null (answers brief A2, finding 9)

`vol_regime.stratum_null`, the production function, on the 100 registered seeds, (A) on rows and (B) on distinct paths. Buckets come from A2's row fixture, checked row by row against this journal read. A reproduces all 75 published thresholds and clear flags (`demo_vol_regime_null.csv`).

- 51 of the 75 measurable strata contain duplicates. Where they do, the path-level null's standard deviation is 1.16 times the emitted one (median).
- Clears: 6 under A, 8 under B. The two that change are R-OP2 nas100fut backtest (gap +2.89; threshold 3.89 against 2.81) and R-OP2 uk100fut backtest (+0.49; 0.54 against 0.44). Both move in the direction opposite to the width change, so they are seed noise at 100 draws, not the construction.
- The four forward R-OP2 legs clear under both by a wide margin (gaps 1.09 to 8.77 against thresholds of 0.18 to 0.92).

## 6. Findings

Blast radius is not assigned here; the plan measures it by the per-fix delta.

1. **CONFIRMED — Register 113 is applied inside one arm only; across sibling arms the same price path counts once per arm.** Forward: 75% of R-NEXIT rows and 19% of R-OP2-set rows have the identical path in a sibling arm; at family scope the R-NEXIT trio is 72,251 paths, not 116,785. The register's text speaks of paths "reached through different sentences" and of cell statistics, so this is a gap in the rule's scope, not a departure from it. It matters wherever cells of sibling arms are counted as separate evidence: field counts, best-of-field maxima, and the status page's expected false crossings (cells × 0.05). Artifacts: `recount_NEXIT.csv`, `recount_OP2SET.csv`, `pairwise_NEXIT.csv`, `pairwise_OP2SET.csv`, `legweek_NEXIT_us30fut_2026-W50.csv`, `legweek_OP2SET_us30fut_2026-W50.csv`.

2. **CONFIRMED — For the H1 arms and the scalp pair the rule is a no-op, and the overlap it was meant to catch is still there.** Rows = distinct paths in every cell. 85% of H1 rows and 93% of scalp rows share their fire with a sibling arm; forward, 4,385 H1 rows sit on 1,764 fires and 3,510 scalp rows on 1,883. The key cannot see it because the entry minute or the points differ between arms. Artifacts: `recount_H1.csv`, `recount_SCALP.csv`, `pairwise_H1.csv`, `h1_arms_per_fire.csv`, `h1_fire_matrix_us30fut_2026-W50.csv`, `legweek_H1_…csv`, `legweek_SCALP_…csv`.

3. **CONFIRMED — The event-clock page counts raw rows in its statistic, its floor and its null.** The row-level null is narrower than one in which duplicates travel together by 1.17 (R-NEXIT arms) and 1.11 (R-OP2 set); nine of 38 clears in those families do not survive. Four cells pass the 10-row floor on rows only; one of them, us30fut R-OP2 backtest `held:high` (12 rows, 8 paths), clears on the published page. Artifacts: `demo_split_width_event_clock.csv`, `demo_event_clock_luck.json`, `demo_event_clock_luck_flips.csv`, `demo_event_clock_floor.csv`.

4. **CONFIRMED (the mismatch) / PLAUSIBLE (its size) — `zone_census_v3.journal_null` admits a fake cell at `n ≥ MIN_CELL_N` on raw rows; the observed cell is admitted at `n_distinct ≥ MIN_CELL_N`.** Planted cell of 12 rows that are 6 paths: not measurable as observed, rankable in the null on all 100 seeds. Artifact: `demo_zone_v3_null_floor.json`. *Verify:* run the census with the null's test changed to `n_distinct` and count the cells whose percentile moves.

5. **CONFIRMED — Nulls that shuffle labels over rows and dedup afterwards (WATCH, register 130, the row review's two, zone census) split co-fired groups, so one path is counted in more than one fake cell.** Measured: 96.5% of groups split per draw in the WATCH null; path-level sd 1.16 times the emitted one in register 130's null. No forward verdict changed in either re-run. This closes A2's finding 9: the one marginal difference A2 saw, and a second one, appear on the registered seeds and are seed noise. Artifacts: `demo_watch_selection_null.csv`, `demo_watch_selection_null_deep.csv`, `demo_vol_regime_null.csv`.

6. **CONFIRMED — The WATCH page's threshold is unstable at its 100 seeds.** Over ten disjoint blocks of 100 seeds, the 95th percentile of the best win rate ranges 0.606 to 0.692 on ger40fut forward and 0.591 to 0.677 on us30fut forward; the published values (0.692 and 0.591) are the highest and the lowest of the ten blocks. At 1,000 seeds they are 0.636 ± 0.007 and 0.643 ± 0.009. At 100 seeds, 18 of 693 measurable cells change a beats-the-null flag between constructions A and B, which the 1,000-seed run shows do not differ. This is about draw count, not counting; it belongs with A3. Artifacts: `demo_watch_selection_null_deep.csv`, `demo_watch_selection_null_flips.csv`.

7. **CONFIRMED — Rows clear a 45 floor where sessions cannot clear 20.** All 56 backtest arm × leg cells have fewer than 20 distinct sessions (0 to 18); 29 hold at least 45 distinct paths. Forward, the R-NEXIT trio averages 312 rows per leg-day. Artifacts: the four `recount_*.csv`, `summary.json` (`arm_leg_cells_vs_floors`).

8. **CONFIRMED (minor) — Two keys are in use.** `last_hour_cut` keys on (open, close, direction) and keeps the first row's points; every other reader keys on (open, direction, points). They differ on four rows, all R-NEXIT. Artifact: `recount_NEXIT.csv` (`paths_k1` against `paths_k2`).

9. **CONFIRMED (minor) — In R-NEXIT-EARLY and R-NEXIT-FULL one entry can carry two outcomes**, depending on which sentence fired: 292 arm × leg × entry groups. Register 113 counts them as distinct paths. Artifact: `summary.json` (`same_arm_same_entry_different_points`), `recount_NEXIT.csv` (`paths_k1` against `entries`).

10. **PLAUSIBLE — The five other row-level nulls (`journal_survey`, `capture_study` ×2, `underwater_census`, `trade_forensics`) are too narrow by the same mechanism as finding 3.** Inputs measured: R-NOTRAIL has 10,436 rows on 9,496 paths (9.0% duplicates inside leg × session, 7.6% inside sentence-family × session, `demo_base_arm_strata.csv`); 145,213 of 259,452 rows (56%) have the identical path under another variant of the same sentence; 72,113 rows (28%) have their path in another sentence's stratum of the same arm (`summary.json`). The nulls themselves were not re-run. *Verify:* re-run each with co-fired groups travelling together and compare thresholds and clears.

11. **PLAUSIBLE — `per_market_watch.census_selection_null` and `narrative_survey.survey_nulls` shuffle labels over fires**, and fires of different signals on one bar and direction share one outcome. Not measured; their inputs are census fires, not journal rows. *Verify:* count same-bar same-direction fires across signals in `bar_persistence_fires.csv` and repeat the section 5.1 comparison.

12. **PLAUSIBLE, for A1 — about 29% of R-NEXIT-EARLY and 27% of R-NEXIT-FULL rows close in the minute they open** (`open_ts` = `close_ts`; 16,274 and 16,716 rows in a console check, not fixtured). *Verify:* A1 to confirm the count and state what fill a zero-minute trade receives.

## 7. Limits

- **Tape.** Journal through 2026-12-24. Spent sealed spans are ordinary tape, as in the journal. The December roll contamination on tape past 2026-12-16 (Order 01 Found) is not removed.
- **Fires are rebuilt from the journal**, not taken from the engine. A fire that no next-open arm traded is invisible. R-NEXIT-EARLY and R-NEXIT-FULL take every S0-H1 entry any other arm takes, so little should be hidden, but that is not proved. `reports/fires.csv` is a different fire stream (396 S0-H1 fires not in the journal, 6 journal entries not in it) and was not used.
- **A session is leg × UTC date of the entry**, the status page's definition. It is not an exchange session; a leg's overnight trading splits across two UTC dates.
- **Construction B and TOGETHER are mine**, built to isolate one effect. Neither is registered and neither is proposed as the fix; A3 owns the null constructions.
- **The split-width run uses its own random stream** and leaves out the `held:high` tag. The page's own stream is reproduced separately in `demo_event_clock_luck.json`.
- **The register-130 re-run depends on A2's row fixture** (`review/A_fixtures/A2/a2_rows.csv.gz`, hash in `summary.json`). The script skips that step if the fixture is absent or does not match the journal.
- **Not re-run:** the zone census on real data, the row review's two nulls, `journal_survey`, `capture_study`, `underwater_census`, `trade_forensics`. Not examined: the B-RANDOM books and member bands (A3).
- **Within-cell session counts** (arm × leg × session × slot) are not computed; the floors are read at arm × leg.
- **The working tree moved during the work.** The head went from `10ed328` to `f615f76` and other briefs' files appeared. The final run was on a clean tree at `f615f76`; the null inventory is read from that commit. `reports/lab/journal_reads.json` was not touched (the script never opens the journal through `open_journal`).

## 8. Re-run

```
venv/bin/python tools/audit/a5_counting.py                 # everything, about 9 minutes, one process
venv/bin/python tools/audit/a5_counting.py --deep-seeds 0  # skip the 1,000-seed WATCH comparison, about 1.5 minutes
venv/bin/python tools/audit/a5_counting.py --no-null       # recount fixtures only, about 15 seconds
```

Deterministic. Writes only under `review/A_fixtures/A5/`; `MANIFEST.json` carries the sha256 of the inputs, of the code read, and of every output.
