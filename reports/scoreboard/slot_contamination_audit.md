# Slot contamination audit — registers 120-138 (register 148)

Engine `baf005b`. Today's journal, tagged twice: OLD = the retired fixed-UTC auction constants (register 104), NEW = the native-zone slots (register 140). Each block is cut at the tape its verdict read. An audit, not an instrument: nothing here clears, routes or grades. The journal itself has been re-emitted since those verdicts, so OLD reproduces the old TAGGING on today's rows, not the old artifact byte for byte.

## Time-of-day percentile (registers 134, 135, 137, 138)

- Journal rows whose value moved: 19763; of those opened on or before 2026-09-20: 0.
- First day with a moved value per leg: ger40fut 2026-10-25, nas100fut 2026-11-01, uk100fut 2026-10-25, us30fut 2026-11-01.

## Event clock, tape through 2026-08-31 (registers 124, 130)

- The held:high span cut (register 124): 111 cells, identical under both taggings: YES.

Scalp-arm forward auction cells (hit gap in-window minus out, percentage points; — = not measurable):

| leg | variant | tag | old n in | old gap | new n in | new gap | moved |
|---|---|---|---|---|---|---|---|
| ger40fut | R-SCALP-H6 | close15 | 0 | — | 0 | — | no |
| ger40fut | R-SCALP-H6 | close30 | 0 | — | 0 | — | no |
| ger40fut | R-SCALP-H6 | open15 | 10 | -11.6 | 10 | -11.6 | no |
| ger40fut | R-SCALP-H6 | open30 | 17 | -21.0 | 17 | -21.0 | no |
| ger40fut | R-SCALP-H6-REF | close15 | 0 | — | 0 | — | no |
| ger40fut | R-SCALP-H6-REF | close30 | 0 | — | 0 | — | no |
| ger40fut | R-SCALP-H6-REF | open15 | 11 | 3.8 | 11 | 3.8 | no |
| ger40fut | R-SCALP-H6-REF | open30 | 14 | -10.2 | 14 | -10.2 | no |
| nas100fut | R-SCALP-H6 | close15 | 1 | — | 1 | — | no |
| nas100fut | R-SCALP-H6 | close30 | 1 | — | 1 | — | no |
| nas100fut | R-SCALP-H6 | open15 | 8 | — | 8 | — | no |
| nas100fut | R-SCALP-H6 | open30 | 16 | -10.4 | 16 | -10.4 | no |
| nas100fut | R-SCALP-H6-REF | close15 | 1 | — | 1 | — | no |
| nas100fut | R-SCALP-H6-REF | close30 | 1 | — | 1 | — | no |
| nas100fut | R-SCALP-H6-REF | open15 | 7 | — | 7 | — | no |
| nas100fut | R-SCALP-H6-REF | open30 | 16 | -22.6 | 16 | -22.6 | no |
| uk100fut | R-SCALP-H6 | close15 | 1 | — | 1 | — | yes |
| uk100fut | R-SCALP-H6 | close30 | 1 | — | 1 | — | yes |
| uk100fut | R-SCALP-H6 | open15 | 5 | — | 8 | — | yes |
| uk100fut | R-SCALP-H6 | open30 | 11 | 4.8 | 11 | -19.0 | yes |
| uk100fut | R-SCALP-H6-REF | close15 | 1 | — | 1 | — | yes |
| uk100fut | R-SCALP-H6-REF | close30 | 1 | — | 2 | — | yes |
| uk100fut | R-SCALP-H6-REF | open15 | 7 | — | 8 | — | yes |
| uk100fut | R-SCALP-H6-REF | open30 | 13 | 9.9 | 10 | -6.5 | yes |
| us30fut | R-SCALP-H6 | close15 | 0 | — | 0 | — | no |
| us30fut | R-SCALP-H6 | close30 | 0 | — | 0 | — | no |
| us30fut | R-SCALP-H6 | open15 | 10 | -6.8 | 10 | -6.8 | no |
| us30fut | R-SCALP-H6 | open30 | 18 | 5.6 | 18 | 5.6 | no |
| us30fut | R-SCALP-H6-REF | close15 | 0 | — | 0 | — | no |
| us30fut | R-SCALP-H6-REF | close30 | 0 | — | 0 | — | no |
| us30fut | R-SCALP-H6-REF | open15 | 8 | — | 8 | — | no |
| us30fut | R-SCALP-H6-REF | open30 | 15 | 8.0 | 15 | 8.0 | no |

## Open pause, tape through 2026-08-31 (register 133 and its register-135 re-read)

| tagging | gap cells | measurable | clearing |
|---|---|---|---|
| old | 111 | 3 | 0 |
| new | 111 | 0 | 0 |

Cells measurable under either tagging:

| cell | old gap | old p95 | old clears | new gap | new p95 | new clears |
|---|---|---|---|---|---|---|
| uk100fut x R-NEXIT-EARLY x backtest | -5.14 | -3.8 | False | — | — | False |
| uk100fut x R-NEXIT-FULL x backtest | -6.45 | 1.88 | False | — | — | False |
| uk100fut x R-OP2 x backtest | -0.26 | 0.35 | False | — | — | False |

Forward in-open distinct rows by the day's open-window stratum (all variants summed):

| leg | tagging | <80 | 80-95 | >=95 |
|---|---|---|---|---|
| uk100fut | old | 342 | 0 | 0 |
| uk100fut | new | 262 | 0 | 0 |
| ger40fut | old | 406 | 0 | 0 |
| ger40fut | new | 406 | 0 | 0 |
| nas100fut | old | 371 | 0 | 0 |
| nas100fut | new | 371 | 0 | 0 |
| us30fut | old | 361 | 0 | 0 |
| us30fut | new | 361 | 0 | 0 |

Scalp-arm forward conditional counterfactual (no member bands recomputed here):

| cell | X | old skipped | old net delta | new skipped | new net delta |
|---|---|---|---|---|---|
| ger40fut x R-SCALP-H6-REF x forward | 80 | 0 | 0.0 | 0 | 0.0 |
| ger40fut x R-SCALP-H6-REF x forward | 95 | 0 | 0.0 | 0 | 0.0 |
| ger40fut x R-SCALP-H6 x forward | 80 | 0 | 0.0 | 0 | 0.0 |
| ger40fut x R-SCALP-H6 x forward | 95 | 0 | 0.0 | 0 | 0.0 |
| nas100fut x R-SCALP-H6-REF x forward | 80 | 0 | 0.0 | 0 | 0.0 |
| nas100fut x R-SCALP-H6-REF x forward | 95 | 0 | 0.0 | 0 | 0.0 |
| nas100fut x R-SCALP-H6 x forward | 80 | 0 | 0.0 | 0 | 0.0 |
| nas100fut x R-SCALP-H6 x forward | 95 | 0 | 0.0 | 0 | 0.0 |
| uk100fut x R-SCALP-H6-REF x forward | 80 | 0 | 0.0 | 0 | 0.0 |
| uk100fut x R-SCALP-H6-REF x forward | 95 | 0 | 0.0 | 0 | 0.0 |
| uk100fut x R-SCALP-H6 x forward | 80 | 0 | 0.0 | 0 | 0.0 |
| uk100fut x R-SCALP-H6 x forward | 95 | 0 | 0.0 | 0 | 0.0 |
| us30fut x R-SCALP-H6-REF x forward | 80 | 0 | 0.0 | 0 | 0.0 |
| us30fut x R-SCALP-H6-REF x forward | 95 | 0 | 0.0 | 0 | 0.0 |
| us30fut x R-SCALP-H6 x forward | 80 | 0 | 0.0 | 0 | 0.0 |
| us30fut x R-SCALP-H6 x forward | 95 | 0 | 0.0 | 0 | 0.0 |

## Per-market WATCH track walkers, forward tape through 2026-09-18 (register 138, block b3)

- Scalp-arm session x slot cells: 82 old, 88 new; 20 differ.
- Cells at or above the 45-row track floor, old: ger40fut x R-SCALP-H6 x london x none, nas100fut x R-SCALP-H6 x london x none, uk100fut x R-SCALP-H6-REF x london x none, uk100fut x R-SCALP-H6 x london x none, us30fut x R-SCALP-H6-REF x london x none, us30fut x R-SCALP-H6 x london x none.
- Cells at or above the 45-row track floor, new: ger40fut x R-SCALP-H6 x london x none, nas100fut x R-SCALP-H6 x london x none, uk100fut x R-SCALP-H6-REF x london x none, uk100fut x R-SCALP-H6 x london x none, us30fut x R-SCALP-H6-REF x london x none, us30fut x R-SCALP-H6 x london x none.
- The cells register 138 named as first track crossings: us30fut x R-SCALP-H6 x london x none old n 48 median 13.22, new n 48 median 13.22; us30fut x R-SCALP-H6-REF x london x none old n 48 median 13.96, new n 48 median 13.96.

| leg | variant | session | slot | old n | old median | new n | new median |
|---|---|---|---|---|---|---|---|
| ger40fut | R-SCALP-H6 | ny_only | close15 | — | — | 3 | 16.74 |
| ger40fut | R-SCALP-H6 | ny_only | none | 4 | 16.09 | 1 | 15.45 |
| ger40fut | R-SCALP-H6 | overlap | close15 | — | — | 1 | 18.76 |
| ger40fut | R-SCALP-H6 | overlap | none | 12 | 14.3 | 11 | 14.14 |
| ger40fut | R-SCALP-H6-REF | ny_only | close15 | — | — | 3 | 21.95 |
| ger40fut | R-SCALP-H6-REF | ny_only | none | 4 | 19.34 | 1 | -86.25 |
| ger40fut | R-SCALP-H6-REF | overlap | close15 | — | — | 2 | 5.1 |
| ger40fut | R-SCALP-H6-REF | overlap | none | 12 | 13.36 | 10 | 14.79 |
| uk100fut | R-SCALP-H6 | asia | none | 28 | 1.77 | 23 | 1.65 |
| uk100fut | R-SCALP-H6 | asia | open15 | — | — | 5 | 2.3 |
| uk100fut | R-SCALP-H6 | london | none | 48 | 3.65 | 45 | 4.41 |
| uk100fut | R-SCALP-H6 | london | open15 | 10 | 4.46 | 13 | 2.12 |
| uk100fut | R-SCALP-H6 | ny_only | close15 | 1 | 5.14 | 2 | 6.15 |
| uk100fut | R-SCALP-H6 | ny_only | none | 3 | 6.12 | 2 | 5.63 |
| uk100fut | R-SCALP-H6-REF | asia | none | 27 | 1.65 | 22 | 1.62 |
| uk100fut | R-SCALP-H6-REF | asia | open15 | — | — | 5 | 2.15 |
| uk100fut | R-SCALP-H6-REF | london | none | 46 | 3.52 | 46 | 4.31 |
| uk100fut | R-SCALP-H6-REF | london | open15 | 14 | 4.38 | 14 | 2.51 |
| uk100fut | R-SCALP-H6-REF | ny_only | close15 | 1 | 5.14 | 2 | 6.15 |
| uk100fut | R-SCALP-H6-REF | ny_only | none | 3 | 6.12 | 2 | 5.63 |
