MEANT FOR: DATA.md — (a) a "Series map" paragraph and (b) a "Per-leg table" section, both after "Instrument registry"; (c) a correction to the "Volume" section and to operational rule 5; (d) a dated note on the cash CFD feed. Not placed by D1. Numbers are from `review/D1/per_leg_table.md` and `review/D1/spread_time_of_day.md` (store read 2026-12-30).

## (a) Series map (v2.8 §0.3, §12.1)

Levels and interactions are measured on the cash series; outcomes on the future at the same timestamp. Pairs: `uk100fut`↔`uk100` · `ger40fut`↔`ger40` · `nas100fut`↔`nas100` · `us30fut`↔`us30`. Joins are on the exact UTC open stamp; a minute present on one side only is unmeasurable. In the stores' cash hours the two sides differ on 3 minutes (uk100 pair) and 2 minutes (ger40 pair) over the whole 1M history, and on none for the two US pairs.

## (b) Per-leg table (v2.8 §12.2; roll columns are D2's — `review/A_fixtures/D2/roll_table.csv`)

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

## (c) Volume — correction to "the cash-CFD feed carries the same series scaled ×4"

That held for `uk100` at the audit (2026-08-10). It does not hold now. Cash-hours volume of the cash CFD over its future, by month: `uk100` 4.2 (Jul–Sep), 2.6 (Oct), 2.5 (Nov), 1.3 (Dec); `ger40` 1.4, 1.4, 0.9, 0.8, 0.7, 0.5; `nas100` 6.0, 8.7, 10.9, 8.0, 5.6, 4.3; `us30` 6.7, 7.2, 5.1, 2.1, 3.4, 2.4. Per-bar correlation between the two in December is 0.67 to 0.73 on three pairs and 0.90 on the us30 pair; in earlier months it ranges from 0.56 to 0.99 (`review/A_fixtures/D1/d1_volume_cash_vs_future_by_month.csv`). The cash CFDs' volume is not a fixed multiple of the future's. What it counts is §12.13's question; until that reports, operational rule 5's phrase "×4-scaled futures volume" should read "cash-CFD volume of undetermined provenance" for the four cash series.

## (d) The cash CFD feed changed on 2026-12-15 at 02:00Z (found 2026-12-30, D1)

On all four cash CFDs at the same hour: (i) every 1M volume had been a multiple of 4 (3 on `us30`), apart from seven isolated hours; from that hour about three bars in four are not (two in three on `us30`); (ii) each series had quoted two spread values inside one clock band, alternating minute to minute — `nas100` 0.9 and 1.8 in cash hours, `uk100` 3 and 5, `ger40` 3.5 and 6, `us30` 3 and 4 overnight — and from that hour only one remains (`nas100` 0.9 in cash hours; 5, 6 and 4 overnight). The futures did not change. The cause is not known. Consequence for anything that reads cash bid or ask before that date on `nas100`: the quoted width flips between two values from one minute to the next.

Three shorter episodes show the same volume fault in one feed product and not the other, so 1M bars do not compose to the 15M row there: 2026-08-12 09:00–10:00Z, 2026-08-20 18:00–19:00Z, 2026-10-15 23:00 – 10-16 01:00Z (`review/A_fixtures/D1/d1_pin_composed_vs_native_15M_mismatches.csv`). "1M bars rebuild 15M bars exactly" (Feed semantics, above) holds outside those units and six others where the open differs.
