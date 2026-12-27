# GLOSSARY (register 60 — enforceable)

One line of plain English per term. Every generated report links here; the
enforcement test (tests/test_glossary.py) sweeps the generated reports,
the register, and docs for uppercase terms and fails the suite on any
term not defined below. New terms enter this file in the same commit that
first uses them, or the commit doesn't pass.

## Measurement terms

- **MAE** — maximum adverse excursion: the worst the price moved against a position before it exited.
- **MFE** — maximum favorable excursion: the best the price moved in a position's favor before it exited.
- **time-to-MFE** — minutes from entry until the favorable extreme was reached.
- **initiation** — strict grading convention: a qualifying episode must BEGIN in the hour after the fire (the signal called the start).
- **participation** — lenient grading convention: the forward window overlapped a move that may already have been underway (the signal was merely aboard).
- **capture** — participation's honesty companion: the median favorable points actually available after the fire.
- **precision** — of all fires, the share followed by the predicted outcome.
- **coverage** — of all outcomes that happened, the share the signal fired before.
- **earliness** — how many points of the eventual move remained available at fire time.
- **lift** — a signal's hit rate minus what chance would give (in percentage points, pp).
- **base rate / chance rate** — how often the outcome happens with no signal at all (the "pp" backdrop lift is measured against).
- **conditioned baseline** — the chance rate computed only over bars in the same state the signal fires in (its class, its session, its volatility) — the fair comparison.
- **episode** — a qualifying directional move, the unit the grading conventions count.
- **qualifying move / major move** — a price move big enough (by the registered thresholds) to count as an episode; "major" is the larger registered tier.
- **drift adjustment** — subtracting the tape's own average drift from an event study so a rising market doesn't flatter long signals.
- **pp** — percentage points (a difference of two percentages, never a ratio).
- **p90 / p95 / p25 / p75 / p10 / p20** — percentiles: the value 90% (95%, …) of observations sit below.
- **n** — sample size; the count behind any number. Small n = weak evidence.
- **Δmed** — delta-median: a median-per-trade difference (signal minus its matched baseline).

## Structure terms

- **working set** — history up to 2026-08-04: freely simulatable, tunable, re-runnable.
- **forward zone** — everything after go-live (2026-08-14): visible to paper trading and grading, never used for tuning.
- **lockbox** — the sealed span between working set and go-live: served for narrative replay only, no metrics or aggregates permitted. Register 85 (2026-08-27): the span is its OWN ZONE — neither backtest nor forward; trades opening inside it are excluded from every evidential aggregate project-wide; spendable only by a future dated ruling, never by default.
- **sealed window** — quarterly futures-roll windows (from 2026-09-01: Sep/Dec/Mar/Jun days 1–14 UTC) excluded from every study.
- **backtest window / forward window** — the two reporting spans: before the lockbox boundary, and after go-live.
- **session names** — asia (Tokyo hours), london (LSE open to NY open), overlap (London and NY both open), ny_only (NY after London close), dead (none of the above); NY = New York.
- **go-live** — the moment the paper deployment started (2026-08-14T15:04:09Z); the forward zone's left edge.

## Object families

- **H-numbers (H1…H16)** — hypotheses: falsifiable claims about the tape. Example: H2 "a failed probe beyond an extreme reverses."
- **S-numbers (S0-H2, S1-H11, …)** — signal configurations: a hypothesis's concrete firing condition; S0 is the founding configuration, S1+ are registered variants. Example: S1-H11 is H11's suppression variant.
- **Q-numbers (Q1-H6, Q2-H9, …)** — pre-registered questions: a prediction with grading conditions attached to a hypothesis, graded on forward accrual. Example: Q1-H6 "the London suppression persists."
- **serial letters (A1, F3, P5, R1–R6, T1, T3, T3B, …)** — register-internal serials: audit findings (F), audit approvals/pins (P/A), open questions of the founding review (R), and the T-series lab experiments; meanings live in the register entries that coined them.

## Label anatomy

- **ND / NS** — no-demand / no-supply: a narrow, low-volume bar closing against the effort direction — the crowd isn't there.
- **upthrust** — a probe above resistance that closes back below — a failed breakout, bearish.
- **spring** — the mirror: a probe below support that closes back above — a failed breakdown, bullish.
- **climax** — an extreme-volume, wide-range bar after a run (SELLING_CLIMAX / BUYING_CLIMAX): potential exhaustion.
- **test** — a low-volume revisit of a prior high-volume area, checking whether supply/demand is still there.
- **effortless move** — price travel on shrinking volume: no opposition (the EFFORTLESS / S-EFFORTLESS-SEQ family).
- **absorption** — heavy volume without price progress: someone is quietly taking the other side.
- **structural label** — any of the above when produced by the classifier on settled bars (UPTHRUST, SPRING, NO_SUPPLY, NO_DEMAND, SELLING_CLIMAX, BUYING_CLIMAX).

## Machinery

- **ATR / ATR15 / k×ATR(15M)** — average true range: the typical bar-to-bar movement, here computed on 15-minute bars; "3×ATR" = a stop three of those units away.
- **stop-width ladder** — the register-59 instrument: the same fires harvested at stops of 1.5/2/3/4/5×ATR(15M) plus NOSTOP.
- **NOSTOP** — the ladder's endpoint: no stop-loss at all, exit at end of day — what looseness ultimately buys or costs.
- **R- prefix (R-OP1, R-FLIPGUARD, R-LADDER, …)** — recipes: exit/stop harvest rules applied to fires; the signal layer never changes. Every registered variant's full mechanics: docs/VARIANTS.md (register 116; generated from the recipe structures each Part C run, enforcement-tested).
- **R-BE / R-ARM15 / R-NOTRAIL** — the management ladder v2 (register 77): breakeven-at-thesis-scale, trail-armed-at-progress (15M anchor), and stop-only-hold-to-EOD — graded beside the R-OP2 incumbent.
- **R-NEXIT-EARLY / R-NEXIT-FULL / R-NEXIT-SENT** — the narrative-exit family (registers 81/82): ARM15 mechanics plus opposing-event exits. EARLY/FULL are the atomic-trigger controls (pre-arming vs any-time); SENT exits only on a minted composite sentence firing against the position — SENT vs FULL is the atoms-vs-sentences exit-layer test.
- **B- prefix (B-TREND, B-RANDOM, B-ALWAYS-LONG)** — baseline pseudo-signals: controls run through the identical harvest machinery, never candidates; they print in the fenced BASELINES section only.
- **PoC / POC** — point of control: the price with the most traded volume in a profile.
- **value area** — the price band around the PoC holding the registered share (70%) of traded volume; VA / VAL / VAH = the area and its low/high edges.
- **VWAP** — volume-weighted average price: the session's average price weighted by volume.
- **one-position rule** — while a signal's position is open, its further fires are not taken.
- **honest fills** — the register-41 rules: stop wins ties, gaps fill at the worse price, trails ratchet on settled bars only, flat at end of day.
- **fill model (pessimistic / optimistic)** — a standing fact of each artifact family (register 65): the harvest-ladder family prices stops PESSIMISTICALLY (always fill against you); any touch=fill family prices targets OPTIMISTICALLY (always fill for you). Every artifact header states its family; numbers across families are not comparable; a real scalp recipe's optimism carries a stated, operator-ratified haircut.
- **dimming (°)** — the small-n convention: n<20 rows print dimmed and are excluded from label arithmetic; single-digit cells are unmeasurable.
- **EOD** — end of day: each instrument's native session close, where every simulated position goes flat.
- **spread** — the buy/sell price gap; charged once per simulated trade at the instrument's measured median.
- **TF / MTF / HTF** — timeframe / multi-timeframe / higher timeframe (1M, 15M = 1-minute, 15-minute bars).
- **OHLC / OHLCV** — a bar's open, high, low, close (and volume).
- **SL / TP** — stop-loss / take-profit levels.
- **fire** — the moment a signal's condition is met on a settled bar.
- **stub** — a placeholder bar carrying no trade data, excluded from studies.
- **coil** — a volatility squeeze: unusually small trailing range (the flagged proxy pending the real instrument).
- **node / gap (volume profile)** — a high-volume price shelf vs a low-volume vacuum between shelves.
- **ratchet** — a trailing stop that only ever tightens, never loosens.
- **arming** — a staged recipe's transition condition (progress or age) that switches its exit behavior on/off.

## Process vocabulary

- **pre-registration** — writing the prediction, grading conditions, and yardsticks into the counted trial log BEFORE looking at the answer.
- **yardsticks** — the mandatory trial-log field naming the conventions a study will be graded by.
- **native slot / slot_relabelled** — a native slot is a time window (auction open/close, or a time-of-day half-hour) computed on the exchange's own wall clock for that day, so clock changes cannot shift it; slot_relabelled marks a row whose slot-derived reading changed when the slots went native (register 140).
- **auto-merge** — the calendar's automatic gate (register 141): High-impact USD/GBP rows move from staging to the live file on every fetch, logged; everything else stays staged.
- **Q-BEVOL** — the operator's label for the pre-registered question of register 146: does R-BE pay on US legs outside the overlap session when volatility is extreme both overall and for the hour (BEVOL = breakeven × volatility). A label on a counted pre-registration, not a schema-v2 Q-number.
- **operator queue** — the backlog table of decisions only the operator can make; the dashboard's "Awaiting operator decisions" block is generated from it (register 139).
- **Evidence Regression** — the register-25 standing rule: when a defect is found, everything computed downstream of it is suspect until rerun and diffed.
- **TAINTED-RERUNNABLE** — an artifact class: known to be contaminated by a fixed defect, and cheap to regenerate cleanly.
- **blast radius** — the set of artifacts, tests, and beliefs a given defect could have contaminated.
- **twin-run** — determinism check: run the same computation twice, require bit-identical output.
- **pin** — a test that freezes a ruling, an incident, or a value so it cannot silently drift; "pinned" = protected by one.
- **counted** — entered in the trial log so multiple-comparisons honesty is preserved.
- **minted** — a new hypothesis admitted through the front door (registered, counted, numbered).
- **ratified** — an operator decision that turned a flagged/proposed value into an authorized one.
- **FLAGGED / implementer-proposed** — a value chosen by the implementer to make a study runnable, awaiting operator ratification.
- **PROVISIONAL** — the stamp on unvalidated instruments (ger40fut, nas100fut, us30fut) until their validation evenings.
- **OBSERVATIONAL** — the stamp on studies that feed no thresholds, rules, or promotions — texture, never validation.
- **canonical** — the home, fully-validated instrument (uk100fut) whose readings carry evidential weight.
- **GENERATED** — the stamp on reports built entirely by code from logged artifacts; hand-editing them is banned.
- **register** — audit/strategy_findings_and_risks.md: the append-only numbered record of findings, rulings, and orders.
- **runbook** — a step-by-step operator procedure document (docs/runbook_*.md): what to run, what healthy output looks like, what to escalate.
- **docket** — the agenda of items awaiting an operator sitting.
- **sitting** — an operator decision session that disposes of the docket.
- **campaign / Part C** — the weekly one-command evidential pipeline; Part C is its forward-zone study block.
- **scoreboard** — the per-instrument signal grading artifact (hypothesis_performance.md).
- **census** — a pre-registered observational sweep over a dimension (VWAP, drift, location, co-fire, conditioning).
- **conditioning matrix** — the census splitting every signal's fires by market state; the grading instrument for the open questions.
- **trade forensics** — the journal deep-review layer (register 84): reports/trades_enriched.csv (mechanical per-trade entry/path/outcome context) + reports/forensics/ (winner/loser separators vs a permutation null, exit-efficiency and winner-MAE design inputs, WATCH list, cross-market synthesis). Candidate-generation only — no gate, filter, or recipe change without its own Q-number.
- **WATCH list** — forensics cells too thin to measure but bright enough to track; each carries its n-to-measurable (rows still needed before it can be read).
- **NET LEDGER** — the forensics discovery table (register 84 amendment): cells ranked by pooled net points with mandatory working/lockbox/forward decomposition columns and a one-word forward verdict. Pooled net is candidate-generation only; no cell quotable without its forward column.
- **leaderboard** — reports/account_curves/_LEADERBOARD.csv (register 86): one row per account curve sorted by end balance, B-RANDOM member curves as the luck reference. Leaderboard-top is best-of-field by construction — never quoted alone.
- **VSA** — volume-spread analysis: reading each bar's volume against its range and result. The in-trade VSA question (register 87): a quiet dip is the story breathing, a loud dip is the story changing — graded by conditional win rates, never assumed.
- **deceleration-against** — an in-trade census event class (register 95): the third successive new extreme in the position's direction whose leg velocity (points per bar, registered swing convention) declined strictly across three legs — the docketed RSI-divergence exit measured indicator-free.
- **key zone / zone census** — an H4-scale price level from a fractal swing extreme whose reversal reached the registered 1.5×ATR(H4); active from the reversal's confirmation, invalidated at the same multiple beyond (register 95). The zone census tags fires in/out of the ratified retest band and splits performance against zone-conditioned bases — the location family's first higher-timeframe member. v2 (register 96) is a STRICTNESS LADDER — reversal multiple {1.5, 3.0}×ATR(H4) × extreme-significance {none, 1, 3, 5}-session high/low — with freshness (zone age in sessions, touch number) carried as measured splits; v1 is the null anchor.
- **H6 refinement program** — a counted experiment family on the scalp thread (register 100): the co-fire context census with a ≥3-of-4-instrument discriminator, veto counterfactuals on identical fires, and the time-cap derivation; v0 untouched, every survivor a candidate v1 arm through the front door.
- **event clock** — the event-clock census (register 104): journal outcomes in vs out of scheduled-news windows (currency-tagged, calendar coverage stated, verified-empty gaps dated) and auction-slot windows (native cash open/close), mechanisms separated; candidate rules are ex-ante entry pauses, distinguished from reactive cooldowns.
- **verified-empty** — a calendar gap a human checked against the source on a stated date and found to hold no in-scope events (data/macro_releases_log.md); it counts as no-news. Unverified gaps exclude their days instead.
- **risk grid** — the scalp risk-grid v1 (register 103): the stop ladder (the arms' own fires re-simulated under tighter initial stops, reachers amputated vs stops saved, with the reacher-MAE curve) and the cooldown ladder (no new entries for T minutes after a full-stop exit, with the mechanism cut beside it); measurement only, member floors under identical rules, survivors propose jointly with the register-101 derivation.
- **circuit breaker** — a measured exposure-control counterfactual on the scalp arms (register 102): halt the rest of the native trading day after k full-stop exits or N consecutive losers, replayed in strict fill order; stops dodged vs targets/eod forfeited, priced from the actual foregone rows, against member floors under identical rules. Exposure control, not harvest timing.
- **veto counterfactual** — the filtered-vs-unfiltered book on identical fires for a candidate-grade class: reach, net, rows retained, amputation cost — the price of the filter, printed before any arm registers.
- **time cap** — a bar-count exit for non-reaching scalp fires only (the target retained), distinguished from register 64's ruled-out time-exit harvest; proposes jointly with the v1 price-stop.
- **fire ledger** — the row-level truth of the grading aggregates (register 91): reports/fires.csv (one row per signal fire — initiation/participation outcomes per the registered conventions) and bar_persistence_fires.csv (per-fire reach outcomes). Aggregates propose, rows confirm: no question's grade is enacted without row-level review.
- **capture study** — the protection measurement layer (register 88 item 4): when a trade has shown +X, which protection (BE rung / trail / ratchet schedule) maximizes kept-points per family × session × tape-character. Scoped policies expected, none adopted without a Q-number.
- **tape-character** — a trade's underwater volume class (register 88 item 4, from the underwater census machinery): clean (no underwater close) / quiet-dip / loud-dip (a loud underwater close before the first positive close).
- **underwater census** — the loser-cutting measurement layer (register 87): per-trade underwater trajectories, path classes, survival curves, the cut-rule and breakeven ladders with baseline floors, and the re-entry read on the undeduped fire stream. Measurement before machinery; no cut rule without its own Q-number.
- **thesis-campaign** — a maximal constant-direction narrative-state episode (register 87; v1 state = the 15M phase-tracker trend). Named to avoid colliding with the weekly campaign pipeline. The thesis-campaign study replays the journal under the operator's probe/BE/re-entry/backoff loop against mandatory random-thesis controls.
- **co-fire** — two signals from different families firing in the same window.
- **organ / sense organ** — a planned market-structure instrument (volume profile, velocity/efficiency) feeding future signals.
- **backlog** — docs/backlog_status.md: one status line per idea so nothing silently stalls.
- **ONBOARDING.md** — the collaborator handover file (repo root): stable method sections plus a marker-driven current-state section that points at generated artifacts and carries only the facts prose must (register 98).
- **staleness** — the class of defect where a hand-maintained page lags the register (register 55); the weekly campaign warns on the backlog's marker (`BACKLOG STALENESS`) and, from register 98, on ONBOARDING.md's marker lagging by more than three entries (`ONBOARDING STALENESS`); tests pin both bounds.
- **lockbox policy / zone fence** — the loader-enforced refusal to serve sealed or locked data to studies.
- **one-home rule** — hypothesis identifiers and firing conditions live in exactly one module (engine/signal_watch.py); everywhere else they are banned literals.
- **namespace closure** — only H/S/Q identifiers exist; lab serials and free names are refused by validators.
- **harvest** — everything downstream of a fire (entries, stops, exits); harvest experiments never touch the signal.
- **falling knife** — the adverse tail where price runs hard against a reversal signal immediately.

## Incidental abbreviations (context, formats, venues)

- **UTC / GMT / BST / CET / CEST / EST / EDT / ET / JST** — timezones; all storage is UTC, sessions are defined in native market timezones.
- **DST** — daylight saving time; session logic is tested against its transitions.
- **FTSE / DAX / NASDAQ / NQ** — the UK, German, and US indices behind uk100, ger40, nas100 (NQ = the CME NASDAQ-100 future, the volume-plausibility reference); US30 tracks the Dow.
- **UK / US / GB / NY** — United Kingdom / United States / Great Britain / New York.
- **GBP / USD / EURUSD** — pound sterling / US dollar / the euro-dollar currency pair (amounts like GBP0.5 / GBP1 / GBP25 read "£0.5" etc.).
- **bankroll** — the account balance the lens simulates; a bankroll lens reports affordability, never evidence (register 83).
- **D1** — the daily timeframe (one bar per day) — accepted by --exec-tf but refused until the ladder carries a daily rung.
- **maxDD** — maximum drawdown: the deepest peak-to-trough fall of the balance curve.
- **LSE** — London Stock Exchange.
- **ADP / URL** — the ADP private-payrolls print (a US release whose name collides with the NFP time anchor) / a web address (the platform chart address that carries an instrument id).
- **NYSE / Xetra** — the New York Stock Exchange / Deutsche Börse's electronic market; with the LSE, the three exchanges whose native open and close times define the event clock's auction slots (register 140).
- **CFD** — contract for difference: the cash execution vehicle quoted with bid/ask.
- **OTC** — over the counter (not exchange-traded).
- **FOMC / MPC** — the US and UK rate-setting committees.
- **NFP / CPI / PPI / PMI / GDP / ISM / PCE / BLS** — recurring macro releases (payrolls, inflation, purchasing managers, output) and the US statistics bureau.
- **EMA / SMA / SMA20 / MA** — moving averages (exponential, simple, 20-period).
- **ORB** — opening range breakout (a parked idea).
- **OCO** — one-cancels-other order pair.
- **RNG** — random number generator (seeded, pinned).
- **CSV / JSON / JSONL / YAML / HTML / MD** — file formats; JSONL is one JSON record per line.
- **README** — a repository's front-page instructions file.
- **CLI / IDE / TTY / UI** — command line / editor / terminal / user interface.
- **SHA / VCS** — commit hash / version control system (git).
- **API** — programming interface.
- **ID** — identifier.
- **TS** — timestamp.
- **NaN / NULL** — missing values.
- **EOF** — end of file.
- **TBD** — to be decided.
- **ISO** — the international standards body; ISO week = the Monday-anchored week numbering used in weekly_summary.csv.
- **WIP** — work in progress.
- **MB / GB** — megabytes / gigabytes.
- **HHMM** — a time printed as hours+minutes.
- **GHLZ / JFE** — the Gao-Han-Li-Zhou paper (Journal of Financial Economics, 2018) H16 cites.
- **OP1 / OP2** — the numbering in R-OP1/R-OP2: operator-specified recipes #1 and #2.
- **HH / HL / LH / LL** — higher high / higher low / lower high / lower low: the latest confirmed swing compared with the previous swing of its type (the trade journal's structure tags).
- **post-hoc** — after the fact: analysis done on results already seen — exploratory by definition, never a gate without the front door.
- **counterfactual** — what would have happened under a different rule on the same trades and fills — a ledger comparison, never a strategy by itself.
- **ATV** — "average time-of-day volume": the operator's 2026-08-22 shorthand; retired unneeded — rel_volume's time-matched baseline is the existing instrument (register 66).
- **SEQ** — sequence (S-EFFORTLESS-SEQ: consecutive effortless prints).
- **GEN / GEO** — the origin-lapse suffixes of the migrated question names (general / geometry), retired at namespace closure.
- **CPG** — CONFIRMED_PENDING_GATE: the hypothesis-lifecycle state between confirmation and the entry gate.
- **per-market specialization doctrine** — register 105: markets are distinct populations with distinct participant psychology; the register specializes claims, never defaults. Cross-market replication (≥3-of-4 legs) stays the luck filter for FIELD screens — it is not an assertion that markets match.
- **per-market track** — register 105 item 2: the route by which a single-market cell becomes a question candidate outside the ≥3-leg rule — ALL of (a) a written mechanism sentence in the operator's pen, (b) a selection-aware luck budget, (c) its own forward clock at elevated n (≥1.5× the pooled-question minimum; 45 proposed at mint).
- **mechanism sentence** — the per-market track's gate (a): one falsifiable sentence, operator's pen, stating why THIS market's participants would produce the cell's behavior; the candidate pool carries an EMPTY slot per cell until it is written.
- **selection-aware null / selection-null percentile** — register 105 item 2b: a cell's permutation null computed against the ENTIRE in-market config field it was selected from (the best-of-field win rate / median under label permutation, pinned seeds), on the same consistency statistic the cell is ranked by; the cell's percentile = the share of best-of-field null values it beats. The most consistent in-market cell must beat the most consistent fake the field can manufacture.
- **consistency ruling** — register 105 item 3 (operator: consistency over magnitude): per-market candidates rank and grade on median-per-trade, win rate, and the weekly-consistency count only; net points print as context (register 62's demotion extended).
- **weekly-consistency count** — positive ISO weeks / measurable weeks (a week measurable at ≥3 rows — ratified 2026-08-29, register 105 follow-through).
- **tail-carry cap** — register 105 item 3, AMENDED 2026-08-29 (follow-through, logged correction): any cell whose single largest winning trade exceeds 25% of its GROSS WINNING points is TAIL-CARRIED and non-candidate at any n. The drafted |net| denominator was degenerate for near-zero-net cells (293 of 454 cells at the first emission — the defect's evidence); a cell with no winning trade is tail-carried by convention.
- **config WATCH page** — reports/scoreboard/per_market_watch.md (register 105 item 5): per instrument × zone, the best window / management / session by consistency statistics, every cell wearing its selection-null percentile, n, and tail-carry check; explicitly a MAP of where specialization would go, never a settings page; cells graduate only via the per-market track.
- **candidate pool (per-market)** — register 105 item 4: cells seeded from existing structure (glints, WATCH cells, the ISO-week-32 refutation cell) each with an empty mechanism-sentence slot; nothing advances without the operator's pen.
- **W32 / W32-refutation cell** — reviewer conversation shorthand for ISO week 32 (2026-08-03..09) and the us30fut open-window cell discussed at the 2026-08-29 sitting; NOT a repo object (register 105 follow-through, resolved) — the nearest artifact is event_clock.md's us30fut open cells.
- **TP ladder** — the scalp target ladder (register 106): the arms' own fires re-simulated under target {0.5 (incumbent), 0.75, 1.0, 1.5}×ATR(15M) with haircut, stop and EOD-flat unchanged; consistency-ranked per register 105 against member bands at the same rung.
- **reach-decay curve** — P(touch) by target rung per leg per arm: how fast the touch rate falls as the target moves away — the TP ladder's descriptive read.
- **geometry package** — the scalp v1 proposal shape (register 106): the stop derivation (register 101) and any surviving target rung proposed TOGETHER through the front door — one package, one ratification; never one side alone.
- **OPTIMA / single-leg optima** — plain English (plural of optimum): the best cell per leg on a ladder or field — a candidate for the WATCH page, never a rule on its own.
- **ladder hand-off** — a single-leg forward optimum from a ladder study, carried to the per-market WATCH page wearing a selection-aware null (the members' best-over-rungs); listed, never a rule.
- **regime gate / regime-gate floors** — register 107: the capture study's phase-at-entry cut with the base cells' member machinery (per regime × session, per-trade net delta vs the B-RANDOM members' per-trade deltas in the same scope) and a printed readout of the register-92 R-SCOPED-BE gate (ranging BE@0.25 clears its member band AND the ranging-minus-trending gap beyond luck).
- **census clear / CENSUS CLEARS** — register 108: a bar-persistence headline cell (net reach 0.5×ATR@5) above its matched floor's FULL member range, measurable at n≥25; routes to the per-market WATCH page wearing a selection-null (signal labels permuted across the leg's census fires); listed, never a rule.
- **INSIGHTS / INSIGHTS ledger** — reports/INSIGHTS.md (register 109): the weekly INDEX emitted by every Part C run — every cell clearing any null, WATCH/glint entries with age-in-weeks, benched candidates with gate status, parked threads' standing nulls, and the DELTA; nothing gains evidential status by appearing; reading-order item 2.
- **DELTA (ledger)** — the INSIGHTS ledger's change section: cells CROSSED (clearing now, not last emission), AGED (both), DIED (last emission, not now) since the previous emission; state in reports/lab/insights_ledger.jsonl.
- **CROSSED / AGED / DIED** — the three DELTA states of a ledger key (see DELTA).
- **glint** — a cell that clears its per-leg null on fewer legs than the candidate bar (or is otherwise bright but below the bar): tracked on the WATCH page or the INSIGHTS ledger, never a candidate by itself.
- **benched (candidate)** — pre-registered or docketed but gated: it waits on a named gate (a grade, a ruling, a build slot); the INSIGHTS ledger lists each with its gate status.
- **cumulative signed volume / sv15 / sv_sess** — organ #4 (register 119): close-direction signed volume per bar (doji = 0), summed over the trailing signal-TF window (sv15) and the UTC trading day to date (sv_sess); the "absorber's direction" vocabulary; the matrix's sv dimension is the sv_sess sign.
- **dwell-time / dwell census** — organ #5 (register 120): consecutive in-band 1M closes per level-touch episode (day-broken) — auction acceptance vs touch; level classes = pre-bar session extremes in the retest band, h11 nodes, v3 zones.
- **efficiency ratio / eff15 / eff_sess** — organ #2's regime half (register 122): |net move| ÷ path length over the trailing signal-TF window / the day to date; 1 = straight line, 0 = chop; the second regime lens beside the phase tracker, never a replacement.
- **stress state (calm / mixed / stressed)** — register 123: the cross-asset organ's per-day state from {realized-vol percentile, cross-correlation percentile, safe-haven co-fire} alarms (≥2 / 1 / 0); prices only from the register-40-parked feeds; a conditioning dimension, never sizing.
- **held-through / held:high / spans_high_event** — register 124: the hold window [open, close] contains a High release (a span flag, not an entry-window tag); holds touching uncovered days are excluded, never no-event.
- **cascade (vs migration chain)** — register 27's split: cascade = label arrival at successive rungs; migration chain = the ≥2-children persistence object; different objects, never pooled; the aggregation-decay census reports cascades.
- **k-lag floor** — the arithmetic minimum time for a 1M event to reach a rung's first bar close; the aggregation-decay census's registered null control for time-to-arrival.
- **open_ts / close_ts (journal)** — bar-CLOSE stamps (register 131): the fill is the OPEN of the bar that closes at open_ts; the fire/trigger bar closes at open_ts − 1M; enrichment MAE/MFE join the same axis (fill-anchored). Reading them against the store's open-stamped bars mislocates fills by one minute.
- **vol_gate(X) / volatility pause** — register 132: the proposed COMPOSABLE entry-gate component — skip new entries when atr_pctl > X — ratified (if ever) onto specific variant × market combinations, never as cloned variants; the counterfactual is vol_pause.md; enactment bars read forward (register 130's evidence).
- **atr_pctl / volatility-regime cut** — register 130: ATR(15M)-at-entry as a percentile of the instrument's own trailing-20-session 15M ATR distribution (strictly prior); buckets <50 / 50–80 / 80–95 / ≥95; the top-bucket degradation statistic feeds any entry-pause proposal through the front door.
- **arrival anatomy** — register 114: the zone-census-v3 addendum comparing per-1M-bar tape character in-zone vs a session-standardized out-of-zone base (rel_volume, loud rate, spread percentile, narrow-loud share, swing-leg velocity into/out, TEST/ND/NS/climax rates, phase-flip rate); tests the zones' mechanism independently of signal conditioning; claims need ≥3 of 4 legs; single-leg findings go to the WATCH page with selection-nulls.
- **R-H1-DELAY3 / R-H1-DELAY10 / R-H1-CONFIRM / R-H1-OWNCURVE / R-H1-KNIFE (DELAY3, DELAY10, OWNCURVE shorthand)** — the five H1 harvest arms (register 128): entry deferred 3/10 bars; entry on the founding confirming print; the signal's own frozen mae60-p90 stop; the falling-knife flip-guard stage. Scoped to the founding sentence; mechanics in docs/VARIANTS.md.
- **EXPIRY-CROSSED / expiry sweep** — register 126: the INSIGHTS DELTA's weekly check of every negative-verdict expiry against current n; a crossed expiry emits its re-read at the next sitting and can never age silently.
- **unbuilt pre-registrations block** — register 127: the INSIGHTS DELTA's idea-to-data alarm — every pre-registered-but-unbuilt item with age in registers and days; a bare "pre-registered" without a build slot or parked-until tag is not a legal state; unparked entries older than 10 registers print loud.
- **distinct paths / n_distinct** — register 113: co-fired identical price paths (same open timestamp, direction and points through different sentences) count once for evidence; every consistency statistic computes on distinct paths; n prints as rows (distinct).
- **departure base / zone census v3** — register 111: a consolidation of ≥ swing_k source-TF bars (collective range ≤ 1×ATR of that TF) followed within swing_k bars by an impulsive departure close ≥ {1.5, 3.0}×ATR beyond the base's edge; the zone is the base's range, active from the bar after the departure close, invalidated on a full trade-through (a close beyond the far edge); source TF D1 primary / H4 secondary — a new definition, not a rerun of the parked v2 (extreme-based ≠ departure-based).
- **PF** — profit factor: gross wins divided by gross losses (a tripwire input).
- **AC** — mains power (the suspension/travel model: the machine sleeps when unplugged).
- **DNS** — network name lookup (an executor-error incident's cause).
- **MIS** — the MIS- prefix of MIS-SCALE: a home-derived value knowingly wrong-sized off-home.
- **RULES / RULES.md** — the founding per-hypothesis specification document.
- **CFTC / COT** — the US futures regulator and its weekly Commitments-of-Traders positioning report (a parked future data source, register 125).
- **atr_pctl_tod (TOD_SLOT_MIN, MIN_TOD_N)** — register 134 companion enrichment column: ATR-at-entry's percentile against the SAME 30-minute time-of-day slot (TOD_SLOT_MIN) across the trailing 20 sessions, close-stamp anchored like atr_pctl; a slot holds at most 40 trailing values, so its own floor MIN_TOD_N=20 replaces the pooled 50. Read the pair together: pooled-high + tod-normal = the open being the open; tod-high = a genuinely abnormal hour.
- **vol_floor / vol_gate(min=X) (FLOOR_X, JOINT_X)** — register 137: the minimum-volatility gate counterfactual — the register-132 machinery with the predicate inverted (skip entries at atr_pctl < X, or atr_pctl_tod < X, or both < 50, the operator's joint form); FLOOR_X = {30, 50}, JOINT_X = 50. Pivot-cut origin (post-hoc-selected by results — motivating, not evidential); a surviving forward/sealed cell composes as vol_gate(min=X), never a cloned variant.
- **SPENT_SEALED (spent window)** — register 138: the ledger of sealed windows spent by their one walk-forward evaluation (a registered operator ruling, never calendar passage). A spent window reads as ordinary record; it can never again buy a sealed-grade verdict. First entry: the 2026-09 window, spent 2026-09-19.
- **Exploration Program (docs/EXPLORATION_PROGRAM.md)** — the standing ideas docket (v2.7, filed 2026-11-28 by the operator and reviewer; register 150). An ideas register, not an evidence register: Wave 0 is its verification list, Wave 1 is HELD pending the Regime Program's R2 finding. Where it and the register conflict, the register wins.
- **EMT** — Exhaustion Mean Theory, an external practitioner framework (C. Ganske) cited by the Exploration Program as the source of customer (e) and the sweep configuration; a source of ideas, never evidence.
- **CLV / CLV-split** — close-location value, (close − low) ÷ range per bar (Chaikin); the Exploration Program's per-minute volume split by it (§5c). Observational; not BVC.
- **BVC** — bulk volume classification, a different way of splitting volume into buy and sell; named in the Exploration Program only to say CLV-split is not it.
- **VR** — variance ratio (Lo–MacKinlay): the variance of q-period returns over q times the one-period variance; the Exploration Program's regime statistic (§5a).
- **DFA** — detrended fluctuation analysis, the estimator named for the parked Hurst exponent item (Exploration Program §5a).
- **IAAFT** — iterative amplitude-adjusted Fourier transform, a surrogate-series method that keeps a series' distribution and spectrum while destroying its shape; a null named for motif discovery (Exploration Program §0.4).
- **PDH / PDL / PDC** — prior day's high, low and closing print on the native cash session (Exploration Program §4b).
- **EMA20** — a 20-period exponential moving average; one member of the parked reference-mean ladder (Exploration Program §1.5e).
- **W37 / W38** — ISO week numbers 37 and 38 of 2026, where the September roll falls (Exploration Program §4c).
- **Q1-RBE** — the schema home of Q-BEVOL (register 147): question 1 on the variant R-BE, recorded in docs/VARIANTS.md under R-BE; H-number none. Rule: a question asked of a variant carries the variant's slug.
- **re-based (emission clock restart)** — register 148: the 2026-11-17 emission was the first on native-zone slots; against the emission before it, INSIGHTS reads re-based — keys entered, left, carried — never crossed/died, and every slot-keyed cell restarts its ≥ 6-emission clock there.
- **slot contamination audit** — register 148: `backtest/slot_audit.py` → `slot_contamination_audit.md`; the slot-dependent cells behind registers 120–138 recomputed on the retired UTC tags and on native slots, side by side. An audit, not an instrument.
- **Q-FUND** — register 153 (operator, 2026-12-20; `prereg_q_fund`): the disaster stop expressed as a fraction of a fixed fund. Stage 1 is a census (`backtest/fund_stop_census.py` → reports/fund_stop_census.md): with stake sized so a 1 × ATR(15M) adverse move costs a set percentage of the fund, how many trades' MAE reaches 20 / 25 / 50 / 75 % of the fund, and what share of those still won. A question across variants: H-number none, schema home docs/VARIANTS.md.
- **R-FUND20 / R-FUND25 / R-FUND50 / R-FUND75** — the four Q-FUND Stage 2 harvest arms, NAMED in the pre-registration and not built: a variant's registered stop replaced by a stop at 20 / 25 / 50 / 75 % of the fund, all other management unchanged. A cell opens only by operator ruling after the Stage 1 census, and only at ≥ 10 exceedances.
- **UNMEASURABLE (rung)** — Q-FUND: a fund-percentage rung that no trade's MAE reached at a given sizing. Printed as such, never as "stop never needed" — the journal's MAE stops at each trade's own exit, so it cannot show what lay beyond a registered stop.
- **H8-inverse** — NAMED (not minted) at the sitting of 2026-12-21 (register 152): the observation that S0-H8's prints precede FEWER qualifying moves than chance on all four forward legs. No H-number, no row, no grading; mints only through the front door with an operator mechanism sentence.
- **sealed-read generator** — `backtest/sealed_read.py` (register 152): the committed script that builds a sealed window's read package from a window (YYYY-MM) and a signed docket file. Refuses an unspent window, an unsigned docket, and any docket item it has no section for. A rewrite: the script behind the September page was never committed.
- **dedup key (calendar staging)** — register 152: one staged row per (UTC date, currency, name) within a 5-minute tolerance, the later-arriving row kept; replaces the exact (utc_time, name) key, which kept a release twice when the feed re-timed it by a minute.
- **EXPIRED (tag)** — the kill-discipline tag set's terminal tag (docs/EXPLORATION_PROGRAM.md §0.6): an item that was built and measured and failed its own floors, or reached its registered clock without a customer. Re-opens only by re-registration on new evidence. Applied to H17–H19 at register 154.
- **STALE-JOURNAL** — register 154: an artifact copy that read a journal older than the campaign that emitted it. The five artifacts that ran before the trade layer (vol regime, vol pause, open pause, vol floor, stress organ) read the PREVIOUS campaign's journal until the campaign was reordered; their 2026-11-17 copies read the 2026-11-09 journal and carry this tag.
- **journal door (`journal_io`)** — register 154: `backtest/journal_io.py`. Every reader of reports/trades.csv or reports/trades_enriched.csv opens it through `open_journal`, which records the SHA-256 of the content read; the campaign's closing assertion fails the run if any reader saw anything but the final content.
- **emission counting rule** — register 154, rule 1: an emission counts toward a ≥ 6-emission clock only when the artifact's inputs contain tape absent from its last counted emission. A same-tape re-run does not count.
- **Q-FUND Stage 2 (replay)** — register 154: `backtest/fund_stop_replay.py` → reports/fund_stop_stage2.md. One cell (us30fut × R-NOTRAIL × forward, the 50% rung) replayed with the registered stop replaced by the fund stop at 10% of fund per ATR, i.e. 5 × ATR(15M). Descriptive only: 12 trades, below the 45-row floor, no grade.
- **stop-fill side columns (`stop_fill_barclose`, `stop_fill_worst`)** — registers 155 and 156: two journal columns beside the registered fill, for a stop exit whose stop bar opens on the minute of a High-impact calendar row. `stop_fill_barclose` is the close of the stop bar (first named `stop_fill_pessimistic`; renamed 2026-12-23 because the bar can come back through the level, making the close the kinder fill). `stop_fill_worst` is the bar's adverse extreme: its low for a long, its high for a short. Together they give a bracket [level, extreme]. `backtest/stop_fill.py` → reports/scoreboard/stop_fill.md. Descriptive; the registered fill is unchanged until a sitting rules.
- **High-release minute** — register 155: a one-minute bar whose open minute equals the UTC minute of a High-impact row in data/macro_releases.csv (any currency).
- **near-miss (sealed read)** — register 155, fixed before the December read: a band cell that does not clear but beats at least 18 of its 20 member books; an H1 cell holding one of its two generator components; an R-OP2 leg above its null's 90th percentile but not its 95th.
- **slice-restricted scoreboard emission (`signals_sealed_slice`)** — register 155: the scoreboard's own scoring run on a spent sealed window's fourteen days, so a sealed read can quote initiation lift on the slice from a stamped artifact.
- **R-NOSTOP** — register 154 note: a NAMED, not yet registered arm without a stop, to follow by operator registration. Nothing is built for it.
- **session-dates stamp (emission clock)** — register 156 (RE-KEYED from register 154's last-open-day stamp): the tape stamp an emission carries — a SHA-256 of the sorted distinct UTC open dates of the journal rows a forward reader may read (ex-lockbox, outside any unspent sealed window), printed as twelve hex characters and the date count. An emission counts toward a ≥ 6 clock when its stamp differs from the last counted emission's. `backtest/insights.py`.
- **RE-KEYED** — said of the emission clock at register 156: the same rule, keyed on a different stamp (see the session-dates stamp).
- **row review (December)** — register 156: `backtest/row_review.py` → reports/sitting/dec_review_*.md and their row files. Data laid out for the operator's sitting after a sealed read; it grades nothing and changes no verdict.
- **day-matched gap** — register 156, the row review's variant of register 130's top-bucket gap: the rest is restricted to rows opened on UTC days that also hold a top-bucket row, and the null permutes bucket labels within each day.
- **March outrights (`uk100mar27`, `ger40mar27`, `nas100mar27`, `us30mar27`)** — register 156: the March 2027 dated futures, platform ids 72816 / 72814 / 72804 / 72802, collected for roll verification only. The engine does not read them.
- **page cap (feed)** — register 156: the most bars the charts feed returns in one response. 10,000 until 2026-12-20; 5,000 from 2026-12-24. The collector pages on the cap it observes.
- **BLOCKED-PENDING-CONSENT** — the tag tick capture carried until 2026-12-23: not buildable until the provider permitted use of its data endpoints. Replaced by BACKLOGGED at register 157.
- **consent record** — register 157: `docs/consent/`. One file per permission received from an outside party, with date, sender and scope.
- **HAR** — a browser's recorded log of the network requests a page made (HTTP Archive). The operator's live-chart HAR is the input to tick-capture Phase 0.
- **API** — application programming interface: here, the provider's two data routes (the legacy charts feed and the platform API). See DATA.md, "Contingency".
- **Feed resilience** — the order queued on 2026-12-23 to follow register 156: response-shape pins, a second adapter for the platform API, daily reconciliation of the two routes, a config switch. Queued, not started.
- **Programme Plan** — register 158: `docs/PROGRAMME_PLAN.md`, the standing plan orders are drawn from. Items carry stream ids: **D0**–D5 (data and infrastructure; **D3** the overnight cost model, **D4** feed resilience), A0–A9 (instrument audit), B-0 / B-A / B-B / B-C (campaign performance), C.1–C.4 (the status page), **E1**–**E5** (operator rulings; **E3** units and consistency, **E4** the machine, **E5** the regime constants), F1–F5 (the idea programme), **G0**–**G4** (the book simulator: **G1** deterministic replay, **G2** Monte Carlo, **G3** the money floor). Amended only by dated appendix; the implementer never edits it.
- **R-HOLD1 / R-HOLDT / R-HOLD-TRAIL / R-SCALE3** (also written **HOLD1**, **HOLDT**) — the Programme Plan's F2 hold-arm family, with R-NOSTOP: five managements NAMED and UNBUILT, gate "A9 landed; D3". Pre-registration text to follow from the reviewer; nothing is built.
- **MDE** — minimum detectable effect: the smallest effect a statistic could distinguish from its null at the current n. A status-page column in the Programme Plan (C.3); not yet computed anywhere.
- **FDAX** — the Eurex DAX future, the exchange contract behind `ger40fut`. Named in docs/EXPLORATION_PROGRAM.md for volume provenance.
