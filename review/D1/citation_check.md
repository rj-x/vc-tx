# D1 section 12.1 — register citation check

v2.8 section 12.1 asks for: "Backlog refresh through the latest register; re-verify every register citation in this docket (...); map docket tags to backlog statuses; add backlog rows; update DATA.md's registry with the away-futures rows and the series map." Section 12 gives no separate "done when" for item 1; the plan's is "each section 12 item's deliverable named in v2.8 exists or is filed".

## What was checked, and how far

- `tools/audit/d1_citations.py` extracts every "register N" reference from `docs/backlog_status.md` and `docs/EXPLORATION_PROGRAM.md` and sets it beside the title of entry N in `audit/strategy_findings_and_risks.md`. Output: `review/A_fixtures/D1/d1_citations.csv` (295 rows) and `d1_register_index.csv` (the register's main series, 160 entries numbered 1 to 161).
- Existence is mechanical and complete: 229 citations in the backlog (98 distinct entries), 66 in the docket (29 distinct entries, counting the list section 12.1 itself names).
- Whether the entry says what the citing line claims is a reading. Every citation was compared with the entry's title. The entry text was searched for the cited claim for all 29 entries the docket cites and for about 45 backlog citations where the title did not settle it. The remaining backlog citations rest on the title match alone.
- Staleness was checked against entries 150 to 161 and against the backlog's own later rows.

## Dangling number

| # | where | text | finding |
|---|---|---|---|
| D1 | docket line 150 (section 3a), line 239 (section 8, `NC_WINDOW`), line 336 (the section 12.1 list); backlog line 152 (sequel census row) | "register-71 two-anchor pilot", "register-71/73 sequel value", "71/73/108", "PILOT (register 71)" | The register has no entry 71: entry 70 is followed by 72. Entries 69, 72, 73 and 79 themselves cite "register 71" for the sequel census, and `docs/parameter_registry.md:312` cites "register 71 (prereg_sequel_census): sequel windows {5,15} bars". The sequel census was built and cited under a number that was never written into the register. `NC_WINDOW` therefore has no register entry to be read from; section 12.11 already sends that value to `hypothesis_register.md`. |
| D2 | backlog line 195 (Found table) | "The register's main series has no entry 71 ... nothing cites 71" | The first half is right. The second is wrong: the four places above cite it, and so do four register entries and the parameter registry. |

## Docket citations that do not match the register

| # | docket line | the docket says | the register says |
|---|---|---|---|
| M1 | 40 (section 0.3 series map) | "nas100fut↔ustech100", source "register-40 validation amendments" | Entry 40: "nas100 (20190, slug RENAMED from ustech100 — stores git-mv'd ...)". The store, `config.yaml` and `DATA.md` hold `nas100`. No file named `ustech100` exists. The pair is nas100fut↔nas100. |
| M2 | 40 and 336 | "DATA.md's registry predates the away futures and is updated in Wave 0" | `DATA.md`'s registry already carries `ger40fut`, `nas100fut` and `us30fut`, each marked validated under the register-40 amendments (2026-08-25 and 08-26). What it lacks is the series map and the per-leg table. Proposed text: `review/D1/proposed/DATA_md_additions.md`. |
| M3 | 116 (section 1.4) | "the register-131 landing report — fire bar closing 13:55, entry at the 13:56 open" | Entry 131: the journal's `open_ts` 13:56 is a bar-close stamp; "the fill bar OPENS 13:55" and closes 13:56. The fire bar closing 13:55 is right. The entry is at the 13:55 open, not the 13:56 open. The docket marks this passage as chat-side and unverified; the reading it gives is the one-minute misreading entry 131 was written to correct. |
| M4 | 186 (section 6.1), and the gate it founds at lines 6, 275, 308 and 314 | "backlog: params FLAGGED"; "Gate: H15's flagged params are ratified at a sitting before S1-H15 registers"; "OWN GATE: H15 parameter ratification" | Entry 57 (2026-08-22): "S0-H15 PARAMETERS RATIFIED as derivation-stated ... flags cleared". Backlog line 40 agrees ("params RATIFIED 2026-08-22, register 57 — the stale 'flagged' parenthetical trued at register 139"), and `engine/signal_watch.py:42` carries "RATIFIED 2026-08-22 (register 57)". By the register, the gate was met four months before the docket was filed. Entries 150 to 161 do not mention H15. The register wins by the docket's own rule; whether the gate is struck is the operator's and reviewer's. One stale line in code repeats the old state: the `_SH15` docstring (`engine/signal_watch.py:508`) still says "ratification pending". |

Docket citations read and found to match: 37 (the thin-tape probe is named there as "the pending instrument"), 40 (pairs and native zones), 51 (VWAP census, 2-sigma band; ORB and EMA parked), 56 (H15 minted 2026-08-22), 60/61 (B-RANDOM, 20-seed ensemble), 63/64 (S0-H6 net 0.5×ATR / 5-bar reach; entry 64 carries the figure), 73, 79 (H15 entry-timing variant parked), 85, 97, 100, 104, 105 (consistency statistics; item 4 is the candidate pool), 107, 108, 113, 119, 120, 130 (trailing 20 sessions), 131 (the stamp convention, apart from M3), 135, 136, 138, 140, 157, 159.

One statement in the docket is not a register citation but does not match the store: section 0.5, "1M history begins 2026-07-12 (~16 pre-lockbox sessions)". That is `uk100fut`. The three away futures begin 2026-07-19 and have 11 native sessions before the lockbox boundary (`review/D1/per_leg_table.md`).

## Backlog rows that are stale or do not match

| # | backlog line | row | finding |
|---|---|---|---|
| B1 | 24 | s9 scenario, "register 27; register 127" | Entry 27 (Part C consideration) does not mention s9. Entry 127 does. |
| B2 | 69 | v0 four: "awaiting-ratification-of-values" | Entry 88(5): "v0 illustrative recipes RETAINED as comparison history (provenance stands, no re-ratification)". The backlog's own closing block says the same. Nothing awaits ratification. |
| B3 | 94 | Q-BEVOL: "PRE-REGISTERED 2026-11-27 (register 146)" | Entry 147 amended clause (a) on 2026-11-28 (one pooled B-RANDOM book per leg; win-rate bar = p95 over 1000 draws). Entry 155 printed the first clock instalment (nas100 5 of 30, us30 9 of 30). The row cites neither. |
| B4 | 95 | December docket: "DRAFTED ... awaiting operator sign-off before 2026-12-01" | Entry 155: signed 2026-12-22, window spent the same day. Backlog line 23 already says "SPENT AND READ". |
| B5 | 100 | R-OP2 × vol ≥ 95: "2 of 6, register 148" | Entry 156 (2026-12-23): "ALL FAMILIES READ 3 OF 6"; backlog line 127 repeats it. |
| B6 | 117, 118 | organ #2 "half-built ... remains unbuilt"; #4/#5 "NAMED future instruments"; both "deferred until after the sealed window's first read" | Entries 119, 120 and 122 built #4, #5 and the #2 regime half on 2026-08-31 (backlog lines 112 to 114). The September window was read under entry 138. Only #3 (coil) is still open. |
| B7 | 147 | baselines: "cadence + skew rule awaiting-ratification" | Entry 126: ratified as flagged, 2026-08-31 (60-bar cadence, 0.8 long-share). The closing block says so. |
| B8 | 152 | sequel census: "PILOT (register 71)" | Dangling (D1). |
| B9 | 195 | "nothing cites 71" | False (D2). |
| B10 | 229, 235 | "H15 params still owed"; "OWN GATE: H15 parameter ratification (operator)" | Entry 57 and backlog line 40: ratified 2026-08-22 (M4). The two rows contradict line 40 of the same file. |
| B11 | 259, 267 | co-fire verdict: "RE-READ ORDERED: next weekly sitting"; docket bullet "74-A5 co-fire re-read ... three weeks stale" | Entry 88 item 7: "ORDERED and EXECUTED this entry" (2026-08-28). Backlog line 78 already says "RE-READ EXECUTED". |
| B12 | 189, 190, 191, 192 | four Found rows of 2026-12-27/28, each still read as open | 189: a production campaign on tape through 2026-12-24 was promoted on 2026-12-28 (entry 159, follow-through). 190: the plan's header now reads v0.5. 191: closed by plan Appendix 3 item 1. 192: closed by the docket's amendment of 2026-12-29. The table marks later resolutions with separate "RESOLVED" rows for three other findings but not for these four. |
| B13 | 227 | section 12 row: "BACKLOGGED → Wave 0 (Programme Plan D1)" | Not wrong; it predates this block. Proposed text states which items now exist, which are filed and which are the operator's. |

Rows whose status I could not settle from the register and leave flagged, not changed: line 52 (August regime observation, "the September window arbitrates" — entry 138 read that window; I did not find the wide-bar chance figure in it); line 62 (R-SCOPED-BE expiry "when the base doubles from 1,847"); line 92 (time-of-day-bucket variants, parked until "read at a sitting" — the sitting of 2026-12-21, entry 152, does not mention them); line 266 (74-A3 quadrant item, still listed for a "next sitting" after two sittings).

## Entries 150 to 161 against the backlog

Cited by the backlog: 150, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161. Not cited: 151 (sealed bars in base-rate denominators). Entry 151 ends "NOT CHECKED: other artifacts ... Queued for an operator decision"; a follow-through note in the register (line 659) records the search and the masks ("register 151, full scope", entry 155), so no operator-queue row is missing. Entries 147 and 149 are also uncited (B3 covers 147).

## Docket tags against backlog statuses

The backlog's "Exploration Program" table carries one row for every item of the docket's section 11 closure table, under the v2.8 label with the v2.7 alias. No docket item lacks a backlog row. The rows that need new text are B10 and B13.

## Elsewhere (seen, not in the two documents)

- `backtest/recipes.py:623` cites "register 160, 2026-12-30" for the lockbox fix to the cost constant. The entry is 161.

## Proposed text

`review/D1/proposed/backlog_status_refresh.md` holds replacement text for the rows above. `review/D1/proposed/EXPLORATION_PROGRAM_errata.md` lists M1 to M4 and D1 as an errata note for the operator or reviewer; the docket is theirs to amend.
