# Consent record — Trade Nation, platform data endpoints (2026-12-20)

Terms: [GLOSSARY.md](../GLOSSARY.md). Register entry: 157, corrected
beneath on 2026-12-27 (`audit/strategy_findings_and_risks.md`).

**Corrected 2026-12-27 (operator, Order 01 item 0).** The consent was
VERBAL, given by telephone on 2026-12-20. No written copy exists. The
first filing of this record (2026-12-24) said "written permission"
dated 2026-12-23, following the wording of the order of that day; both
were wrong and are corrected here. The file keeps its original name
because register 157 cites it; 2026-12-23 in the name is the date of
the order that recorded the consent, not the date it was given.

| field | value |
|---|---|
| Date of consent | 2026-12-20 |
| Sender | Trade Nation (the platform provider), by telephone, to the operator |
| Recipient | the operator |
| Recorded by | operator order of 2026-12-23 (item 4d), filed the same order; corrected by operator order of 2026-12-27 |
| Form | verbal consent, by telephone; no written copy exists |

## Scope, as the operator recorded it in the order of 2026-12-23

> Trade Nation has given written permission to use the platform's data
> endpoints "as is", no support, no guarantee the legacy API remains or
> the new one keeps its shape.

The word "written" in that order is corrected by the operator's order
of 2026-12-27: the permission was verbal. The scope is unchanged.

Read clause by clause:

- **Granted:** use of the platform's data endpoints.
- **"As is":** no warranty on the data.
- **No support:** the provider answers no questions about the endpoints.
- **No continuity guarantee:** the legacy API may be withdrawn; the new
  API may change shape. Either can happen without notice.

## The endpoints the consent covers, as this repository knows them

| route | address | access | status here |
|---|---|---|---|
| legacy charts feed ("finsa") | `charts.finsatechnology.com/data/{timeframe}/{id}/{side}` | unauthenticated | the collector's only route (`scripts/collect.py`) |
| platform API | `tradenation.com/platform/api/Chart/GetChartData` (MaxTicks ≤ 1380, PaginationOffset paging, bid / mid / ask) | session-authenticated | NOT BUILT — queued under "Feed resilience" |

Both routes serve identical rows (operator, 2026-12-23).

## What this record is, and is not

- **There is no verbatim text.** The consent was spoken, not written;
  no message, letter or recording exists to file. The scope above is
  the operator's own record of the call, and it is the whole record.
- No credential, session token or account detail belongs in this
  directory or anywhere in the repository. The platform API's session
  token is supplied by the operator outside the repo (order of
  2026-12-23, item 5).

## Verbatim text

None exists. The consent was verbal, by telephone, on 2026-12-20
(operator, 2026-12-27). Nothing is to be pasted here.

## What the consent changed (register 157)

- Tick capture: BLOCKED-PENDING-CONSENT → BACKLOGGED. The consent gate
  is gone; the build gate stays.
- `docs/EXPLORATION_PROGRAM.md` §10b: 3b lead-lag and Hurst lose the
  consent gate and keep the build gate.
- `DATA.md`: the contingency note (two routes, identical rows).
- Nothing was built on the strength of this record in the order that
  filed it.
