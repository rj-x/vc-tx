MEANT FOR: scripts/param_registry.py (one entry in `RATIFIED_YARDSTICKS`, so the generated docs/parameter_registry.md carries it), after the operator or reviewer rules which count is the baseline. Not placed by D1.

Proposed registry row (value and source from `review/D1/matrix_baseline.md`):

| yardstick | value | source | date set | authority |
|---|---|---|---|---|
| WAVE_BASELINE_matrix | 6,336 defined cells (22 signal rows × 2 windows × 36 state values × 4 legs); beside it 4,091 populated, 2,994 measurable (n ≥ 10); a Wave opens only at ≤ 2× the baseline | reports/scoreboard/conditioning_matrix.json, engine 7cc2a8636, tape through 2026-12-24 (sha256 d8ce31e4…51a4); recomputed by tools/audit/d1_matrix_baseline.py | 2026-12-30 (proposed) | docs/EXPLORATION_PROGRAM.md v2.8 §0.6 and §12.7; review/R2_ADJUDICATION.md item 20 — PROPOSED, not ratified |

Open point for the ruling: v2.8 says "defined cell"; the emission prints populated cells ("cells emitted"). The row above proposes the defined count. If the populated count is preferred the value is 4,091.

Described code change (not written): a check at the opening of a Wave that recomputes the three counts from the current emission with the same formula and fails when the chosen count exceeds twice the registered baseline. `tools/audit/d1_matrix_baseline.py` is the formula; it imports nothing from the engine.

`WAVE_BASELINE_screen` and `WAVE_BASELINE_motif` are not proposed: by §0.6 a new artifact's baseline is its defined-cell count at its first emission, and neither artifact exists.
