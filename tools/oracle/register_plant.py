#!/usr/bin/env python3
"""Register the A6 plant BEFORE the planted run (review/A_ORACLE.md).

    venv/bin/python tools/oracle/register_plant.py --walk-run <run dir> \
        --key plant --x 0.25 --n 5 --expect "<text>"

Reads the fires ledger (reports/fires.csv) and the journal
(reports/trades.csv) of a run made on the `walk` tape, takes every fire
of SIGNAL on LEG, and writes the plant - arm, X, N, each fire with its
direction and ATR in points, the expected consequence - under KEY in
review/A_fixtures/A6/PLANT.json with a UTC timestamp. An existing key is
never overwritten: a plant is recorded once.

ATR of a fire: the journal's `atr_entry` (ATR(15min) at entry, the
engine's own figure) of any row of the leg opened on the fire's entry
bar; where no arm entered there, the `atr_entry` of the latest earlier
journal row of the leg.
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLANT = os.path.join(ROOT, "review", "A_fixtures", "A6", "PLANT.json")
LEG, SIGNAL, ARM = "us30fut", "S0-H1", "R-H1-KNIFE"


def reports_of(run):
    for sub in ("_run/ckpt/reports", "reports"):
        p = os.path.join(run, sub)
        if os.path.exists(os.path.join(p, "fires.csv")):
            return p
    raise SystemExit(f"no fires.csv under {run}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--walk-run", required=True)
    ap.add_argument("--key", required=True)
    ap.add_argument("--x", type=float, required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--expect", required=True)
    ap.add_argument("--out", default=PLANT)
    a = ap.parse_args(argv)
    rep = reports_of(a.walk_run)
    fires = pd.read_csv(os.path.join(rep, "fires.csv"), comment="#")
    trades = pd.read_csv(os.path.join(rep, "trades.csv"), comment="#")
    f = fires[(fires.instrument == LEG) & (fires.signal == SIGNAL)].copy()
    f["fire_ts"] = pd.to_datetime(f.fire_ts, utc=True)
    f["entry_bar_ts"] = f.fire_ts + pd.Timedelta(minutes=1)
    t = trades[trades.instrument == LEG].copy()
    t["open_ts"] = pd.to_datetime(t.open_ts, utc=True)
    atr = (t.dropna(subset=["atr_entry"]).sort_values("open_ts")
           .drop_duplicates("open_ts", keep="first")[["open_ts", "atr_entry"]])
    m = pd.merge_asof(f.sort_values("entry_bar_ts"), atr,
                      left_on="entry_bar_ts", right_on="open_ts",
                      direction="backward")
    if m.atr_entry.isna().any():
        raise SystemExit("a fire has no earlier journal ATR")
    rows = [{"fire_ts": str(r.fire_ts), "entry_bar_ts": str(r.entry_bar_ts),
             "dir": int(r.direction), "atr_points": float(r.atr_entry),
             "atr_from_own_entry": bool(r.open_ts == r.entry_bar_ts),
             "session": r.session}
            for r in m.itertuples()]
    doc = json.load(open(a.out)) if os.path.exists(a.out) else {}
    if a.key in doc:
        raise SystemExit(f"{a.key} is already registered in {a.out} "
                         f"({doc[a.key]['registered_utc']}); not overwritten")
    man = json.load(open(os.path.join(a.walk_run, "manifest.json")))
    doc[a.key] = {
        "registered_utc": dt.datetime.now(dt.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"),
        "status": "REGISTERED BEFORE THE RUN - flagged choice of the A6 "
                  "brief, not tuned after",
        "leg": LEG, "signal": SIGNAL, "arm": ARM,
        "arm_note": "the plant sits on the fires of the signal, so every "
                    "arm that trades S0-H1 on this leg is exposed: the "
                    "five H1 arms (R-H1-KNIFE and R-H1-OWNCURVE enter on "
                    "the entry bar's open; R-H1-DELAY3 enters 3 bars and "
                    "R-H1-DELAY10 10 bars later; R-H1-CONFIRM on a "
                    "confirming print) and the seven all-sentence arms "
                    "on their S0-H1 rows",
        "X_atr": a.x, "N_bars_1min": a.n,
        "size_rule": "X * ATR(15min) points per fire, in the fire's "
                     "direction, in N equal steps on the closes of the N "
                     "1M bars starting with the entry bar; level kept",
        "fires_source_run": man["run_id"],
        "fires_source_sha256": hashlib.sha256(open(os.path.join(
            rep, "fires.csv"), "rb").read()).hexdigest(),
        "n_fires": len(rows),
        "mean_plant_points": round(a.x * sum(r["atr_points"] for r in rows)
                                   / max(len(rows), 1), 2),
        "expected_consequence": a.expect,
        "fires": rows,
    }
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(doc, open(a.out, "w"), indent=1)
    print(f"registered {a.key}: {LEG} {SIGNAL} X={a.x} N={a.n} "
          f"fires={len(rows)} at {doc[a.key]['registered_utc']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
