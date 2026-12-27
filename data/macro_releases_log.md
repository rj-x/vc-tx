# Macro-calendar log (register 104)

The dated, attributed record behind `data/macro_releases.csv`: every
hand merge from staging, and every MANUAL VERIFICATION of a calendar
gap. STANDING RULE (register 104): unverified gaps EXCLUDE their days
from news cells (never counted as no-news); verified-empty windows
COUNT as no-news days — verification dated and attributed here.

The fetcher (`scripts/macro_fetch.py`) reads the provider's
`thisweek` feed ONLY (no `nextweek` variant exists), so past-week gaps
are UNRECOVERABLE from the feed — manual verification per the rule
above is the only backfill. The human merge gate (validated review
before live) stays as designed; the daily sync's verify step now warns
loudly when it lapses (`UNMERGED BACKLOG`) or when the live file has
no future-dated entry.

## Merges

- **2026-08-29 (operator, by hand)** — four rows appended from staging
  to the live schema (forecast/previous dropped): 2026-08-26T12:30Z
  USD High Core PCE Price Index m/m · 2026-08-26T12:30Z USD High
  Prelim GDP q/q · 2026-08-28T14:00Z USD High Fed Chairman Warsh
  Speaks · 2026-08-28T14:00Z USD High Prelim Benchmark Payrolls
  Revision. Staging's AUD High rows stay unmerged per the live file's
  USD/GBP convention.

## Verified-empty windows

- **2026-08-20 → 2026-08-22 — VERIFIED-EMPTY (operator, eyeballed
  ForexFactory 2026-08-29):** no High USD/GBP events; AUD employment
  only, out of scope. These days COUNT as no-news days in the
  event-clock census.

## Coverage

- Live file span: 2026-07-14 → the file's max date (stated in every
  census header). Days outside the span are excluded from news cells.

## 2026-09-16 — hand backfill of the fetch-lapse gap (staging only)
- Span: Aug 30 00:00Z → Sep 12 24:00Z (the two feed weeks missed while
  the daily fetch lapsed; the feed serves the current week only, so the
  gap was unrecoverable from it — probed lastweek/nextweek: both 404).
- Source: operator's full-tier board screenshots (2026-09-16). Board
  clock verified as UTC+1 by cross-checking its FOMC row (7:00pm) vs
  the feed's staged row (2026-09-16T18:00:00Z); all times converted -1h.
- 184 rows added across all tiers. Forecast/previous left blank
  (not consumed by the live merge).
- EXCLUDED, untimed (no utc_time can be honest): G20 Meetings Day 2/3/4
  (Aug 30/31, Sep 1); German Prelim CPI m/m All Day (Aug 31, Medium);
  GBP Bank Holiday (Aug 31); Omdia Total Vehicle Sales All Day (Sep 1);
  CAD + USD Bank Holidays (Sep 7); BRICS Summit Day 1 (Sep 12).
- EXCLUDED, anomalous: a postponed "ADP Weekly Employment Change" row
  displayed under Sep 9 with an "Aug 15th" date label — a mis-timed
  makeup print is worse for news windows than an absent one.
- EXCLUDED, validator conflict: ADP Non-Farm Employment Change
  (Sep 2, 12:15Z — a REAL release at its real time). The engine.macro
  NFP anchor matches any name containing "Non-Farm" and would reject
  it. FLAG TO OPERATOR: this predicate is a latent false-positive —
  the next monthly ADP print that lands inside a normally fetched week
  will fail macro_fetch's validation the same way; narrowing the anchor
  to the BLS print is an operator call (register-104 machinery), not
  bent here.
- KNOWN SEAM: Tue Sep 8 after 20:00Z (post the Consumer Credit row) was
  cut off in the source screenshots — any late-evening Sep 8 rows are
  still missing pending one more screenshot.

## 2026-09-16 — High-tier merge into live (operator-directed)
- 46 staged High rows merged (operator instruction: "merge all High
  events"); live now 71 rows spanning 2026-07-14 → 2026-09-18T05:30Z;
  validated (engine.macro); the stale gate CLEARS.
- Composition note, disclosed: these are the FIRST non-USD/GBP rows the
  live file has carried (new: EUR 3, CAD 9, NZD 5, AUD 4, JPY 3,
  All 1). Every prior merge was USD/GBP-only — ger40's native-currency
  news tags were structurally empty until now; census readers should
  expect the EUR footprint to begin 2026-08-28 (Jackson Hole "All"
  row) / 2026-09-10 (ECB set), not at the file's start.
- Medium/Low tiers remain staged-only, per the live file's standing
  High-only convention (now explicit here; previously implicit).
- The 12 rows past the live max are the already-fetched Sep 18-19
  Low/Medium tail (post-BOJ Friday + Saturday) — normal backlog under
  the High-only convention, not a lapse.

## 2026-11-29 — AUTO-MERGE (register 141): 2 High USD/GBP/EUR row(s) staged -> live
- 2026-11-25T13:30:00Z USD Core PCE Price Index m/m
- 2026-11-25T13:30:00Z USD Prelim GDP q/q

## 2026-12-08 — AUTO-MERGE (register 141): 10 High USD/GBP/EUR row(s) staged -> live
- 2026-12-07T13:30:00Z EUR ECB President-Designate Hernandez de Cos Speaks
- 2026-12-09T19:00:00Z USD FOMC Economic Projections
- 2026-12-09T19:00:00Z USD FOMC Statement
- 2026-12-09T19:00:00Z USD Federal Funds Rate
- 2026-12-09T19:30:00Z USD FOMC Press Conference
- 2026-12-10T13:30:00Z USD CPI m/m
- 2026-12-10T13:30:00Z USD CPI y/y
- 2026-12-10T13:30:00Z USD Core CPI m/m
- 2026-12-10T13:30:00Z USD Core CPI y/y
- 2026-12-11T07:00:00Z GBP GDP m/m

## 2026-12-20 — AUTO-MERGE (register 141): 12 High USD/GBP/EUR row(s) staged -> live
- 2026-12-15T07:00:00Z GBP Unemployment Rate
- 2026-12-15T13:30:00Z USD Core PPI m/m
- 2026-12-15T13:30:00Z USD PPI m/m
- 2026-12-16T07:00:00Z GBP CPI y/y
- 2026-12-16T13:30:00Z USD Core Retail Sales m/m
- 2026-12-16T13:30:00Z USD Retail Sales m/m
- 2026-12-17T12:00:00Z GBP MPC Official Bank Rate Votes
- 2026-12-17T12:00:00Z GBP Monetary Policy Summary
- 2026-12-17T12:00:00Z GBP Official Bank Rate
- 2026-12-17T13:15:00Z EUR Main Refinancing Rate
- 2026-12-17T13:15:00Z EUR Monetary Policy Statement
- 2026-12-17T13:45:00Z EUR ECB Press Conference

## 2026-12-20 — hand backfill of the week of 2026-12-13 (staging; feeds the auto-merge entry above)
- Span: Dec 13 21:30Z → Dec 18 15:00Z (the feed week of 2026-12-13,
  never fetched; last fetch 2026-12-08).
- Source: operator's full-tier board screenshots (2026-12-20, range
  Dec 6–20). Board clock verified as UTC by cross-checking its FOMC row
  (Dec 9, 7:00pm) and US CPI row (Dec 10, 1:30pm) against the feed's
  staged rows (19:00Z / 13:30Z); no conversion applied.
- 127 rows added across all tiers. Forecast/previous filled AS DISPLAYED
  on the board after the fact — "previous" is the revised figure where
  the board marks a revision, unlike feed rows (as-of-fetch).
- 12 High USD/GBP/EUR rows went live through `macro_fetch.py --merge`
  (entry above). Staged-only High, other currencies: CAD CPI set
  (Dec 14), NZD GDP q/q (Dec 16), AUD employment pair (Dec 17), BOJ set
  (Dec 18).
- EXCLUDED, untimed (2026-09-16 precedent): G20 Meetings Day 1/2
  (Dec 14/15); EU Economic Summit Day 1/2 (Dec 17/18, Medium).
- Week of Dec 7–11 NOT touched (already feed-staged). Board vs staged
  differences left as fetched, all Low tier: CNY M2 Money Supply /
  New Loans staged at Dec 10 09:03Z but printed Dec 14 09:02Z (the
  Dec 10 rows are now stale placeholders beside the Dec 14 ones);
  Federal Budget Balance staged 19:00Z, board 18:58Z; AUD MYEFO staged
  Dec 11 00:03Z, board Dec 10 21:30Z; several "previous" values since
  revised.
- POSSIBLE SEAMS: screenshots break between Dec 16 21:45Z and Dec 17
  00:00Z, and between Dec 17 23:30Z and Dec 18 00:00Z — any rows in
  those late-evening gaps are not captured.

## 2026-12-20 — AUTO-MERGE (register 141): 2 High USD/GBP/EUR row(s) staged -> live
- 2026-12-23T13:30:00Z USD Core PCE Price Index m/m
- 2026-12-23T13:30:00Z USD Final GDP q/q

## 2026-12-20 — AUTO-MERGE (register 141): 8 High USD/GBP/EUR row(s) staged -> live
- 2026-11-10T13:30:00Z USD CPI m/m
- 2026-11-10T13:30:00Z USD Core CPI m/m
- 2026-11-12T07:00:00Z GBP GDP m/m
- 2026-11-13T13:30:00Z USD Core PPI m/m
- 2026-11-13T13:30:00Z USD PPI m/m
- 2026-12-04T13:30:00Z USD Average Hourly Earnings m/m
- 2026-12-04T13:30:00Z USD Non-Farm Employment Change
- 2026-12-04T13:30:00Z USD Unemployment Rate

## 2026-12-20 — hand backfill of the week holes 2026-11-08 and 2026-11-29 (staging; feeds the 8-row auto-merge entry above)
- Spans: Nov 8 22:30Z → Nov 14 11:00Z (98 rows) and Nov 29 23:50Z →
  Dec 4 15:00Z (100 rows); 198 rows across all tiers. Both feed weeks
  were never fetched; verified by hand here, the gate's two WEEK HOLE
  warnings clear.
- Source: operator's full-tier board screenshots (2026-12-20). Board
  clock UTC (same board as the Dec 13 backfill; its US CPI row Nov 10
  and NFP row Dec 4 sit at 1:30pm = 13:30Z, the NFP anchor); no
  conversion applied.
- Forecast/previous filled AS DISPLAYED after the fact ("previous" is
  the revised figure where the board marks a revision).
- 8 High USD/GBP/EUR rows went live through `macro_fetch.py --merge`
  (entry above). Staged-only High, other currencies: JPY BOJ Gov Ueda
  Speaks and CAD GDP m/m (Nov 30), AUD RBA Gov Bullock Speaks (Dec 1),
  AUD GDP q/q and CHF CPI m/m (Dec 2), CAD Employment Change (Dec 4).
- EXCLUDED, untimed (2026-09-16 precedent): G7 Meetings Day 1/2
  (Nov 9/10); ECOFIN and Eurogroup Meetings All Day (Nov 9); French,
  CAD and USD Bank Holidays (Nov 11); OPEC-JMMC Meetings, OPEC Meetings
  and Spanish Parliamentary Election All Day (Nov 29, Medium); German
  Prelim CPI m/m All Day (Nov 30, Medium); Omdia Total Vehicle Sales
  All Day (Dec 1).
- EXCLUDED, anomalous (same precedent): the "ADP Weekly Employment
  Change" makeup row shown under Nov 10 with an "Oct 17th" label.
- EXCLUDED, key collision: CAD Unemployment Rate (Dec 4 13:30Z, High)
  shares (utc_time, name) with the USD row; staging upserts on that
  key, so only one can be held — the USD row kept, as on 2026-11-06.
- POSSIBLE SEAMS: Nov 10 23:50Z → Nov 11 06:00Z, and Dec 3 15:30Z →
  Dec 4 07:45Z, fall between screenshots — any rows there are not
  captured.

## 2026-12-20 — REDEFINITION under register 141: the automatic merge now carries EUR High rows (operator ruling 2026-11-28 item 4; register 150)
- Before: the gate merged High USD and GBP rows only; EUR High rows went
  live by hand merges (2026-09-16 onward).
- Now: `AUTO_MERGE_CCY = ("USD", "GBP", "EUR")` in scripts/macro_fetch.py.
  Every EUR High row in staging is live (10 of 10 at this date). The
  gate itself has merged four of them: one on 2026-12-08 (the operator's
  sync ran the then-uncommitted code) and the three 2026-12-17 ECB rows
  on 2026-12-20.
- Re-emitted 2026-12-20, before the first December campaign run (no
  campaign ran between 2026-11-17 and that run).
- Feed weeks 2026-11-08 → 11-14 and 2026-11-29 → 12-05 stay EXCLUDED from
  the event clock (`UNVERIFIED_GAPS`, backtest/event_clock.py) until the
  operator hand-verifies them.
- Same day, an incident: the ADP "Non-Farm Employment Change" row tripped
  the payroll anchor check and blocked the 2026-11-28 merge; names
  containing "ADP" no longer count as the payroll row (engine/macro.py).

## 2026-12-21 — both feed-week exclusions LIFTED; staging re-keyed; daily fetch scheduled (register 152; logged under register 150)
- VERIFIED by the operator (staging reviewed, 1,737 rows, 2026-08-23 →
  2026-12-25): UTC conversion consistent across both clock changes; no
  exact duplicates; no weekday gaps. The one open check — whether US
  CPI y/y and Core CPI y/y were released on 2026-11-10 — answered by the
  operator: NO, only the m/m pair that day. Nothing added.
- LIFTED: feed weeks 2026-11-08 → 11-14 and 2026-11-29 → 12-05 re-enter
  the event clock (`UNVERIFIED_GAPS` empty, backtest/event_clock.py).
- RE-KEYED: staging dedup is now (UTC date, currency, name) within 5
  minutes, later-arriving row kept. Dropped today, three Low rows:
  2026-10-06T12:14Z USD ADP Weekly Employment Change (12:15Z kept);
  2026-12-07T00:29Z AUD ANZ Job Advertisements m/m (00:30Z kept);
  2026-12-08T13:14Z USD ADP Weekly Employment Change (13:15Z kept).
- SCHEDULED: scripts/calendar_daily.sh runs the fetch and automatic
  merge daily at 07:05 local (launchd, `local.vc-tx.calendar-daily`);
  log in logs/calendar/. The gate stays in scripts/sync_daily.sh.

## 2026-12-27 — AUTO-MERGE (register 141): 1 High USD/GBP/EUR row(s) staged -> live
- 2026-12-30T19:00:00Z USD FOMC Meeting Minutes
