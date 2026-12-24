# Consent record — Trade Nation, platform data endpoints (2026-12-23)

Terms: [GLOSSARY.md](../GLOSSARY.md). Register entry: 157
(`audit/strategy_findings_and_risks.md`).

| field | value |
|---|---|
| Date of consent | 2026-12-23 |
| Sender | Trade Nation (the platform provider), in writing, to the operator |
| Recipient | the operator |
| Recorded by | operator order of 2026-12-23 (item 4d), filed the same order |
| Form | written permission |

## Scope, as the operator recorded it in the order of 2026-12-23

> Trade Nation has given written permission to use the platform's data
> endpoints "as is", no support, no guarantee the legacy API remains or
> the new one keeps its shape.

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

- **The verbatim text of the provider's message is NOT in this file.**
  The order relayed the consent's scope in the operator's words (quoted
  above); the message itself was not supplied to the repository. The
  operator holds the original. To complete the filing, paste the
  message below this line, with its date and sender as received, and
  nothing else needs to change.
- No credential, session token or account detail belongs in this
  directory or anywhere in the repository. The platform API's session
  token is supplied by the operator outside the repo (order of
  2026-12-23, item 5).

## Verbatim text (to be pasted by the operator)

_Not yet filed._

## What the consent changed (register 157)

- Tick capture: BLOCKED-PENDING-CONSENT → BACKLOGGED. The consent gate
  is gone; the build gate stays.
- `docs/EXPLORATION_PROGRAM.md` §10b: 3b lead-lag and Hurst lose the
  consent gate and keep the build gate.
- `DATA.md`: the contingency note (two routes, identical rows).
- Nothing was built on the strength of this record in the order that
  filed it.
