# Backlog Status — every idea, exactly one status

**Register 45 (2026-08-20): "is everything moving?" is a glance at this
table.** Register-current-through: 163 (freshness-checked by the weekly
campaign, register 55). Statuses: `testable-now` (a weekly artifact measures it) ·
`awaiting-ratification-of-X` (operator word unblocks) · `awaiting-build-Y`
(a named build unblocks) · `awaiting-decision-Z` (operator decision, not a
ratification). Hand-maintained; the register entries cited are
authoritative.

## Operator queue

**The one home of "what is waiting on the operator" (register 139).**
`reports/DASHBOARD.md` generates its "Awaiting operator decisions" block
from this table — add a row when a decision is raised, delete it in the
commit that records the decision. kind: RULING (a sitting verdict) ·
DECISION (operator's call) · SENTENCE (operator's pen) · SIGN-OFF ·
CHECK (an operator-side verification).

| kind | item | what is owed | raised |
|---|---|---|---|
| SENTENCE | Per-market candidate pool (three slots) | Mechanism sentences for R-NEXIT-EARLY × open-window (ger40, nas100), us30fut × open-window, ger40fut S0-H19 reach; the us30 London scalp twins crossed the 45-row track floor with slots still empty. Note: on native slots (register 140) the pool's R-NEXIT-EARLY × open-window row has LOST its founding open15 glint — decide whether the row stays in the pool before writing its sentence. | register 105 item 4; register 138 (b3) |
| DECISION | December sealed read — row review | The window is SPENT AND READ (registers 155, 156). The read package is reports/sealed/sealed_read_2026_12.md; the rows are reports/sitting/sealed_2026_12_rows.csv (re-exported 2026-12-24: every row carries the fields its verdict reads). The row-review data the operator ordered is laid out in reports/sitting/dec_review_item3.md (R-OP2 gap in points and in ATR units), dec_review_item6.md (the track cells' tail-carry, weekly P&L, losers) and dec_review_items_2_4.md (slice rows per cell, daily net, exit mix, member band), each with its row file. NOTHING ENACTS: the sitting's rulings follow in a later order. | register 155; register 156 |
| RULING | s9 scenario | The one-line ruling owed since 2026-08-31. | register 127 |
| DECISION | H11 node-stall grading mode | The register-46 sub-question, open since 2026-08-20. | register 46 |
| CHECK | Thin-tape probe | One evening (~50 min); the post-close regime is unmeasured. Runbook ready. | register 40 amendments |
| CHECK | Broker verifications | Leverage, maintenance, minis — the account lens runs on unverified defaults. | register 83 |
| DECISION | After clause 3 | H17–H19 are tagged EXPIRED, measurement only: the rows keep emitting and the journal does not change (register 155, flag b). No successor principle is named; the Regime Program (docs/REGIME_PROGRAM_R0.md, to follow) is the pending proposal. | register 152; register 154; register 155 |
| DECISION | Stop fills on release minutes | The journal fills a stop at its level inside a one-minute bar that travelled 5–7 ATR. Two side columns ride beside the registered fill on High-release stop minutes: `stop_fill_barclose` (the stop bar's close; renamed from `stop_fill_pessimistic` — it is not uniformly pessimistic) and `stop_fill_worst` (the bar's adverse extreme), a bracket [level, extreme]. reports/scoreboard/stop_fill.md prints both per arm × leg: forward, bar close +3,582.9 and worst extreme −21,921.0 on 604 affected trades; the close lies inside the bracket on 275 of them and is kinder than the level on 329. The registered fill is unchanged — the next sitting rules on the fill model. | register 154; register 155; register 156 |
| DECISION | R-NOSTOP | Named in the register-154 note as the pre-registered arm the Q-FUND whole-arm table motivates (that table is post hoc, unregistered, not citable). To follow by operator registration; nothing is built. | register 154 note |

## Hypotheses

| idea | status |
|---|---|
| H1, H2, H3, H4, H7 (+dual), H8, H9, H10 signal rows | testable-now (weekly scoreboard; labels = open recommendations) |
| H5, H6, H11, H12 | testable-now (ratified 2026-08-20, register 46; all twelve entries signal-live) |
| H11 node-stall clause | awaiting-decision-grading-mode (register 46 sub-question) |
| H13 value-area reclaim | testable-now (S0-H13 live 08-20; expected-rare, accruing) |
| H14 counter-trend absorption, H15 sweep-reclaim (params RATIFIED 2026-08-22, register 57 — the stale "flagged" parenthetical trued at register 139), H16 intraday momentum | testable-now (minted 08-22; rows open next run) |
| H20 breakout companion (wide-bar close-through of a session extreme) | MINTED 2026-08-31 (register 117: H6's vocabulary verbatim, zero new constants; conditioned row on the wide-bar class; rows open next run; S1-H20 level-quality clause parked with the mint; recipe-geometry note — stop at the broken level — noted, not enacted) |
| S1-H11 node-stall (SUPPRESSION grading) | testable-now (negative lift = the claim winning) |
| R2 refinement experiment | VERDICT READ 2026-08-23 (register 70): refinement = PER-FAMILY design choice — worsens climax/trend, improves rejection/absorption; future recipes cite refined/unrefined |
| composites (H14+) | SUPERSEDED (register 126 reconciliation): H17–H19 were minted via the narrative survey (register 76); the co-fire route to composites is retired — the weekly cofire artifact remains the pair-lift instrument, mint-on-lift |
| candidate docket | **CLEARED at the 2026-08-22 sitting (register 56)**: H14/H15/H16 minted; S1-H11 suppression ratified; R2 design commissioned (run on approval); modifier-reframe + ND/NS-recall routed; rung-consensus + 1M-H5 + drift-inversion parked with reasons; gated items unchanged; new ideas queue for the next sitting |
| ORB, EMA levels | examined-and-PARKED (register 51, reasons recorded; revisitable by re-registration) |
| Q1-H1 (GEN), Q1-H7 (GEO) | testable-now (accruing; graded at ≥30 post-validation forward episodes per instrument) |
| Q1-H11, Q2-H9 (matrix-cell promotions) | testable-now (register 58; clocks on the dashboard) |
| Q1-H6 | GRADED: PARTIAL (YES 08-27 amended same day, register 93 — at-chance, not below-chance; practical claim holds, mechanism claim does not; composite HOLD; bases-confirm rule registered) |
| Q2-H6 | GRADED: YES (register 92) — CHAIN COMPLETE: R-SCALP-H6 (v0) REGISTERED with two counted arms (register 94, all gates ratified); runs in the journal from the next Part C; v1 tighter stop deferred, derivation-required |
| Q3-H6 (away reach) | GRADED: YES x3 (register 99, rows-confirm on the current emission: ger40 35.8 / nas100 29.0 / us30 41.9 net vs range maxes 18.7 / 19.2 / 16.7); register 94's evidence base amended to four-instrument; scalp away rows carry claim status; ger40 S0-H19 glint WATCH-only |
| August-vs-July regime observations | sealed-window docket (register 93: the wide-bar class's London initiation chance collapsed ~41% -> 7.0%; the September window arbitrates; no mint) |
| H6 refinement program (counted family) | PRE-REGISTERED + BUILT 2026-08-28 (register 100: co-fire context census with 3-of-4 discriminator, veto counterfactuals, time-cap derivation; v0 untouched; survivors -> ratification -> v1 arms; weekly Part C) |
| circuit-breaker counterfactual (scalp thread) | PRE-REGISTERED + BUILT 2026-08-28 (register 102: halt-after-k-stops / N-losers in strict fill order on the scalp arms' rows, member floors under identical rules; exposure control not harvest timing; survivors propose as v1 arm components) |
| scalp risk-grid v1 (stop + cooldown ladders) | PRE-REGISTERED + BUILT 2026-08-29 (register 103: the arms' own fires re-simulated under tighter stops with the reacher-MAE curve; cooldown ladder with the mechanism cut; member floors under identical rules; survivors propose jointly with the register-101 derivation; weekly Part C) |
| event-clock census (news + auction windows) | PRE-REGISTERED + BUILT 2026-08-29 (register 104: currency-tagged news windows with the coverage/verified-empty rule, auction-slot windows, mechanisms separated; ex-ante pause candidates via the front door; weekly Part C) |
| macro-calendar merge gate | AUTOMATIC 2026-11-15 (register 141, amending register 104 part 3: High USD/GBP staged rows merge themselves with a dated log entry; the sync fetches, merges, then gates — failing only on unmerged High USD/GBP rows or an unfetched current week; past week holes warn and the event clock excludes them until verified by hand) |
| per-market config WATCH page | PRE-REGISTERED + BUILT 2026-08-29 (register 105 item 5: per instrument × zone, best variant / session / slot by consistency statistics only, selection-null percentile + tail-carry check on every cell; a map, never a settings page; weekly Part C) |
| per-market candidate pool (R-NEXIT-EARLY × open-window ger40+nas100; us30fut × open-window; ger40fut S0-H19 reach) | awaiting-decision-mechanism-sentence (register 105 item 4: each slot EMPTY until the operator's pen; then the track's selection-aware null + own forward clock at ≥45 rows, proposed) |
| scalp TP ladder (target rungs) | PRE-REGISTERED + BUILT 2026-08-30 (register 106: the arms' own fires re-simulated at 0.75/1.0/1.5xATR targets, same haircut/stop/EOD; consistency-ranked per register 105; reach-decay curve; member bands; single-leg optima to the WATCH page per statistic with own nulls; survivors join the v1 geometry package; follow-through 2026-08-30: 0.25 rung added (spread-negative as expected), hand-off defects RULED (per-statistic optima, same-rung median nulls); no rung clears; 4 single-leg hand-offs listed) |
| per-market glints with HELD sentences (nas100fut R-NEXIT-FULL × overlap; us30fut R-ARM15 × dead) | awaiting-accrual (register 105 follow-through: sentences drafted and HELD; condition (b) unmet — and further from met at register 113's distinct-path recompute: nas100 83/87, us30 COLLAPSED to 0/0 under accrual + dedup; activate for ruling only if a future emission clears the selection-null; nothing opens) |
| R-SCOPED-BE (contingent variant) | pre-registered (register 92); gate now a PRINTED READOUT (register 107: regime-gate floors + luck budget in capture_study.md) — NOT PASSED on any leg 2026-08-30 (ranging BE@0.25 inside its member band everywhere; gap inside luck, positive on 2 of 4 legs); re-reads weekly; expiry: re-read when the ex-lockbox R-NOTRAIL base doubles from 1,847 |
| H1 harvest program | BUILT AS VARIANTS 2026-08-31 (register 128: the register-60 tickets restated — R-H1-DELAY3/DELAY10/CONFIRM/OWNCURVE/KNIFE, scoped to the founding sentence, counted, rows open at the first sealed-window campaign; the session-read ticket satisfied by standing machinery; time-exit DROPPED per register 64 unless distinguished; the harness framing retired) |

## Recipes

| idea | status |
|---|---|
| v0 four (illustrative) | testable-now (weekly, provenance-stamped); RETAINED as comparison history, no re-ratification (register 88(5)) |
| R-OP1 | testable-now (ATR TF 15M CONFIRMED 2026-08-20, register 46 — row trued at the register-126 reconciliation, a sweep-found extra) |
| R-FLIPGUARD | testable-now (forward accrual; arming values RATIFIED 2026-08-20, register 46 — row trued at the register-126 reconciliation, a sweep-found extra) |
| narrative-exit rules beyond R-FLIPGUARD | blocked by register 44 ruling (gate not passed; cherry-pick forbidden) |

## Censuses & studies

| idea | status |
|---|---|
| co-fire census | RE-READ EXECUTED 2026-08-28 (register 88 item 7: zero qualifying pairs; accrual decides); the dated artifact ARCHIVED 2026-08-31 per its binding (register 126; reports/archive/) |
| excursion profiles | testable-now (weekly; the v1 values input) |
| flip cut | archived standing reference (register 44) |
| aggregation-decay census | BUILT 2026-08-31 (register 121; weekly Part C; see the Organs table) |
| scalp location census | parked-until-next-sitting-prioritization (register 127 sweep; location-split per amendment stands) |
| T3b recipe-layer build | BUILT 2026-08-31 (register 121: T1d-exact gate + signature fallbacks; H10's enacted deprioritize on record as the input; exploratory run behind the boundary check, reports/lab/) |
| s9 scenario | parked-until-operator-ruling (register 127 sweep: one-line ruling owed) |
| decelerating-thrust divergence (docketed external) | MEASURED FIRST as the in-trade census class deceleration-against (register 95 item 1; indicator-free, registered swing legs, no new thresholds); standalone hypothesis only via front door on a census read |
| persistence-census matched blocks + census-clears routing | BUILT 2026-08-30 (register 108: n + member count + CLEARS RANGE flag in every matched block; clears measurable at n≥25 route to per_market_watch.md wearing a signal-label selection-null; ger40 forward n-check done — 4 of 7 measurable, only graded S0-H6 beats its field null; nas100 R-NOTRAIL×overlap +149.75 n=16 CONFIRMED with receipts — day-carried and path-duplicated, forward cell is the live read) |
| VARIANTS reference (docs/VARIANTS.md) | BUILT 2026-08-31 (register 116 item 2: generated each Part C run from the recipe one-home, no hand-written numbers; enforcement pin — a journal variant without a section fails the suite; linked from dashboard, glossary R- entry, the journal's header line, reading order after the glossary) |
| volatility-regime cut (atr_pctl buckets) | PRE-REGISTERED + BUILT 2026-08-31 (register 130: trailing-20-session ATR percentile, buckets <50/50-80/80-95/>=95; top-bucket degradation vs within-stratum nulls; first emission — R-OP2 CANDIDATE on 4/4 forward legs with an EMPTY mechanism slot (the ex-ante mechanism was scalp-bracket-specific), 5 glints, 10 WATCH rows; the scalp strata unmeasurable forward (n 1-2), accruing — the sealed window answers; nothing proposes; weekly Part C) |
| volatility-pause counterfactual (vol_gate) | PRE-REGISTERED + BUILT + READ 2026-08-31 (register 132: strict fill-order skip at atr_pctl>{80,95}; FIRST READ — the pause does not pay: forward scalp cells all negative, no cell beats its random-book floor (members improve more), forensic coverage 3/27 at X=95 with 10/27 in lockbox; vol_gate stays architecture-only, gate-not-clones; weekly retest under Part C; enactment bar = register-130 forward evidence, accruing) |
| conditional open-pause cut (open×vol gate) | PRE-REGISTERED + BUILT + READ 2026-09-01 (register 133: post-hoc fence stated — backtest motivating, not evidential; first read — the concentration question UNMEASURABLE (0/111 gaps, legs cluster by stratum: clock-as-proxy texture), one forward cell beats its floor (ger40 plain arm X=80, +233.9 vs 198.2) but the REF twin does not — glint-grade, nothing proposes; weekly retest; the sealed window's campaigns accrue the deciding cells) |
| atr_pctl_tod companion column (time-of-day volatility percentile) | ORDERED + BUILT + EMITTED 2026-09-01 (register 134); SLOTS MADE NATIVE 2026-11-15 (register 140 — the UTC-minute slots mixed native half-hours across clock changes; re-emitted, moved rows marked slot_relabelled) |
| time-of-day-bucket variants of the 130/132/133 machinery | RE-PARKED 2026-11-15 (register 143): parked-until-the-first-native-slot-emission-is-read-at-a-sitting — four emissions overdue on its register-134 "next emission" tag; the field it buckets on was defective until register 140, and the re-entry order is repairs-only ("no new analysis") |
| event-clock auction slots → native exchange zones | FIXED + PINNED + RE-EMITTED 2026-11-15 (register 140: LSE 08:00/16:35 London, Xetra 09:00/17:35 Berlin, NYSE 09:30/16:00 New York; Evidence Regression note lists the blast radius; cells not comparable with earlier emissions) |
| Q-BEVOL (R-BE × extreme volatility, US legs, non-overlap) | PRE-REGISTERED 2026-11-27 (register 146: discovery-tape origin fenced; graded on forward tape from 2026-12-01 at ≥30 qualifying trades per leg; weekly cell in vol_floor.md, FLAGGED post-hoc; no recipe or gate changes; docket item 8). Clause (a) AMENDED 2026-11-28 (register 147: one pooled B-RANDOM book per leg; win-rate bar = the 95th percentile over 1000 draws of the variant's own n). First clock instalment at the December read (register 155): nas100 5 of 30, us30 9 of 30 |
| December sealed-window docket | SIGNED 2026-12-22 and the window SPENT the same day (register 155; docs/sealed_docket_2026_12.md; drafted 2026-11-15, register 145). The read is in the Operator queue row "December sealed read — row review" |
| timebase incident (microsecond axes; registers 111/119/122/130/132/133) | FOUND + FIXED + PINNED 2026-09-01 (register 135: six modules converted to explicit nanosecond axes; Evidence Regression open — re-emissions and re-reads land as follow-through notes under 135) |
| repo-wide lookahead audit (truncation test + rotating behavioral pin) | PRE-REGISTERED 2026-09-01 (register 136: anchors and sample sizes fixed seed 136 before computing; standing pin tests/test_lookahead_truncation.py rotates weekly; findings land as the follow-through note) |
| minimum-volatility gate counterfactual (pooled/tod/joint, inverted predicate) | PRE-REGISTERED + BUILT 2026-09-07 (register 137: operator pivot discovery 2026-09-05; motivating-not-evidential fence; B-RANDOM floors decisive; vol_gate(min=X) composes per the register-132 ruling; weekly under Part C) |
| September window spend (unseal-by-ruling; sitting read package) | RULED + MECHANIZED 2026-09-19 (register 138: policy-not-defect stated, notice language corrected, SPENT_SEALED ledger live, docket pre-stated; package lands as follow-through under rows-confirm) |
| R-OP2 × vol>=95 mechanism sentence | WATCH — the sitting of 2026-12-21 (register 152) left the mechanism slot EMPTY and minted no sentence; the candidate stays on the ≥ 6-emission native clock (2 of 6, register 148). History: register 130 (the candidate as measured); register 138 b5 (3 of 4 legs on sealed tape). The register-135 line "uk100fut R-OP2 backtest clears" is withdrawn |
| Q-FUND (disaster stop as a fraction of a fixed fund) | CLOSED AS A FINDING 2026-12-22 (registers 153, 154): Stage 1 census emitted; Stage 2 replayed for the one eligible cell, descriptive only — the 12 exceedances are release-minute bars the registered stop had already closed, and the wider stop doubles the loss on the 5 it still trades. Re-opens only on a successor registered by the operator |
| distinct-path counting (WATCH / INSIGHTS / v3 journal cells) | ACCEPTED + BUILT 2026-08-30; interpretation RATIFIED AS IMPLEMENTED 2026-08-30 (register 116 item 1: dedup governs all statistics, raw-row alternative declined) (register 113, resolving the register-108 proposal: co-fired identical paths count once for every consistency statistic; n prints as rows (distinct); selection-nulls recomputed — beats-null cells 39→35 win / 47→40 median; the nas100 founding case n 16 (14), median +136.25, still clears) |
| arrival anatomy (v3-zone addendum) | PRE-REGISTERED + BUILT 2026-08-30 (register 114: in-zone vs session-standardized base — volume/loud, spread/quadrant mix, leg velocity, TEST/ND/NS/climax rates, phase flips; two-sided permutation nulls; ≥3-of-4-leg claims; first emission ZERO claims, 16 single-leg findings resting on 1–2 zones per leg — episodes, not zone law; zones/days honesty columns; weekly with v3) |
| zone census v3 (departure bases, D1/H4) | PRE-REGISTERED + BUILT 2026-08-30 (register 111: NEW definition + source, not a v2 rerun — base = ≥swing_k bars inside 1×ATR, impulsive departure {1.5,3}×ATR, zone = the base's range, full trade-through invalidation; scarcity check stated: D1 ~5–15 active/leg, hundreds = definition FAILED and the census says so; register-105 consistency statistics + selection-null on journal cells; mint-on-lift only; weekly Part C) |
| H4 key-zone conditioner census | PARKED 2026-08-28 (register 97): the v2 ladder stands as the STANDING NULL, accruing weekly under Part C; no further rungs (window-relative touch variant explicitly not taken); the source idea measured-and-unsupported at every reading of 'significant and recent'; revisitable only by re-registration on new evidence |

## Organs (register 16; one at a time — the one-at-a-time rule spent by the 2026-08-31 session order, which built three in one dated order)

| idea | status |
|---|---|
| #1 volume profile (re-ranked first) | BUILT 2026-08-20; proposals RATIFIED (register 46); engine field emission awaiting-decision-if-needed |
| #4 cumulative signed volume | BUILT 2026-08-31 (register 119: sv15 + sv_sess fields; matrix sv dim; anatomy (a)/(b) metrics; H12's named sign source — its re-registration stays a future operator proposal) |
| #5 dwell-time at levels | BUILT 2026-08-31 (register 120: per level-touch episode over session extremes / h11 nodes / v3 zones; H12's visit definition + anatomy (e) + location family) |
| #2 regime/efficiency half | BUILT 2026-08-31 (register 122: eff15 + eff_sess; the capture study's efficiency-at-entry second lens; the deceleration class remains the built half) |
| cross-asset stress organ (NEW) | PRE-REGISTERED + BUILT 2026-08-31 (register 123: calm/mixed/stressed per day from gold/eurusd/us500 PRICES — register-40 park acknowledged, volume untouched; matrix dim + scalp split with day-state permutation luck; conditioning only, never sizing) |
| T3b + aggregation-decay census | BUILT 2026-08-31 (register 121: T3b as pre-sketched — T1d-exact gate, signature fallbacks specified at prereg, runs post-commit behind the boundary check; the decay census weekly under Part C — cascade arrival vs the k-lag floor, per-event rv survival from the rung FeatureEngines; H9's instrument) |
| #2 velocity/efficiency | SUPERSEDED by the row "#2 regime/efficiency half" above (BUILT 2026-08-31, register 122). History: register 115 recorded the organ as half-built; the register-95 deceleration class is the other half |
| #3 coil | disposition registered 2026-08-30 (register 115): eventual, params ratified as flagged (register 88). #4 and #5 were BUILT 2026-08-31 (registers 119, 120 — rows above). Queue page archived (reports/archive/sense_organ_queue.md) |
| #6 order-flow delta | unreachable (data ceiling, recorded) |

## Infrastructure & evenings

| idea | status |
|---|---|
| live loops (narrate, paper) | STOPPED 2026-08-27 ~12:34Z (register 142). frozen_v1 paper is RETIRED, end = the 2026-08-27 stop (operator ruling 2026-11-28, register 150); the journal carries its baseline function. Narrate is not restarted; no decision is pending on it |
| daily calendar fetch | LIVE since 2026-12-21 (register 152): launchd agent `local.vc-tx.calendar-daily`, 07:05 local, runs scripts/calendar_daily.sh (fetch + automatic merge; no gate). Log: logs/calendar/. Remove with scripts/install_calendar_schedule.sh --remove |
| journal door + campaign order | BUILT 2026-12-22 (register 154): every journal reader records the content hash it read (backtest/journal_io.py); the campaign asserts all saw the final hash; the trade layer runs before the five formerly lagged readers. Emission clocks count new tape only (rule 1). RE-KEYED 2026-12-23 (register 156): the clock's tape stamp is a hash of the session dates in the inputs, not the journal's last open day; the post-spend emission counts; all families read 3 of 6 |
| uk100sep26 dated contract | ARCHIVED 2026-11-15 (register 144: scenario A — the id went quiet at expiry, last bar 2026-09-17 20:00Z; collector tripwire drops any later bar). Confirmed silent again 2026-12-24; tripwire kept (register 156) |
| March 2027 outrights (uk100mar27 72816, ger40mar27 72814, nas100mar27 72804, us30mar27 72802) | REGISTERED + SYNCED 2026-12-24 (register 156): ids from the operator's market list; contract-specific (scenario A confirmed, Sep 72516 → Mar 72816); every timeframe and side on file from each contract's first bar, 2026-12-14; roll-verification series only — the engine does not read them; they ride the daily sync across the March roll |
| feed page cap (collector) | FOUND + FIXED 2026-12-24 (register 156): the charts feed now returns 5,000 bars per response (10,000 on 2026-12-20); the collector's short-page stop rule keyed on 10,000 and would have stopped after one page. The cap is now observed, not assumed. No bars lost. Response-shape PINS are not built — they are item (i) of the queued Feed resilience order |
| Feed resilience (the NEXT order) | QUEUED 2026-12-23 by operator order, NOT STARTED (register 156): (i) response-shape pins on the finsa endpoint, failing the sync on any change; (ii) a second adapter behind the same collector port for the platform API — session token supplied by the operator outside the repo, hard failure on expiry, no scripted login; (iii) daily reconciliation of both routes on the trailing week, divergence or failure = alarm; (iv) route switch by config, finsa primary. Then tick-capture Phase 0 from the operator's live-chart HAR per docs/tickd_requirements_spec.md (that file is NOT in the repository yet), with browser-extension capture named as a candidate live adapter — SUPERSEDED IN PART 2026-12-27 (register 158): item (i), the response-shape pins, is BUILT as Programme Plan D0.3; items (ii)–(iv) are the plan's D4 and tick-capture Phase 0 is its D5, both NOT STARTED |
| feed pins (Programme Plan D0.1, D0.3) | BUILT 2026-12-27 (register 158): scripts/feed_pins.py inside collect.py sync. Shape pins — payload keys, 6 fields per row, timestamp and numeric parse, page size 5,000 — halt the sync with exit 2, nothing merged (tests/test_feed_pins.py, ten malformed fixtures). Completeness pin — 1M rows per slug × native cash session × side against expected minutes, printed on every sync; a shortfall with no recorded cause in data/_completeness_causes.json exits 1. State: the 2026-12-27 back-fill added no row; every shortfall in the store is recorded per day (DATA.md, Feed pins) |
| December 2026 roll (Programme Plan D0.2) | FOUND 2026-12-27, NOT MASKED: all four rolling futures hopped to the March contract on 2026-12-16 (uk100fut and ger40fut at 21:30Z, nas100fut and us30fut at 23:00Z; steps +21.0 / +204.2 / +262.8 / +371.3 points). Detector scripts/roll_detect.py (constants PROVISIONAL; uk100fut not detectable by basis, settled by the outright). The journal holds 128 trades open across the hop, +12,624.1 points of step in their P&L. An A4 finding by the plan's rule — the roll mask at load (D2) goes on the A8 fix list; nothing is fixed or re-emitted. Evidence: DATA.md, The December 2026 roll |
| detached campaign runs (Programme Plan B-0.i) | BUILT 2026-12-28 (register 159): backtest/run.py — a run is a git worktree under runs/<id>/; manifest of every input; production refuses a dirty tree; clean exit = modules exit 0 and pins pass; promotion by renaming the reports/current symlink; FAILED marker and MISSED on failure; pid-file lock; one-deep queue. `python -m backtest.run start` · `status` · `adopt <id>` |
| dev slice (Programme Plan B-0.ii) | BUILT 2026-12-28 (register 159): config.dev_slice + engine/dev_slice.py — us30fut, tape from 2026-07-13, scored 2026-09-01 to 09-14, 5 B-RANDOM seeds, 10 null seeds, half the cores; outputs under runs/dev/<id>/ with `grade: DEV` on every file; INSIGHTS, the dashboard, the status step and the register test refuse DEV files. `python -m backtest.run dev` |
| checkpoints (Programme Plan B-0.iii) | BUILT 2026-12-28 (register 159): per-module completion markers keyed on hash(inputs, config, source tree, environment lock); any source change invalidates every checkpoint; `--force-full` ignores them; `python -m backtest.run parity A B` compares two runs. Graph-coarsened keys are a later item |
| artifact graph + fixture pack (Programme Plan A0) | BUILT 2026-12-28 (register 159): docs/ARTIFACT_GRAPH.yaml (module → inputs → outputs → register entries) checked on every run from file-open traces; rule 2(iv) foreign-read pin; tests/fixtures/A0/ (604 forward stop trades with their stop bars; one B-RANDOM book; one leg-week row export; the conditioning-matrix row file) |
| ideas file + status step (Programme Plan C.1) | BUILT 2026-12-28 (register 159): status/ideas.yaml, one record per idea, hand-seeded once; backtest/status_step.py fails the campaign when an idea has no record. The status page (C.2–C.4) is NOT STARTED |
| last-hour cut (Order 01 item 6) | BUILT 2026-12-28, read-only, NOT REGISTERED: reports/sitting/last_hour_cut.md — final 60 minutes of the native cash session against the rest, per journal arm × leg. The R1 day-type split waits for R1 |
| tick capture | BACKLOGGED 2026-12-23 (register 157: was BLOCKED-PENDING-CONSENT; Trade Nation's consent is recorded under docs/consent/ — VERBAL, by telephone, 2026-12-20; no written copy exists: corrected 2026-12-27, register 158). The consent gate is gone; the build gate stands — Phase 0 follows the Feed resilience order. Hurst and 3b lead-lag stay PARKED on that build (EXPLORATION_PROGRAM §10b) |
| item 22 session-JSONL | parked-until-operator-restart-window (register 126/127: plain awaiting-build reworded — the behind-the-organ-start framing was stale; a live-loop restart is operator-supervised) |
| scoreboard live attachment + calendar/suspension fixes | DEPLOYED 2026-08-19 12:38Z restart (attachment itself rides item 22's restart) |
| thin-tape probe | awaiting-decision-evening (standalone ~50 min; runbook ready; in the Operator queue) |
| validation evenings | ALL DONE (register 40 amendments: nas100 08-25, ger40 08-26, us30 08-26 — EXPANSION COMPLETE, every pair canonical; provisional set empty) |
| Part C weekly forward studies | ADOPTED (register 55); runs in the weekly campaign |
| stop-width ladder + SIGNAL_POINTS page | BUILT 2026-08-22 (register 59; instrumentation) |
| baseline pseudo-signals (B-TREND/B-RANDOM/B-ALWAYS-LONG) | BUILT 2026-08-22; ENSEMBLE-UPGRADED same day (register 60/61: 20 seeds / 20 phase-offsets, floor = distribution); cadence + skew rule RATIFIED AS FLAGGED 2026-08-31 (register 126: 60-bar cadence, 0.8 long-share) |
| GLOSSARY + enforcement test | BUILT 2026-08-22 (register 60; reading-order item 3 since register 109 inserted INSIGHTS) |
| bar-persistence census (scalp viability) | BUILT 2026-08-22; EXTENDED with expectancy curve + quadrant rows + bar+1 scalp screen (registers 63/64/68; weekly under Part C) |
| quadrant dimension (effort×result 2×2) | BUILT 2026-08-23 (register 66; rides the weekly matrix; narrow-loud has no family — mint follows lift) |
| seam & gap census | BUILT 2026-08-23 (register 67; weekly Part C; gap-fill folk strategy NOT registered — mint-on-lift) |
| sequel census (two-anchor) | PILOT (prereg_sequel_census; cited in the register as "register 71", an entry number that was never written — see the Found table) — superseded by the narrative survey (register 73); artifact retained as the pilot record |
| narrative survey (the sentence space) | BUILT 2026-08-23; AMENDED same day with the consistency statistic (register 73 + amendment: extremity + consistency side by side, either route mints with a mechanism; focal cell S0-H1×absorption; weekly Part C) |
| H17/H18/H19 composite sentences | MINTED 2026-08-24 (register 76; front door from the consistency families; rows open next run; H19 = suppression/fade and says so) |
| narrative trade layer (trades.csv + weekly_summary.csv + management_grades.csv) | BUILT 2026-08-24; REWORKED same day (registers 76/77: rule-5 fill fix, 4-variant ladder, mandatory baseline control, re-fire dedup) |
| management ladder v2 + narrative exits (7 variants) | GRADING (registers 77/80/81/82; ARM15 concentration field-significant; R-NEXIT-SENT vs R-NEXIT-FULL = the atoms-vs-sentences exit-layer test; EARLY/FULL relabeled atomic controls) |
| journal field survey | BUILT 2026-08-25 (register 80; concentration null + session floors; survivors listed, not minted; weekly Part C) |
| Q1-H19 (S0-H19 x R-ARM15 x London) | GRADED: NO (the sitting 2026-08-28, register 88 — the register's first grade; fwd London pooled -16.84 median n=38; row accrues unchanged) |
| Q2-H11 (ger40fut S0-H11 x R-NEXIT-EARLY x London) | testable-now (register 88; >=30 further fwd London trades from mint; clock on the dashboard; mechanism REWORDED by operator ruling, register 89 — prediction/clock/conditions unchanged) |
| capture study (protection ladder x tape-character) | testable-now (register 88 item 4; weekly under Part C; scoped policies expected, front-door outcomes only) |
| account mode (bankroll lens) | Restructured 2026-08-27 (register 86: per-strategy isolated accounts, reports/account_curves/ + _LEADERBOARD.csv, blended stream retired/archived; curves born ex-lockbox per register 85; NEVER evidence; leverage/maintenance/minis still flagged operator-unverified) |
| weekly runbook | WRITTEN 2026-08-25 (register 81; docs/runbook_weekly.md) |
| in-trade narrative census | BUILT 2026-08-24 (register 78; measurement before machinery; flip trade needs both legs) |
| exit-and-reverse grammar capability | CAPABILITY ONLY (register 78; pinned); parked-until-in-trade-census-flip-legs-read-at-a-sitting (register 127 sweep) |
| pyramiding counterfactual | PRE-REGISTERED 2026-08-24 (register 79); parked-until-next-sitting-prioritization (register 127 sweep: its stated gate — the in-trade census reads — is MET; the park is a priority choice, dated) |
| H15 sweep-zone entry variant | PARKED (register 79; mechanism quote in the register doc; no build until H15's record justifies) |
| MTF pullback question (fade family, H14 first) | testable-now (register 79; rides the weekly matrix; front door on lift) |
| regime overlay (hold-to-EOD on trending days) | DOCKETED future pre-registration (register 77; not built) |
| portfolio heat / sizing | OPEN DESIGN ITEM (register 77; no ad-hoc sizing) |
| instrument exclusion (spread burden) | OPEN RECOMMENDATION to operator (register 77; home 0.111xATR flagged; never auto-applied) |
| narrative doctrine | CLAUSE 3 FIRED at the sitting of 2026-12-21 (register 152): the thesis stands falsified as tested, through the H17–H19 composites on the named arbiter window (register 138 b1; untouched by the slot defect, register 148). The narrative instruments keep running as measurement; the front door stays open with no presumption. History: registered 2026-08-23 (register 69); stress note 2026-08-30 (register 110). Open: the Operator queue row "After clause 3" |
| held-through-event enrichment | BUILT 2026-08-31 (register 124: spans_high_event in trades_enriched + the event clock's held:high cut; span coverage rule; luck-priced) |
| COT positioning source | PARKED 2026-08-31 (register 125: weekly CFTC as a future fetcher on the calendar-fetcher precedent; weekly cadence + 3-day lag + index proxies limit relevance; revisit post-window) |
| dealer gamma / prime-broker data | DROPPED 2026-08-31 (register 125: unobtainable; stated so nobody rediscovers it) |
| sizing layer | PARKED 2026-08-31 (register 125, FIRST RECORDED: no sizing machinery exists — the stress organ's de-risking response and every position-size idea wait on a designed layer; register 77's portfolio-heat item is the open design slot) |
| weekly INSIGHTS ledger | PRE-REGISTERED + BUILT 2026-08-30 (register 109: reports/INSIGHTS.md every Part C run — cells clearing any null, WATCH/glints with age-in-weeks, bench with gate status, parked standing-nulls, DELTA crossed/aged/died; index only, nothing gains status by appearing; reading order DASHBOARD → INSIGHTS → SIGNAL_POINTS → trades_enriched; state in lab/insights_ledger.jsonl) |
| scalp thread | OPENED 2026-08-23 (register 64): candidate list = census cells clearing spread + floor range + forward accrual only; first question Q2-H6; no recipe without a YES; IF YES the recipe is TARGET-BASED (64 amendment — time-exit ruled out by the expectancy curve) |
| Observer Cockpit | free-to-interleave (no queue position) |
| Rust perimeter port | post-round-1 option (registered, dormant) |

## Found — recorded under Programme Plan rule 2, not acted on (register 158)

Unordered findings from Order 01 on. Each is recorded here and in its landing report; none is fixed unless it blocks an ordered item's Done-when test or meets a DATA-INTEGRITY test.

| found | finding | state |
|---|---|---|
| 2026-12-27 | The December roll is unmasked in the journal and in every futures-side base spanning 2026-12-16 (see the Infrastructure row above) | A4 finding by rule; for the A8 fix list |
| 2026-12-27 | The collector prints FAILED and carries on when a feed fetch raises (network error, timeout); the sync still exits 0. The completeness pin now catches the missing rows on the minute feed; the quarter, hour and day feeds have no such pin | recorded |
| 2026-12-27 | The clean store moved on 2026-12-26 (operator's sync, commit 5dba0a0: 1M tape through 2026-12-24) while every report under reports/ is still the campaign of 2026-12-24 on tape through 2026-12-18. Nothing was re-emitted | recorded; the next campaign reads the new tape |
| 2026-12-27 | docs/PROGRAMME_PLAN.md's header reads v0.4 (2026-12-25) with Appendices 1–2; Order 01 and register 158 call it v0.5 | the operator's or reviewer's to change |
| 2026-12-27 | The plan's operator calendar and D1 ask for the provider's verbatim consent text in docs/consent/; the operator's order of the same day says the consent was verbal and no written copy exists | needs a plan appendix; D5's gate cannot be met as written |
| 2026-12-28 | docs/EXPLORATION_PROGRAM.md v2.8, as placed, still reads "tick capture (Trade Nation consent pending)" on the Hurst route (§10b); register 157 removed that gate on 2026-12-24 and v2.8 replaced the file that carried the edit | the operator's or reviewer's to restore; the register stands |
| 2026-12-28 | backtest/vol_floor.py reads nas100fut on a us30fut dev run: its Q-BEVOL legs are written in the module, not taken from the leg list | recorded; dev-slice output only |
| 2026-12-28 | Three dev-slice limits: module 0 and forward_migration are home-leg (uk100fut) by construction and are skipped on a dev run; the report, dashboard and parameter registry are not produced; the scored span is enforced through the sealed mask, so a reader that ignores that mask would score the whole tape (none was seen to: the dev journal opens 2026-09-01 to 09-14 only) | recorded |
| 2026-12-28 | The register's main series has no entry 71 (70 is followed by 72). It is cited as the sequel census's entry by register entries 69, 72, 73 and 79, by docs/parameter_registry.md, by this backlog's sequel-census row and by docs/EXPLORATION_PROGRAM.md (sections 3a, 8 and 12.1) | recorded; D1 citation check 2026-12-30. Whether an entry 71 is written retrospectively is the operator's |
| 2026-12-28 | reports/scoreboard/insights.json and reports/lab/insights_ledger.jsonl are written in an order that changes from run to run (set iteration): two runs on the same tree and tape hold the same entries but different bytes. Found by the dev-slice parity check, which compares after canonical sort | recorded; an RNG-free ordering fix belongs with B-A's parity harness |
| 2026-12-28 | Next gates and holders on the 146 backlog-derived records of status/ideas.yaml were read off the backlog's status text, and nine group assignments were judgement calls (marked `group_ambiguous`) | for the operator and reviewer to correct in the file |
| 2026-12-29 | Production-scale weekly parity FAILS on stamps, not statistics (register 159, second follow-through note): forced full run `20261228T214114Z-40758b0` against promoted `20261228T214002Z-40758b0` — 84 of 129 artifacts differ; 80 only in the printed engine commit (the checkpoint key excludes files such as docs/ARTIFACT_GRAPH.yaml, so a restored artifact prints the commit that computed it); the rest in wall-clock dates (dashboard time; INSIGHTS emission date and ages). Journal and fires byte-identical. Not fixed: plan rule 4 puts timestamps inside parity. For B-A (the first frozen fixture meets both causes) | — |
| 2026-12-28 | The journal file nears the host's size limit: reports/trades_enriched.csv is 86.7 MB at push (host warns above 50 MB, refuses above 100 MB) and grows weekly. Not fixed | — |
| 2026-12-29 | RESOLVED by ruling (register 160, Order 02 item 0.f/0.g): production weekly parity now compares content with provenance beside it — the two runs of 2026-12-28 PASS, 129 artifacts, 0 differ; the INSIGHTS first-seen map sorts before writing; emissions are dated by tape cutoff | resolved |
| 2026-12-29 | RESOLVED by ruling (register 160, Order 02 item 0.h): the journal is committed as parquet (4.8 MB + 10.1 MB); the CSVs are untracked | resolved |
| 2026-12-29 | RESOLVED by order (register 160, Order 02 item 0.e, D0.4): a fetch failure on any feed fails the sync with exit 3 | resolved |
| 2026-12-30 | Thirty-seven tracked files are READ by a campaign module, are not campaign outputs, and are outside the checkpoint key: docs/backlog_status.md, docs/hypothesis_register.md and ONBOARDING.md (the closing step; the dashboard is generated from the backlog), reports/archive/** (27), reports/paper/** (3), reports/lab/trial_log.jsonl, reports/scoreboard/location_census.json and r2_experiment.json. An edit to one does not force a recompute, so an incremental run can restore a dashboard built from the old backlog. Declared and marked `read_by_modules` in docs/ARTIFACT_GRAPH.yaml (Order 02 item 0.c); not moved into the key | recorded; not fixed |
| 2026-12-30 | The environment is defined by the venv alone: there is no requirements or lock file in the repo; the environment lock is a hash of `pip freeze`. pyarrow 27.0.0 was added for the journal parquet (register 160) | recorded; not fixed |
| 2026-12-30 | Programme Plan rule 4 and the heading of Appendix 4's parity section still read as before the ruling ("rulings pending"); the ruling is in Order 02 and register 160. The plan is the operator's and reviewer's to amend | recorded |
| 2026-12-30 | backtest/campaign.py's closing step prints its sealed-span warning from the wall clock (line 676); it prints to the log only and enters no artifact | recorded; not fixed |
| 2026-12-30 | Store verify fails on nas100mar27 after the sync of 2026-12-30: "cash session holds most volume" reads 44.2% of volume inside the declared session (13 of 14 checks pass). A roll-verification series, not traded; the other sixteen instruments pass 14 of 14 | recorded; not fixed |
| 2026-12-30 | The spread is flat inside cash hours: the close/open spread recipe (last and first five cash minutes) returns the whole-session median on every leg (uk100fut 1.3, ger40fut 1.5, nas100fut 1.8, us30fut 2.6 points), so it measures no widening at the close. Whatever a position carried over the close pays is outside cash hours; D1 §12.5's time-of-day spread table is where it will show (reports/sitting/overnight_gaps.md) | recorded; for D3's values |
| 2026-12-30 | The B-RANDOM books draw entry bars by one `choice` over the whole tape of a leg (backtest/signal_points.py), so appending a session changes every earlier random entry; every permutation null has the same dependence on array length. Predicted to fail A4's append-invariance pin; the remedy is the per-session streams of docs/B_A_DESIGN.md | PLAUSIBLE until the pin runs |
| 2026-12-30 | Forty-six backlog-derived tags in status/ideas.yaml are not named by Programme Plan C.2's state mapping (for example ADOPTED, DEPLOYED, GRADING, OPEN DESIGN ITEM); the status page reads them UNBUILT and lists them in its header | recorded; mapping is the reviewer's to extend |
| 2026-12-30 | The status page's luck budget counts only artifacts that print `measurable_cells` (event_clock, h6_refinement, per_market_watch: 1,519 cells); thirty-six scoreboard artifacts print no field size and are outside the sum | recorded |
| 2026-12-30 | DATA-INTEGRITY, rule 2 test (iii) (register 161): lockbox-span bars were in the sample of the per-leg cost constant (`_spread_median`). No number moved (the median is the same with and without them). Campaign `20261230T123854Z-b54614f` halted; minimal fix landed and pinned; NO RE-EMISSION WITHOUT AN ORDER | fixed by rule; awaiting the operator's order to re-emit |
| 2026-12-30 | DATA-INTEGRITY, rule 2 test (ii) (register 162; review/A4_anchors.md): six classes of reader field read an input closing at or after the scored unit's open — the `stress` day state, zone membership in `zone_census` v2 and v3, `vwap_band` / `vwap_signed`, `atr_entry` and the fields built on it, and the S0-H16 firing time. The truncation pin fails on four of them. Sizes are rows whose field changes; the effect on clears is not measured. Campaign stays halted | NOT fixed: each fix is a choice of definition; awaiting the operator's ruling (fix now, or A8) |
| 2026-12-30 | Order 02 item 13, blast-radius tags on Q1/Q2/Q3-H6 and the WATCH cells: NOT ASSIGNED. The plan assigns a tag only to a finding with a reproducing artifact and MEASURES it by the per-fix delta; no fix has run. What the briefs show touches them, unmeasured: the WATCH cells — the selection null pools arms of different exit geometry (review/A3_nulls.md finding 1; review/A_ORACLE.md finding 1: scalp cells clear on a random walk), 93 of 202 re-read clears sit under 20 sessions; Q2-H6 and Q3-H6 (the scalp arm) — the same exit-geometry reading, and the floor comparison of a fixed-geometry arm measures spread over volatility at the entry hour (A3 finding 7); every row conditioned on volatility, zone, stress or the volume-weighted price band — the look-ahead fields of register 162. All recomputable from the tape, so none is expected to be unrecoverable; that is an expectation, not a tag | open; tags follow the A8 fixes |
| 2026-12-31 | The start command's lock is check-then-take, not atomic: two start commands issued one second apart both started (trial runs `20261231T103348Z-18b451a`, the oracle walk, and `20261231T103349Z-18b451a`, the sign-flipped tape). The second was stopped after about a minute (recorded FAILED; nothing of it is kept or read) and the lock file, which named the stopped run, was rewritten by hand to name the surviving one. Two production-scale runs overlapped for about a minute; neither is an emission | recorded; not fixed. Until it is, start commands are issued one at a time, each after the previous has printed its run id |
| 2027-01-01 | A run whose first step (`campaign.stage0`) is restored from a checkpoint does not reset the journal-read record (`reports/lab/journal_reads.json`, register 154): the reset sits inside the step. Trial run `20261231T205205Z-b5d4395` (oracle, sign-flipped tape) restored that step from the stopped run `20261231T103349Z-18b451a`, kept the committed record of a hand-run reader (`last_hour_cut`, at the journal of 2026-12-28) and failed its closing guard on it. All 42 modules before the closing step computed; their 25 reads are at the run's own journal. On a weekly cached run the same path would fail the guard whenever the journal changes | recorded; not fixed (a fix in backtest/ changes every checkpoint key) |
| 2026-12-30 | RESOLVED (row of 2026-12-27, the store moved while reports stood on tape through 2026-12-18): reports now stand on tape through 2026-12-24 (production run 20261228T214002Z-40758b0, promoted 2026-12-28; register 159 follow-through). The store has since moved again (sync of 2026-12-30); the halted run 20261230T123854Z was to read it (register 161) | resolved; superseded by the row of register 161 |
| 2026-12-30 | RESOLVED (row of 2026-12-27, the plan's header): docs/PROGRAMME_PLAN.md's header reads v0.5 (2026-12-28) | resolved |
| 2026-12-30 | RESOLVED by plan Appendix 3 item 1 (register 160; row of 2026-12-27, the consent text): the consent gate is the record on file (docs/consent/, verbal, 2026-12-20) | resolved |
| 2026-12-30 | RESOLVED by the docket's amendment of 2026-12-29 (Order 02 item 0.b; row of 2026-12-28, the Hurst route): the consent words are struck | resolved |
| 2026-12-30 | All four cash CFD series changed at 2026-12-15 02:00Z: until then each quoted two spread values inside one clock band, alternating minute to minute (nas100 in cash hours: 0.9 and 1.8; the other three overnight only), and every volume was a multiple of 4 (3 on us30) outside seven isolated hours; from that hour one value is gone and the multiple is gone. The cash/future volume ratio had been falling since October (uk100: 4.2 in September, 2.5 in November, 1.3 in December). DATA.md's "same series scaled ×4" no longer describes the cash volume. Evidence: review/D1/spread_time_of_day.md, review/D1/per_leg_table.md | recorded; bears on §12.13 and on 4d, which builds volume nodes on the cash series |
| 2026-12-30 | Composed 1M bars do not equal the native 15M row on 16 futures units and 64 cash units (review/D1/filed_for_A8.md, §12.6): three feed episodes (2026-08-12 09:00–10:00Z, 2026-08-20 18:00–19:00Z, 2026-10-15 23:00 – 10-16 01:00Z) where the minute and quarter feeds carry different volume, and six units where they carry a different open. Clean store equals raw store on the rows checked; the two feed products disagree | filed for A8 as a failing §12.6 pin |
| 2026-12-30 | docs/EXPLORATION_PROGRAM.md names the nas100fut cash twin "ustech100" (§0.3); the slug has been nas100 since register 40 | the operator's or reviewer's to amend |

## Exploration Program (docs/EXPLORATION_PROGRAM.md v2.8, filed 2026-12-27 — registers 150, 159; tags are its §11 closure table)

**Wave 1 is HELD pending R3 (plan F1)** — an ex-ante regime reader
clearing on ≥ 3 legs, day-matched — or until a sitting decouples it
(restated 2026-12-27, Programme Plan E2; was "pending R2"). Wave 0 may
proceed. The docket's "earliest first emission" dates are struck:
sequencing is the Programme Plan's.

The docket tag is the v2.8 label. Rows resolve under the old label too:
`4c-audit` = 4c, `4c-calendar` = 4e.

| docket tag | alias (v2.7) | idea | status |
|---|---|---|---|
| §12 | — | §12 verifications · thin-tape probe · NY fix · backlog + DATA.md refresh · SCREEN enforcement | BACKLOGGED → Wave 0 (Programme Plan D1). D1 block run 2026-12-30 (review/D1/D1_wave0.md): §12.2, §12.4, §12.5 and §12.7 deliverables exist; §12.1 placed in part (backlog rows, DATA.md, glossary; docket errata are the operator's); §12.8's code and test are proposed, not placed; §12.3 found already landed (store.py, commit 6115e8a) and pinned by tests/test_store_ny_session.py; §12.6 (one failing pin; four pins not buildable before Wave 1) and §12.9 are filed for A8. Operator's: §12.10 thin-tape probe, §12.13 volume provenance. §12.11 deferred to registration by design; §12.12 optional, not run |
| 4c | 4c-audit | Roll / contract / session audit + per-leg table | BACKLOGGED → Wave 0 (Programme Plan D2). The December 2026 roll is dated (D0.2, DATA.md); the mask is on the A8 fix list |
| — | — | Sitting rulings (clause-3; R-OP2; H15 params) | BACKLOGGED → Wave 0 (gates §1.5 mints, §6) — clause 3 and R-OP2 ruled 2026-12-21 (register 152); H15 params still owed |
| — | — | Day-matched joint permutation for ≥ 3-of-4 (register proposal) | BACKLOGGED → Wave 0 (§12.9; filed into A8) |
| organ #7 | — | Organ #7 clock unit + ORGAN SCREEN | BACKLOGGED → Wave 1 (after Wave 0) — HELD pending R3 (plan F1) |
| 4a · 4b · 5c | — | 4a round numbers · 4b prior-day levels · 5c CLV-split | BACKLOGGED → Wave 1 (after audit; 4a after pins) — HELD pending R3 (plan F1) |
| 4d | — | Volume nodes (v2.8) | BACKLOGGED → Wave 1 (after 4a/4b) — HELD pending R3 (plan F1). OWN GATE: §12.13 volume provenance (operator lookup against exchange statistics) |
| approach unit | — | Approach unit and customer (f) effort-on-approach (v2.8) | BACKLOGGED → Wave 1 — gate: customer (f) minted. OWN GATE: §12.13 volume provenance |
| S1-H15 | — | S1-H15 sweep configuration (§6.1) | BACKLOGGED → Wave 1 (after 4a/4b) — HELD pending R3 (plan F1). OWN GATE: H15 parameter ratification (operator) |
| customers | — | Customers (a)–(f) | NAMED (not minted); (f) added v2.8, gated on §12.13 |
| 2a · 2b | — | Rolling / swing units | BACKLOGGED → Wave 2 (gate: minted customer names the unit) |
| 3a · 5a | — | 3a non-confirmation · 5a variance ratio | BACKLOGGED → Wave 2 |
| 2c | — | 2c information-driven units | BACKLOGGED → Wave 3 (gate: a minted customer names the unit type; forward-only; clock 2027-06-01) |
| §6.2 | — | Motif discovery | BACKLOGGED → Wave 4 |
| 3b | — | 3b lead-lag | PARKED (feed-skew bound → §10b route) |
| 2d | — | 2d auction units | PARKED (developing-VA definition → Wave 2 definition task) |
| Hurst | — | Hurst | PARKED (`HURST_MIN_OBS` → tick capture or multi-session variant, Wave 3) |
| EMT ladder | — | EMT reference-mean ladder | PARKED ((e) must mint and emit once → stratum in the following order) |
| folk candles | — | Folk candle vocabulary as a customer | PARKED (no mechanism sentence → operator sentence) |
| 2e | — | 2e volume-time | DEFERRED (neutral N → Wave 2 derivation study) |
| 5b | — | 5b multi-scale coherence | DEFERRED (5M/1H unit types → Wave 2 order) |
| 4e | 4c-calendar | Flow calendar | DEFERRED (`EVENT_DAYS_MIN`; file built Wave 1, census ≈ mid-2027) |
| — | — | DROPPED items (duplicates and rule conflicts) | DROPPED — listed in the program's §11; not re-listed here |

## Negative verdicts & expiries (register 74-C.3 — verdicts age with accrual; expiries implementer-proposed, operator-adjustable)

| verdict | registered | expiry condition |
|---|---|---|
| VWAP: nothing survives the re-cut (−0.9pp) | register 51 | re-read when forward fires double from the verdict date, or at the first monthly review |
| H8: at/below base rate (collapse) | register 36; re-verified under initiation (register 74) | **STANDS — re-read ruled and closed at the sitting of 2026-12-21 (register 152):** forward initiation lift negative on 4 of 4 legs, 18 of 20 session cells below base. The 4-of-4 negative is NAMED (not minted) as "H8-inverse" — front door only, with an operator sentence |
| quadrant persistence: class doesn't predict next close | register 68; survives consistency lens (74-A4) | re-read when forward quadrant n doubles (~1400 bars/quadrant) |
| quadrant base rates: "flat" — AMENDED (74-A3: sign-consistent structure found) | register 66/74 | watched weekly under the consistency lens; sitting item queued |
| co-fire: starved/UNMEASURABLE — STALE (74-A5) | register 45/74 | RE-READ EXECUTED 2026-08-28 (register 88 item 7: zero qualifying pairs; accrual decides) |
| drift census: no base-rate change | register 51 | re-read on change only (self-expiring by design) |
| flip-gate: NOT PASSED | register 44 | no expiry — procedural gate, re-openable only by re-registration |
| R2: refinement worsens climax family | register 70 | RESOLVED RE-AFFIRMED (register 89(2): the post-rule-5 re-emit verified the family split, clean penalty sharpened to −90.0; register-126 reconciliation trued this row) |

## Next-sitting docket (register 74-C.4)

- 74-A3 quadrant base-rate structure under the consistency lens (wide-loud 7/8 negative ≈−4pp; narrow-quiet 7/8 positive ≈+1pp) — read, no mint implied.
- 74-A5 co-fire re-read: executed 2026-08-28 (register 88 item 7).

## Standing ratifications — CLEARED (trued to register 88(5) at the
## 2026-08-31 reconciliation, register 126)

All items ratified: promote/deprioritize numbers, the ±2pp marker band,
session scoping, coil proxy, R-ARM15 N=1, the 5-bar dedup and the v0
recipe values at the 2026-08-28 sitting (register 88(5), where this
block should have been trued); baseline cadence + drift-skew match rule
RATIFIED AS FLAGGED 2026-08-31 (register 126 — the implementer-proposed
values stand: 60-bar cadence, 0.8 long-share). Earlier: the Part-1
sitting 2026-08-20 (H5 draft, H6/H11/H12 parameters, R-OP1 ATR TF,
R-FLIPGUARD arming). Nothing awaits a sitting; new ratifiables open new
rows.
