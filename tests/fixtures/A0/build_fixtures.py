"""A0 fixture pack (Programme Plan A0; register 158) — the generator.

    venv/bin/python tests/fixtures/A0/build_fixtures.py

Writes, beside this file:
  stop_trades_forward.csv         the forward-window stop exits priced by
                                  the stop-fill side columns (604), each
                                  with the 1M bar of its stop minute
  brandom_book_us30fut_seed60.csv one B-RANDOM member book: seed 60 on
                                  us30fut, its fires replayed under
                                  R-SCALP-H6 (every trade, ex-lockbox)
  row_export_us30fut_2026W50.csv  the sealed-read row export for one
                                  leg-week (us30fut, 2026-12-07..13)
  conditioning_matrix_rows.csv.gz the conditioning matrix's row file
  MANIFEST.json                   provenance and a hash per fixture

The audit briefs (A1-A7) read these; nothing in the campaign does. The
pack is a SNAPSHOT: it is rebuilt only by an order, and MANIFEST.json
says which journal and which tape it was cut from.
"""
import csv
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)

import pandas as pd                                    # noqa: E402

from backtest import stop_fill as sf                   # noqa: E402
from engine.store_loader import in_lockbox_span, zones  # noqa: E402

LEG, SEED, ARM = "us30fut", 60, "R-SCALP-H6"
WEEK = ("2026-12-07", "2026-12-14")                    # [from, to)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def stop_trades():
    go_live = zones()["go_live"]
    bars = {}

    def bar(leg, open_ns):
        if leg not in bars:
            df = pd.read_csv(os.path.join(ROOT, "clean_finsa",
                                          f"{leg}_1min.csv"),
                             index_col=0, parse_dates=[0])
            bars[leg] = df
        ts = pd.Timestamp(open_ns, tz="UTC")
        return bars[leg].loc[ts] if ts in bars[leg].index else None

    out = []
    src = os.path.join(ROOT, "reports", "trades.csv")
    for r in csv.DictReader(l for l in open(src) if not l.startswith("#")):
        if r.get(sf.COLUMN) in (None, ""):
            continue
        if in_lockbox_span(r["open_ts"]) \
                or pd.Timestamp(r["open_ts"]) < go_live:
            continue
        o = sf.stop_bar_open(r["close_ts"])
        b = bar(r["instrument"], o)
        row = dict(r)
        row["stop_bar_open_ts"] = str(pd.Timestamp(o, tz="UTC"))
        for c in ("open", "high", "low", "close", "volume", "spread"):
            row["bar_" + c] = (b[c] if b is not None and c in b.index
                               else "")
        out.append(row)
    p = os.path.join(HERE, "stop_trades_forward.csv")
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return p, len(out)


def brandom_book():
    from backtest.recipes import (RECIPE_SET_VERSION, RECIPE_SETS, simulate,
                                  specialize)
    from backtest.signal_points import BASELINE_SEEDS, baseline_fires
    from backtest.underwater_census import build_instrument
    A = build_instrument(LEG)
    env = A["env"]
    member = baseline_fires(env, A["engine_events"])["B-RANDOM"][
        BASELINE_SEEDS.index(SEED)]
    recipe = specialize(RECIPE_SETS[RECIPE_SET_VERSION][ARM], LEG)
    rows = []
    for t in simulate(member, env, recipe, A["spread"]):
        if in_lockbox_span(t["entry_ts"]):
            continue
        rows.append({k: (str(v) if isinstance(v, pd.Timestamp) else v)
                     for k, v in t.items()})
    p = os.path.join(HERE, f"brandom_book_{LEG}_seed{SEED}.csv")
    keys = sorted({k for r in rows for k in r})
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    return p, len(rows)


def row_export():
    src = os.path.join(ROOT, "reports", "sitting", "sealed_2026_12_rows.csv")
    rows = list(csv.DictReader(open(src)))
    leg_col = "instrument" if "instrument" in rows[0] else "leg"
    keep = [r for r in rows if r[leg_col] == LEG
            and WEEK[0] <= r["open_ts"][:10] < WEEK[1]]
    p = os.path.join(HERE, f"row_export_{LEG}_2026W50.csv")
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(keep)
    return p, len(keep)


def matrix_rows():
    src = os.path.join(ROOT, "reports", "scoreboard",
                       "conditioning_matrix_rows.csv")
    p = os.path.join(HERE, "conditioning_matrix_rows.csv.gz")
    with open(src, "rb") as a, gzip.GzipFile(p, "wb", mtime=0) as b:
        shutil.copyfileobj(a, b)
    n = sum(1 for _ in open(src)) - 1
    return p, n, sha(src)


def main():
    man = {"built_by": "tests/fixtures/A0/build_fixtures.py",
           "engine_commit": subprocess.run(
               ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
               text=True).stdout.strip(),
           "journal_sha256": sha(os.path.join(ROOT, "reports", "trades.csv")),
           "fixtures": {}}
    last = open(os.path.join(ROOT, "clean_finsa", f"{LEG}_1min.csv")
                ).read().strip().splitlines()[-1].split(",")[0]
    man["store_last_1m_bar"] = {LEG: last}
    p, n = stop_trades()
    man["fixtures"][os.path.basename(p)] = {
        "rows": n, "sha256": sha(p),
        "what": "forward stop exits priced by the stop-fill side columns, "
                "with the 1M bar of each stop minute (bar_* columns)"}
    p, n = row_export()
    man["fixtures"][os.path.basename(p)] = {
        "rows": n, "sha256": sha(p),
        "what": f"sealed-read row export, {LEG}, opens {WEEK[0]} to "
                f"{WEEK[1]} exclusive"}
    p, n, src_sha = matrix_rows()
    man["fixtures"][os.path.basename(p)] = {
        "rows": n, "sha256": sha(p), "source_sha256": src_sha,
        "what": "reports/scoreboard/conditioning_matrix_rows.csv, gzipped"}
    p, n = brandom_book()
    man["fixtures"][os.path.basename(p)] = {
        "rows": n, "sha256": sha(p),
        "what": f"B-RANDOM member book: seed {SEED}, {LEG}, replayed under "
                f"{ARM}; every trade ex-lockbox, on the store as it stood"}
    json.dump(man, open(os.path.join(HERE, "MANIFEST.json"), "w"), indent=1,
              sort_keys=True)
    for k, v in man["fixtures"].items():
        print(f"  {k}: {v['rows']} rows")


if __name__ == "__main__":
    main()
