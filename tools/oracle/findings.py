#!/usr/bin/env python3
"""A6: the tables behind the findings of review/A_ORACLE.md.

    venv/bin/python tools/oracle/findings.py

Reads review/A_fixtures/A6/runs.json (label -> dev run id) and the runs'
pristine artifacts; writes review/A_fixtures/A6/findings.json. Reads
artifacts only.
"""

import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIX = os.path.join(ROOT, "review", "A_fixtures", "A6")


def sb(run, name):
    return json.load(open(os.path.join(ROOT, "runs", "dev", run, "_run",
                                       "ckpt", "reports", "scoreboard", name)))


def main():
    runs = json.load(open(os.path.join(FIX, "runs.json")))["dev_runs"]
    ids = {k: v["run_id"] for k, v in runs.items()}
    out = {"runs": ids}

    # 1. the size of "above the 95th percentile of ten null draws"
    rng = np.random.default_rng(20270106)
    x = rng.standard_normal((1_000_000, 11))
    out["size_of_p95_test_at_10_null_seeds"] = {
        "one_sided": round(float((x[:, 0] > np.percentile(
            x[:, 1:], 95, axis=1)).mean()), 4),
        "two_sided_abs": round(float((np.abs(x[:, 0]) > np.percentile(
            np.abs(x[:, 1:]), 95, axis=1)).mean()), 4),
        "note": "probability that one more exchangeable draw exceeds "
                "numpy.percentile(ten draws, 95); the nominal rate is 0.05",
    }

    # 2. scalp WATCH cells on every tape
    scalp, held, census, h1 = {}, {}, {}, {}
    for tag, r in ids.items():
        pm = sb(r, "per_market_watch.json")
        m = pm["markets"]["us30fut|forward"]
        cells = [c for c in m["cells"] if "SCALP" in c["variant"]]
        scalp[tag] = {
            "field_null_p95_win": m["null_best_win_p95"],
            "field_null_p95_median": m["null_best_median_p95"],
            "measurable_scalp_cells": len(cells),
            "clearing_win": sum(bool(c["beats_field_null_win"]) for c in cells),
            "clearing_median": sum(bool(c["beats_field_null_median"])
                                   for c in cells),
            "all_clearing_watch_cells_are_scalp": all(
                "SCALP" in c["variant"] for c in m["cells"]
                if not c.get("tail_carried") and (
                    c["beats_field_null_win"] or c["beats_field_null_median"])),
            "cells": [{k: c[k] for k in ("variant", "session", "n", "win_rate",
                                         "median", "sel_pct_win",
                                         "sel_pct_median")} for c in cells]}
        t = pd.read_csv(os.path.join(ROOT, "runs", "dev", r, "_run", "ckpt",
                                     "reports", "trades.csv"), comment="#")
        s = t[t.variant.str.contains("SCALP")]
        scalp[tag]["journal_win_rate_scalp_rows"] = round(float(
            (s.points > 0).mean()), 3) if len(s) else None
        scalp[tag]["journal_win_rate_all_other_rows"] = round(float(
            (t[~t.variant.str.contains("SCALP")].points > 0).mean()), 3)
        ev = sb(r, "event_clock.json")["cells"]
        held[tag] = {k.split("|")[1]: {
            "in_n": v["in"]["n"], "in_hit": v["in"]["hit_rate"],
            "out_n": v["out"]["n"], "out_hit": v["out"]["hit_rate"],
            "gap_pp": v["hit_gap_pp"], "null_p95_pp": v["null_p95_pp"],
            "clears": v["clears"]}
            for k, v in ev.items() if "held:high" in k and v["measurable"]}
        d = t.assign(dur=t.duration_min)
        held[tag]["_median_duration_min_by_arm"] = {
            a: float(g.dur.median()) for a, g in d.groupby("variant")}
        bp = sb(r, "bar_persistence.json")["results"][0]["matched"]
        cw = {c["signal"]: c for c in pm["census_watch"]}
        census[tag] = {s: {"n": v["forward"]["n"], "net": v["forward"]["net"],
                           "floor": v["forward"]["floor_net_range"],
                           "members": v["forward"]["floor_members"],
                           "measurable": v["forward"]["measurable"],
                           "clears_floor": v["forward"]["clears_range"],
                           "sel_pct": cw.get(s, {}).get("sel_pct"),
                           "beats_selection": cw.get(s, {}).get(
                               "beats_field_null")}
                       for s, v in bp.items() if "forward" in v}
        k = t[t.sentence_id == "S0-H1"].groupby("variant").points.agg(
            ["size", "mean", "median", lambda x: (x > 0).mean()])
        k.columns = ["n", "mean", "median", "win"]
        h1[tag] = k.round(3).to_dict("index")
    out["scalp_watch_cells"] = scalp
    out["held_high_cells"] = held
    out["census_forward"] = census
    out["S0-H1_rows_by_arm"] = h1
    json.dump(out, open(os.path.join(FIX, "findings.json"), "w"), indent=1,
              sort_keys=True)
    print(json.dumps(out["size_of_p95_test_at_10_null_seeds"]))
    for tag in ids:
        s = scalp[tag]
        print(f"{tag:<16} scalp cells {s['measurable_scalp_cells']} win-clear "
              f"{s['clearing_win']} median-clear {s['clearing_median']} "
              f"journal win scalp {s['journal_win_rate_scalp_rows']} other "
              f"{s['journal_win_rate_all_other_rows']} only-scalp "
              f"{s['all_clearing_watch_cells_are_scalp']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
