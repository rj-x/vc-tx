# Exploration Program — Market-Analysis Ideas Docket
**v2.8 — 2026-12-24. v2.7 → v2.8 (operator + reviewer, chat-side, unreviewed by panel): adds the volume-node location family (§4d), the approach unit and organ #7 customer (f) effort-on-approach (§1.3, §1.5), four FLAGGED constants (§8), and the volume-provenance verification (§12.13) that gates both; renumbers the two `4c` items to 4c (audit) and 4e (calendar). Wave 1 remains HELD pending R2. v2.7 — 2026-10-04 (final). Supersedes v2.6 after a confirmation pass (four residuals closed). v2.5 → v2.6: a targeted review of the kill-discipline edit (EXPIRED tag added; 2d minimum-n; neutral volume-time N; feed-skew route scoped; three DROPPED items re-tagged). Operator's ruling on kill discipline (§0.6: DROPPED is reserved for duplicates and rule conflicts; unbuildable-yet ideas are PARKED with a stated constraint and a route). Hurst, auction units and the EMT mean-selection question are restored as PARKED; every PARKED/DEFERRED item now carries a dependency route (§10b). Three items are deliberately deferred to registration and listed in §12.11 (the `NC_WINDOW` value; the VWAP anchor definition; 4b's relation to the prior-session-extremes family); everything else raised by the panel and verifiers is applied in the body. Lineage: v1.0–v1.3 single-author passes (44 findings) → five-reviewer adversarial panel + adjudication (`review/R2_ADJUDICATION.md`: 235 raw → 73 canonical; 8 root causes; 14 items dropped/deferred) → v2.0 → verification passes → v2.4. Target home: `docs/EXPLORATION_PROGRAM.md`. The register is authoritative: where this docket and a register entry conflict, the register wins and the docket is amended. Register citations above the backlog's current marker, and all chat-side evidence, are UNVERIFIED until the Wave-0 verifications (§12) close.**

**Filing note, 2026-11-28 (operator + reviewer): filed as a standing docket. Wave 1 is HELD pending the Regime Program's R2 finding (`docs/REGIME_PROGRAM_R0.md`, to follow). Wave 0 verifications (§12) may proceed; nothing in Wave 1 builds until the hold is lifted by a sitting. §0.1's time taxonomy is now the register-140 native-zone slot definition; where the two differ, register 140 wins.**

**Amendment, 2026-12-27 (operator order 01, item 5; Programme Plan E2; register 159). Three changes, made here so the docket reads as amended; nothing else in v2.8 is altered.** (1) **The Wave-1 hold is restated: Wave 1 is HELD pending R3 (plan F1)** — an ex-ante regime reader clearing on ≥ 3 legs, day-matched — or until a sitting decouples it. This supersedes "HELD pending R2" in the version line and in the filing note above; R2 is descriptive and does not gate Wave 1. (2) **§10's "Earliest first emission" dates are struck**: no item of this docket carries a calendar date for its first emission; sequencing is the Programme Plan's (`docs/PROGRAMME_PLAN.md`, stream F4). (3) **Own gates, restated for the backlog:** 4d volume nodes and customer (f) are gated on §12.13 (volume provenance); S1-H15 is gated on H15 parameter ratification; both gates stand in addition to the hold. The v2.7 labels `4c-audit` and `4c-calendar` remain aliases of 4c and 4e.

**Amendment, 2026-12-29 (operator order 02, item 0.b; Programme Plan Appendix 3 item 3). One change.** In §10b the Hurst route read "tick capture (Trade Nation consent pending)", which undid the register-157 edit: consent is on file (`docs/consent/`, verbal, 2026-12-20). The words are struck in place; **the route keeps its build gate only.** Nothing else in v2.8 is altered.

---

## 0. Rules of the road

This docket is an *ideas register*, not an evidence register. Nothing here carries a claim until it has walked the standard chain: pre-register → build → emit → luck-price → mint-on-lift → forward/sealed accrual → rows-confirm grade.

### 0.1 Time and session taxonomy (every clock value derives from this table)

| Leg | Native cash session incl. closing print (local) | Summer UTC | Winter UTC |
|---|---|---|---|
| uk100fut | LSE 08:00–16:35 Europe/London (16:30–16:35 closing auction) | 07:00–15:35Z | 08:00–16:35Z |
| ger40fut | Xetra 09:00–17:35 Europe/Berlin (17:30–17:35 auction) | 07:00–15:35Z | 08:00–16:35Z |
| nas100fut, us30fut | 09:30–16:00 America/New_York (16:00 closing cross) | 13:30–20:00Z | 14:30–21:00Z |

- Both legs of each pair open at the same UTC instant in both seasons (UK and EU switch DST on the same Sundays). Common spans start at the pair's native open.
- **DST transitions inside the Wave-1 tape:** UK/EU Sun 2026-10-25; US Sun 2026-11-01. The week between is the US-session misalignment window DATA.md records for `store.py`. **The `store.py` America/New_York fix, asserted on 15M (§12.3), is the Wave-0 gate for every US-leg emission.**
- **Provider trading day** (~22:00→21:00Z, DATA.md) is a feed artefact used only to bound the Aug 4–14 quarantine span (§0.5). Levels (§4) use native cash sessions. The per-leg nightly pause is measured from the store per date and recorded in the Wave-0 per-leg table (§12.2).
- **Slot** = 30-minute bucket indexed from the leg's native cash open (`SLOT_WIDTH`), computed in the exchange's local zone per day; a unit's slot is assigned by its **close_ts**. Out-of-session units carry `slot = none` and are excluded from slot-stratified statistics until the thin-tape probe reports.
- News-window slots are never strata (the calendar is merged after the fact).

### 0.2 Timestamp conventions and derived storage

- Store/feed **open-stamped**; engine/journal **close-stamped** (close = open + TF; DATA.md; register 131). A 15M unit closing at 13:45 comprises the 1M bars closing 13:31–13:45 (store open-stamps 13:30–13:44).
- **Every derived row carries `open_ts` and `close_ts` and is keyed by `close_ts`.** Consumers join per §1.4. Keying by open-stamp would expose close-known attributes 14 minutes early.
- Derived fields live in a **regenerated, uncommitted derived table** (`reports/derived/<organ>_<instr>.parquet`), keyed to the store's content hash, fully regenerated each campaign, carrying `n_constituents` provenance; never in `clean_finsa/`, never committed.
- **Truncation pin (register 136) for derived units:** keep only 1M bars with `close_ts <= T`, rebuild every derived unit from scratch, assert equality; one asserted row per unit type; fixtures **pre-Aug-4 or post-Aug-14** (never inside the quarantine). The Aug-4 13:56 row is a convention illustration only.
- **Composed-vs-native pin:** composed 15M OHLCV equals the native 15M store row (DATA.md); mismatch → `composition_mismatch`, unmeasurable.

### 0.3 Series rule (cash vs futures)

**Levels live on the cash series. Interaction with a level (touch, strike, dwell, breach, reclaim) is measured on the cash series during native cash hours. Outcomes are read on the futures series at the same timestamp. No basis estimate is ever used to place or test a level.** (The roll detector in §4c, the audit, uses the futures−cash basis *series* for change-point detection only.) Series map (source: register-40 validation amendments and `config.yaml`; DATA.md's registry predates the away futures and is updated in Wave 0, §12.1): uk100fut↔uk100 · ger40fut↔ger40 · nas100fut↔ustech100 · us30fut↔us30. Off-hours the cash CFD is futures-derived (DATA.md), hence cash-hours-only interaction. Cash↔futures joins are on exact `open_ts`; unmatched minutes are unmeasurable (no fill). Pairs and legs are always named with futures slugs.

### 0.4 Statistic shapes (one per artifact class)

| Class | Cell | Statistic | Null | n and measurability |
|---|---|---|---|---|
| **Harvest row** | variant × leg × window | register-105 consistency statistics; net as context | B-RANDOM ensemble range (20 seeds, registers 60/61) + selection-aware null | distinct paths (register 113); 45-row floor |
| **Census** (levels, divergence, sweeps) | condition × leg × window | outcome-rate gap in vs out | within-slot label permutation, 100 pinned seeds; **census field-count percentile** vs null = luck budget | n = distinct non-overlapping **episodes**; both sides ≥ 10; effect floor 10pp |
| **Screen** (organ fields) | family × field × signal × leg × window, per outcome panel | split above/below the field's trailing within-slot median (`PCTL_WINDOW`; mid-rank ties) vs the panel's outcome | within-slot label permutation; one budget per family; one screen-level budget (families clearing vs joint null, same permutations); `SEEDS_SCREEN` ≥ 1000 | n = distinct non-overlapping units; raw and effective n printed; both sides ≥ 10; 10pp |
| **Discovery** (motifs) | motif × leg | predictive statistic on a named outcome | max-type selection-aware null over the *searched* field; surrogates destroy shape at scale m, preserve marginals and sub-m autocorrelation (IAAFT or within-slot return shuffle) | searched field printed |

- **"Inside floors"** = the item's statistic does not exceed its own null's p95 on the stated legs. **"Informative" / "clears"** for a screen family = family-count percentile ≥ 95 **and** the cell's split ≥ 10pp beyond its own p95 on ≥ 3 of 4 legs, same sign, in non-overlapping units.
- **SCREEN-grade** is a code property: `grade = SCREEN` in the ledger schema, a router filter, and a pin asserting no SCREEN cell appears in INSIGHTS "clears" or on the WATCH page (built in Wave 0, §12.8). The conditioning matrix gains an organ dimension only when a minted hypothesis names it.
- **Cross-leg replication (≥ 3 of 4)** is the house rule; pairs share same-day shocks, so a **day-matched joint permutation** across legs is proposed to the register (§12.9) and printed beside the per-leg nulls until ruled.
- **Trigger-coupled fields** carry a class-conditioned baseline column and print their correlation with the trigger variable.
- **Block permutation** where units overlap: `BLOCK_LEN` ≥ unit length + outcome horizon.
- **WATCH selection-set impact:** any new location-family member changes the register-105 selection field; the first emission after such a change prints the WATCH percentiles before/after side by side.

### 0.5 Trailing windows, warm-up, quarantine, sealed spans

- Trailing, **strictly prior**: inputs have `close_ts < scored unit's open_ts`; lengths ledgered per consumer (`TRAIL_SESSIONS_*`); warm-up units unmeasurable.
- **Ex-lockbox** (register 85): Aug 4–14 2026 by provider days whose `close_ts` fall inside. Aggregates exclude it; **trailing and lagged inputs skip quarantined and sealed spans** (window lengthens to keep its session count), else unmeasurable. Pin: the first unit after Aug 14.
- 1M history begins 2026-07-12 (~16 pre-lockbox sessions). Items whose `TRAIL_SESSIONS_*` warm-up exceeds the pre-lockbox zone are **forward-only**.

### 0.6 Constants, tags, expiries, cap, sealed windows

- **No invented numbers.** Every constant appears once in §8, FLAGGED with authority; a reused value in a **new role is re-flagged**; no ladders unless pre-registered.
- **Tag set** (exactly one per item): `BACKLOGGED → Wave n [gate]` · `NAMED (not minted)` (customers only) · `PARKED (constraint → route)` · `DEFERRED (dependency → route)` · `EXPIRED (built and measured; failed its own floors, or reached its registered clock without a customer)` · `DROPPED (reason)`. PARKED and DEFERRED items emit nothing; **every one carries a route** (§10b) — the build or data that clears its constraint and the wave that build belongs to — and the route's build is budgeted in that wave. `EXPIRED` is the terminal tag for an item that was built and measured and either failed its own floors or reached its registered clock without a customer, per §7; it re-opens only by re-registration with a changed definition (the standing-null pattern, register 97). **Kill discipline (operator ruling, 2026-10-04):** `DROPPED` is reserved for an idea that duplicates a registered object or contradicts a house rule. An idea that cannot yet be measured — because the data is too short, too coarse, or a definition does not yet exist — is **PARKED with the constraint stated**, never dropped; a missing definition or a missing mechanism sentence is a task, not a verdict. An idea that was measured and failed is **EXPIRED**, not dropped. (A `SENT` tag is not used.)
- **Expiry schema** (§7): (artifact, statistic, null, threshold, clock) per item; gates are labelled gates; every registered item has a clock.
- **Field-size cap:** cell = *defined* cell. **Baseline** for each budgeted artifact (matrix, ORGAN SCREEN, motif) = its defined-cell count at the close of the previous Wave (for a new artifact, at its first emission); persisted as `WAVE_BASELINE_<artifact>`. A Wave may open only if every artifact ≤ 2× its baseline, else a register re-budget precedes it. **Pre-budgeted:** Wave 2 multiplies the screen by up to 3× (rolling + swing units). The matrix baseline is restated at Wave 0 (§12.7).
- **Sealed windows are spent by one operator ruling, never by calendar** (register 138). §10 states which window each item can meet; nothing here reaches December 1–14 as a gradeable mint. The spend ruling prints its pre-enumerated tests and a window-level luck budget.

### 0.7 Architecture principle (operator ruling, 2026-10-02) and vocabulary

1M bars are raw material with no derived attributes. **Units** aggregate and are where questions are asked. The composition function is **unit-agnostic**: an ordered sequence of 1M bars in, attributes out; position = constituent index k of n (1-based). **Unit types** (the word "rung" is reserved for the TF ladder): clock unit, rolling unit, swing-leg unit, information-driven unit, approach unit (§1.3, v2.8).

**Vocabulary:** *bar* = a 1M constituent; *unit* = an aggregate; *episode* = a maximal run of consecutive constituents (or, in §3a, consecutive leader extremes) satisfying one stated condition — always qualified (strike episode, hold episode, refusal episode). Case: SCREEN-grade, PARKED, DEFERRED.

---

## 1. Organ #7 — Bar Composition (intra-unit anatomy)  — *Wave 1*

(#7 because the backlog's organ #6 is order-flow delta, unreachable.)

### 1.1 Definitions

- **move**_i = close_i − close_{i−1} (first constituent: vs unit open). **direction** = sign(close − open). **range** = high − low. **unit volume** = Σ constituent volume.
- **At the high:** a constituent whose high is within `STRIKE_BAND` = max(`STRIKE_FRAC` × range, 1 tick) of the unit high (symmetric for the low). **Strike/hold episodes at the high** = maximal runs of consecutive at-the-high constituents, separated when a constituent's high falls more than `STRIKE_LEAVE` (> `STRIKE_BAND`, hysteresis) below the unit high. An episode whose last constituent closes at the high is a **hold**; otherwise a **strike**. The extreme-setting episode is counted like any other.
- **Degenerate units:** range = 0 → range-normalised and extreme-interaction fields unmeasurable; Σ|moves| = 0 → `path_eff` unmeasurable; unit volume = 0 → volume fields unmeasurable; direction = 0 → direction-dependent fields (`dir_consistency`, `pullback_depth`, `half_split` sign use) unmeasurable.
- **Missing constituents:** `n_constituents` on every unit. **No-print minute** = a clock minute with no store row → a **missing constituent** (n decrements); a **flat bar** (store row with move 0, volume 0) is a constituent. Which of the two the feed emits in thin tape is verified in the thin-tape probe. **Fill class A** (unmeasurable below `FILL_FLOOR`): Timing, Extreme-interaction, direction-dependent fields. **Class B** (flagged): Path, Volume. `FILL_FLOOR` = fraction of expected n for clock/rolling units; path-defined units use `MIN_LEG_N`. The dropped fraction is printed per emission.
- **Series:** mid bars (the per-leg half-spread from the Wave-0 table bounds any touch). **Session scope:** native-session tag on every unit; the ORGAN SCREEN reads native-cash-session units only until the thin-tape probe reports.

### 1.2 Fields (atomic; one luck budget per family)

- **Timing:** `hi_k`, `lo_k` (index of the first constituent setting each extreme; `hi_at` = `hi_k`/n derived; percentiles use mid-rank ties) · `extreme_order` ∈ {−1, 0, +1} · `half_split` ((net of first ⌊n/2⌋ − net of last ⌊n/2⌋) ÷ range; odd middle in neither) · `n_constituents`.
- **Path:** `close_pos` · `path_eff` (|close − open| ÷ Σ|moves|) · `impulse_share` (max|move| ÷ range) · `dir_consistency` (fraction of n with the unit's sign) · `longest_run` · `pullback_depth` (max adverse excursion from the running favourable extreme ÷ range).
- **Extreme interaction:** `hi_strikes`, `hi_holds`, `lo_strikes`, `lo_holds` · `dwell_hi`, `dwell_lo`.
- **Volume:** `epi_vol_first/last/max` per extreme = **per-constituent volume rate** of each strike-or-hold episode (totals derivable; the three count as **one** for the family budget) · `vol_hi_share`, `vol_lo_share` and the dwell-normalised `vol_hi_share_x` = share ÷ (`dwell_hi`/n) (screens read the normalised form) · `bar_poc` (`close_pos` of the highest-volume constituent; ties → earliest) · `vol_centroid`.
- Conventions: share/centroid assign each constituent's volume to its close; episode fields use whole constituent volume. Provenance header per DATA.md rule 5 on every emission (volume type and usable 1M range per leg, from the Wave-0 table).

### 1.3 Unit types

| Type | Definition | Anchor | Lags | Null |
|---|---|---|---|---|
| **Clock 15M** | native TF-stack boundaries | unit close | prev-1, prev-2 (`LAG_DEPTH`; store-row lags, within-instrument, boundary-agnostic) | within-slot label permutation |
| **Rolling 15** | 15 constituents ending at every 1M close | the ending constituent's close | none | within-slot block permutation, `BLOCK_LEN`; n = non-overlapping |
| **Swing leg** | registered fractal convention, swing_k = 3, on the **15M pipe** | **confirmation of the terminating extreme incl. supersession** (pinned with a superseded-swing fixture) | prior confirmed leg | within-slot label permutation; `MIN_LEG_N` |
| **Information-driven unit** | §2c | unit `close_ts` | prior closed unit | slot of the closing constituent |
| **Approach unit** (v2.8) | opens at the first 1M close within `APPROACH_DIST` × ATR15 (cash series, last 15M unit closed strictly before) of a registered level of any location family (§4a, §4b, §4d); closes at the touch (organ #5's registered touch episode begins) or at the first close outside the band without a touch (abandoned) | the closing constituent's close; outcomes read after it on futures | prior approach unit at the same level | within-slot label permutation among approach units of the same level type and leg, matched on `APPROACH_DIST` band; `MIN_APPROACH_N` constituents or unmeasurable |

Wave 1 builds the clock unit. Other unit types open only on a **minted** customer that names them (the single gate).

### 1.4 Anchor rule for consumers

- **Clock units:** a consumer reads the last clock unit with `close_ts < fire.close_ts` (strict) when the fire's TF is finer than the unit's; equality only when the fire's TF equals the unit's. Design choice (clock view = pre-fire context), not ontology: at a :45 fire the containing 15M unit exists and is excluded by rule. **Pinned on a :45 fire.**
- **Rolling units:** a consumer reads the window **ending at the fire bar** (`close_ts == fire.close_ts`) — this is the rolling view's purpose and is permitted by construction.
- **Fire TFs — Wave-0 verification (§12.4).** S0-H6 is believed to fire at a 1M close (chat-side evidence: the register-131 landing report — fire bar closing 13:55, entry at the 13:56 open; `bar_persistence_fires.csv` outcomes in 1M bars — **not in the reviewable sources**). H20 reuses H6's constants and is inferred 1M. Both will be verified from signal code (§12.4). **Contingencies:** if S0-H6 fires on the 15M pipe, view (c) collapses to the clock view (the unit closing at the fire is the fire's own unit) and (c)'s rolling claim is withdrawn; if H20 fires on the 15M pipe, (d) becomes a clock-unit customer and its rolling claim is withdrawn.
- Per-fire journal column, budgeted under Timing: `fire_pos_in_unit` = clock offset of the fire bar within its clock unit, 1–15 (defined for the clock unit only; under a 15M fire it is constant and the column is withdrawn).

### 1.5 Named customers — tag `NAMED (not minted)`; each mints via the front door with one sentence

- **(a) Multi-strike exhaustion.** *Repeated strikes at a session extreme with a declining per-constituent episode volume rate mark supply exhaustion; reach improves.* Pre-registered alternative: rising rate = defended level, reach degrades. Two-sided pricing. "Multi" = ≥ 2 strike episodes (`MULTI_MIN`, §8). Null base rate of "declining" printed.
- **(b) Effort-at-extreme vs close position** — high `vol_hi_share_x` with low `close_pos`.
- **(c) H6 anatomy, two views** — clock: the last completed 15M unit before the fire if S0-H6 fires at 1M, or the unit closing at the fire if it fires at 15M (§1.4 contingency); rolling: the window ending at the fire bar (1M case only; trigger-coupled; class-conditioned baseline column).
- **(d) H20 break anatomy** — rolling-unit customer (window ending at the break); clock unit = pre-break context. Minting (d) opens the rolling unit.
- **(e) EMT composition** (external: Exhaustion Mean Theory, C. Ganske, via summary 2026-10-03): VWAP stretch beyond the registered 2σ band (anchor = the session VWAP as registered by the vwap_census, register 51 — cited by its registered definition; if that definition is per-provider-day it is restated per native session at registration) × H6's registered wide-rejection class × declining `epi_vol` rate; conjunction vs best single component, max-type null over the 2³ cells; `no-vwap` cells unmeasurable. EMT's **"which mean?"** question is **PARKED (constraint: (e)'s VWAP form must mint and emit once before a second reference is compared → route: register the reference-mean ladder {session VWAP, EMA20@15M, prior-day POC}, each member FLAGGED, as a stratum of (e) in the order that follows (e)'s first emission)**. EMT's discretionary rotation-distance is DROPPED (it duplicates the TP ladder's priced target distances). Prediction: adds little over H6.
- **(f) Effort on approach** (v2.8; operator, 2026-12-24). On the approach unit, `vol_approach_x` = the unit's per-constituent volume rate ÷ the slot's trailing median per-constituent volume rate (`TRAIL_SESSIONS_*`, strictly prior); `path_eff` and `dir_consistency` of the approach; the strike fields at the touch. **Two-sided sentence, priced as one test with two outcomes:** rising approach effort followed by a stall and reversal at the level = *absorption* (resting interest or a participant accumulating at the level); rising approach effort followed by a break that holds = *stops run through the level*. Outcome classes: reversal = organ #5's registered rejection; break-and-hold = close beyond the level by `LEVEL_BAND` and no re-entry within the registered reach window; else unresolved. Readout per leg × level type × day type (R1, once labels exist); null per §1.3; field = level types × legs × 2 outcomes, printed with its budget. The field is level-agnostic: it is measured at every registered location family, not only at volume nodes. **Mechanism language is gated on §12.13:** if the feed's volume is exchange volume, "participant" and "accumulation" may appear in the sentence; if it is tick count or provider flow, the sentence is restated as *attention on approach* and the size reading is withdrawn. Prediction recorded: the approach field has content and splits by leg — absorption dominates on uk100fut/ger40fut, stop-runs on nas100fut/us30fut (index composition, as §3a); if §12.13 reports tick count the field weakens.

### 1.6 ORGAN SCREEN (`reports/organ_screen.md|.json`, weekly Part C; dashboard-map row; reading order after INSIGHTS)

Per §0.4 screen row, in **two outcome panels, each with its own budget**: panel 1 = registered initiation hit for every S-row; panel 2 = S0-H6's registered net 0.5×ATR reach within 5 × 1M bars (registers 63/64). Outcome windows begin at the first bar with `open_ts ≥ unit.close_ts`. Prints: family and screen-level budgets; defined cells vs `WAVE_BASELINE_screen`; per-slot percentile n; raw and effective n; provenance header; in-session share; dropped-fraction. INSIGHTS carries a separate **Screen** section that routes nothing.

**Expiry (§7):** kill = no customer minted by 2026-12-01; survival judged at the first sealed read after a minted customer reaches its forward floor (45 rows / ≥ 30 episodes), against the selection-aware null over the screen field it came from plus the B-RANDOM range for any harvest statistic.

---

## 2. Alternative units of analysis

**2a. Rolling 15** — §1.3; opens on the mint of (c)/(d).
**2b. Swing legs** — §1.3; opens on a mint naming it.

**2c. Information-driven units** — `BACKLOGGED → Wave 3 [gate: a minted customer names the information-driven unit type; forward-only]`. Volume units close when cumulative volume ≥ `K_INFO` × trailing median per-constituent volume; range units when cumulative |move| ≥ `K_INFO` × trailing median per-constituent |move|; imbalance units when |cumulative signed volume| ≥ the trailing `IMB_PCTL` percentile of |15-constituent signed-volume sums| (cumulative quantities do not scale linearly, so the imbalance threshold is a percentile of the 15-constituent sum, not `K_INFO` × a per-constituent median). `K_INFO` = 15 = the registered unit length used as a multiplier (new role, re-flagged in §8). Signed volume = organ #4's registered per-bar close-direction sign (register 119). Thresholds fixed at the unit's first constituent's close from `TRAIL_SESSIONS_INFO` strictly-prior sessions; accumulators reset at the native session boundary; roll hours masked; the unit closes at the first 1M close exceeding threshold (overshoot ≤ one minute, stated); `open_ts` + `close_ts` stamped, consumed on `close_ts`; slot = closing constituent's. **Scoring in clock time and points.** Clock: if no mint names this unit type by 2027-06-01 → EXPIRED (no customer at clock; re-opens on a later mint that names it).

**2d. Auction-defined units** — `PARKED (constraint: no developing value-area definition exists → route: define it, Wave 2)`. Definition task pre-registered now: a **developing value area** = the central `VA_SHARE` (FLAGGED; 70% proposed) of volume accumulated **within the unit from its open**, built from constituents ≤ t−1 (strictly prior), on organ #1's existing profile machinery with its bucket = `VA_BUCKET_FRAC` × the cash series' ATR15 of the last 15M unit closed strictly before the unit's open (fixed for the unit's life); the exit test is live only once the unit holds ≥ `VA_MIN_N` constituents (without a floor the VA is one bucket at t = 2 and every unit collapses); the unit **ends on the first constituent whose close lies outside** the developing VA, that constituent belonging to the closing unit; nulls computed within auction units only (end-of-unit fields are mechanically extreme at a breakout). Mechanism: initiative vs responsive activity when a balance breaks. Becomes a unit type in §1.3 once the definition is registered **and** a minted customer names it (§1.3's single gate applies to every non-clock unit type).
**2e. Volume-time** — `DEFERRED (dependency: a neutral N derivation → route: derivation study, Wave 2)`. The study: for each session slot, N = the trailing median volume of the registered reach window over **all** bars in the slot (strictly prior per §0.5, so a fire bar is never in its own N; excluding fire bars would make N signal-specific and would handicap fires against B-RANDOM windows), `TRAIL_SESSIONS_VT`; emits as a second reach column beside the clock-bar reach; registers 63/64/100 amended by name; no grade revisited.

---

## 3. Cross-market at minute scale

**3a. Non-confirmation** — *Wave 2.* Pairs **uk100fut↔ger40fut**, **nas100fut↔us30fut**. Common span = the pair's native open per day. **Refusal episode** (a **new counting rule**, registered as such — register 113's identical-path dedup does not apply across instruments; within a leg, 113 applies as usual): the leader prints a new session extreme (on closes, exceeding its prior extreme by ≥ `TICK_BAND`) while the pair leg's own extreme is not exceeded within `NC_WINDOW` 1M bars; consecutive leader extremes during one refusal form one episode, timestamped at its first bar; the episode ends when the pair confirms. **Anchor = close of (first leader extreme + `NC_WINDOW`)**; outcomes begin the next bar. **Truncation-pin case:** an episode anchored at bar A must be absent when the store is cut at any `T < A`'s close_ts and present when cut at A's close_ts. Outcome = each leg's registered initiation/reach measured in 1M bars. Null = within-slot label permutation among leader episodes matched on extension in ATR. Roles leader/refuser; consistency **2-of-2 pairs per role** (`PAIR_RULE`, §8 — the ≥ 3-of-4 house rule cannot apply to two pairs). First slot after the open stratified separately. `NC_WINDOW` = the sequel-window value from the register-71 two-anchor pilot as carried into register 73's survey — named at registration from `hypothesis_register.md` (new role, re-flagged). Mechanism: **index composition** (FTSE GBP-inverse/miners/banks vs DAX autos/industrials; Nasdaq growth vs Dow value); us500 noted as a future US hub. Header carries the feed-latency caveat.

**3b. Lead-lag** — `PARKED (constraint: an exchange-side inter-instrument feed-skew bound → route: §10b)`. Futures↔futures only. No emission while parked.

---

## 4. Participant-psychology locations

*(Numbering, v2.8: 4a round numbers · 4b prior-day levels · 4c roll/contract/session audit · 4d volume nodes · 4e flow calendar. The v2.7 labels `4c-audit` and `4c-calendar` are aliases of 4c and 4e in the register and backlog.)*

**4a. Round-number magnetism** — *Wave 1 (after §12).* Levels on cash (§0.3); interaction via **organ #5's registered level-touch episode definition** (register 120) — 4a adds a location-family member to organ #5; outcomes on futures at the same timestamp. `ROUND_GRID` by **denomination rank** (rank 1: thousands US / hundreds EU; rank 2: hundreds US / fifties EU), FLAGGED. **Controls = the distribution over all non-watched offsets** (k × finest spacing, excluding watched denominations, tens and quarters); any control within `LEVEL_BAND` of a **native-future** round level is excluded. `LEVEL_BAND` = max(`LEVEL_FRAC` × the **cash series'** ATR15 of the last 15M unit closed strictly before, 1 tick) — cash, so roll-free, consistent with §0.3. Primary statistic: in-band(round) − in-band(control distribution) on the same outcome; rejection per H6's registered wick/close convention; the artifact prints the in-band fraction of bars and spacing/ATR15 per leg (per-leg values come from the Wave-0 table; none are assumed here). Stratified by rank; ≥ 3-of-4 only within rank. **Pins before first emission:** (i) cash 1M coverage equals the futures span per pair — fallback: cash **15M** levels with interaction measured by organ #5 at 15M resolution on the cash 15M series (coarser; stated in the header) — the 1M cash series being absent is the reason for the fallback; (ii) cash-hours basis dispersion printed (descriptive; an official-index-close comparison is optional with operator-supplied daily closes, `SKEW_SESSIONS`). Mechanism: resting-order and stop clustering at salient numbers.

**4b. Prior-day / prior-week levels** — *Wave 1.* On cash. PDH/PDL/PDC = the native cash session's high/low/closing print (`PD_SESSION` FLAGGED; the full provider-day alternative is **recorded, not taken** — it is not DROPPED). Weekly open = Monday's native cash open. "Yesterday" = the last **full** native session per `FULL_DAY` (both open and closing segments present per the exchange calendar; half-days and non-native holidays masked — Aug 31 UK bank holiday and Nov 27 US early close are in the tape). Controls = **time-shifted levels** (day-before-yesterday's H/L/C). No roll mask on the (cash) levels; the futures-side outcomes inherit the audit's masks. Boundary pinned pre/post Oct 25. Relation to the registered prior-session-extremes family stated at registration (supersede or withdraw).

**4c. Roll / contract / session audit** (v2.7 label `4c-audit`; renumbered v2.8) — *Wave 0.* First deliverable: the **per-leg table** (§12.2). Roll detector `ROLL_STEP` = multiple of the trailing SD of the futures−cash basis over `BASIS_WINDOW` (detection only; §0.3), FLAGGED; index ex-dividend dates tagged non-roll; validated on the four 15M-history rolls (Sep 2025 → Jun 2026); cross-checked via roll-night volume collapse where no outright exists. Every **futures-side** level, baseline, ATR, VWAP and organ computation verified roll-masked (cash-defined levels need none); a roll is declared at the close of the first detectable post-roll 1M bar of the futures−cash basis series, masked forward, intervening 1M bars `roll_undetected`; `roll_scheduled` vs `roll_detected` kept separate. **Each finding states its blast radius** (UNTOUCHED / TAINTED-RERUNNABLE / TAINTED-UNRECOVERABLE) on Q1/Q2/Q3-H6 and the WATCH cells; the **re-emit path** is pre-stated (mask at load → rerun the affected artifacts → old/new side by side → register note), budgeted in Wave 0. The September 2026 roll placement (CME ≈ Sep 10 = W37; FTSE ≈ Sep 17–18 = W38; Eurex differs) is read from the table. DATA.md's `uk100sep26` expiry watch item (scenario A/B) **is checked** in Wave 0; scenario B → a new slug, never a store edit.

**4d. Volume nodes** (v2.8; operator, 2026-12-24) — *Wave 1, after 4a/4b and §12.13.* A third location family for organ #5. **Node** = a price bucket of width `NODE_BUCKET` × ATR15 (cash series, last 15M unit closed strictly before the session open; fixed for the session) whose share of volume over the prior `NODE_SESSIONS` native cash sessions is at or above the `NODE_PCTL` percentile of bucket shares; **low-volume node** = at or below the `1 − NODE_PCTL` percentile. Built on the cash series per §0.3, strictly prior, refreshed at each session close; volume provenance per §12.13 printed in the header. Interaction via organ #5's registered touch episode; outcomes on futures at the same timestamp. **Controls** = non-node buckets at the same distance from the price at episode start, excluding buckets within `LEVEL_BAND` of any other registered level (4a/4b cross-type exclusion as §6.1). **Statistics, two, both pre-registered:** (i) at high-volume nodes, dwell and rejection rate against controls (acceptance); (ii) at low-volume nodes, traverse speed (constituents from entry to exit of the bucket) against controls. Within-slot label permutation, 100 pinned seeds; ≥ 3-of-4 legs. **Circularity fence:** the node is defined on prior sessions' volume and tested on the current session's path; no bar contributes to both. Mechanism: acceptance (value) at high-volume nodes; absence of resting interest at low-volume nodes. Prediction recorded: modest, inside floors on most legs — the same shape as 4a/4b; the content, if any, is in customer (f) measured at these levels.

**4e. Flow calendar** (v2.7 label `4c-calendar`; renumbered v2.8) — `DEFERRED (dependency: ≥ EVENT_DAYS_MIN event-days of each type → route: calendar file built now in Wave 1 so accrual starts; census opens when the count is met, ≈ mid-2027)`. When taken: whole-provider-day windows, day-level null, hand-maintained dated file with provenance/coverage rule, register-104 amendment.

---

## 5. Regime and structure

**5a. Variance ratio** — *Wave 2.* VR(q, N) on 5M close-to-close returns within the native cash session; q ∈ {3, 12} (registered ladder ratios 15M/5M, 60M/5M); N = one session; Lo–MacKinlay robust statistic; side column in the capture study's regime cut by register-107 amendment. **Hurst exponent** `PARKED (constraint: ≥ HURST_MIN_OBS observations per estimation window — unreachable on 1M bars within a session; reachable with tick data or multi-session windows → route: tick capture (Trade Nation written consent pending) or a multi-session daily-return variant, Wave 3)`; on arrival it emits beside VR with its estimator (DFA) and `HURST_WINDOW` FLAGGED. Readout statistic: the regime cut's outcome split by VR above/below its trailing session median over `TRAIL_SESSIONS_VR`; null = robust VR null for the statistic itself plus within-slot label permutation for the split.

**5b. Multi-scale coherence** — `DEFERRED (dependency: 5M and 1H clock units → route: register them as unit types in the Wave-2 order with their cap impact pre-budgeted; agreement field = sign of `extreme_order` and `close_pos` tercile per scale; null = day-matched permutation preserving nesting)`.

**5c. Close-location volume split (CLV-split)** — *Wave 1.* Per-minute volume split by (close − low)/range (Chaikin close-location, **not** BVC); zero-range → 0.5; tick-granularity floor per leg. Observational beside organ #4's `sv15`/`sv_sess` (canonical for H12). Any H12 reading uses a pre-registered S1-H12 (CLV sign), never a silent re-sign. **Clock:** CLV-split's only named customer is H12; after ≥ 6 emissions it is EXPIRED unless an S1-H12 naming it has been pre-registered (a gate on the operator's pen, stated).

---

## 6. Candidate generators beyond the organ (an external sentence; shape mining)

### 6.1 Sweep — S1-H15 configuration (EMT pillar 5)  — *Wave 1, after 4a/4b and H15 param ratification*

**H15 sweep-and-reclaim is a minted hypothesis** (register 56, 2026-08-22; backlog: params FLAGGED; register 79 parked an H15 sweep-zone variant). The EMT sweep is H15's geometry at a new level set with a volume clause → registers as **S1-H15** (v1.3's H2 routing and contingent H21 are withdrawn). **Gate:** H15's flagged params are ratified at a sitting before S1-H15 registers; the operator registers the two S-rows (S1a/S1b) at that sitting. S1-H15 = H15's machinery with: (i) level set = round levels (4a) and prior-day levels (4b) in Wave 1; **current-session extremes** (already an organ #5 level, register 120) join as a later stratum only once a control that is not itself a watched level has been registered (prior-session extremes are 4b's levels and cannot serve as its control); (ii) breach judged on cash **bid/ask** at 1M (ask above a level for buy stops; bid below for sell stops) — `BREACH_SIDE` FLAGGED, one-tick-on-mid as the recorded alternative; cash bid/ask availability per leg checked in §12.5; (iii) breaching constituent **loud** by `LOUD_1M` (rel_volume on 1M over `TRAIL_SESSIONS_LOUD` — a new role for H6's 15M loud threshold, re-flagged); (iv) reclaim = close back inside within `SWEEP_RECLAIM` ∈ {1, 2} units of H15's registered TF (two S-rows, each firing at the close of its own reclaim unit, outcomes after it); (v) direction = reversal. **Path (consistent with §0.3):** level, breach and reclaim are all measured on the cash 1M series; the reclaim close is composed up to H15's unit TF (composition rule verified in §12.4); the S1-H15 fire is that unit's close; the outcome is read on futures at the same timestamp. Controls per level type: 4a's control distribution for round levels; time-shifted levels (4b's rule) for prior-day levels. Cross-type exclusion: a control for one type is excluded if within `LEVEL_BAND` of a level of any other type in the set. Mechanism: clustering of systematic and discretionary stop/breakout orders at salient levels. **Contingencies:** if cash 1M coverage fails pin 4a(i), S1-H15 is DEFERRED (its breach is a 1M event; the 15M fallback does not serve it); if cash bid/ask is unavailable for a leg, `BREACH_SIDE` falls to one-tick-on-mid for that leg, stated in the header.

---

### 6.2 Motif discovery  — *Wave 4; first sealed exam = the window after its forward-zone exam*

Matrix-profile shape mining on 1M return paths and organ-#7 anatomy vectors, m ∈ `UNIT_LENGTHS` = {15, 60}. Discovery statistic (nearest-neighbour distance) separate from the predictive statistic (registered initiation outcome after the subsequence's last bar). Null per §0.4 discovery row; `TOP_K`, `EXCL_ZONE` FLAGGED. Own campaign stage (monthly cadence; runtime printed). Candidates with empty mechanism slots; no mint without an operator sentence.

---

## 7. Expiries and gates

| Item | Artifact | Statistic | Null | Threshold / clock |
|---|---|---|---|---|
| Organ #7 + SCREEN | organ_screen | mint + forward clear | selection-aware + B-RANDOM range | kill: no mint by 2026-12-01; survival at first sealed read after the mint's forward floor |
| Rolling / swing units | — | **gate** | — | opens on a mint naming the unit |
| Information-driven units (2c) | — | gate + clock | — | opens on a mint naming the unit type; EXPIRED if none by 2027-06-01 (re-opens on a later naming mint) |
| Round numbers (4a) | organ #5 census | in-band(round) − in-band(controls) | within-slot label permutation | EXPIRED if census field-count percentile < 95 on every leg after ≥ 6 emissions (judged on measurable cells) **or** after `EMISSION_CEILING` emissions regardless |
| Prior-day levels (4b) | organ #5 census | in-band(level) − in-band(time-shifted control) | within-slot label permutation | same as 4a |
| CLV-split (5c) | sv side artifact | descriptive (gate) | none | EXPIRED after ≥ 6 emissions unless an S1-H12 naming it is pre-registered |
| S1-H15 (§6.1) | its census | reach/initiation | within-slot label permutation (own floors) | EXPIRED if inside floors on ≥ 3 legs after ≥ 6 emissions |
| Non-confirmation (3a) | divergence census | per-role outcome gap | within-slot label permutation among leader episodes, matched on extension | EXPIRED if inside floors on both pairs, both roles, after ≥ 6 emissions |
| Variance ratio (5a) | capture-study side column | regime-cut outcome split by VR above/below its trailing session median | robust VR null + within-slot label permutation | EXPIRED if no split ≥ 10pp beyond p95 on ≥ 3 legs after ≥ 6 emissions |
| Motif discovery (6.2) | motif artifact | predictive statistic | max-type surrogate null | EXPIRED if nothing clears on discovery tape, or all clearing motifs die at the first sealed exam |
| Volume nodes (4d) | organ #5 census | in-band(node) − in-band(controls), dwell/rejection at high nodes, traverse speed at low nodes | within-slot label permutation | same as 4a; gated on §12.13 |
| Customers (a)–(f) | — | none until minted | — | no expiry while NAMED; (e) `no-vwap` cells unmeasurable from first emission; (f) gated on §12.13 and on a registered level family |
| Lead-lag (3b) | — | PARKED | — | skew bound established |
| 2d · 2e · 4e · 5b · Hurst · EMT mean ladder · folk candles | — | PARKED / DEFERRED | — | constraints and routes in §10b; each re-opens on its route's completion, not on calendar |

---

## 8. Flagged Constants Ledger

| Constant | Used by | Form | Authority |
|---|---|---|---|
| `SLOT_WIDTH` | slot statistics | 30 min | event-clock ±30 value, new role — FLAGGED |
| `STRIKE_FRAC` → `STRIKE_BAND` = max(frac × range, 1 tick) | §1 | one value | FLAGGED |
| `STRIKE_LEAVE` (> `STRIKE_BAND`) | §1 | one value | FLAGGED |
| `FILL_FLOOR` | class-A/B fields | fraction of expected n | FLAGGED |
| `MIN_LEG_N` | path-defined units | count | FLAGGED |
| `MULTI_MIN` | §1.5(a) | 2 | definitional — ledgered |
| `PCTL_WINDOW` | screen percentiles | sessions | FLAGGED |
| `SEEDS_SCREEN` (≥ 1000); census seeds 100 | nulls | counts | 100 existing; 1000 FLAGGED |
| `BLOCK_LEN` ≥ unit + outcome horizon | rolling nulls | derived | re-flagged |
| `LAG_DEPTH` | clock-unit lags | 2 | FLAGGED |
| 10pp · both-sides ≥ 10 · ≥ 3-of-4 · ≥ 6 emissions · 2× cap · 45-row floor · ≥ 30-episode clock | rule constants | — | existing house rules |
| `TRAIL_SESSIONS_*` default | all trailing consumers | 20 sessions | register-130 value, new roles — FLAGGED per consumer |
| `EMISSION_CEILING` | §7 4a/4b | count | FLAGGED |
| `fire_pos_in_unit` | journal column | 1–15 | field (listed for the registry pin) |
| `K_INFO` | 2c volume/range units | 15 | registered unit length used as a multiplier — new role, FLAGGED |
| `IMB_PCTL`, `TRAIL_SESSIONS_INFO` | 2c | percentile; sessions | FLAGGED |
| `TICK_BAND` | 3a | 1 tick | existing tick, new role — FLAGGED |
| `PAIR_RULE` | 3a | 2-of-2 pairs per role | exception to ≥ 3-of-4 — FLAGGED |
| `NC_WINDOW` | 3a | register-71/73 sequel value | existing, new role — FLAGGED |
| `ROUND_GRID` (by rank) | 4a | per instrument | FLAGGED |
| `LEVEL_FRAC` → `LEVEL_BAND` = max(frac × prior ATR15, 1 tick) | 4a/4b/§6 | one value | FLAGGED |
| `SKEW_SESSIONS` | 4a pin (ii), optional | 20 | FLAGGED |
| `PD_SESSION`, `FULL_DAY` | 4b | choice; rule | FLAGGED |
| `ROLL_STEP`, `BASIS_WINDOW` | 4c (detection only) | multiple of trailing basis SD; sessions | FLAGGED |
| `EVENT_DAYS_MIN` | 4e | 8 | FLAGGED |
| `VA_SHARE`, `VA_BUCKET_FRAC`, `VA_MIN_N` | 2d developing VA | 70% proposed; fraction of prior ATR15; min constituents before the exit test | FLAGGED |
| `TRAIL_SESSIONS_VT` | 2e | sessions | FLAGGED |
| `HURST_MIN_OBS`, `HURST_WINDOW` | Hurst | observations floor; estimation window | FLAGGED |
| `PROBE_SESSIONS` | §12.12 | opens probed | FLAGGED |
| `NODE_BUCKET`, `NODE_SESSIONS`, `NODE_PCTL` | 4d | fraction of ATR15; sessions; percentile (one value each) | FLAGGED (v2.8) |
| `PROVENANCE_DAYS` | §12.13 | sessions compared (≥ 5) | FLAGGED (v2.8) |
| `APPROACH_DIST`, `MIN_APPROACH_N` | approach unit, §1.3 / (f) | multiple of ATR15; minimum constituents | FLAGGED (v2.8) |
| Reference-mean ladder {VWAP, EMA20@15M, prior-day POC} | §1.5(e) | members | FLAGGED, stratum added only after the VWAP read |
| `BREACH_SIDE` | §6 | bid/ask vs one-tick-mid | FLAGGED |
| `LOUD_1M`, `TRAIL_SESSIONS_LOUD` | §6 | rel_volume threshold on 1M; sessions | H6 loud threshold, new role — FLAGGED |
| `SWEEP_RECLAIM` | §6 | {1, 2} | FLAGGED, two values |
| VR q ∈ {3, 12}; N = 1 session; `TRAIL_SESSIONS_VR` | 5a | — | ladder ratios; N and window FLAGGED |
| `UNIT_LENGTHS` = {15, 60}; `TOP_K`; `EXCL_ZONE` | §6.2 | — | TF-ladder lengths (15M, 60M rungs exist in the stack; no organ unit at 1H is implied); FLAGGED |
| `WAVE_BASELINE_<artifact>` | cap | persisted | registry |

Reused in original role: B-RANDOM 20 seeds (registers 60/61); S0-H6's 0.5×ATR / 5-bar reach (registers 63/64); VWAP 2σ band; swing_k = 3; H6 wide-rejection class; organ #4 `sv15`/`sv_sess`; organ #5 episode definition; H15 machinery.

---

## 9. Review history

v1.0 → v1.3: 44 single-author findings; seven later overturned by the panel (#5, #15, #20, #22, #23, #29, #38) and one refined (#4). v1.3 → v2.0: five-reviewer panel + adjudication (235 → 73 canonical; 8 root causes; 14 drops/deferrals; 13 reviewer errors). v2.0 → v2.4: five closing verification passes (R3: 48/25/24; R4: 19/24 fixed + 11 new; R5: 11 new; R6: 7 new; R7: 5 minor, verdict ready) — applied; registration-deferred items in §12.11. v2.4 → v2.7: operator kill-discipline ruling applied (three ideas restored as PARKED; EXPIRED tag; routes table §10b) and a targeted review of that edit. Records committed beside the docket: `review/R2_ADJUDICATION.md`, `review/R3_VERIFICATION.md`, `review/R4-R7_delta_reports.md`.

---

## 10. Sequencing and calendar

| Wave | Items | Earliest first emission | Window that can grade a mint |
|---|---|---|---|
| **0** | §12 verifications; **thin-tape probe evening** (runbook ready; gates ORGAN SCREEN session scope); `store.py` NY fix; roll/contract audit + per-leg table; backlog refresh; DATA.md update; SCREEN-grade enforcement; sitting rulings (clause-3; R-OP2 — register 105 item 4 / sealed-read package; **H15 param ratification**; gate only §1.5 mints and §6) | — | — |
| **1** | Organ #7 clock unit + ORGAN SCREEN; CLV-split; 4a (after pins) and 4b; 4d (after §12.13); then S1-H15 (after H15 param ratification) | ~~late Oct 2026 (US legs after the NY fix)~~ struck 2026-12-27 | **March 2027** |
| **2** | Rolling + swing units (on mint; screen re-budget in the order); non-confirmation; variance ratio | ~~Dec 2026 – Jan 2027~~ struck 2026-12-27 | March / June 2027 |
| **3** | Information-driven units (forward-only; on a mint naming the unit type) | ~~2027~~ struck 2026-12-27 | June 2027 |
| **4** | Motif discovery | ~~2027~~ struck 2026-12-27 | after its forward-zone exam |

The December 1–14 window is spent on the project's already-pending dockets; this program contributes SCREEN-grade texture only, stated "not graded" in the spend ruling.

---

## 10b. Routes for PARKED, DEFERRED and gated items (what clears each constraint, and when)

| Item | Constraint / dependency | Route (the build or data that clears it) | Wave |
|---|---|---|---|
| 2d auction units | no developing-VA definition | define it per §2d (three FLAGGED constants, organ #1 machinery) → a minted customer names it → register as a unit type | 2 (definition) / on mint (unit) |
| 2e volume-time | neutral N | derivation study (§2e: all-bar, slot-stratified, strictly prior) → second reach column | 2 |
| 5b multi-scale coherence | 5M/1H clock units | register the two unit types in the Wave-2 order, cap pre-budgeted; agreement field and nesting null as stated | 2 |
| Hurst | observations per window | tick capture ~~(Trade Nation consent pending)~~ struck 2026-12-29 **or** multi-session daily-return variant | 3 |
| EMT reference-mean ladder | (e) must mint and emit once | register the ladder as a stratum of (e) in the order following its first emission | the order after (e)'s first emission |
| 4e flow calendar | event-day count | build the calendar file in Wave 1 so accrual begins; census opens at `EVENT_DAYS_MIN` | 1 (file) / ≈ mid-2027 (census) |
| 3b lead-lag | exchange-side feed-skew bound | tick capture or provider statement; §12.12's two-leg probe narrows the constraint to delivery skew but does not clear it | 3 |
| Rolling / swing / info-driven units (BACKLOGGED-gated, listed for completeness) | a minted customer naming them | rolling: customers (c)/(d) name it; swing and info-driven: no current customer names them — a future mint must, or they expire at their clocks | 2–3 |
| Folk candle vocabulary | no mechanism sentence | operator writes one; fields already exist | any |

A route that completes re-opens its item at the next session order; nothing re-opens by calendar.

---

## 11. Closure table (one tag each)

| Item | Tag |
|---|---|
| §12 verifications · thin-tape probe · NY fix · roll/contract audit · backlog + DATA.md refresh · SCREEN enforcement | BACKLOGGED → Wave 0 |
| Sitting rulings (clause-3; R-OP2; H15 params) | BACKLOGGED → Wave 0 [gates §1.5 mints, §6] |
| Organ #7 clock unit + ORGAN SCREEN | BACKLOGGED → Wave 1 [after Wave 0] |
| 2a rolling · 2b swing-leg units | BACKLOGGED → Wave 2 [gate: minted customer names the unit] |
| 4a round numbers · 4b prior-day levels · 5c CLV-split | BACKLOGGED → Wave 1 [after audit; 4a after pins] |
| 4d volume nodes (v2.8) | BACKLOGGED → Wave 1 [after 4a/4b; after §12.13] |
| Approach unit (v2.8) | BACKLOGGED → Wave 1 [gate: customer (f) minted; §12.13] |
| S1-H15 (§6.1) | BACKLOGGED → Wave 1 [after 4a/4b; after H15 param ratification] |
| Customers (a)–(f) | NAMED (not minted); (f) added v2.8 |
| 3a non-confirmation · 5a variance ratio | BACKLOGGED → Wave 2 |
| 2c information-driven units | BACKLOGGED → Wave 3 [gate: a minted customer names the unit type; forward-only; clock 2027-06-01] |
| 3b lead-lag | PARKED (feed-skew bound → §10b route) |
| §6.2 motif discovery | BACKLOGGED → Wave 4 |
| 2d auction units | PARKED (developing-VA definition → Wave 2 definition task) |
| 2e volume-time | DEFERRED (neutral N → Wave 2 derivation study) |
| 5b multi-scale coherence | DEFERRED (5M/1H unit types → Wave 2 order) |
| 4e flow calendar | DEFERRED (`EVENT_DAYS_MIN`; file built Wave 1, census ≈ mid-2027) |
| Hurst | PARKED (`HURST_MIN_OBS` → tick capture or multi-session variant, Wave 3) |
| EMT reference-mean ladder | PARKED ((e) must mint and emit once → stratum in the following order) |
| H21 (duplicates minted H15) · retest-band-as-breach (conceptual rule conflict: a proximity band is not a breach threshold) · half-step controls (subsumed by 4a's control-exclusion rule) · `strike_vol_trend` (composite field — conflicts with §1.2's atomic rule; its content lives in customer (a)) · EMT rotation-distance (duplicates the TP ladder) | DROPPED — each a duplicate or a house-rule conflict, per §0.6 |
| Uniform-across-range volume assignment · provider-day levels | recorded alternatives, not taken (§1.2, §4b) — not items |
| Cash↔futures DST join pin | not an item (a pin, replaced by §12.3) |
| Folk candle vocabulary as a customer | PARKED (constraint: no mechanism sentence → route: operator sentence; derivable from §1.2 fields at any time) |
| Day-matched joint permutation for ≥ 3-of-4 (register proposal) | BACKLOGGED → Wave 0 |

---

## 12. Wave-0 verifications (items 1–9 close before Wave 1 opens; item 10 may close during Wave 1 and bounds its scope; item 11 is deferred by design; item 12 is optional and narrows 3b's constraint without clearing it; item 13 gates 4d and customer (f))

1. **Backlog refresh** through the latest register; re-verify **every** register citation in this docket (including, not limited to: 37, 40, 51, 56, 60/61, 63/64, 71/73/108, 79, 85, 104, 105, 107, 113, 119, 120, 130, 131, 135, 136, 138); map docket tags to backlog statuses; add backlog rows; **update DATA.md's registry with the away-futures rows and the series map.**
2. **Per-leg table:** roll timestamps/steps (detector validated on the four 15M-history rolls), nightly pause, volume type, usable 1M range, tick, cash-hours spread, median ATR15.
3. **`store.py` America/New_York fix**, asserted on 15M across the two prior misalignment windows (2025-10-26 → 2025-11-02 and 2026-03-08 → 2026-03-29) — **this closes the Wave-0 gate for US-leg emissions**. The 1M assertion across 2026-10-25 → 11-01 is a Wave-1 running check; if it fails, US-leg emissions covering that week are re-emitted after the fix and the affected rows carry a `dst_relabelled` flag.
4. **Fire TFs** of S0-H6 and S0-H20 from signal code (contingency in §1.4); H15's unit TF and composition rule.
5. **Cash series checks:** 1M coverage per pair (fallback: cash 15M); bid/ask availability per cash leg (for §6); exact-`open_ts` join behaviour.
6. **Pins:** composed-vs-native 15M equality; derived-table keying; truncation fixtures pre-Aug-4 or post-Aug-14; the :45-fire anchor pin; superseded-swing fixture.
7. **Matrix baseline** restated from the latest emission; `WAVE_BASELINE_*` persisted.
8. **SCREEN-grade enforcement:** `grade = SCREEN` enum, router filter, pin; glossary entries (unit, constituent, episode kinds, ORGAN SCREEN, SCREEN-grade, CLV-split, S1-H15, refusal episode, information-driven unit, surrogate null, unit type); artifact paths and dashboard-map rows.
9. **Register proposal:** day-matched joint permutation printed beside per-leg nulls.
10. **Thin-tape probe** (`docs/runbook_thin_tape_probe.md`, register 37; ~50-minute operator evening): measures the feed's post-close behaviour per leg — whether no-print minutes arrive as missing rows or as flat bars, settle timing, and spread/mid staleness. **Decision rule:** if post-close minutes arrive as rows, flat bars count as constituents (§1.1) and out-of-session units may enter slot-less descriptive panels; if they arrive as gaps, `n_constituents` carries the hole and out-of-session units stay excluded. Until it reports, the ORGAN SCREEN is native-cash-session only (§1.1); after it reports, the register amends §1.1 accordingly.
11. **Deferred-to-registration items (explicit):** the `NC_WINDOW` value (read from `hypothesis_register.md` at 3a's registration) and the VWAP anchor definition (read from the vwap_census registration, register 51, at (e)'s); and 4b's relation to the registered prior-session-extremes family (supersede or withdraw, decided at 4b's registration). None of these is a value this docket may invent.
12. **Feed-skew bound (partial route for 3b):** run the registered feed probe on two legs simultaneously across `PROBE_SESSIONS` opens, recording per leg (arrival − provider stamp); report the median inter-leg difference and its spread. **Scope stated:** this bounds *delivery* skew between the two legs on the shared provider feed only; it is blind to exchange→provider latency differences (LSE vs Eurex), which is the quantity 1M lead-lag actually depends on. It therefore narrows 3b's constraint to "exchange-side latency bound" — it does not clear it. 3b stays PARKED until that bound exists (tick capture or a provider statement).
13. **Volume provenance (v2.8; gates 4d and customer (f)):** establish what the feed's `volume` field counts, per leg. Method: for `PROVENANCE_DAYS` (≥ 5, FLAGGED) recent sessions, compare the feed's daily volume on each rolling future against the exchange's published daily futures volume (ICE FTSE 100, Eurex FDAX, CME NQ and YM) and against the feed's own count of 1M price changes. Report, per leg: correlation and scale ratio to exchange volume; correlation to tick count; verdict = EXCHANGE / TICK-COUNT / PROVIDER-FLOW / UNDETERMINED. DATA.md rule 5's provenance line is amended with the verdict. Consequence: EXCHANGE → (f)'s participant language stands; TICK-COUNT or PROVIDER-FLOW → (f) restated as attention on approach, 4d's node definition unchanged. Operator-run (public exchange statistics), no build.
