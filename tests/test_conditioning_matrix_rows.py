"""Register 152 (sitting 2026-12-21, ruling 1a): every conditioning-
matrix cell is reproducible from the matrix's own row file, and the
matrix carries both the either-direction and the directional hit
column. The instrument defect of register 149 (cell totals only; the
only row file counted a different hit) cannot recur."""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SB = os.path.join(ROOT, "reports", "scoreboard")


def test_cells_from_rows_counts_both_hit_columns():
    from backtest.conditioning_matrix import cells_from_rows
    rows = [{"instrument": "x", "window": "forward", "name": "S0-H11",
             "hit_either": "1", "hit_directional": "0", "session": "overlap"},
            {"instrument": "x", "window": "forward", "name": "S0-H11",
             "hit_either": "1", "hit_directional": "1", "session": "overlap"},
            {"instrument": "x", "window": "forward", "name": "S0-H11",
             "hit_either": "0", "hit_directional": "0", "session": "london"}]
    got = cells_from_rows(rows, ["session"])
    assert got[("x", "S0-H11|forward|session|overlap")] == [2, 2, 1]
    assert got[("x", "S0-H11|forward|session|london")] == [1, 0, 0]


def test_every_emitted_cell_reproduces_from_the_row_file():
    from backtest.conditioning_matrix import ROWS_FILE, cells_from_rows
    art = json.load(open(os.path.join(SB, "conditioning_matrix.json")))
    rows = list(csv.DictReader(open(os.path.join(SB, ROWS_FILE))))
    dims = list(art["results"][0]["field"]["dim_values"])
    got = cells_from_rows(rows, dims)
    n_cells = 0
    for res in art["results"]:
        for key, c in res["cells"].items():
            n_cells += 1
            assert got[(res["instrument"], key)] == \
                [c["n"], c["hits"], c["hits_dir"]], (res["instrument"], key)
    assert n_cells == len(got) and n_cells > 0
