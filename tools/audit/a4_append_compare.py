"""A4 append-invariance pin: compare the three runs of a4_append.py.

  venv/bin/python tools/audit/a4_append_compare.py                # needs the worktrees
  venv/bin/python tools/audit/a4_append_compare.py random-books   # needs only *_steps.json

Reads runs/audit_a4/{D,D1,WHOLE}/reports (the worktrees must still
exist) and writes review/A_fixtures/A4/append/:

  compare.json                 the whole result
  rows_<artifact>.csv          every differing row of a row-level artifact
  json_dated_<artifact>.csv    differing dated leaves of a JSON artifact
  d1_vs_whole.txt              unified diff of every file that differs
                               between D1 and WHOLE (choke-point check)

D  = store physically ends 2026-09-11 23:59:59 (session D, Friday)
D1 = store physically ends 2026-09-14 23:59:59 (session D+1, Monday)
WHOLE = store as committed (the loader's VC_PERIOD_TO is the only limit)
"""

import csv
import difflib
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, "runs", "audit_a4")
FIX = os.path.join(ROOT, "review", "A_fixtures", "A4", "append")
D_END = "2026-09-11 23:59:59"
D_DAY = "2026-09-11"
D_WEEK = "2026-W37"          # ISO week of D; W37 ends Sunday 09-13

# row-level artifacts: (path, time column, key columns, reader columns,
# outcome columns). A reader column is one a verdict conditions,
# stratifies or gates on; an outcome column is what happened afterwards.
ROW_ARTIFACTS = [
    ("reports/trades.csv", "open_ts",
     ["instrument", "variant", "sentence_id", "open_ts", "direction"],
     ["status", "is_composite", "open_price", "session", "atr_entry",
      "spread_x_atr", "with_trend", "new_hh", "new_hl", "new_lh", "new_ll",
      "retest_level"],
     ["close_ts", "close_price", "points", "exit_reason", "duration_min",
      "stop_fill_barclose", "stop_fill_worst"]),
    ("reports/trades_enriched.csv", "open_ts",
     ["instrument", "variant", "sentence_id", "open_ts", "direction"],
     ["status", "is_composite", "open_price", "session", "atr_entry",
      "spread_x_atr", "with_trend", "new_hh", "new_hl", "new_lh", "new_ll",
      "retest_level", "dow", "hour_utc", "quadrant", "mtf", "h11", "phase",
      "vwap_band", "vwap_signed", "sequel_class", "in_lockbox_span",
      "atr_pctl", "atr_pctl_tod", "slot_relabelled"],
     ["close_ts", "close_price", "points", "exit_reason", "duration_min",
      "stop_fill_barclose", "stop_fill_worst", "mae_pts", "mfe_pts",
      "mae_atr", "mfe_atr", "time_to_mfe_min", "bars_to_resolution",
      "cont_30m_pts", "cont_60m_pts", "postexit_mfe_60m_pts", "r_multiple",
      "outcome", "spans_high_event"]),
    ("reports/fires.csv", "fire_ts",
     ["instrument", "fire_ts", "signal", "grading", "direction"],
     ["session", "zone", "conditioned_class", "in_class"],
     ["initiation_hit", "matched_episode_start", "points_remaining_at_fire",
      "participation_hit", "participation_capture_pts"]),
    ("reports/scoreboard/bar_persistence_fires.csv", "fire_ts",
     ["instrument", "fire_ts", "signal", "direction"],
     ["session", "zone", "spread_pts", "atr15_at_fire"],
     ["touched_0p5atr_5b", "touched_0p5atr_5b_net_of_spread",
      "bar_of_first_touch", "cum_pts_bar3", "cum_pts_bar5", "cum_pts_bar8",
      "cum_pts_bar10"]),
    ("reports/scoreboard/conditioning_matrix_rows.csv", "ts",
     ["instrument", "window", "name", "ts", "dir"],
     ["mtf", "quadrant", "h11", "coil", "va", "phase", "session", "sv",
      "stress"],
     ["hit_either", "hit_directional"]),
]
DATE_RX = re.compile(r"20\d\d-\d\d-\d\d")
VOLATILE = re.compile(r'"at": "[^"]*"|a4-(D1|D|WHOLE)|audit_a4/(D1|D|WHOLE)')


def read_rows(path):
    with open(path) as f:
        lines = [l for l in f if not l.startswith("#")]
    return list(csv.DictReader(lines))


def written(wt):
    out = subprocess.run(["git", "status", "--porcelain"], cwd=wt,
                         capture_output=True, text=True).stdout.splitlines()
    fs = [l[3:] for l in out]
    fs = [f for f in fs if f.startswith("reports/")]
    # untracked journal files
    for extra in ("reports/trades.csv", "reports/trades_enriched.csv"):
        if os.path.exists(os.path.join(wt, extra)) and extra not in fs:
            fs.append(extra)
    return sorted(set(fs))


def row_compare(rel, tcol, keys, readers, outcomes, a, b, tag):
    ra, rb = read_rows(os.path.join(BASE, a, rel)), \
        read_rows(os.path.join(BASE, b, rel))
    cols = list(ra[0].keys()) if ra else []
    readers = [c for c in readers if c in cols]
    outcomes = [c for c in outcomes if c in cols]
    unclassified = [c for c in cols if c not in keys + readers + outcomes]

    def index(rows):
        ix = {}
        for r in rows:
            if r[tcol][:19] <= D_END:
                ix.setdefault(tuple(r[k] for k in keys), []).append(r)
        return ix
    ia, ib = index(ra), index(rb)
    only_a = sorted(set(ia) - set(ib))
    only_b = sorted(set(ib) - set(ia))
    reader_diff, outcome_diff, diff_rows = {}, {}, []
    for k in sorted(set(ia) & set(ib)):
        la, lb = ia[k], ib[k]
        if len(la) != len(lb):
            diff_rows.append({"key": "|".join(k), "column": "(row count)",
                              a: len(la), b: len(lb), "class": "key"})
            continue
        for x, y in zip(la, lb):
            for c in readers:
                if x[c] != y[c]:
                    reader_diff[c] = reader_diff.get(c, 0) + 1
                    diff_rows.append({"key": "|".join(k), "column": c,
                                      a: x[c], b: y[c], "class": "reader"})
            for c in outcomes + unclassified:
                if x[c] != y[c]:
                    outcome_diff[c] = outcome_diff.get(c, 0) + 1
                    diff_rows.append({"key": "|".join(k), "column": c,
                                      a: x[c], b: y[c], "class": "outcome"})
    for k in only_a:
        diff_rows.append({"key": "|".join(k), "column": "(row)",
                          a: "present", b: "absent", "class": "key"})
    for k in only_b:
        diff_rows.append({"key": "|".join(k), "column": "(row)",
                          a: "absent", b: "present", "class": "key"})
    name = os.path.basename(rel).replace(".csv", "")
    if diff_rows:
        with open(os.path.join(FIX, f"rows_{tag}_{name}.csv"), "w",
                  newline="") as f:
            w = csv.DictWriter(f, ["key", "column", a, b, "class"])
            w.writeheader()
            w.writerows(diff_rows)
    return {"rows_le_D": {a: sum(map(len, ia.values())),
                          b: sum(map(len, ib.values()))},
            "rows_only_in_" + a: len(only_a),
            "rows_only_in_" + b: len(only_b),
            "reader_columns": readers, "outcome_columns": outcomes,
            "unclassified_columns": unclassified,
            "reader_cells_differing": reader_diff,
            "outcome_cells_differing": outcome_diff,
            "fixture": (f"rows_{tag}_{name}.csv" if diff_rows else None)}


def flatten(o, pre=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flatten(v, f"{pre}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from flatten(v, f"{pre}[{i}]")
    else:
        yield pre, o


def json_compare(rel, a, b):
    try:
        ja = json.load(open(os.path.join(BASE, a, rel)))
        jb = json.load(open(os.path.join(BASE, b, rel)))
    except (ValueError, FileNotFoundError) as e:
        return {"error": str(e)}
    fa, fb = dict(flatten(ja)), dict(flatten(jb))
    common = set(fa) & set(fb)
    diff = sorted(p for p in common if fa[p] != fb[p])
    # dated leaves: a path that names a date or ISO week at or before D
    def dated_le_d(p):
        ds = DATE_RX.findall(p)
        ws = re.findall(r"20\d\d-W\d\d", p)
        return (ds and max(ds) <= D_DAY) or (ws and max(ws) <= D_WEEK)
    dated = [p for p in diff if dated_le_d(p)]
    dated_only = [p for p in (set(fa) ^ set(fb)) if dated_le_d(p)]
    name = os.path.basename(rel).replace(".json", "")
    if dated or dated_only:
        with open(os.path.join(FIX, f"json_dated_{name}.csv"), "w",
                  newline="") as f:
            w = csv.writer(f)
            w.writerow(["path", a, b])
            for p in dated:
                w.writerow([p, fa[p], fb[p]])
            for p in sorted(dated_only):
                w.writerow([p, fa.get(p, "(absent)"), fb.get(p, "(absent)")])
    return {"leaves": {a: len(fa), b: len(fb)}, "common": len(common),
            "differing": len(diff),
            "only_in_" + a: len(set(fa) - set(fb)),
            "only_in_" + b: len(set(fb) - set(fa)),
            "dated_le_D_differing": len(dated),
            "dated_le_D_one_sided": len(dated_only),
            "sample_differing": diff[:6],
            "fixture": (f"json_dated_{name}.csv"
                        if dated or dated_only else None)}


def main():
    os.makedirs(FIX, exist_ok=True)
    res = {"D_END": D_END, "files": {}}
    files = written(os.path.join(BASE, "D1"))
    res["files_written"] = len(files)
    # ---- 1. choke-point check: D1 vs WHOLE, byte level ----
    cp, txt = {}, []
    for rel in files:
        pa, pb = (os.path.join(BASE, n, rel) for n in ("D1", "WHOLE"))
        if not (os.path.exists(pa) and os.path.exists(pb)):
            cp[rel] = "missing on one side"
            continue
        ta = VOLATILE.sub("", open(pa, errors="replace").read())
        tb = VOLATILE.sub("", open(pb, errors="replace").read())
        if ta != tb:
            d = list(difflib.unified_diff(ta.splitlines(), tb.splitlines(),
                                          "D1/" + rel, "WHOLE/" + rel,
                                          lineterm="", n=0))
            cp[rel] = sum(1 for l in d if l[:1] in "+-"
                          and l[:3] not in ("+++", "---"))
            txt += d[:400] + ["", ""]
    open(os.path.join(FIX, "d1_vs_whole.txt"), "w").write("\n".join(txt))
    res["d1_vs_whole"] = {"identical": len(files) - len(cp),
                          "differing": cp}
    # ---- 2. append-invariance: D vs D1 ----
    rowres = {}
    for rel, tcol, keys, readers, outcomes in ROW_ARTIFACTS:
        rowres[rel] = row_compare(rel, tcol, keys, readers, outcomes,
                                  "D", "D1", "D_D1")
    res["row_artifacts"] = rowres
    # weekly summary: complete weeks at or before D's week
    wa = {(r["variant"], r["sentence_id"], r["iso_week"]): r
          for r in read_rows(os.path.join(BASE, "D", "reports",
                                          "weekly_summary.csv"))}
    wb = {(r["variant"], r["sentence_id"], r["iso_week"]): r
          for r in read_rows(os.path.join(BASE, "D1", "reports",
                                          "weekly_summary.csv"))}
    wk = [k for k in sorted(set(wa) | set(wb)) if k[2] <= D_WEEK]
    wd = [k for k in wk if wa.get(k) != wb.get(k)]
    with open(os.path.join(FIX, "rows_D_D1_weekly_summary.csv"), "w",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["variant", "sentence_id", "iso_week", "side", "row"])
        for k in wd:
            w.writerow([*k, "D", json.dumps(wa.get(k))])
            w.writerow([*k, "D1", json.dumps(wb.get(k))])
    res["weekly_summary"] = {"rows_le_week_of_D": len(wk),
                             "differing": len(wd),
                             "by_week": {wkk: sum(1 for k in wd
                                                  if k[2] == wkk)
                                         for wkk in sorted({k[2]
                                                            for k in wk})}}
    # everything else: identical / differing, JSON dated leaves
    other = {}
    for rel in files:
        if rel in rowres or rel.endswith("weekly_summary.csv") \
                or rel.endswith("journal_reads.json"):
            continue
        pa, pb = (os.path.join(BASE, n, rel) for n in ("D", "D1"))
        if not (os.path.exists(pa) and os.path.exists(pb)):
            other[rel] = {"state": "missing on one side"}
            continue
        same = open(pa, "rb").read() == open(pb, "rb").read()
        e = {"state": "identical" if same else "differs"}
        if not same and rel.endswith(".json"):
            e.update(json_compare(rel, "D", "D1"))
        other[rel] = e
    res["other_artifacts"] = other
    res["summary"] = {
        "identical_D_D1": sorted(r for r, e in other.items()
                                 if e["state"] == "identical"),
        "differs_D_D1": sorted(r for r, e in other.items()
                               if e["state"] != "identical")}
    json.dump(res, open(os.path.join(FIX, "compare.json"), "w"), indent=1)
    # ---- print ----
    print("D1 vs WHOLE:", res["d1_vs_whole"]["identical"], "identical,",
          len(cp), "differ:", cp)
    for rel, r in rowres.items():
        print(rel, json.dumps({k: v for k, v in r.items()
                               if "columns" not in k}))
    print("weekly:", res["weekly_summary"])
    for rel, e in other.items():
        if e["state"] != "identical":
            print(rel, {k: e.get(k) for k in ("differing",
                                              "dated_le_D_differing",
                                              "dated_le_D_one_sided")})
    print("identical D/D1:", res["summary"]["identical_D_D1"])


def random_books():
    """Are the B-RANDOM books append-invariant? The draw is
    RandomState(seed).choice(n, k) over ALL n bars of the tape
    (backtest/signal_points.py baseline_fires), so n and k both move
    when a session is appended. Re-make the draw at the two tape lengths
    and count the entries at or before D's last bar that the two share."""
    import sys
    import numpy as np
    sys.path.insert(0, ROOT)
    from backtest.signal_points import (BASELINE_INTERVAL_BARS,
                                        BASELINE_SEEDS)
    n = {}
    for name in ("D", "D1"):
        s = json.load(open(os.path.join(FIX, name + "_steps.json")))
        n[name] = s["store_cut"]["us30fut_1min.csv"]["rows_after"]
    rows = []
    for seed in list(BASELINE_SEEDS)[:5]:
        draw = {}
        for name in ("D", "D1"):
            rs = np.random.RandomState(seed)
            k = max(1, n[name] // BASELINE_INTERVAL_BARS)
            idx = np.sort(rs.choice(n[name], size=min(k, n[name]),
                                    replace=False))
            dirs = rs.choice([-1, 1], size=len(idx))
            draw[name] = dict(zip(idx.tolist(), dirs.tolist()))
        a = draw["D"]
        b = {i: d for i, d in draw["D1"].items() if i < n["D"]}
        both = set(a) & set(b)
        rows.append({"seed": seed, "bars_D": n["D"], "bars_D1": n["D1"],
                     "entries_D": len(a),
                     "entries_D1_at_or_before_D_end": len(b),
                     "same_bar_in_both": len(both),
                     "same_bar_and_direction": sum(1 for i in both
                                                   if a[i] == b[i])})
    with open(os.path.join(FIX, "random_books.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    import sys as _sys
    if len(_sys.argv) > 1 and _sys.argv[1] == "random-books":
        random_books()
    else:
        main()
        random_books()
