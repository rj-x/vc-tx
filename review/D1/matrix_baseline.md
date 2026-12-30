# D1 section 12.7 — conditioning-matrix baseline

v2.8 section 12.7: "Matrix baseline restated from the latest emission; `WAVE_BASELINE_*` persisted." Section 0.6 defines what the number is for: "cell = *defined* cell. Baseline for each budgeted artifact (matrix, ORGAN SCREEN, motif) = its defined-cell count at the close of the previous Wave ... persisted as `WAVE_BASELINE_<artifact>`. A Wave may open only if every artifact ≤ 2× its baseline". No separate "done when".

## Result

Computed by `tools/audit/d1_matrix_baseline.py` from the matrix on disk (`reports/scoreboard/conditioning_matrix.json`, engine commit printed by the emission `7cc2a8636`; file dated 2026-12-28 11:09, which by register 159's follow-through is the forced full production run `20261228T092001Z` on tape through 2026-12-24, later restored into the promoted run of 2026-12-28; I did not confirm that from the run directory). Data: `review/A_fixtures/D1/d1_matrix_baseline.csv` and `.json`.

| leg | dimensions | state values | signal rows declared | signal rows with a cell | defined cells | populated cells | measurable cells (n ≥ 10) |
|---|---|---|---|---|---|---|---|
| uk100fut | 9 | 36 | 22 | 20 | 1,584 | 1,028 | 772 |
| ger40fut | 9 | 36 | 22 | 20 | 1,584 | 1,031 | 727 |
| nas100fut | 9 | 36 | 22 | 20 | 1,584 | 999 | 743 |
| us30fut | 9 | 36 | 22 | 21 | 1,584 | 1,033 | 752 |
| **all four** | | | | | **6,336** | **4,091** | **2,994** |

**Proposed `WAVE_BASELINE_matrix` = 6,336 defined cells** (cap for opening a Wave: 12,672). Beside it, for the ruling: 4,091 populated (cap 8,182) and 2,994 measurable (cap 5,988).

## The three counts, and why three

The docket says "defined cell" and the emission prints "cells emitted". They are different numbers, and the adjudication that set the rule drew the same line ("cell count is undefined (defined vs populated ...)", `review/R2_ADJUDICATION.md:62`). I give all three and propose the first, because it is the one the docket's words name and the only one that does not move with the tape.

- **Defined** = signal rows that can enter the matrix × 2 windows (backtest, forward) × state values. Signal rows: the 19 keys of `FIRING_CONDITIONS` (`engine/signal_watch.py:672-693`) plus the event-derived rows the matrix asks for, S0-H9, S1-H9 and S0-H5 (`backtest/conditioning_matrix.py:264`; it calls `event_derived_fires` without an instrument, so S0-H16 is not in the field; S0-H8 is excluded at `:266`). That is 22. State values: the 36 the emission lists per leg across its 9 dimensions (mtf, quadrant, h11, coil, va, phase, session, sv, stress). 22 × 2 × 36 = 1,584 per leg.
- **Populated** = cells with at least one fire. This is the emission's own "cells emitted" figure (1,028 / 1,031 / 999 / 1,033 in the headers of `conditioning_matrix.md`).
- **Measurable** = populated cells with n ≥ 10, the artifact's own floor (`backtest/conditioning_matrix.py:368`).

The defined count depends on one reading that the operator may want to rule on: a state value is "defined" if the emission lists it for the leg. Those lists are read off the bars (for example the stress dimension includes "uncovered" because some days have no stress state), so a new state value appearing in the data would raise the count without any code change.

## Checks

- Every populated cell's n equals the count rebuilt from the row file `reports/scoreboard/conditioning_matrix_rows.csv` (105,617 fire rows): 0 of 4,091 differ, and the row file holds no cell the JSON lacks. The repository's own pin says the same (`tests/test_conditioning_matrix_rows.py`, run read-only: passes).
- The fixture `tests/fixtures/A0/conditioning_matrix_rows.csv.gz` is an earlier emission (101,521 rows, 4,088 cells). 3,047 of its cells have the same n in today's row file. It was not used for the baseline.
- Declared rows with no cell: S0-H15 on all four legs; S0-H12 on three (one fire, on us30fut). They are inside the defined count and outside the populated one.

## Not done: persistence

`WAVE_BASELINE_matrix` is not written anywhere a campaign reads. The adjudication names the home ("persist `WAVE_BASELINE_{matrix,screen,motif}` in the registry"), which is `scripts/param_registry.py` and the generated `docs/parameter_registry.md`; both are outside what this block may edit. The proposed entry is `review/D1/proposed/WAVE_BASELINE_matrix.md`. The screen and motif baselines do not exist yet: by section 0.6 a new artifact's baseline is taken at its first emission.

## Input hashes (SHA-256)

| file | hash |
|---|---|
| `reports/scoreboard/conditioning_matrix.json` | `d8ce31e46789ccee68c994e24c468d6c48cf73285c22958f5914150166ce51a4` |
| `reports/scoreboard/conditioning_matrix_rows.csv` | `7950537c6bf7717774209bd47d603daad2c67f7025cc3eeac17967dee2b9b698` |
| `tests/fixtures/A0/conditioning_matrix_rows.csv.gz` | `e6b21a4e4f789b1a687e6f77bbce9a846a8487aad859759c292001146d0b2da3` |
| `engine/signal_watch.py` | `0c8237d5a28a6c197b84e7cadc5da84c860b28f32379206149cad3c9e16f210e` |

The matrix was read from `reports/scoreboard/`, the tracked copy. The copy under the promoted run directory in `runs/` was not opened, by instruction.
