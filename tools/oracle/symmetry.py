#!/usr/bin/env python3
"""A6 (c): row-level comparison of two runs' fires ledgers and journals.

    venv/bin/python tools/oracle/symmetry.py <reference run> <other run> \
        [--json out.json]

For the sign-flipped tape against the real tape (the identity control)
the expectation is exact mirroring: the same fire on the same bar with
the opposite direction, and the same trade (arm, sentence, entry minute)
with the opposite direction and the same outcome sign. Points are in
price units and the flipped tape's price is K^2/p, so a mirrored trade's
points differ by the factor (K/p)^2; outcome SIGN and exit reason are
the comparable fields. For any other pair the script simply reports how
much of the reference survives. Reads artifacts only.
"""

import argparse
import json
import os
import sys

import pandas as pd


def rep(run):
    for sub in ("_run/ckpt/reports", "reports"):
        p = os.path.join(run, sub)
        if os.path.exists(os.path.join(p, "fires.csv")):
            return p
    raise SystemExit(f"no fires.csv under {run}")


def compare(ref, oth):
    a, b = rep(ref), rep(oth)
    out = {"reference": ref, "other": oth}
    fa = pd.read_csv(os.path.join(a, "fires.csv"), comment="#")
    fb = pd.read_csv(os.path.join(b, "fires.csv"), comment="#")
    key = ["instrument", "fire_ts", "signal"]
    j = fa.merge(fb, on=key, how="outer", suffixes=("_a", "_b"),
                 indicator=True)
    both = j[j._merge == "both"]
    d = both[both.direction_a != 0]
    out["fires"] = {
        "reference": int(len(fa)), "other": int(len(fb)),
        "same_bar_and_signal": int(len(both)),
        "only_reference": int((j._merge == "left_only").sum()),
        "only_other": int((j._merge == "right_only").sum()),
        "directional_matched": int(len(d)),
        "direction_opposite": int((d.direction_a == -d.direction_b).sum()),
        "direction_same": int((d.direction_a == d.direction_b).sum()),
        "long_short_reference": [int((fa.direction == 1).sum()),
                                 int((fa.direction == -1).sum())],
        "long_short_other": [int((fb.direction == 1).sum()),
                             int((fb.direction == -1).sum())],
    }
    per = {}
    for sig, g in j.groupby("signal"):
        gb = g[g._merge == "both"]
        per[sig] = {"reference": int((g._merge != "right_only").sum()),
                    "other": int((g._merge != "left_only").sum()),
                    "matched": int(len(gb)),
                    "opposite": int((gb.direction_a == -gb.direction_b).sum()),
                    "same": int(((gb.direction_a == gb.direction_b)
                                 & (gb.direction_a != 0)).sum())}
    out["fires_by_signal"] = per
    ta = pd.read_csv(os.path.join(a, "trades.csv"), comment="#")
    tb = pd.read_csv(os.path.join(b, "trades.csv"), comment="#")
    key = ["instrument", "variant", "sentence_id", "open_ts"]
    ta = ta.drop_duplicates(key)
    tb = tb.drop_duplicates(key)
    j = ta.merge(tb, on=key, how="outer", suffixes=("_a", "_b"),
                 indicator=True)
    both = j[j._merge == "both"]
    opp = both[both.direction_a == -both.direction_b]
    out["trades"] = {
        "reference": int(len(ta)), "other": int(len(tb)),
        "same_arm_sentence_entry_minute": int(len(both)),
        "only_reference": int((j._merge == "left_only").sum()),
        "only_other": int((j._merge == "right_only").sum()),
        "direction_opposite": int(len(opp)),
        "direction_same": int((both.direction_a == both.direction_b).sum()),
        "of_opposite_same_close_minute": int(
            (opp.close_ts_a == opp.close_ts_b).sum()),
        "of_opposite_same_exit_reason": int(
            (opp.exit_reason_a == opp.exit_reason_b).sum()),
        "of_opposite_same_outcome_sign": int(
            ((opp.points_a > 0) == (opp.points_b > 0)).sum()),
    }
    arms = {}
    for v in sorted(set(ta.variant) | set(tb.variant)):
        x, y = ta[ta.variant == v], tb[tb.variant == v]
        g = both[both.variant == v]
        go = g[g.direction_a == -g.direction_b]
        arms[v] = {
            "rows": [int(len(x)), int(len(y))],
            "matched_opposite": int(len(go)),
            "win_rate": [round(float((x.points > 0).mean()), 3) if len(x) else None,
                         round(float((y.points > 0).mean()), 3) if len(y) else None],
            "median_points": [round(float(x.points.median()), 2) if len(x) else None,
                              round(float(y.points.median()), 2) if len(y) else None],
            "long_share": [round(float((x.direction == 1).mean()), 3) if len(x) else None,
                           round(float((y.direction == 1).mean()), 3) if len(y) else None],
            "long_win_short_win": [
                [round(float((x[x.direction == s].points > 0).mean()), 3)
                 if (x.direction == s).any() else None for s in (1, -1)],
                [round(float((y[y.direction == s].points > 0).mean()), 3)
                 if (y.direction == s).any() else None for s in (1, -1)]],
        }
    out["arms"] = arms
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("reference")
    ap.add_argument("other")
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    out = compare(a.reference, a.other)
    print(json.dumps({k: out[k] for k in ("fires", "trades")}, indent=1))
    for v, d in out["arms"].items():
        print(f"{v:<16}", d)
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
