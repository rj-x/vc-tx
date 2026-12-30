"""D1 (Exploration Program v2.8 section 12 item 7): the conditioning
matrix's cell counts, restated from the latest emission on disk, as a
PROPOSED WAVE_BASELINE_matrix. READ-ONLY: reads
reports/scoreboard/conditioning_matrix.json, conditioning_matrix_rows.csv,
tests/fixtures/A0/conditioning_matrix_rows.csv.gz and
engine/signal_watch.py (text only; nothing is imported from the engine).
Writes review/A_fixtures/D1/d1_matrix_baseline.{csv,json}.

    venv/bin/python tools/audit/d1_matrix_baseline.py

Three counts are printed because v2.8 section 0.6 says "cell = defined
cell" and the emission prints "cells emitted":
  defined    = signal rows in the field x 2 windows x state values, where a
               state value is one the emission lists for the leg
               (field.dim_values; for mtf, the fire-relative values that
               occur in the leg's cells, since the field lists the
               bar-level proxy for that dimension)
  populated  = cells with at least one fire (what the emission calls
               "cells emitted")
  measurable = populated cells with n >= 10 (the artifact's own floor)
"""
import csv
import gzip
import hashlib
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SB = os.path.join(ROOT, "reports", "scoreboard")
OUT = os.path.join(ROOT, "review", "A_fixtures", "D1")
os.makedirs(OUT, exist_ok=True)
P_JSON = os.path.join(SB, "conditioning_matrix.json")
P_ROWS = os.path.join(SB, "conditioning_matrix_rows.csv")
P_FIX = os.path.join(ROOT, "tests", "fixtures", "A0", "conditioning_matrix_rows.csv.gz")
P_SW = os.path.join(ROOT, "engine", "signal_watch.py")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


art = json.load(open(P_JSON))
# signal rows that can enter the matrix, from the signal module's text:
# FIRING_CONDITIONS keys + the event-derived rows the matrix asks for
# (run_instrument calls event_derived_fires without instr, so S0-H16 is
# not in the field), minus AGNOSTIC_ROWS.
sw = open(P_SW).read()
fc = re.search(r"FIRING_CONDITIONS = \{(.*?)\n\}", sw, re.S).group(1)
declared = sorted(set(re.findall(r'"(S\d+-H\d+)":', fc)) | {"S0-H9", "S1-H9", "S0-H5"})
WINDOWS = ("backtest", "forward")


def count_from_rows(rows, dims):
    out = {}
    for r in rows:
        for d in dims:
            k = (r["instrument"], "|".join((r["name"], r["window"], d, r[d])))
            out[k] = out.get(k, 0) + 1
    return out


dims = list(art["results"][0]["field"]["dim_values"])
rows = list(csv.DictReader(open(P_ROWS)))
from_rows = count_from_rows(rows, dims)
fix = list(csv.DictReader(io.TextIOWrapper(gzip.open(P_FIX))))
from_fix = count_from_rows(fix, dims)

table, tot = [], {"defined": 0, "populated": 0, "measurable": 0}
mismatch_rows = 0
for res in art["results"]:
    leg = res["instrument"]
    cells = res["cells"]
    names = sorted({k.split("|")[0] for k in cells})
    vals = {}
    for d in dims:
        listed = set(res["field"]["dim_values"][d])
        seen = {k.split("|")[3] for k in cells if k.split("|")[2] == d}
        vals[d] = sorted(seen) if d == "mtf" else sorted(listed | seen)
    n_vals = sum(len(v) for v in vals.values())
    defined = len(declared) * len(WINDOWS) * n_vals
    populated = len(cells)
    measurable = sum(1 for c in cells.values() if not c["unmeasurable"])
    for k, c in cells.items():
        if from_rows.get((leg, k)) != c["n"]:
            mismatch_rows += 1
    table.append({
        "leg": leg, "dims": len(dims), "state_values_listed_by_emission": sum(
            len(v) for v in res["field"]["dim_values"].values()),
        "state_values_used_for_defined": n_vals,
        "signal_rows_declared": len(declared), "signal_rows_with_a_cell": len(names),
        "declared_rows_without_any_cell": " ".join(sorted(set(declared) - set(names))),
        "rows_with_cells_not_declared": " ".join(sorted(set(names) - set(declared))),
        "defined_cells": defined, "populated_cells": populated,
        "measurable_cells_n_ge_10": measurable,
        "populated_backtest": sum(1 for k in cells if k.split("|")[1] == "backtest"),
        "populated_forward": sum(1 for k in cells if k.split("|")[1] == "forward"),
        "fire_rows_in_row_file": sum(1 for r in rows if r["instrument"] == leg),
    })
    tot["defined"] += defined
    tot["populated"] += populated
    tot["measurable"] += measurable

with open(os.path.join(OUT, "d1_matrix_baseline.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(table[0].keys()))
    w.writeheader()
    w.writerows(table)

fix_keys_in_rows = sum(1 for k, n in from_fix.items() if from_rows.get(k) == n)
summary = {
    "artifact": "conditioning matrix",
    "engine_commit_printed_by_emission": art.get("engine_commit"),
    "dims": dims,
    "signal_rows_declared": declared,
    "PROPOSED_WAVE_BASELINE_matrix": {
        "defined_cells": tot["defined"],
        "populated_cells": tot["populated"],
        "measurable_cells_n_ge_10": tot["measurable"],
        "per_leg": {t["leg"]: {"defined": t["defined_cells"], "populated": t["populated_cells"],
                               "measurable": t["measurable_cells_n_ge_10"]} for t in table}},
    "cap_2x": {k: 2 * v for k, v in tot.items()},
    "checks": {
        "populated_cells_whose_n_differs_from_row_file": mismatch_rows,
        "cells_in_row_file_not_in_json": len(set(from_rows) - {(r["instrument"], k) for r in art["results"] for k in r["cells"]}),
        "row_file_rows": len(rows), "fixture_rows": len(fix),
        "fixture_cells": len(from_fix), "fixture_cells_equal_in_row_file": fix_keys_in_rows},
    "inputs_sha256": {os.path.relpath(p, ROOT): sha(p) for p in (P_JSON, P_ROWS, P_FIX, P_SW)},
}
json.dump(summary, open(os.path.join(OUT, "d1_matrix_baseline.json"), "w"), indent=1)
for t in table:
    print(t)
print(json.dumps({k: v for k, v in summary.items() if k not in ("signal_rows_declared",)}, indent=1))
