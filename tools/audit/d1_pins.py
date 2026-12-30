"""D1 (Exploration Program v2.8 section 12 item 6, read-only part): the
one section-12.6 pin that can run today without a Wave-1 build —
composed-vs-native 15M equality — on all eight series, plus the count of
S0-H6 / S0-H20 fires that land on a 15M boundary (the case the ":45-fire
anchor pin" is written for). READ-ONLY: reads clean_finsa/ and
reports/scoreboard/conditioning_matrix_rows.csv; writes
review/A_fixtures/D1/d1_pin_*.csv.

    venv/bin/python tools/audit/d1_pins.py
"""
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEAN = os.path.join(ROOT, "clean_finsa")
OUT = os.path.join(ROOT, "review", "A_fixtures", "D1")
SERIES = ["uk100fut", "uk100", "ger40fut", "ger40", "nas100fut", "nas100", "us30fut", "us30"]
COLS = ["open", "high", "low", "close", "volume"]

rows, bad_rows = [], []
for s in SERIES:
    m = pd.read_csv(os.path.join(CLEAN, f"{s}_1min.csv"), usecols=["time"] + COLS)
    q = pd.read_csv(os.path.join(CLEAN, f"{s}_15min.csv"), usecols=["time"] + COLS)
    m["time"] = pd.to_datetime(m["time"], utc=True)
    q["time"] = pd.to_datetime(q["time"], utc=True)
    m["k"] = m["time"].dt.floor("15min")
    comp = m.sort_values("time").groupby("k").agg(
        open=("open", "first"), high=("high", "max"), low=("low", "min"),
        close=("close", "last"), volume=("volume", "sum"), n=("open", "size"))
    q = q.set_index("time")
    # compare only units wholly inside the 1M span
    lo = m["time"].min().ceil("15min")
    hi = m["time"].max().floor("15min") - pd.Timedelta(minutes=15)
    comp = comp[(comp.index >= lo) & (comp.index <= hi)]
    nat = q[(q.index >= lo) & (q.index <= hi)]
    j = comp.join(nat, how="outer", rsuffix="_nat")
    both = j.dropna(subset=["open", "open_nat"])
    diff = {c: (np.abs(both[c] - both[f"{c}_nat"]) > 1e-6) for c in COLS}
    any_price = diff["open"] | diff["high"] | diff["low"] | diff["close"]
    full = both["n"] == 15
    r = {"series": s, "span_from": str(lo), "span_to": str(hi),
         "composed_units": len(comp), "native_units": len(nat), "units_in_both": len(both),
         "composed_only": int(j["open_nat"].isna().sum()), "native_only": int(j["open"].isna().sum()),
         "units_with_15_constituents": int(full.sum()),
         "units_with_fewer_constituents": int((~full).sum())}
    for c in COLS:
        r[f"mismatch_{c}"] = int(diff[c].sum())
    r["mismatch_any_price"] = int(any_price.sum())
    r["mismatch_any_price_full_units"] = int((any_price & full).sum())
    r["mismatch_volume_full_units"] = int((diff["volume"] & full).sum())
    r["max_abs_price_diff"] = float(max(np.abs(both[c] - both[f"{c}_nat"]).max() for c in COLS[:4]))
    r["max_abs_volume_diff"] = float(np.abs(both["volume"] - both["volume_nat"]).max())
    r["verdict"] = "PASS" if (r["mismatch_any_price"] == 0 and r["mismatch_volume"] == 0
                              and r["composed_only"] == 0 and r["native_only"] == 0) else "FAIL"
    rows.append(r)
    b = both[any_price | diff["volume"]].copy()
    b.insert(0, "series", s)
    bad_rows.append(b.reset_index().rename(columns={"index": "unit_open_utc", "k": "unit_open_utc"}))
    for side, sub in (("composed_only", j[j["open_nat"].isna()]), ("native_only", j[j["open"].isna()])):
        if len(sub):
            x = sub.copy()
            x.insert(0, "series", f"{s} ({side})")
            bad_rows.append(x.reset_index().rename(columns={"index": "unit_open_utc", "k": "unit_open_utc"}))
res = pd.DataFrame(rows)
res.to_csv(os.path.join(OUT, "d1_pin_composed_vs_native_15M.csv"), index=False)
pd.concat(bad_rows).to_csv(os.path.join(OUT, "d1_pin_composed_vs_native_15M_mismatches.csv"), index=False)
pd.set_option("display.width", 250, "display.max_columns", 40)
print(res.drop(columns=["span_from", "span_to"]).T.to_string())

# fires on a 15M boundary (close-stamped fire ts whose minute is a multiple of 15)
f = pd.read_csv(os.path.join(ROOT, "reports", "scoreboard", "conditioning_matrix_rows.csv"),
                usecols=["instrument", "window", "name", "ts"])
f["ts"] = pd.to_datetime(f["ts"], utc=True)
f["minute"] = f["ts"].dt.minute
f["second"] = f["ts"].dt.second
g = f.groupby("name").agg(fires=("ts", "size"),
                          on_15M_boundary=("minute", lambda x: int((x % 15 == 0).sum())),
                          at_45=("minute", lambda x: int((x == 45).sum())),
                          distinct_minutes_mod15=("minute", lambda x: int((x % 15).nunique())),
                          nonzero_seconds=("second", lambda x: int((x != 0).sum()))).reset_index()
g["share_on_15M_boundary"] = (g["on_15M_boundary"] / g["fires"]).round(4)
g.to_csv(os.path.join(OUT, "d1_pin_fire_minute_distribution.csv"), index=False)
print(g.to_string())
