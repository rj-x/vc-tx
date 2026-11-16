# Data Layer Notes

Findings from the step-zero audit (2026-08-10) of the Finsa pipeline, plus standing
operational rules. The engine reads only from `clean_finsa/` (built by
`scripts/store.py build` from the raw store in `data/`). Path constants live in
`scripts/paths.py` and resolve to the project root, so the commands work from any
working directory.

## Feed semantics (verified empirically)

- **Endpoint:** `https://charts.finsatechnology.com/data/{tf}/{instr}/{side}?l={n}`
  with `tf ∈ minute|quarter|hour|day` (`quarter` = 15 min, confirmed),
  `side ∈ mid|bid|ask`. Cap is **10,000 bars per response** (not 5,000);
  pagination exists via an undocumented `m` end-anchor parameter, which
  `collect.py` uses to walk history backwards.
- **Timestamps:** true UTC, **open-time labeled** (1M bars rebuild 15M bars exactly
  under `label='left'`). DST verified correct: the FTSE cash-open volume surge sits
  at 08:00 London in both GMT and BST months.
- **Bid/ask/mid:** ask ≥ bid always; mid is exactly (bid+ask)/2.
- **Retention floors (rolling):** minute ~30 days · quarter ~12 months ·
  hour ~24 months · day = full history (2012+; EURUSD 1999).
  **Data older than a floor is gone for good — see sync cadence below.**
- **Provider trading day:** ~22:00 → ~21:00 UTC; native `day` bars use that
  boundary (labeled midnight of the close's calendar day), **not** the cash close.
  Hybrid D1 context seeding must account for this.

## Volume: real futures volume (the step-zero hard gate — answered)

- The futures feed (`uk100fut`) reports **raw traded contract counts**: quantum 1,
  median ~46/min, daily totals ≈ ICE FTSE 100 future ADV (~55–70k), day feed ≈ sum
  of minute volume, 0% zero-volume bars intraday.
- The cash-CFD feed (`uk100`) carries **the same series scaled ×4** (all values
  divisible by 4; per-day ratio ≈ 4.0–4.14). So even the older cash history is
  futures-volume-grade, not tick volume.
- **Daily-feed volume starts late:** `uk100` daily volume is zero before
  **2020-08-24**; `uk100fut` daily volume is zero before **2024-01-17**. D1
  volume features must respect these start dates (cash has the deeper D1 volume).

## Instrument registry

| Slug | Finsa ID | What it is | Role |
|---|---|---|---|
| `uk100fut` | 70152 | UK 100 Rolling Future | **Primary development instrument** |
| `uk100` | 16645 | UK 100 cash CFD | Cross-check; deeper D1 volume (2020+) |
| `uk100sep26` | 72516 | UK 100 Future, Sep-2026 outright | Roll verification (see below) |
| `ger40` | 17068 | DAX cash CFD | Pair cash leg; **VALIDATED 2026-08-26** (register 40 amendment) |
| `ger40fut` | 70088 | DAX Rolling Future | Pair future leg (register 40); **VALIDATED 2026-08-26**: real futures volume (quantum 1, cash/fut ratio 1.72, 0.0% zero-vol in-cash); FOUR recurring windows — main pause 20:59→22:02Z, nightly 23:59→00:15Z, evening micro-pauses 19:59→20:05Z (present from 2026-08-18, dated) and 20:14→20:30Z; Fri close 19:59Z; Sun reopen with JITTER (22:06Z/22:42Z observed, recorded not averaged) — these seed the instrument watchdog/session calendar |
| `nas100` | 20190 | NASDAQ 100 cash CFD (slug renamed from `ustech100`, register 40 — stores git-mv'd, history intact) | Pair cash leg; **VALIDATED 2026-08-25** (register 40 amendment) |
| `nas100fut` | 70433 | NASDAQ 100 Rolling Future | Pair future leg (register 40); **VALIDATED 2026-08-25**: real futures volume (quantum 1, cash/fut ratio 9.37, 0.0% zero-vol in-cash), pause 20:59→22:00Z, Fri close 20:29Z / Sun reopen 22:01Z |
| `us30` | 17322 | Dow cash CFD | Pair cash leg; **VALIDATED 2026-08-26** (register 40 amendment) |
| `us30fut` | 70153 | Dow Rolling Future | Pair future leg (register 40); **VALIDATED 2026-08-26**: real futures volume (quantum 1, cash/fut ratio 8.35, 0.0% zero-vol in-cash); CME calendar matching nas100 — pause 20:59→22:00Z, Fri close 20:29Z, Sun reopen 22:01Z |
| `us500` | 67995 | S&P cash CFD | Collected, unused by strategy |
| `gold` / `goldvar` | 68924 / 72302 | Gold (fixed / variable spread) | **Examined and PARKED (register 40, 2026-08-19): no rolling-future / real-volume feed visible at the provider** — revisitable by re-registration |
| `eurusd` | 16635 | EURUSD | **Examined and PARKED (register 40): spot FX volume is synthetic; futures volume is a minority shadow of an OTC market** — revisitable by re-registration |

**Register 40 fence (AMENDED 2026-08-19, operator):** replay-only studies
over synced stores are permitted immediately for ger40/nas100/us30, every
output stamped **PROVISIONAL — validation pending** per instrument.
Canonical status, live attachment, and Asia/pause-sensitive cell
interpretation still require each instrument's staged validation evening
(feed probe per the measured-contract template — the FTSE index-0 finding
is NOT inherited; volume provenance verdict per pair; native-calendar
session boundary measurement incl. each market's own pause windows; store
verification in the daily run). Rationale recorded with the amendment: the
replay-relevant checks (store verification, volume provenance, basis
sanity) were already green at the first sync; the outstanding items gate
live semantics and session edges, not replays. No pooling across
instruments — cross-instrument aggregation is a future registration.
Priority: nas100 → ger40 → us30. Sealed-window schedule applies from each
instrument's first bar.

History depth for `uk100fut` (as of 2026-08-11): 1d from 2021-07-05 · 1h from
2024-08-11 · 15m from 2025-08-10 · 1M from 2026-07-12 (~26 sessions). The
backtestable Signal/Execution window equals accumulated 1M history.

## The rolling future is a RAW SPLICE — no back-adjustment

Verified against cash: at each quarterly roll (~17th–18th of Mar/Jun/Sep/Dec,
landing ~20:00–22:00 UTC, i.e. overnight) the rolling series steps **20–50 pts**
in a single hour unexplained by cash moves (e.g. 2024-09-18 22:00: 59.1 pt jump
vs 5.3 pt cash move). Consequences for the engine:

- Roll gaps must **never** register as price/volume signatures.
- Levels, baselines, and context spanning a roll need back-adjustment at load
  time (or roll-window masking) — config choice per the spec.
- Roll dates are detectable mechanically: basis-step vs the cash series.

Spread costs: `uk100fut` ≈ 1.3 pts in cash hours vs 0.8 on the cash CFD (the
outright `uk100sep26` is quoted wider, ≈ 4.0). Cost model uses measured
per-bar spreads either way.

## Dated-contract lifecycle — WATCH ITEM for ~2026-09-18

`uk100sep26` (ID 72516) appears to be a **contract-specific ID**: its history
starts exactly 2026-06-11 (its platform listing) on every timeframe, even where
retention would allow more. It expires ~**Fri 2026-09-18** (third Friday).
Two scenarios:

- **A (expected):** the feed goes quiet after expiry. The store becomes a clean
  archive of one contract. A new market (e.g. "UK 100 - Future (Oct)" or "(Dec)")
  appears with a **new ID** → add it as a new slug (`uk100dec26`, …) and start
  syncing before the roll so both outrights straddle it.
- **B (dangerous):** the provider recycles ID 72516 for the next contract. Tell:
  **72516 keeps producing new bars after ~Sep 18.** If so, freeze the Sep archive
  at expiry and treat post-expiry bars as a separate series — the collector's
  union-merge would otherwise silently splice two contracts into one file.

In the week after expiry: check which scenario occurred, and grab the next
contract's ID from the platform (the number in the chart data URL). Having old
and new outrights live across the roll lets us measure exactly when and how the
rolling series (70152) hops contracts.

**RESULT, checked 2026-11-15 (register 144): SCENARIO A.** ID 72516 went
quiet at expiry. Its last bar is 2026-09-17 20:00Z on every intraday
feed (daily: 2026-09-16); the six syncs from 2026-09-21 to 2026-10-16
returned nothing newer, and from 2026-10-24 the minute feed returns
nothing at all (the whole contract is past the retention floor). The
store is a clean archive of one contract: 64,239 1M bars, 2026-07-12 →
2026-09-17. `uk100sep26` is listed in `scripts/paths.py:ARCHIVED_CONTRACTS`
— the collector DROPS and shouts about any bar at/after 2026-09-19 on
that id (the scenario-B tripwire stays armed forever) and the store no
longer warns the archive is stale. **NOT DONE: no next outright is
registered.** The December contract's id has to be read off the
platform's chart URL by the owner; it was not collected across the
September roll, so how the rolling series (70152) hopped contracts on
that roll is UNRECOVERABLE at 1M (retention). The requirement it leaves:
register the next outright at least a month before each third-Friday
expiry.

## Operational rules

1. **Sync at least every ~3 weeks** (ideally every trading day) or 1M history
   is permanently lost to the ~30-day retention floor. One command does the
   whole pipeline (sync all instruments → status → validate → build →
   verify, logged to `logs/sync/`): `scripts/sync_daily.sh`.
   **Run manually by the owner** (scheduling was offered and declined —
   owner prefers manual runs).
2. Naming: contract-dated slugs carry month+year (`uk100sep26`), so future
   contracts stay unambiguous.
3. `store.py build --instr <subset>` merges into `_report.json` (fixed
   2026-08-11; it previously clobbered other instruments' entries).
4. Known data quirks: 2 malformed `uk100` daily bid/ask bars (clamped and counted
   by the store); US/gold cash sessions FIXED at commit `6115e8a` (2026-08-13):
   `store.py` defines them in `America/New_York` via the per-instrument
   `SESSION_TZ` map, so `in_cash` stays correct through the ~2–3 week US/UK DST
   misalignment windows (this note previously deferred the fix to the NASDAQ
   portability stage; the fix predates the deferral note's removal — see
   register finding 24's family sweep, 2026-08-18); `data/rates_*.csv` are
   daily interest rates from other work, not part of this pipeline.
5. Every report must state the volume type used (real futures volume vs ×4-scaled
   futures volume vs unknown) and the usable 1M date range per instrument.
