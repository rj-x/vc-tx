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

**CORRECTION, 2026-12-30 (D1): the cash CFD volume is no longer "the same series scaled ×4".** The ×4 relation above held for `uk100` at the audit (2026-08-10). It does not hold now. Cash-hours volume of the cash CFD over its future, by month: `uk100` 4.2 (Jul–Sep), 2.6 (Oct), 2.5 (Nov), 1.3 (Dec); `ger40` 1.4, 1.4, 0.9, 0.8, 0.7, 0.5; `nas100` 6.0, 8.7, 10.9, 8.0, 5.6, 4.3; `us30` 6.7, 7.2, 5.1, 2.1, 3.4, 2.4. Per-bar correlation between the two in December is 0.67 to 0.73 on three pairs and 0.90 on the us30 pair; in earlier months it ranges from 0.56 to 0.99 (`review/A_fixtures/D1/d1_volume_cash_vs_future_by_month.csv`). The cash CFDs' volume is not a fixed multiple of the future's. What it counts is §12.13's question; until that reports, operational rule 5 calls it "cash-CFD volume of undetermined provenance" for the four cash series.

## Instrument registry

| Slug | Finsa ID | What it is | Role |
|---|---|---|---|
| `uk100fut` | 70152 | UK 100 Rolling Future | **Primary development instrument** |
| `uk100` | 16645 | UK 100 cash CFD | Cross-check; deeper D1 volume (2020+) |
| `uk100sep26` | 72516 | UK 100 Future, Sep-2026 outright | Roll verification (see below) |
| `uk100mar27` | 72816 | UK 100 Future, Mar-2027 outright | Roll verification across the March 2027 roll (register 156; history starts 2026-12-14) |
| `ger40mar27` | 72814 | DAX Future, Mar-2027 outright | as above |
| `nas100mar27` | 72804 | NASDAQ 100 Future, Mar-2027 outright | as above |
| `us30mar27` | 72802 | Dow Future, Mar-2027 outright | as above |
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

## Series map and per-leg table (Exploration Program v2.8 §12.1, §12.2; D1, store read 2026-12-30)

**Series map.** Levels and interactions are measured on the cash series; outcomes on the future at the same timestamp. Pairs: `uk100fut`↔`uk100` · `ger40fut`↔`ger40` · `nas100fut`↔`nas100` · `us30fut`↔`us30`. Joins are on the exact UTC open stamp; a minute present on one side only is unmeasurable. In the stores' cash hours the two sides differ on 3 minutes (uk100 pair) and 2 minutes (ger40 pair) over the whole 1M history, and on none for the two US pairs.

**Per-leg table** (roll columns are D2's — `review/A_fixtures/D2/roll_table.csv`; all eight series and the evidence: `review/D1/per_leg_table.md`, `review/D1/spread_time_of_day.md`).

| | uk100fut | ger40fut | nas100fut | us30fut |
|---|---|---|---|---|
| native zone | Europe/London | Europe/Berlin | America/New_York | America/New_York |
| cash session in the store | 08:00–16:30 | 09:00–17:30 | 09:30–16:00 | 09:30–16:00 |
| usable 1M range from (UTC) | 2026-07-12 22:05 | 2026-07-19 22:41 | 2026-07-19 22:01 | 2026-07-19 22:01 |
| native sessions before the lockbox boundary | 16 | 11 | 11 | 11 |
| nightly pause, UTC, US summer time | 20:59→22:05 | 20:59→22:02 | 20:59→22:00 | 20:59→22:00 |
| nightly pause, UTC, US winter time (from 2026-11-02) | 21:59→23:05 | 21:59→23:02 | 21:59→23:00 | 21:59→23:00 |
| other recurring gaps | 20:14→20:30 (winter 21:14→21:30) | the same, 23:59→00:15 every night, and five-minute gaps at 19:59 (summer) and on some winter nights at 20:59 | none | none |
| volume | contract counts, quantum 1, no zero-volume cash minute | the same | the same | the same |
| tick in `config.yaml` | 0.5 | not recorded | not recorded | not recorded |
| smallest price step in the stored mid bars | 0.1 | 0.1 | 0.1 | 0.1 |
| cash-hours spread (one value) | 1.3 | 1.5 | 1.8 | 2.6 |
| spread outside cash hours (two bands) | 1.6 / 6.0 | 2.5 / 7.0 | 2.2 / 2.8 | 3.5 / 6.0 |
| median ATR15, cash hours | 14.8 | 41.2 | 71.6 | 84.8 |

The nightly pause follows the New York clock on every series: it moved an hour later in UTC on 2026-11-02, not on 2026-10-26.

The `spread` column is a tariff by clock band, not a measurement (A1 finding 3). On the two European futures the bands follow London time; on the two US futures the cash band follows New York time and the morning band starts at 07:00 London.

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

**PLATFORM IDS CONFIRMED AND THE MARCH OUTRIGHTS REGISTERED, 2026-12-23
(operator, from the platform's spread-bet market list; register 156).**
The collector's ids match the list: rolling futures 70152 (`uk100fut`),
70088 (`ger40fut`), 70433 (`nas100fut`), 70153 (`us30fut`); cash 16645 /
17068 / 20190 / 17322. The collector calls
`https://charts.finsatechnology.com/data/{timeframe}/{id}/{side}?l={n}`
(plus `&m=<UTC stamp>` to page backwards), unauthenticated.
**SCENARIO A CONFIRMED A SECOND TIME:** ids are contract-specific — the
UK 100 outright moved from 72516 (Sep 2026) to 72816 (Mar 2027); 72516
is still silent (checked 2026-12-24: minute feed empty; quarter and hour
feeds end 2026-09-17 20:00Z; daily ends 2026-09-17) and its tripwire
stays armed. Four March 2027 outrights are registered and synced on
every timeframe and side: `uk100mar27` 72816, `ger40mar27` 72814,
`nas100mar27` 72804, `us30mar27` 72802. Each one's history begins on
**2026-12-14** (first bar 03:00–03:34Z, on every timeframe — the listing
date, as with the September contract). They are roll-verification
series only: nothing in the engine reads them. Keep them in the daily
sync so both sides of the March roll are on file at 1M.

**THE FEED'S PAGE CAP CHANGED, found 2026-12-24 (register 156).** Every
id now returns at most **5,000 bars per response**; the sync of
2026-12-20 received 10,000. The collector's stop rule was "a page
shorter than 10,000 is the start of history", so against the new cap it
would have stopped after ONE page on every feed — about 3.5 days of 1M
bars per sync, silently. Fixed in `scripts/collect.py`: the cap is
observed, not assumed (a page shorter than the fullest page seen ends
the walk), and the first page says so loudly when it is not 10,000. No
bars were lost: the store's last sync predates the change. This is the
kind of change the queued "Feed resilience" order pins (response-shape
pins; not built here).

## Feed pins (Programme Plan D0.1 and D0.3; register 158; built 2026-12-27)

Both live in `scripts/feed_pins.py` and run inside `collect.py sync`.

**Shape pins (D0.3).** A response is checked before it is parsed: the
payload is an object with exactly the keys `data` and `last_offset`;
`data` is a list of strings; every row has exactly 6 comma-separated
fields; the first parses as a timezone-aware timestamp; the other five
as finite numbers; no page holds more than 5,000 rows; and in a
backwards walk every page but the last holds exactly 5,000. Any
departure raises `ShapeError`: the sync halts with exit code 2 and
nothing from the offending response is merged. The collector no longer
coerces an unparseable number to a blank. Test: `tests/test_feed_pins.py`
(ten malformed fixtures in `tests/fixtures/D0/feed_payloads.json`).

**Completeness pin (D0.1).** Per slug, per native cash session, per side
(mid / bid / ask): 1M rows in the raw store against the session's
expected minutes (510 for the UK and German sessions, 390 for the US
ones). A weekday session short of its minutes needs a recorded cause in
`data/_completeness_causes.json` (holiday, half-day, or "unrecoverable");
a shortfall with no cause fails the sync with exit code 1. The pin
prints the last ten ended weekday sessions at the end of every sync;
`collect.py completeness --all` judges the whole store. The session in
progress and each series' first stored day are not judged.

**State on 2026-12-27.** The sync of that day paged every minute feed
back to its retention floor (about 27,000 bars per feed) and added no
row to any feed: the store already held everything the feed still
serves. On the whole store, every full session of the eight traded
series holds exactly its expected minutes on all three sides, except
the days below, each now recorded:

| date | series | rows | cause |
|---|---|---|---|
| 2026-08-31 | UK | 0 of 510 | summer bank holiday |
| 2026-09-07 | US | 210 of 390 | Labor Day, shortened holiday session |
| 2026-09-10 | ger40 | 508 of 510 | 2 minutes absent; unrecoverable |
| 2026-09-18 | uk100 / uk100fut | 508 / 506 of 510 | 2 / 4 minutes absent; unrecoverable |
| 2026-10-13 | uk100 | 509 of 510 | 1 minute absent; unrecoverable |
| 2026-11-26 | US | 210 of 390 | Thanksgiving, shortened holiday session |
| 2026-11-27 | US | 225 of 390 | half-day, early close |
| 2026-12-24 | UK / DE / US | 289 of 510 / 0 / 224 of 390 | Christmas Eve: London half-day, Frankfurt closed, US early close |
| 2026-12-25 | all | 0 | Christmas Day |

"Unrecoverable" means the minutes were already outside the feed's
30-day retention when the pin was built; why the feed lacked them is
not known. The untraded series (`us500`, `gold`, `goldvar`, `eurusd`)
are pinned the same way; their records are in the causes file.

**D0.4 — a failed fetch fails the sync (register 160).** A feed whose fetch raises (network, HTTP error, timeout after three attempts) is listed at the end of the sync and the sync exits **3**. Nothing from that feed is merged, including pages its walk had already fetched. The other feeds still sync: a 1M bar not fetched today may be past the retention floor tomorrow. This holds on every timeframe (minute, quarter, hour, day) and every side (mid, bid, ask). Exit codes of `collect.py sync`: 0 clean; 1 completeness shortfall with no recorded cause; 2 shape pin (halted); 3 fetch failure. Re-run the sync after a 3.

## The December 2026 roll (Programme Plan D0.2; run 2026-12-27)

**All four rolling futures hopped to the March 2027 contract on the
evening of 2026-12-16 (UTC).** Two independent readings agree on the
minute.

Detector: `scripts/roll_detect.py --from 2026-12-10 --to 2026-12-23`
(basis = futures close − cash close on common 1M bars; a roll is a bar
whose basis sits more than `ROLL_STEP` trailing SDs from the trailing
median and stays there for the next 60 common bars). `ROLL_STEP` = 8
and `BASIS_WINDOW` = 3,000 common bars are PROVISIONAL values chosen to
run this item: the docket flags both and neither is registered.

| leg | basis detector: roll declared | last pre-roll bar | basis before → after | step | outright: future = March contract from |
|---|---|---|---|---|---|
| uk100fut | not detectable | — | 6.9 → 27.9 at 21:30Z | +21.0 (12.6 SD; does not hold 60 bars) | 2026-12-16 21:30Z |
| ger40fut | 2026-12-16 21:31Z | 21:14Z | 9.0 → 213.2 | +204.2 (51.8 SD) | 2026-12-16 21:30Z |
| nas100fut | 2026-12-16 23:01Z | 21:59Z | 22.9 → 285.7 | +262.8 (71.7 SD) | 2026-12-16 23:00Z |
| us30fut | 2026-12-16 23:01Z | 21:59Z | 27.7 → 399.0 | +371.3 (86.8 SD) | 2026-12-16 23:00Z |

- **uk100fut is "not detectable" by the basis detector at the
  provisional constants.** The step at 21:30Z is 12.6 trailing SDs, but
  the overnight basis is noisy enough that it does not stay beyond the
  threshold for 60 bars. The outright settles it: `uk100fut` minus
  `uk100mar27` is −24.7 (median) on 3,779 common bars before 21:30Z and
  0.0 on every bar from it. The constants were not tuned to make the
  detector fire; D2 validates them.
- The outrights give the same minute on the other three legs: the
  rolling future minus the March outright is the calendar spread before
  the hop (−217.3 / −273.0 / −395.0, medians) and zero from it.
- The hop lands in each leg's daily pause: the first post-roll bar is
  the reopening bar (21:30Z on the two European legs after the 21:15Z
  pause; 23:00Z on the two US legs after the 22:00Z pause).

**The March outrights in the store, 1M bars per UTC day**
(`clean_finsa/*mar27_1min.csv`, after the 2026-12-27 build):

| slug | 12-14 | 12-15 | 12-16 | 12-17 | 12-18 | 12-20 | 12-21 | 12-22 | 12-23 | 12-24 |
|---|---|---|---|---|---|---|---|---|---|---|
| uk100mar27 | 1,146 | 1,360 | 1,360 | 1,358 | 1,258 | 55 | 1,358 | 1,360 | 1,359 | 738 |
| ger40mar27 | 1,150 | 1,344 | 1,343 | 1,343 | 1,245 | 44 | 1,344 | 1,344 | 1,285 | 0 (closed) |
| nas100mar27 | 1,185 | 1,380 | 1,380 | 1,380 | 1,290 | 59 | 1,380 | 1,380 | 1,380 | 1,094 |
| us30mar27 | 1,188 | 1,380 | 1,380 | 1,380 | 1,290 | 59 | 1,380 | 1,380 | 1,380 | 1,094 |

**NOT MASKED.** Nothing in the engine masks the hop. The journal on
disk (tape through 2026-12-18) holds 128 trades open across it — 44 on
uk100fut, 44 on ger40fut, 14 on nas100fut, 26 on us30fut — whose
recorded points include the step (−203.5 / −5,774.7 / +10,385.6 /
+8,216.7; +12,624.1 in all). Every futures-side level, ATR and base
that spans 2026-12-16 reads the step as price. By the plan this is an
A4 finding (the roll mask at load, D2), filed for the A8 fix list; it
is recorded here and in the backlog and not fixed.

## The cash CFD feed changed on 2026-12-15 at 02:00Z (found 2026-12-30, D1)

On all four cash CFDs at the same hour: (i) every 1M volume had been a multiple of 4 (3 on `us30`), apart from seven isolated hours; from that hour about three bars in four are not (two in three on `us30`); (ii) each series had quoted two spread values inside one clock band, alternating minute to minute — `nas100` 0.9 and 1.8 in cash hours, `uk100` 3 and 5, `ger40` 3.5 and 6, `us30` 3 and 4 overnight — and from that hour only one remains (`nas100` 0.9 in cash hours; 5, 6 and 4 overnight). The futures did not change. The cause is not known. Consequence for anything that reads cash bid or ask before that date on `nas100`: the quoted width flips between two values from one minute to the next.

Three shorter episodes show the same volume fault in one feed product and not the other, so 1M bars do not compose to the 15M row there: 2026-08-12 09:00–10:00Z, 2026-08-20 18:00–19:00Z, 2026-10-15 23:00 – 10-16 01:00Z (`review/A_fixtures/D1/d1_pin_composed_vs_native_15M_mismatches.csv`). "1M bars rebuild 15M bars exactly" (Feed semantics, above) holds outside those units and six others where the open differs.

## Contingency — two routes to the same rows (operator, 2026-12-23; register 157)

Trade Nation has given VERBAL consent (by telephone, 2026-12-20; no
written copy exists — corrected 2026-12-27, register 158) to use the platform's data
endpoints "as is": no support, and no guarantee that the legacy API
remains or that the new one keeps its shape. The record is
`docs/consent/2026-12-23_trade_nation_data_endpoints.md`.

| route | address | access | notes |
|---|---|---|---|
| legacy charts feed ("finsa") | `charts.finsatechnology.com/data/...` | unauthenticated | the collector's route today |
| platform API | `tradenation.com/platform/api/Chart/GetChartData` | session-authenticated | MaxTicks ≤ 1380 per request; PaginationOffset paging; bid / mid / ask |

Both routes serve identical rows. Only the first is built. If the legacy
feed is withdrawn or changes shape, the second is the fallback; it needs
a session token the operator supplies outside the repository (no
scripted login). The build is the queued "Feed resilience" order — see
`docs/backlog_status.md`.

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
