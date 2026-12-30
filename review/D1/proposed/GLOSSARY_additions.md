MEANT FOR: docs/GLOSSARY.md (eleven entries, v2.8 §12.8), and backtest/dashboard.py's map plus docs/ARTIFACT_GRAPH.yaml (the artifact path and map row, when the ORGAN SCREEN is built). Not placed by D1.

Each entry is one line of plain English, in the glossary's form, written from the docket's own definition (section cited). `tests/test_glossary.py` sweeps `docs/*.md` for uppercase terms, so ORGAN SCREEN, SCREEN-grade and the constants the docket prints in capitals need entries before the docket's terms are used in a generated report.

## Proposed section: "Exploration Program terms (docs/EXPLORATION_PROGRAM.md v2.8)"

- **unit** — an aggregate of 1M bars on which a question is asked; 1M bars themselves carry no derived attributes (§0.7).
- **constituent** — one 1M bar inside a unit, counted by its position k of n; a clock minute with no store row is a missing constituent, a flat bar with zero volume is a constituent (§0.7, §1.1).
- **unit type** — the rule that says which 1M bars make a unit: clock unit, rolling unit, swing-leg unit, information-driven unit, approach unit; the word "rung" stays reserved for the timeframe ladder (§0.7, §1.3).
- **information-driven unit** — a unit that closes when cumulative volume, cumulative movement or the signed-volume imbalance crosses a threshold fixed from prior sessions, instead of when the clock says so (§2c).
- **episode** — a maximal run of consecutive constituents that satisfy one stated condition; always named with its kind (§0.7).
- **strike episode / hold episode** — a run of constituents at a unit's high or low; a hold if its last constituent closes at the extreme, a strike otherwise (§1.1).
- **refusal episode** — in the non-confirmation study, the leading leg of a pair closes at a new session extreme while the other leg does not exceed its own within the registered number of 1M bars; consecutive leader extremes during one refusal are one episode, stamped at its first bar (§3a).
- **ORGAN SCREEN** — the weekly artifact that splits each organ-#7 field above and below its trailing within-slot median and prices the split by permutation, in two outcome panels (reports/organ_screen.md; §1.6).
- **SCREEN-grade** — the grade of a screen's output: texture that may be printed and listed in its own INSIGHTS section but routes nothing, never appears among cells that clear a null or on the WATCH page, and is never cited as evidence (§0.4).
- **CLV-split** — each minute's volume divided into a buying and a selling part by where the close sits in the minute's range, (close − low) ÷ range, a zero-range minute counting half and half; printed beside organ #4's signed volume, never replacing it (§5c).
- **S1-H15** — the second signal configuration of hypothesis H15 (sweep-and-reclaim): H15's machinery at round and prior-day levels with a volume clause on the breaching bar (§6.1).
- **surrogate null** — a null built from artificial series that keep a real series' distribution and short-range autocorrelation but destroy its shape at the scale being tested (§0.4, §6.2).

Each entry was checked against the section it cites. The surrogate-null entry paraphrases §0.4's discovery row; §6.2 was not read in full.

## Dashboard-map row (backtest/dashboard.py, "Map — what answers what"), for the Wave-1 build

`- **`reports/organ_screen.md|.json`** — the ORGAN SCREEN (docs/EXPLORATION_PROGRAM.md §1.6): organ #7 fields split at their trailing within-slot median, two outcome panels, family and screen-level luck budgets, defined cells against WAVE_BASELINE_screen. SCREEN-grade: texture, routes nothing. Reading order: after INSIGHTS. Weekly.`

## Artifact paths (docs/ARTIFACT_GRAPH.yaml), for the Wave-1 build

- `reports/organ_screen.md`, `reports/organ_screen.json` — outputs of the ORGAN SCREEN module; every file stamped `grade: SCREEN`.
- `reports/derived/<organ>_<instr>.parquet` — the regenerated, uncommitted derived table (§0.2); an input of the screen, not a report.
