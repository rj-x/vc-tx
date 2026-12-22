# Canonical Hypothesis Register

**The single authoritative list (register 35; SCHEMA v2, register 49,
2026-08-20).** A hypothesis H\<n\> = falsifiable claim (one plain
sentence) + origin + status. A SIGNAL S\<k\>-H\<n\> = one mechanical
configuration testing that claim: exact condition, parameters, provenance,
registration date, status. One hypothesis may have many signals; every
signal belongs to exactly one hypothesis. Global yardsticks stay shared
and outside both — signals define what fires, never how fires are marked.
NAMESPACE (CLOSED, register 54): exactly THREE identifier families —
H\<n\> (claims), S\<k\>-H\<n\> (signal configurations), Q\<k\>-H\<n\>
(pre-registered questions). A QUESTION = a dated bet about future
measurements of one hypothesis: prediction + explicit grading conditions
(data window, thresholds, minimum n) + the convention it grades under
(initiation, register 53); bound to exactly one hypothesis; graded exactly
once (YES/NO/PARTIAL) when its conditions are met; never edited — a
revised prediction is a NEW Q-number; Q-numbers per-hypothesis, never
reused. Cards list questions beneath signals. Otherwise:
S-numbers are per-hypothesis, never reused; parameters are never edited in
place — any change is a NEW S-number. STANDING GUARDS: every signal
pre-registered with rationale before first computation; configuration
counts printed on every card and in the matrix; review labels and
promote-candidate eligibility attach to SIGNALS, never hypotheses; no
best-of-configurations display anywhere — all of a hypothesis's signals
print or none do; when claim and implementation diverge, the resolution is
a NEW signal under the honest claim — never a silent rewrite of either.
Every entry has the same five fields. The trial log, scoreboard, and lab cite
H-numbers from here — **nothing runs that isn't in this register**
(scoreboard refuses unknown IDs; test-enforced). Signal rows are named
S-H\<n\>, nothing else; lab serials and descriptive names survive only as
cross-references inside entries. Doctrine: a hypothesis is a firing
condition (register 34, pure signals); recipes live at the bottom as
historical spec.

Companion queue page: ARCHIVED 2026-08-30 (register 115; frozen at
reports/archive/sense_organ_queue.md) — docs/backlog_status.md is the
one-status glance for every authorized-but-unbuilt instrument; the
hypothesis mappings live as register-115 dispositions.

Audit test applied to every entry (register 35 item 3): *is the claim one
falsifiable sentence, and is the firing condition mechanical enough that
two people would agree on every fire?*

**Review governance (register 36, 2026-08-19):** reviews emit
RECOMMENDATIONS, never actions — a **Latest review** label per entry
(keep-watching / deprioritize / retire / promote-candidate), per the fixed
criteria in register 36. **Status changes only via explicit dated operator
decision entries.** Unactioned recommendations persist visibly (the
performance table shows label and status side by side). *Retire* requires
a stated reason to stop free evidence accrual. *Promote-candidate* is the
only gate-opening label and grants walk-forward ELIGIBILITY only — round
entry is a separate decision.

---

## H1
- **Claim:** A climactic bar — extreme volume on a wide spread late in an
  extended move — marks exhaustion, and price then reverses against the
  climax direction.
- **Firing condition:** structural `SELLING_CLIMAX` → +1,
  `BUYING_CLIMAX` → −1, per 1M bar
  ([signal_watch.py `_s_h1`](../engine/signal_watch.py)); climax anatomy =
  the founding structural core (config `labels.climax_*`).
- **Origin:** founding spec (prompt.md Part 2/4; RULES v3.1, 2026-08-11).
- **Signals:**
  - **S0-H1** (migrated from S-H1, all history attached): bare structural
    climax anatomy — **labeled "anatomy-only — context clause untested by
    this signal"** (audit F1). Signal-live since 2026-08-18.
  - **S1-H1** (registered 2026-08-20, register 49; resolves F1): the
    FOUNDING context-qualified climax (qualified POTENTIAL_* labels — the
    "late in an extended move" clause lives in the qualification).
    Signal-live now; record opens at the next run.
- **Questions:**
  - **Q1-H1** (migrated from Q-H1-GEN, 2026-08-22; description: GEN —
    generalization): PREDICTION (dated 2026-08-19): S0-H1 shows positive
    directional lift on ger40/nas100/us30 FORWARD windows; the uk100
    at-chance home reading stands as the null's advocate. GRADING:
    INITIATION convention (register 53, stated before any grade); forward
    accrual + post-validation data ONLY; at the first review where each
    instrument holds ≥30 forward episodes post-validation. STATUS:
    pending-conditions.
- **Status:** **signal-live** (2 signals, 1 question pending).
- **Latest review:** keep-watching (labels attach to signals; both open).
- AUDIT: F1 RESOLVED by the S0/S1 split (claim unchanged). Trade logic
  stripped to the recipes section.

## H2
- **Claim:** A failed probe beyond a prior extreme — an upthrust above or
  spring below that closes back inside — reverses against the probe.
- **Firing condition:** structural `UPTHRUST` → −1, `SPRING` → +1, per 1M
  bar (`_s_h2`).
- **Origin:** founding spec (as H1).
- **SHARED CONDITION (register 37):** H2 and H8 are ONE firing condition
  (these prints) graded two ways — H8's fires are copied from H2's
  (`DERIVED_FIRES`, signal module), never independently computed. A reader
  must never count them as two signals.
- **Signals:**
  - **S0-H2** (migrated from S-H2, ALL history attached — including the
    2026-08-19 forward two-layer observation, whose register entry cites
    S0-H2 specifically): bare upthrust/spring anatomy — "anatomy-only —
    prior-extreme clause untested by this signal" (audit F2).
  - **S1-H2** (registered 2026-08-20, register 49; resolves F2): the
    FOUNDING qualified upthrust/spring (range-extreme context in the
    qualification). Signal-live now; record opens at the next run.
- **Status:** **signal-live** (2 signals).
- **Label resolution (the sitting, 2026-08-28, register 88):** the
  promote-candidate label on S0-H2 is WITHDRAWN — the case was
  participation, per register 53 (recorded; NOT a demotion of the
  hypothesis; the row accrues unchanged).
- **Latest review:** promote-candidate ATTACHES TO S0-H2 (2026-08-19,
  review R1; note amended same day under the corrected PER-CONTEXT chance
  rates of register 38 — backtest lift is only +1.2pp (86/347 vs 23.6% directional
  chance), inside the ±2pp at-chance band, while forward is +10.0pp
  (26/71) and London backtest +6.3pp; the criterion ("above chance both
  windows, n≥30") is still met LITERALLY but the backtest leg is
  materially weaker than the original note stated. Payoff adds texture:
  backtest net +781 pts / forward net −60 despite the precision lift.
  RECOMMENDATION ONLY — walk-forward eligibility awaits the operator
  decision entry).
- AUDIT: PASS. Recipe stripped as H1.

## H3
- **Claim:** Repeated absorption — high effort with no result — at a price
  level precedes a breakout through that level.
- **Firing condition:** ≥ `h3.min_absorption_bars` structural `ABSORPTION`
  prints within `h3.cluster_window` bars, level-identity within
  `context.level_identity_atr_frac`×ATR, each within
  `context.level_atr_mult`×ATR of a 1M swing level; fire toward the level
  (`_SH3`). All parameters founding config, registry-cited.
- **Origin:** founding spec (as H1).
- **Status:** **signal-live** (S0-H3).
- **Latest review:** keep-watching (2026-08-19, review R1 — 0 backtest
  fires, 3 forward; the level list needs confirmed 1M swings to exist).
- AUDIT: PASS with note — the founding spawn also directioned by
  phase/range context; the bare row directions purely *through the level*
  (the claim as written). Zone growth, breakout confirmation, and the OCO
  logic are recipe layer.

## H4
- **Claim:** In an established trend, a quiet (low-volume) pullback
  resolves with trend resumption.
- **Firing condition:** *qualified* `NO_SUPPLY` → +1 / `NO_DEMAND` → −1
  per 1M bar (`_s_h4`) — the classifier's qualification (trending phase +
  active pullback, classifier.py:103-108) is exactly the founding context,
  computed mechanically.
- **Origin:** founding spec (as H1).
- **Status:** **signal-live** (S0-H4). Known property: extremely sparse on
  1M under frozen thresholds (T3 finding — the phase gate rarely opens;
  n≈1/month; see H10 for the re-anchored variant).
- **Latest review:** keep-watching (2026-08-19, review R1 — 7 fires, 0
  hits; too sparse for any criterion to bite).
- AUDIT: PASS. Pullback-mean confirm, structural-break refute, pullback
  stop = recipe layer.

## H5
- **Claim:** A buying climax that extends far above its trend mean
  mean-reverts (climax-extension fade; registered short-side only).
- **Firing condition (DRAFTED 2026-08-20, ratification pending):**
  structural `BUYING_CLIMAX` with extension — `close − SMA20(1M closes)
  ≥ 2.0 × ATR(1M)` → fire −1 (short-side only, per the founding
  registration; no mirror). Values cited to founding `h5.extension_atr`
  (2.0) and `h5.ma_period` (20); INTERPRETATION FLAG: the founding spec
  was signal-TF-flavored — the bare row reads both on the 1M pipe like
  every other row; operator may re-anchor at ratification.
- **Origin:** **founding-anatomy / fresh-start** (operator decision
  2026-08-20: REVIVE-AS-NEW — data-innocent birth, revived without its
  lost rationale; the pre-crash disable rationale stays lost, register
  finding H5-audit).
- **Status:** **signal-live** (S0-H5, event-derived, ratified 2026-08-20 —
  read on the SIGNAL TF (15M) per its founding origin; a 1M variant, if
  ever, is a separate hypothesis).
- **Latest review:** keep-watching (rows begin at the next run).

## H6
- **Claim:** A wide-spread rejection bar at a session extreme (measured
  day-relative, volume-agnostic) reverses away from the extreme.
- **Firing condition:** **not written** — definition-pending. Missing
  pieces, named: day-relative spread percentile threshold; session-extreme
  proximity band (k×ATR); close_pos and wick_frac thresholds. All are
  registered free parameters (two-layer form, candidate register
  2026-08-13) reserved for walk-forward — a bare variant would need an
  operator ruling picking provisional values or a parameter-free
  formulation.
- **Origin:** data-born 2026-08-13 (06:56Z Asia-high rejection; register
  items 8–9). Cross-ref: audit/candidate_hypotheses.md H6.
- **Status:** **signal-live** (S0-H6, ratified 2026-08-20): proximity
  0.25×ATR(15M); day-relative spread ≥ p90 over a trailing 480-bar
  window (the window length is an implementer constant, registry-flagged
  operator-adjustable); close_pos ≤ 0.25 / ≥ 0.75; wick ≥ 0.33;
  volume-agnostic. Walk-forward may still re-tune (two-layer form
  preserved).
- **Questions:**
  - **Q1-H6** (registered 2026-08-22, register 58): PREDICTION — S0-H6's
    London SUPPRESSION (−34.2pp conditioned, n=31 backtest, conditioning
    matrix) PERSISTS forward: the signal actively misleads in London.
    GRADING: ≥30 forward London-session fires; initiation convention;
    conditioned baseline; weekly matrix. IF YES: the composite action is
    a SUPPRESSION RULE (H6-not-in-London), registered THEN, not now.
    DISCOUNTS: best-of-many + single-month.
    **GRADED: YES (2026-08-27, register 92; enacted on row-level
    review per the register-91 rule).** Forward London home
    initiation 3/40 (7.5%) at the conditioned base (7.0%), collapsed
    from the founding 16%; 0 hits on 7 of 9 days; date table and
    reconciliation in the register entry; row file fires.csv. The
    suppression composite may now register — register-now-or-hold
    is the operator's open choice on the dashboard queue.
    **AMENDED: YES → PARTIAL (2026-08-27, register 93; logged
    correction, the enacted YES preserved above).** The prediction
    claimed persisting BELOW-CHANCE suppression; the rows show
    AT-CHANCE (7.5% vs 7.0% current conditioned base; the current
    emission's backtest cell is also at-chance, 12.9% vs 12.9%).
    The practical claim holds (no usable information in London);
    the mechanism claim (active misleading) does not. Basis error
    recorded; bases-confirm rule registered (conditioned bases from
    the current emission at enactment, never memory). Composite
    ruling: HOLD — re-proposes only if below-chance suppression
    reappears on fresh accrual. Reviewer strike logged.
  - **Q2-H6** (registered 2026-08-23, register 64; the scalp thread's
    FIRST question, minted through the census entry's own gate):
    PREDICTION — S0-H6's net 0.5×ATR/5-bar reach (33.9% backtest,
    +22.8pp above B-RANDOM's floor, clear of its full member range,
    bar-persistence census) PERSISTS in forward accrual ABOVE its
    matched floor's full member range. GRADING: ≥30 forward fires
    (home; away cells post-validation); census conventions
    (net-of-spread reach, ensemble floors). NO SCALP RECIPE registers
    unless this grades YES. IF YES (register 64 amendment, 2026-08-23):
    the recipe must be TARGET-BASED (resting order at the reach level;
    touch = fill, queue-risk optimism stated WITH a haircut assumption —
    e.g. touch must exceed the level by one tick to count as filled —
    proposed at registration, operator-ratified; register 65) — the
    time-exit variant is
    RULED OUT by the expectancy curve (cumulative net median
    non-positive at all k; peak-k=2 at −0.10). STATUS:
    pending-conditions.
    **GRADED: YES (2026-08-27, register 92; enacted on row-level
    review per the register-91 rule; the conditional resolved on the
    stated floor).** Net 0.5×ATR/5-bar reach 18/62 = 29.0% forward
    home vs the B-RANDOM member range [5.7 .. 12.8] — exceeds the
    range max 2.3×; gross 38.7%, touch-bar median 2, net touches on
    9 of 10 days; date table in the register entry; row file
    bar_persistence_fires.csv. THE CHAIN ACTIVATES: target-based
    recipe design → 0.5pt haircut ratification → scalp recipe
    registration, each its own front-door step, nothing auto-built.
  - **Q3-H6** (minted and graded 2026-08-28, register 99;
    prereg_Q3-H6 counted before reading): PREDICTION — S0-H6's net
    0.5×ATR/5-bar reach clears its floor's full member range on each
    away instrument in forward accrual; one grade per instrument,
    ≥30 forward fires, rows-confirm on bar_persistence_fires.csv,
    current-emission floors (bases-confirm). **GRADED: YES × 3** —
    ger40fut 35.8% (n=81) vs range max 18.7; nas100fut 29.0% (n=69)
    vs 19.2; us30fut 41.9% (n=62) vs 16.7; date tables in the
    register entry. Consequence enacted: register 94's evidence base
    amends to four-instrument; the R-SCALP-H6 arms' away rows carry
    claim status.
- **Latest review:** keep-watching (rows begin at the next run).
- AUDIT: PASS (parameters ratified; the anatomy's confirm/refute/stop
  stay recipe layer in the candidate register).

## H7
- **Claim:** Quiet decline at a session extreme is disguised accumulation:
  effortless (low-volume) weakness reverses UP once selling fails to
  attract participation (mirror: quiet advance at a high reverses down).
- **Firing condition (bare variant, signal-live):** `SEQUENCE_N` (=2)
  consecutive same-direction `EFFORTLESS_*` structural prints → fire
  AGAINST the drift (`_s_h7`). AUDIT FLAG: the registered anatomy's
  **session-extreme proximity is a walk-forward free parameter and is NOT
  applied** — the bare row grades the claim direction without the location
  condition; treat readouts as the unconditioned variant.
- **Origin:** data-born 2026-08-13 (tracked EFFORTLESS_DECLINE signal,
  standing ruling 1; candidate register H7 — the falsifiable core "quiet
  ages, participation kills" is recipe/refutation layer, preserved there).
- **Status:** **signal-live** (S0-H7, bare variant). **Grading: BOTH
  modes** (register 36) — directional (the claim) and either-direction
  (movement), reported side by side.
- **Movement-not-direction finding (2026-08-18/19, recorded per operator
  order):** both directions of the effortless sequence read above chance
  in the July window (claim direction 29.5%, retired continuation
  direction 30.4%, vs ~22% per-direction chance) — the print localizes
  VOLATILITY, not direction; the either-direction grading now measures
  that property explicitly, and the directional edge question stays open.
- **Questions:**
  - **Q1-H7** (migrated from Q-H7-GEO, 2026-08-22; description: GEO —
    geography): PREDICTION (dated 2026-08-19): S0-H7's lift is positive
    on European indices (uk100, ger40) and absent on US ones (nas100,
    us30) in FORWARD windows — the split persists. GRADING: INITIATION
    convention; same ≥30-post-validation-episode gate as Q1-H1. STATUS:
    pending-conditions.
- **Latest review:** keep-watching (2026-08-19, review R1).
- **Standing adverse evidence, on the record:** the event study reads
  effortless declines as continuing (−19bps excess at +20, n=16), and the
  retired continuation-direction row measured 30.4% (34/112) continuation
  precision vs ~23% chance in July. H7 bets against this; the scoreboard
  now grades that bet directly.

## H8
- **Claim:** Reversal-signature bar anatomy (upthrust/spring) predicts
  imminent range expansion irrespective of direction.
- **Firing condition:** structural `UPTHRUST` or `SPRING` per 1M bar
  (`_s_h8` — same prints as S0-H2, DIFFERENT claim and grading).
  **Grading: either-direction** (register 36 mode): precision = a
  qualifying move follows in EITHER direction; chance baseline = the
  either-direction base rate (own registered baseline, shown per window).
  Free parameters (bracket buffer, fill window) remain walk-forward
  recipe layer. **SHARED CONDITION (register 37):** these are H2's fires,
  copied (`DERIVED_FIRES`) — one condition, two gradings; never
  double-count.
- **Origin:** data-born 2026-08-13 (2026-08-11 10:27Z/15:47Z annotations).
  Cross-ref: candidate register H8; expansion study = its evidence
  instrument. **Standing adverse evidence:** expansion-vs-spread readouts
  (register: "evidence adverse").
- **Status:** **signal-live** (S0-H8, either-direction mode; operator
  order 2026-08-19 resolved the grading-model mismatch by defining the
  mode).
- **Latest review:** keep-watching (2026-08-19, review R1 — first
  readout).
  **EXPIRY RE-READ, RULED (the sitting, operator + reviewer,
  2026-12-21; register 152): the at/below-base verdict STANDS;
  closed.** Forward, initiation convention: S0-H8 fires begin a
  qualifying move less often than the either-direction base on 4 of 4
  legs (−5.3 / −1.5 / −7.0 / −5.2pp on 2,685–3,342 fires per leg), 18
  of 20 session cells below base (reports/sitting/h8_expiry_reread.md).
  The 4-of-4 negative is tagged **NAMED (not minted) — "H8-inverse"**:
  the observation that these prints precede FEWER moves than chance.
  It has no H-number, no row and no grading; it mints only through the
  front door with an operator mechanism sentence (the register-97
  pattern: parked with reasons, revisitable only by registration).
- AUDIT: PASS under the either-direction mode.

## H9
- **Claim:** Persistent lower-TF directional pressure that recruits
  expanding participation at the parent timeframe precedes continuation
  beyond what the parent label alone predicts; pressure without
  participation expansion does not.
- **Firing condition (pre-registered 2026-08-19, changeable only by
  re-registration):** a migration chain reaching **depth ≥ 2**, fire
  stamped at the completing event's close, in the chain's direction
  (event-derived row: `scoreboard.h9_fires`, `H9_CHAIN_DEPTH_MIN`
  registry-cited). Recruitment measurement unbiased since register 28;
  the recruited/unrecruited split stays the falsifiable second clause at
  walk-forward.
- **Origin:** data-born 2026-08-14 (week-review; candidate register H9).
  Cross-refs: migration study; forward readout; cascade analysis 3a0988b.
- **Signals:**
  - **S0-H9** (migrated, history attached): pooled depth-≥2 chains —
    **labeled "recruitment-agnostic — does not test the claim's core"**
    (audit F3). [Flagged for the next sitting: operator may retire S0-H9
    if the pooled configuration isn't worth continued measurement;
    default = keep running.]
  - **S1-H9** (registered 2026-08-20, register 49; resolves F3):
    RECRUITED-ONLY depth-≥2 chains — the claim's falsifiable core.
    Signal-live now; EXPECTED STARVED at current n (July: 16/89 forward
    chains recruited), stated at registration.
- **Questions:**
  - **Q2-H9** (registered 2026-08-22, register 58; operator-designated
    number — Q1-H9 unassigned): PREDICTION — S0-H9's NY-session lift on
    nas100 (+34.2pp conditioned, conditioning matrix) PERSISTS in forward
    accrual. GRADING: ≥30 forward NY-session fires POST-VALIDATION
    (nas100's evening gates this clock); initiation convention;
    conditioned baseline; the weekly matrix is the instrument. TENSION
    STATED HONESTLY: H9's family reads forward-negative overall — this
    cell bets a session-specific exception AGAINST its own family trend.
    DISCOUNTS: best-of-many + single-month. STATUS: pending-conditions.
- **Status:** **signal-live** (2 signals, 1 question pending).
- **Latest review:** keep-watching (per signal).
- AUDIT: F3 RESOLVED by the S0/S1 split (claim kept).

## H10
- **Claim:** In an established 1-minute trend, no-demand/no-supply prints
  in the trend's direction signal continuation.
- **Firing condition:** structural `NO_SUPPLY`/`NO_DEMAND` with 1M
  `trend == dir` and `trend_age ≥ 10` (T1d's measured conditions exactly,
  no phase gate) → fire in trend direction (`_s_h10`;
  `ESTABLISHED_TREND_AGE` registry-cited).
- **Origin:** data-born 2026-08-17/18 — the timeframe question via the
  T1/T1d censuses; an **H4 variant re-anchored to 1M**. Cross-refs: lab
  serials T1d, T3 (transplant-null), T3b (pre-sketch — superseded by this
  entry as the signal-layer read; the recipe-layer T3b build remains
  next lab cycle's first candidate).
- **Status:** **signal-live** (S0-H10).
- **Latest review:** deprioritize (2026-08-19, review R1 — at/below
  chance in both windows, n=293 backtest, per the register-36 criterion;
  evidence keeps accruing free; the T3b recipe-layer question and any
  status change are the operator's queue decision).
- **Label resolution (the sitting, 2026-08-28, register 88):**
  deprioritize ENACTED under the ratified criteria — S0-H10 accrues
  free, no active workstream; any revival is a fresh review call.
- AUDIT: PASS. First readouts at/below chance (18.8% backtest, 7.1%
  forward vs ~23%) — evidence, not verdict.

## H11
- **Claim:** Price entering a low-volume price zone traverses it faster
  than baseline; entering a high-volume node it stalls or reverses at
  above-baseline rates.
- **Firing condition:** **not written** — definition-pending. Parameters
  to pre-register BEFORE any computation: price bucket size, rolling
  lookback, node/gap thresholds. Grading is behavioral/either-direction
  (traversal speed and stall/reversal rates need their own grading model —
  to be defined with the parameters). Also noted as a candidate
  CONDITIONER for existing signals (location machinery, the H6 thread) —
  the session volume profile sense-organ (register 16, backlog #2) is the
  natural instrument.
- **Origin:** data-born 2026-08-19 — operator volume-profile question +
  institutional-execution thought experiment. **Causal story (recorded per
  the origin note):** institutions execute size where they found liquidity
  before — high-volume nodes mark standing interest that absorbs or repels
  price; low-volume gaps mark prices where no business was done and none
  defends them, so price traverses fast because nobody trades there.
- **Status:** **signal-live** (S0-H11, ratified 2026-08-20): bucket 4.0
  pts, lookback 5 sessions, node = p90 / gap = p10 of the trailing
  profile. THE ROW GRADES THE TRAVERSAL CLAUSE (directional fire into a
  gap bucket, direction of travel); the NODE-STALL clause needs its own
  grading mode — registered pending sub-question. TWO STANDING FLAGS:
  (a) the weak-persistence measurement (next-session profile corr ~0.13,
  K=5 best-of-weak-field) stands as the premise's own first stress — the
  row tests exactly this; (b) the bucket is HOME-DERIVED — other
  instruments' cells carry a mis-scale caveat until per-instrument
  values are ratified.
- **Signals (addendum, register 56):**
  - **S1-H11** (registered 2026-08-22; the NODE-STALL clause, grading
    mode RATIFIED as **SUPPRESSION**): fires on entry INTO a high-volume
    node bucket, travel direction; **the claim succeeds when initiation
    lift is NEGATIVE** (node entries suppress episode-begins below their
    class-conditioned baseline). A positive lift REFUTES the stall
    clause. Closes the register-46 sub-question.
- **Questions:**
  - **Q1-H11** (registered 2026-08-22, register 58): PREDICTION — S0-H11's
    Overlap-session lift (+39.3pp conditioned, n=40 backtest,
    conditioning matrix) PERSISTS in forward accrual. GRADING: ≥30
    forward Overlap-session fires (post-validation for away instruments);
    INITIATION convention; conditioned baseline; the weekly conditioning
    matrix (Part C) is the grading instrument. DISCOUNTS STATED:
    best-of-many (the cell was selected from a scanned matrix) and
    single-month backtest. STATUS: pending-conditions. No composite mints
    unless YES.
    **GRADED: NOT CONFIRMED (the sitting, operator + reviewer,
    2026-12-21; register 152).** Graded on the registered instrument —
    the conditioning matrix, whose hit is NON-DIRECTIONAL (an episode
    in either direction begins in the fire's forward hour; registers
    52/53, quoted in reports/sitting/q1_h11_package.md). Home leg,
    Overlap, forward: 54 hits of 179 fires, 30.2% against a
    state-conditioned base of 30.4% — lift −0.2pp against the backtest
    cell's +38.4pp (n=40). The lift did not persist. Descriptive, not
    graded: 17 of 179 (9.5%) were followed by an episode in the fire's
    own direction. INSTRUMENT DEFECT, a finding of the same sitting:
    the matrix emitted cell totals only, so no row file could
    reproduce its hit column; repaired — the matrix now emits both hit
    columns and its own row file, and every cell is pinned
    reproducible (tests/test_conditioning_matrix_rows.py). No
    composite mints. S0-H11's rows accrue unchanged.
  - **Q2-H11** (registered 2026-08-28, the sitting, register 88;
    prereg_Q2-H11 counted): PREDICTION — the ger40fut S0-H11 ×
    R-NEXIT-EARLY × London cell RETAINS POSITIVE NET and floor
    clearance at ≥30 FURTHER forward London trades (accrual from
    mint). Founding cell verified at mint: forward net +158.6 pts,
    n=43, median +1.5. MECHANISM SENTENCE (operator ruling
    2026-08-28, register 89 — REWORDED to the minimum the data
    supports; prediction, clock, and conditions unchanged): "H11
    map-events carry their edge in ger40's home session, where
    story-exits protect young trades." [Superseded original, kept
    per the append-only convention: map-events fire most
    meaningfully in ger40's home session, and story-exits protect
    young trades where the four-window calendar chops holds.]
    PROVENANCE: two-lens
    convergence (register-84 separator survivors + net-ledger
    forward-positive top cell); post-hoc discovery discounts apply.
    Census conventions; ex-lockbox (register 85); NO recipe until
    graded. STATUS: pending-conditions; clock on the dashboard.
    **GRADED: NOT CONFIRMED, CLOSED (the sitting, operator + reviewer,
    2026-12-21; register 152).** At the registered 30th further London
    trade (2026-09-04): net +43.0 points — positive — but median −6.00
    (−0.168 ATR) against a London-only B-RANDOM member maximum of
    −0.028 ATR (20 members, identical management): floor clearance
    −0.139 ATR. The prediction needed both; it kept the net and lost
    the floor. THE FORWARD READ, trades 31–244 (through 2026-12-18),
    recorded and never part of the grade: 214 trades, net −481.9,
    median −3.75, win rate 40.2%. No recipe.
- **Latest review:** keep-watching (rows begin at the next run).
- AUDIT: PASS — both claim components now measurable (traversal S0,
  stall S1-suppression).

## H12
- **Claim:** A zone showing repeated visits with elevated volume,
  diminishing range-per-unit-volume, and drying pullback volume precedes a
  directional move away from the zone in the absorber's direction.
- **Firing condition:** **not written** — definition-pending. Sequence
  parameters to pre-register: minimum visits, visit window, and the
  mechanical definitions of "diminishing range-per-unit-volume" and
  "drying pullback volume". Directional grading (the absorber's direction
  signs the fire).
- **Origin:** data-born 2026-08-19 — same operator thought experiment as
  H11. **Causal story:** a large buyer (seller) absorbing supply (demand)
  at a level caps the range produced per unit of volume while refilling;
  when opposing pullback volume dries up, the absorber's inventory is
  complete and price moves away in their direction. **Cross-reference:**
  the multi-visit COMPOSITE of H3's single-cluster claim — H3 fires on one
  absorption cluster; H12 requires the repeated-visit sequence with the
  exhaustion signature.
- **Status:** **signal-live** (S0-H12, ratified 2026-08-20): zone = 1M
  swing level ± 0.25×ATR(15M); visit = band entry after leaving by > band
  width; ≥3 visits within 90 min; strictly diminishing per-visit median
  range-per-unit-volume; pullbacks drying (mean rel_volume < 0.7 and
  each quieter); fire at the completing visit's close, direction = the
  higher-volume approach side.
- **Latest review:** keep-watching (rows begin at the next run).
- AUDIT: PASS (mechanical conjunction; every threshold ratified or
  founding-cited).

## H13
- **Claim:** After price breaks out of the session value area on declining
  volume and reclaims it on expanding volume, it continues toward the far
  side of the value area.
- **Origin:** external trader advice via the operator, 2026-08-20 —
  **source description, verbatim:** *"I wait for the market to show it's
  hand first, and it always does. Draw the volume profile over the
  session. Shows you where the most money traded. That's the value area.
  Now the trade. Price drops below the value area low. The second it
  does, your eyes go on the volume bars. If they are declining, nobody is
  really selling and the money isn't following price lower. Then the
  buyers step in and form a wall the sellers can't push through. There's
  the bubble, sellers getting absorbed. So price gets pulled back towards
  the money. When it closes back inside the value area, and the volume
  bars grow again, that's your long. Stop below the low. Target the value
  area high, right back into the money."*
- **Lineage:** the composition of the operator's H11/H12 origination
  questions (2026-08-19) with the externally-sourced reclaim trigger —
  the register's FIRST COMPOSITE born from its own prior entries.
- **Cross-references:** H11 (geography — the value area is its map), H4
  (the fade anatomy), H2 (the spring shape at a level), H12 (the
  mechanism's causal story).
- **Signals:**
  - **S0-H13** (pre-registered then implemented 2026-08-20, register 50):
    value area = central 70% volume band of the trailing profile (POC
    expansion; H11's ratified bucket 4.0 / lookback 5); break = 1M close
    beyond the band edge; fade = excursion mean rel_volume < 1.0 vs the
    session-time baseline AND last excursion rv ≤ first (the registered
    reading of "declining" — a stricter monotone variant would be a new
    S-number); reclaim = close back inside with rel_volume > 1.0; fire at
    the reclaim close toward the far edge. Expected fire rate LOW
    (multi-clause conjunction) — stated at registration.
- **SCOPE NOTE:** the absorption clause (the buyers'-wall mechanism —
  "the bubble, sellers getting absorbed") is DELIBERATELY OMITTED from
  S0 — unmeasurable at our resolution without the dwell-time and
  cumulative-signed-volume organs (#4/#5); a richer S<k> may add it when
  those exist. S0 tests the tradeable skeleton: break, fade, reclaim,
  continuation. The source's stop/target geometry (stop below the low,
  target the far edge) is NOT part of the signal — recipe-layer material,
  noted for the future level-based grammar extension.
- **Status:** **signal-live** (1 signal). Grading: directional, standard
  yardsticks, standard sessions; conditioned-baseline check n/a.
- **Latest review:** keep-watching (record opens at the next run).
- AUDIT: PASS (every parameter cites the registry or H11's ratified
  config; the one new value — the 70% band — was operator-specified at
  registration).

## H14
- **Claim:** Counter-trend No Demand / No Supply prints in an established
  trend mark absorption and precede trend continuation.
- **Origin:** the parked T1d contra-direction curiosity (2026-08-17;
  minted at the 2026-08-22 sitting, register 56).
- **Signals:**
  - **S0-H14** (registered 2026-08-22): structural ND/NS AGAINST the 1M
    trend's direction with trend_age ≥ 10 (the mirror of H10's
    trend-matched configuration); fire WITH the trend.
- **Status:** **signal-live** (1 signal).
- **Latest review:** keep-watching (record opens at the next run).
- AUDIT: PASS (all parameters registry-cited; exact mirror of S0-H10).

## H15
- **Claim:** A range sweep followed by aggressive traversal to the
  opposite boundary continues toward the range's volume center.
- **Origin:** operator-relayed external advice (docket #13, 2026-08-20;
  minted 2026-08-22). **Original six-clause schematic, preserved
  verbatim as future S<k> material:** range consolidation → sweep of one
  side → aggressive traversal breaking the opposite side → retrace toward
  the range's PoC → reaction → entry, stop outside the range. (The
  retrace/reaction/entry clauses await organs and level-plumbing; the
  stop geometry is recipe layer.)
- **Signals:**
  - **S0-H15** (registered 2026-08-22; deliberately LOOSENED three-clause
    skeleton — the H12/H13 starvation lesson applied): RANGING phase +
    sweep print beyond the phase tracker's own range boundary + close
    beyond the OPPOSITE boundary within 30 min → fire toward the trailing
    profile's PoC. Parameters RATIFIED 2026-08-22
    (register 57) as derivation-stated: range = the phase tracker's own
    ranging object (no new free parameter — the best possible
    derivation); speed limit = 30 min (measured t-MFE medians 25–33 min).
- **Status:** **signal-live** (1 signal).
- **Latest review:** keep-watching (record opens at the next run).
- AUDIT: PASS with the two flags above.
- **Parked S-variant note (register 79, external advice
  operator-relayed 2026-08-24; NO BUILD until H15's own record
  justifies variants):** entry at the sweep-termination zone (the
  stop-cluster side) versus after-reclaim — mechanism quote as relayed:
  "the fill you want is where the stops were run, not after the reclaim
  confirms; the reclaim is the exam, the sweep extreme is the price."
  A future S-number configuration, registered then, not now.

## H16
- **Claim:** The opening session's direction predicts the closing
  session's direction.
- **Origin:** external literature — Gao, Han, Li & Zhou, *Journal of
  Financial Economics* 2018 (first half-hour return from prior close
  predicts last half-hour return; stronger on volatile/high-volume/
  macro-news days, FOMC R² ~11%; survives reasonable costs; holds across
  international index ETFs). Minted 2026-08-22 (docket #14). Fills the
  session-boundary coverage hole.
- **Signals:**
  - **S0-H16** (registered 2026-08-22, event-derived): fire at the
    closing window's open (native close − 30 min), direction = the
    opening window's return sign (first-window return measured from the
    PRIOR session close to the price 30 min after the native open; GHLZ
    construction adapted to each instrument's native calendar). Graded on
    the standard yardsticks for board comparability, with a bespoke
    RETURN-SIGN companion readout (its native exam) reported
    census-style alongside (`h16_native_companion` in the scoreboard
    JSON). One fire per session per instrument.
- **Questions:** macro-day amplification RESERVED as a future Q-number
  (not yet registered).
- **Status:** **signal-live** (1 signal).
- **Latest review:** keep-watching (record opens at the next run).
- AUDIT: PASS (window construction literature-cited; 30-min window
  operator-ordered).

---

## Retired signal rows (register 35 sweep — no third category)

- **S-TEST** (bare test prints): RETIRED. TEST is the founding
  *confirmation* pattern (RULES Sec 0) — recipe layer under the
  pure-signals doctrine, preserved in the recipes section. Bare readout
  at/below chance (21.2% backtest, 3.6% forward).
- **S-ND-NS** (bare no-demand/no-supply, unconditioned): RETIRED. An
  unconditioned fragment of H4/H10 — measured at chance (24.2% vs ~23%,
  n=2046); the conditioned versions are the registered hypotheses; a
  duplicate row adds noise, not information. Its one distinctive readout
  (49% coverage, high-noise early warning) is recorded here for the
  future recall question.
- **S-EFFORTLESS-SEQ (continuation direction)**: RETIRED as mis-mapped —
  it graded the OPPOSITE of H7's registered claim. Its readout survives
  as H7's standing adverse evidence (above). Replaced by S0-H7 (claim
  direction).

## Recipes (historical spec — NOT hypotheses; frozen_v1 baseline record)

The founding H1–H5 machinery — confirmation windows, TEST-of-signature and
midpoint confirms, strength ledger, MTF gates, refinement micro-loop,
signature/pullback/zone stops, 2R exits, EOD discipline — is the
**recipe layer** (RULES v3.1; engine/hypotheses.py SPECS). It runs
untouched in frozen_v1 on paper as the null-baseline record. Under the
pure-signals doctrine it is graded as `founding_recipes_at_confirmation`
in the scoreboard, kept distinct from signal rows. Candidate recipe
layers (H6–H9 confirm/refute/stop anatomy; H7's "quiet ages,
participation kills" core) stay frozen in audit/candidate_hypotheses.md
for walk-forward.

## H17
- **Claim:** A climax reversal signal followed by absorption within five
  bars — effort meeting a quiet counter-party — marks a genuine
  exhaustion turn: the two-chapter story (exhaustion needs absorption to
  become reversal).
- **Origin:** COMPOSITE, front door (register 76; narrative doctrine
  register 69): the survey's focal family — S0-H1 × absorption
  consistency-notable at register 73 amendment (all four cells
  same-signed: +11.3/+11.6pp backtest, +5.1/+5.4pp forward), mechanism
  and prediction pre-registered before the survey existed (register 71
  pilot). Operator mechanism sentence approved 2026-08-24.
- **Signals:**
  - **S0-H17** (registered 2026-08-24): anchor S0-H1 fire + absorption
    sequel (S0-H3 signature, narrow-loud quadrant bar, or qualifying
    TEST print — survey vocabulary, register 73 cited) within 5 bars;
    direction = the anchor's reversal call; one composite fire per
    anchor, first qualifying sequel consumes it.
- **Status:** **signal-live** (statistic shape at mint: cross-window
  consistency, field-priced).
- **Tag:** **EXPIRED** (operator ruling 2026-12-22; register 154;
  MEASUREMENT ONLY — the row keeps emitting, register 155) — the
  kill-discipline tag set's terminal tag (docs/EXPLORATION_PROGRAM.md
  §0.6): built and measured; failed its own floors. The composite read
  deeply negative at scale on the doctrine's named arbiter window
  (register 138 b1), and clause 3 fired on it (register 152). It
  re-opens only by re-registration on new evidence. MECHANICS,
  UNCHANGED AND FLAGGED: the Status line above stays `signal-live`
  because the row still emits — the journal's sentence arms, R-NEXIT-SENT
  among them, consume the composite's fires, and retiring the row
  would change the journal. Whether the row is retired is not ruled.
- **Latest review:** rows begin at the next run.

## H18
- **Claim:** A gap-traversal signal followed by a same-direction
  effortless print within five bars — travel meeting no opposition —
  continues: the map says vacuum, the tape confirms no resistance.
- **Origin:** COMPOSITE, front door (register 76): the S0-H11 ×
  effortless-same consistency pair (register 73 amendment; +20.1pp
  backtest n=51, +22.9pp forward n=20, positive payoff both windows).
  Operator mechanism sentence approved 2026-08-24.
- **Signals:**
  - **S0-H18** (registered 2026-08-24): anchor S0-H11 fire +
    same-direction EFFORTLESS print within 5 bars; direction = the
    traversal direction.
- **Status:** **signal-live** (statistic shape at mint: cross-window
  consistency, field-priced).
- **Tag:** **EXPIRED** (operator ruling 2026-12-22; register 154;
  MEASUREMENT ONLY — the row keeps emitting, register 155) — the
  kill-discipline tag set's terminal tag (docs/EXPLORATION_PROGRAM.md
  §0.6): built and measured; failed its own floors. The composite read
  deeply negative at scale on the doctrine's named arbiter window
  (register 138 b1), and clause 3 fired on it (register 152). It
  re-opens only by re-registration on new evidence. MECHANICS,
  UNCHANGED AND FLAGGED: the Status line above stays `signal-live`
  because the row still emits — the journal's sentence arms, R-NEXIT-SENT
  among them, consume the composite's fires, and retiring the row
  would change the journal. Whether the row is retired is not ruled.
- **Latest review:** rows begin at the next run.

## H19
- **Claim:** A probe-failure reversal signal followed by continued
  wide-loud effort in the anchor bar's own close direction within five
  bars is NOT the start of the claimed reversal — a SUPPRESSION/FADE
  configuration, and it says so.
- **Origin:** COMPOSITE, front door (register 76): the S0-H2/S1-H2 ×
  opposing consistency pairs (register 73 amendment; direction-agnostic
  lift consistently NEGATIVE). The origin evidence supports SUPPRESSION
  of the reversal claim; the fade DIRECTION is a configuration choice,
  not an evidenced direction — stated here and in the module. Operator
  mechanism sentence approved 2026-08-24.
- **Signals:**
  - **S0-H19** (registered 2026-08-24, SUPPRESSION/FADE): anchor S0-H2
    fire + opposing sequel (wide-loud closing in the anchor bar's own
    close direction — survey vocabulary as computed; the survey
    docstring's "(against the predicted move)" gloss was anchor-specific
    and is corrected at register 76) within 5 bars; fire direction = the
    FADE of the anchor's reversal call.
- **Questions:**
  - **Q1-H19** (registered 2026-08-25, register 80): PREDICTION —
    S0-H19 under R-ARM15 management, London session, RETAINS positive
    median-per-trade (founding cell: +7.1 pts median, n=63 pooled) and
    CLEARS its session-scoped baseline floor in forward accrual.
    GRADING: ≥30 forward London trades pooled across CANONICAL
    instruments (per-instrument reported; pooling PROVISIONAL until
    the validation evenings). PROVENANCE, stated: POST-HOC — the cell
    was found by the operator's session-cut of the journal
    (2026-08-25); seasonality (single-month) and best-of-many
    discounts apply. MECHANISM SENTENCE: probe-failure fades need room
    then protection — the armed trail is that shape, and London is
    where probes fail into effort. NO recipe scoping, NO live-signal
    gating: the question grades first.
    ANNOTATION (register 85, 2026-08-27): the founding cell FAILS
    re-verification on the excluded cut — ex-lockbox pooled median
    −7.29, n=62 (registered +7.1, n=63). Zone decomposition: working
    set +30.32 (n=24) · lockbox slice +3.75 (n=15, excluded by the
    ruling) · forward −16.84 (n=38) — the reversal is FORWARD-DRIVEN,
    not exclusion-driven.
    **GRADED: NO (the sitting, operator + reviewer, 2026-08-28;
    register 88 — the register's first grade, enacted by the
    operator on an operator-found cell).** Forward London pooled
    median −16.84 (n=38); 27/38 losers; all four instruments
    negative-median (ger40 −6.54 / uk100 −15.86 / us30 −18.49 /
    nas100 −40.16); regime split ISO week 34 net +95.6 vs week 35 net −640.2;
    capture-failure texture: twelve losers with MFE ≥ 40 pts (range
    43.9..216.5 — reviewer count; the sitting's "ten" was the
    operator's cut, drift stated). The fade-direction
    re-registration is NOT exercised off this window
    (fitting-to-the-grade barred); S0-H19's row accrues unchanged.
- **Status:** **signal-live** (statistic shape at mint: cross-window
  consistency of a NEGATIVE, field-priced; suppression grading reads
  negative anchor-claim lift as the sentence winning).
- **Tag:** **EXPIRED** (operator ruling 2026-12-22; register 154;
  MEASUREMENT ONLY — the row keeps emitting, register 155) — the
  kill-discipline tag set's terminal tag (docs/EXPLORATION_PROGRAM.md
  §0.6): built and measured; failed its own floors. The composite read
  deeply negative at scale on the doctrine's named arbiter window
  (register 138 b1), and clause 3 fired on it (register 152). It
  re-opens only by re-registration on new evidence. MECHANICS,
  UNCHANGED AND FLAGGED: the Status line above stays `signal-live`
  because the row still emits — the journal's sentence arms, R-NEXIT-SENT
  among them, consume the composite's fires, and retiring the row
  would change the journal. Whether the row is retired is not ruled.
- **Latest review:** rows begin at the next run.

## H20
- **Claim:** A wide-bar close-through of a session extreme (the same
  conditioned wide-bar class the retest anchor fires on; resolution =
  the close beyond the level, not a rejection back inside) initiates
  continuation in the break direction.
- **Origin:** operator gap-analysis 2026-08-31 (the extreme-interaction
  vocabulary graded only the rejection outcome; the close-through
  outcome was unnamed) + an external practitioner block recorded
  verbatim as PRIOR in the mint ticket (close-above confirmation;
  level-validity via prior sellers at the level; stop at the broken
  level). PRIORS DISTINGUISHED: the parked ORB (register 51) is
  time-anchored opening ranges — H20's level is the session extreme,
  not a clock box; the H2-family probe-failure shape (a push through
  that fails back inside) is the OPPOSITE resolution — H20 requires the
  close to hold beyond. Front door: mint_H20, counted (register 117).
- **Signals:**
  - **S0-H20** (registered 2026-08-31): the wide-bar class verbatim —
    day-relative spread ≥ p90 over the trailing 480-bar window (H6's
    constants, reused; no new thresholds); levels = the running session
    extreme BEFORE the bar and the prior session's extreme; fire at the
    bar's close when it clears the outermost tracked extreme (a close
    inside the current session's range is not a break — derived from
    the claim's wording, no new number); direction = the break;
    volume-agnostic. CONDITIONED ROW (register 47): graded against the
    wide-bar class's own chance rate, never unconditioned.
- **Status:** **signal-live** (statistic shape at mint: conditioned
  initiation lift per the register-47 convention; the wide-bar class's
  own base is the floor).
- **Latest review:** rows begin at the next run.
- **Parked S-variant note (register 117; NO BUILD until H20's own
  record justifies variants):** the practitioner's level-quality clause
  — the level carries ≥2 prior same-session rejections before the break
  ("the range is real") — is a future S1-H20 configuration, registered
  then via the front door, not now.
- **Recipe-geometry note (register 117; noted, NOT enacted):** any
  future H20 recipe's natural stop is the BROKEN LEVEL
  (retest-invalidation), not the generic 2.5×ATR disaster cap — the
  practitioner's stop, recorded for the recipe-layer discussion; no
  recipe exists and none registers without its own front-door chain.
