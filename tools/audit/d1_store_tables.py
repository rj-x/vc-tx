"""D1 (Exploration Program v2.8 section 12, items 2, 3 and 5): tables read
from the clean store. READ-ONLY on the repository: reads clean_finsa/,
data/ (raw bid/ask files) and lockbox.json; writes only under
review/A_fixtures/D1/.

    venv/bin/python tools/audit/d1_store_tables.py

Every aggregate here EXCLUDES the legacy lockbox span (lockbox.json:
boundary_utc <= bar open < go_live_utc; register 85). The only standing
sealed windows inside the tape (September and December 2026) are spent
(engine/store_loader.py SPENT_SEALED), so no unspent sealed bar exists in
the store on the day this was run; the script asserts that from the
calendar rule rather than importing the engine.
"""
import hashlib
import json
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEAN = os.path.join(ROOT, "clean_finsa")
RAW = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "review", "A_fixtures", "D1")
os.makedirs(OUT, exist_ok=True)

PAIRS = [("uk100fut", "uk100"), ("ger40fut", "ger40"),
         ("nas100fut", "nas100"), ("us30fut", "us30")]
TZ = {"uk100fut": "Europe/London", "uk100": "Europe/London",
      "ger40fut": "Europe/Berlin", "ger40": "Europe/Berlin",
      "nas100fut": "America/New_York", "nas100": "America/New_York",
      "us30fut": "America/New_York", "us30": "America/New_York"}
# scripts/store.py SESSIONS (in_cash) and docket section 0.1 (closing print)
STORE_SESSION = {"uk100fut": (8.0, 16.5), "uk100": (8.0, 16.5),
                 "ger40fut": (9.0, 17.5), "ger40": (9.0, 17.5),
                 "nas100fut": (9.5, 16.0), "nas100": (9.5, 16.0),
                 "us30fut": (9.5, 16.0), "us30": (9.5, 16.0)}
DOCKET_SESSION_END = {"uk100fut": 16 + 35 / 60, "ger40fut": 17 + 35 / 60,
                      "nas100fut": 16.0, "us30fut": 16.0}
SPENT_SEALED = ("2026-09", "2026-12")       # engine/store_loader.py:97
SERIES = [s for p in PAIRS for s in p]

LB = json.load(open(os.path.join(ROOT, "lockbox.json")))
LB_A = pd.Timestamp(LB["boundary_utc"])
LB_B = pd.Timestamp(LB["go_live_utc"])


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def load(slug, tf):
    p = os.path.join(CLEAN, f"{slug}_{tf}.csv")
    df = pd.read_csv(p, usecols=["time", "open", "high", "low", "close",
                                 "volume", "spread", "in_cash"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.sort_values("time").reset_index(drop=True)
    df["lockbox"] = (df["time"] >= LB_A) & (df["time"] < LB_B)
    # unspent sealed: days 1-14 of Mar/Jun/Sep/Dec not in SPENT_SEALED
    ym = df["time"].dt.strftime("%Y-%m")
    sealed = (df["time"].dt.month.isin([3, 6, 9, 12]) & (df["time"].dt.day <= 14)
              & ~ym.isin(SPENT_SEALED) & (df["time"] >= pd.Timestamp("2026-08-18", tz="UTC")))
    df["unspent_sealed"] = sealed
    return df


def local_cols(df, tz):
    loc = df["time"].dt.tz_convert(tz)
    df["lmin"] = loc.dt.hour * 60 + loc.dt.minute
    df["ldate"] = loc.dt.strftime("%Y-%m-%d")
    df["wd"] = loc.dt.weekday
    return df


def hhmm(m):
    m = int(round(m))
    return f"{m // 60:02d}:{m % 60:02d}"


def ranges(slots, width=30):
    """Compress sorted slot-start minutes into 'HH:MM-HH:MM' spans."""
    out, start, prev = [], None, None
    for s in sorted(slots):
        if start is None:
            start = prev = s
        elif s == prev + width:
            prev = s
        else:
            out.append(f"{hhmm(start)}-{hhmm((prev + width) % 1440)}")
            start = prev = s
    if start is not None:
        out.append(f"{hhmm(start)}-{hhmm((prev + width) % 1440)}")
    return " ".join(out)


hashes, m1, m15 = {}, {}, {}
for s in SERIES:
    for tf, store in (("1min", m1), ("15min", m15)):
        hashes[f"clean_finsa/{s}_{tf}.csv"] = sha(os.path.join(CLEAN, f"{s}_{tf}.csv"))
        store[s] = local_cols(load(s, tf), TZ[s])
unspent_total = int(sum(int(m1[s]["unspent_sealed"].sum()) for s in SERIES))

# ---------------------------------------------------------------- 12.5 spread
tod_rows, band_rows, clock_rows = [], [], []
for s in SERIES:
    d = m1[s][~m1[s]["lockbox"] & ~m1[s]["unspent_sealed"]].copy()
    d["spread_r"] = d["spread"].round(4)
    d["slot"] = (d["lmin"] // 30) * 30
    n_all = len(d)
    for slot, g in d.groupby("slot"):
        sp = g["spread_r"].dropna()
        vc = sp.value_counts()
        tod_rows.append({
            "series": s, "native_tz": TZ[s], "half_hour_local": hhmm(slot),
            "bars": len(g), "share_of_bars": round(len(g) / n_all, 5),
            "share_in_cash": round(float(g["in_cash"].mean()), 4),
            "spread_median": float(sp.median()) if len(sp) else np.nan,
            "spread_p95": float(sp.quantile(0.95)) if len(sp) else np.nan,
            "spread_min": float(sp.min()) if len(sp) else np.nan,
            "spread_max": float(sp.max()) if len(sp) else np.nan,
            "distinct_values": int(sp.nunique()),
            "modal_value": float(vc.index[0]) if len(vc) else np.nan,
            "modal_share": round(float(vc.iloc[0] / len(sp)), 4) if len(vc) else np.nan,
            "spread_nan": int(g["spread_r"].isna().sum()),
        })
    # bands: one row per distinct value
    modal_by_slot = d.groupby("slot")["spread_r"].agg(lambda x: x.value_counts().index[0])
    for val, g in d.groupby("spread_r"):
        slots = [k for k, v in modal_by_slot.items() if v == val]
        band_rows.append({
            "series": s, "native_tz": TZ[s], "spread_value": float(val),
            "bars": len(g), "share_of_bars": round(len(g) / n_all, 5),
            "share_of_band_in_cash": round(float(g["in_cash"].mean()), 4),
            "half_hours_where_modal_local": ranges(slots),
            "first_bar": str(g["time"].iloc[0]), "last_bar": str(g["time"].iloc[-1]),
        })
    # which clock does the tariff follow? purity = share of bars whose
    # spread equals the modal spread of their minute-of-day, per zone
    for zone in ("UTC", "Europe/London", "Europe/Berlin", "America/New_York"):
        loc = d["time"].dt.tz_convert(zone)
        mod = loc.dt.hour * 60 + loc.dt.minute
        modal = d.groupby(mod)["spread_r"].agg(lambda x: x.value_counts().index[0])
        pur = float((d["spread_r"].values == modal.reindex(mod).values).mean())
        clock_rows.append({"series": s, "clock": zone, "purity": round(pur, 5),
                           "bars_off_modal": int(round((1 - pur) * len(d)))})
tod = pd.DataFrame(tod_rows)
tod.to_csv(os.path.join(OUT, "d1_spread_time_of_day.csv"), index=False)
bands = pd.DataFrame(band_rows)
bands.to_csv(os.path.join(OUT, "d1_spread_bands.csv"), index=False)
clock = pd.DataFrame(clock_rows)
clock.to_csv(os.path.join(OUT, "d1_spread_band_clock.csv"), index=False)

# transition minutes of the tariff per series in the best clock (London),
# split by the DST regime, so the reader can see band edges move or not
edge_rows = []
REGIMES = [("BST+EDT (to 2026-10-24)", "2026-07-01", "2026-10-25"),
           ("GMT+EDT (2026-10-25 to 10-31)", "2026-10-25", "2026-11-01"),
           ("GMT+EST (from 2026-11-01)", "2026-11-01", "2027-01-01")]
for s in [x for x in SERIES if x.endswith("fut")]:   # the cash CFDs flicker between two values (see d1_cash_feed_change)
    d = m1[s][~m1[s]["lockbox"]].copy()
    d["spread_r"] = d["spread"].round(4)
    for name, a, b in REGIMES:
        g = d[(d["time"] >= pd.Timestamp(a, tz="UTC")) & (d["time"] < pd.Timestamp(b, tz="UTC"))]
        g = g[g["wd"].isin([1, 2, 3])]          # Tue-Thu: no weekend edges
        if g.empty:
            continue
        for zone in ("UTC", TZ[s]):
            loc = g["time"].dt.tz_convert(zone)
            mod = (loc.dt.hour * 60 + loc.dt.minute)
            modal = g.groupby(mod.values)["spread_r"].agg(lambda x: x.value_counts().index[0])
            mins = modal.index.values
            vals = modal.values
            segs, st = [], 0
            for i in range(1, len(vals) + 1):
                if i == len(vals) or vals[i] != vals[st]:
                    segs.append(f"{hhmm(mins[st])}-{hhmm(mins[i - 1])}={vals[st]:g}")
                    st = i
            edge_rows.append({"series": s, "regime": name, "clock": zone,
                              "days": g["ldate"].nunique(),
                              "bands_first_to_last_minute": " | ".join(segs)})
pd.DataFrame(edge_rows).to_csv(os.path.join(OUT, "d1_spread_band_edges_by_regime.csv"), index=False)

# ------------------------------------------------------- 12.5 cash checks
cov_rows, cov_day_rows, unmatched_rows, ba_rows = [], [], [], []
for fut, cash in PAIRS:
    f, c = m1[fut], m1[cash]
    a, b = STORE_SESSION[fut]
    b_docket = DOCKET_SESSION_END[fut]
    fset = pd.Index(f["time"])
    cset = pd.Index(c["time"])
    lo = max(fset.min(), cset.min())
    hi = min(fset.max(), cset.max())
    fz = f[(f["time"] >= lo) & (f["time"] <= hi)]
    cz = c[(c["time"] >= lo) & (c["time"] <= hi)]
    fz = fz.assign(in_other=fz["time"].isin(cset).values)
    cz = cz.assign(in_other=cz["time"].isin(fset).values)
    for label, fm, cm in (
        ("all hours", np.ones(len(fz), bool), np.ones(len(cz), bool)),
        ("store cash hours (in_cash)", fz["in_cash"].values, cz["in_cash"].values),
        ("docket native session incl. closing print",
         ((fz["lmin"] >= a * 60) & (fz["lmin"] < round(b_docket * 60)) & (fz["wd"] < 5)).values,
         ((cz["lmin"] >= a * 60) & (cz["lmin"] < round(b_docket * 60)) & (cz["wd"] < 5)).values),
        ("outside store cash hours", ~fz["in_cash"].values, ~cz["in_cash"].values),
    ):
        ff, cc = fz[fm], cz[cm]
        common = int(ff["in_other"].sum())
        cov_rows.append({
            "pair": f"{fut}<->{cash}", "scope": label,
            "common_span_from": str(lo), "common_span_to": str(hi),
            "fut_bars": len(ff), "cash_bars": len(cc), "matched_open_ts": common,
            "fut_only": int(len(ff) - common),
            "cash_only": int(len(cc) - int(cc["in_other"].sum())),
            "fut_matched_share": round(common / max(len(ff), 1), 6),
            "cash_matched_share": round(int(cc["in_other"].sum()) / max(len(cc), 1), 6),
            "fut_dup_ts": int(ff["time"].duplicated().sum()),
            "cash_dup_ts": int(cc["time"].duplicated().sum()),
        })
    # per native session date, docket session
    exp = int(round((b_docket - a) * 60))
    fm = (f["lmin"] >= a * 60) & (f["lmin"] < round(b_docket * 60)) & (f["wd"] < 5)
    cm = (c["lmin"] >= a * 60) & (c["lmin"] < round(b_docket * 60)) & (c["wd"] < 5)
    fs, cs = f[fm], c[cm]
    days = sorted(set(fs["ldate"]) | set(cs["ldate"]))
    fg = {k: set(v) for k, v in fs.groupby("ldate")["time"]}
    cg = {k: set(v) for k, v in cs.groupby("ldate")["time"]}
    for dday in days:
        A, B = fg.get(dday, set()), cg.get(dday, set())
        cov_day_rows.append({"pair": f"{fut}<->{cash}", "native_date": dday,
                             "expected_minutes": exp, "fut_rows": len(A),
                             "cash_rows": len(B), "matched": len(A & B),
                             "fut_only": len(A - B), "cash_only": len(B - A)})
    # where unmatched minutes fall (common span), by native half-hour
    for side, z in (("fut_only", fz), ("cash_only", cz)):
        u = z[~z["in_other"]]
        if len(u):
            g = u.groupby((u["lmin"] // 30) * 30).size()
            for slot, n in g.items():
                unmatched_rows.append({"pair": f"{fut}<->{cash}", "side": side,
                                       "half_hour_local": hhmm(slot), "minutes": int(n),
                                       "in_store_cash_hours": bool(a * 60 <= slot < b * 60)})
    # 15M fallback coverage
    f15, c15 = m15[fut], m15[cash]
    lo15, hi15 = max(f15["time"].min(), c15["time"].min()), min(f15["time"].max(), c15["time"].max())
    f15z = f15[(f15["time"] >= lo15) & (f15["time"] <= hi15) & f15["in_cash"]]
    c15z = c15[(c15["time"] >= lo15) & (c15["time"] <= hi15) & c15["in_cash"]]
    com15 = int(f15z["time"].isin(pd.Index(c15z["time"])).sum())
    cov_rows.append({"pair": f"{fut}<->{cash}", "scope": "15M fallback, store cash hours",
                     "common_span_from": str(lo15), "common_span_to": str(hi15),
                     "fut_bars": len(f15z), "cash_bars": len(c15z), "matched_open_ts": com15,
                     "fut_only": len(f15z) - com15, "cash_only": len(c15z) - com15,
                     "fut_matched_share": round(com15 / max(len(f15z), 1), 6),
                     "cash_matched_share": round(com15 / max(len(c15z), 1), 6),
                     "fut_dup_ts": int(f15z["time"].duplicated().sum()),
                     "cash_dup_ts": int(c15z["time"].duplicated().sum())})
    # bid/ask availability on the cash leg (raw store) and, for reference, the future
    for slug in (cash, fut):
        row = {"series": slug}
        mid_p = os.path.join(RAW, f"{slug}_minute_mid.csv")
        mid = pd.read_csv(mid_p, usecols=["time", "close"])
        mid["time"] = pd.to_datetime(mid["time"], utc=True)
        mid = mid.drop_duplicates("time").set_index("time")["close"]
        row["mid_rows"] = len(mid)
        sides = {}
        for side in ("bid", "ask"):
            p = os.path.join(RAW, f"{slug}_minute_{side}.csv")
            row[f"{side}_file"] = os.path.exists(p)
            if os.path.exists(p):
                x = pd.read_csv(p, usecols=["time", "high", "low", "close"])
                x["time"] = pd.to_datetime(x["time"], utc=True)
                x = x.drop_duplicates("time").set_index("time")
                sides[side] = x
                row[f"{side}_rows"] = len(x)
                row[f"{side}_first"] = str(x.index.min())
                row[f"{side}_last"] = str(x.index.max())
                row[f"mid_minutes_with_{side}"] = round(float(mid.index.isin(x.index).mean()), 6)
        if len(sides) == 2:
            j = sides["bid"].join(sides["ask"], lsuffix="_b", rsuffix="_a", how="inner")
            row["minutes_with_both"] = len(j)
            row["ask_close_lt_bid_close"] = int((j["close_a"] < j["close_b"]).sum())
            jm = j.join(mid.rename("mid"), how="inner")
            row["mid_equals_half_sum_share"] = round(float(
                (np.abs((jm["close_a"] + jm["close_b"]) / 2 - jm["mid"]) < 0.051).mean()), 6)
            cl = m1[slug]
            inc = cl[cl["in_cash"] & ~cl["lockbox"]]
            row["cash_hours_minutes"] = len(inc)
            row["cash_hours_minutes_with_both"] = int(inc["time"].isin(j.index).sum())
            row["clean_spread_nan_in_cash_hours"] = int(inc["spread"].isna().sum())
        ba_rows.append(row)
pd.DataFrame(cov_rows).to_csv(os.path.join(OUT, "d1_cash_join_coverage.csv"), index=False)
pd.DataFrame(cov_day_rows).to_csv(os.path.join(OUT, "d1_cash_join_by_session.csv"), index=False)
pd.DataFrame(unmatched_rows).to_csv(os.path.join(OUT, "d1_cash_join_unmatched_by_half_hour.csv"), index=False)
pd.DataFrame(ba_rows).to_csv(os.path.join(OUT, "d1_cash_bid_ask_availability.csv"), index=False)

# basis dispersion in cash hours (descriptive; 4a pin ii) and off-hours
basis_rows = []
for fut, cash in PAIRS:
    f = m1[fut][~m1[fut]["lockbox"]].set_index("time")
    c = m1[cash].set_index("time")
    j = f[["close", "in_cash", "ldate"]].join(c["close"].rename("cash_close"), how="inner")
    j["basis"] = j["close"] - j["cash_close"]
    for scope, g in (("store cash hours", j[j["in_cash"]]), ("outside", j[~j["in_cash"]])):
        dev = g["basis"] - g.groupby("ldate")["basis"].transform("median")
        basis_rows.append({"pair": f"{fut}<->{cash}", "scope": scope, "bars": len(g),
                           "within_day_basis_sd": round(float(dev.std()), 3),
                           "within_day_abs_dev_p95": round(float(dev.abs().quantile(0.95)), 3),
                           "one_minute_basis_change_sd": round(float(g["basis"].diff().std()), 3)})
pd.DataFrame(basis_rows).to_csv(os.path.join(OUT, "d1_cash_basis_dispersion.csv"), index=False)

# ------------------------------------------------------ 12.2 per-leg table
gap_rows, leg_rows = [], []
for s in SERIES:
    d = m1[s]
    t = d["time"]
    gap = t.diff().dt.total_seconds().div(60)
    idx = np.where(gap.values > 5)[0]
    for i in idx:
        a_, b_ = t.iloc[i - 1], t.iloc[i]
        mins = float(gap.iloc[i]) - 1            # missing minutes between
        la = a_.tz_convert(TZ[s])
        kind = "weekend/holiday" if mins >= 6 * 60 else "nightly/intraday"
        gap_rows.append({"series": s, "last_bar_before_utc": a_.strftime("%Y-%m-%d %H:%M"),
                         "first_bar_after_utc": b_.strftime("%Y-%m-%d %H:%M"),
                         "missing_minutes": int(mins), "kind": kind,
                         "weekday_of_last_bar": a_.strftime("%a"),
                         "last_bar_utc_hhmm": a_.strftime("%H:%M"),
                         "first_bar_utc_hhmm": b_.strftime("%H:%M"),
                         "last_bar_native_hhmm": la.strftime("%H:%M"),
                         "utc_date": a_.strftime("%Y-%m-%d")})
gaps = pd.DataFrame(gap_rows)
gaps.to_csv(os.path.join(OUT, "d1_gaps_over_5min.csv"), index=False)

pause_rows = []
for s in SERIES:
    g = gaps[(gaps["series"] == s) & (gaps["kind"] == "nightly/intraday")]
    n_days = m1[s]["time"].dt.strftime("%Y-%m-%d").nunique()
    pat = (g.groupby(["last_bar_utc_hhmm", "first_bar_utc_hhmm"])
             .agg(nights=("utc_date", "nunique"), first_seen=("utc_date", "min"),
                  last_seen=("utc_date", "max"), missing_minutes=("missing_minutes", "median"))
             .reset_index().sort_values("nights", ascending=False))
    for _, r in pat.iterrows():
        pause_rows.append({"series": s, "last_bar_utc": r["last_bar_utc_hhmm"],
                           "first_bar_after_utc": r["first_bar_utc_hhmm"],
                           "missing_minutes": int(r["missing_minutes"]),
                           "nights": int(r["nights"]), "first_seen": r["first_seen"],
                           "last_seen": r["last_seen"], "utc_days_in_store": n_days})
pauses = pd.DataFrame(pause_rows)
pauses.to_csv(os.path.join(OUT, "d1_pause_patterns.csv"), index=False)


def atr15(df, period=14):
    """backtest/scoreboard.py:_atr15 convention: simple mean of the last
    `period` true ranges over consecutive 15M rows, keyed to each row."""
    pc = df["close"].shift(1)
    tr = np.maximum(df["high"] - df["low"],
                    np.maximum((df["high"] - pc).abs(), (df["low"] - pc).abs()))
    tr.iloc[0] = df["high"].iloc[0] - df["low"].iloc[0]
    return tr.rolling(period).mean()


def quantum(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    k = np.round(x * 100).astype(np.int64)
    k = np.abs(np.diff(np.unique(k)))
    k = k[k > 0]
    return float(np.gcd.reduce(k)) / 100 if len(k) else np.nan


for s in SERIES:
    d, q = m1[s], m15[s]
    ok = ~d["lockbox"] & ~d["unspent_sealed"]
    cash = d[ok & d["in_cash"]]
    q = q.copy()
    q["atr15"] = atr15(q)
    span0 = d["time"].iloc[0]
    q_ok = q[(q["time"] >= span0) & ~q["lockbox"] & ~q["unspent_sealed"]]
    vol = d.loc[d["volume"] > 0, "volume"].astype(np.int64).values
    twin = dict(PAIRS).get(s) or {c: f for f, c in PAIRS}[s]
    j = d[["time", "volume", "in_cash", "ldate"]].merge(
        m1[twin][["time", "volume"]], on="time", suffixes=("", "_twin"))
    jc = j[j["in_cash"]]
    day = jc.groupby("ldate")[["volume", "volume_twin"]].sum()
    ratio = (day["volume"] / day["volume_twin"]).replace([np.inf, -np.inf], np.nan).dropna()
    pp = pauses[pauses["series"] == s].head(3)
    sessions_native = d[d["in_cash"]]["ldate"].nunique()
    full = (d[d["in_cash"]].groupby("ldate").size())
    exp = int(round((STORE_SESSION[s][1] - STORE_SESSION[s][0]) * 60))
    leg_rows.append({
        "series": s, "role": "rolling future" if s.endswith("fut") else "cash CFD",
        "twin": twin, "native_tz": TZ[s],
        "store_cash_session_local": f"{hhmm(STORE_SESSION[s][0] * 60)}-{hhmm(STORE_SESSION[s][1] * 60)}",
        "docket_native_session_local": (f"{hhmm(STORE_SESSION[s][0] * 60)}-"
                                        f"{hhmm(DOCKET_SESSION_END.get(s, DOCKET_SESSION_END.get(twin)) * 60)}"),
        "usable_1M_from_utc": d["time"].iloc[0].strftime("%Y-%m-%d %H:%M"),
        "usable_1M_to_utc": d["time"].iloc[-1].strftime("%Y-%m-%d %H:%M"),
        "bars_1M": len(d), "bars_1M_in_cash": int(d["in_cash"].sum()),
        "bars_1M_lockbox_span": int(d["lockbox"].sum()),
        "bars_1M_unspent_sealed": int(d["unspent_sealed"].sum()),
        "native_sessions_1M": int(sessions_native),
        "native_sessions_1M_full": int((full == exp).sum()),
        "native_sessions_1M_pre_lockbox": int(d[d["in_cash"] & (d["time"] < LB_A)]["ldate"].nunique()),
        "history_15M_from_utc": m15[s]["time"].iloc[0].strftime("%Y-%m-%d %H:%M"),
        "bars_15M": len(m15[s]),
        "price_quantum_observed": quantum(pd.concat([d["open"], d["high"], d["low"], d["close"]]).values),
        "volume_quantum_observed": int(np.gcd.reduce(vol)),
        "zero_volume_bars_in_cash": int((cash["volume"] <= 0).sum()),
        "median_volume_per_min_in_cash": float(cash["volume"].median()),
        "cash_hours_volume_ratio_to_twin_median": round(float(ratio.median()), 3),
        "cash_hours_volume_ratio_to_twin_min": round(float(ratio.min()), 3),
        "cash_hours_volume_ratio_to_twin_max": round(float(ratio.max()), 3),
        "cash_hours_spread_median": float(cash["spread"].round(4).median()),
        "cash_hours_spread_p95": float(cash["spread"].round(4).quantile(0.95)),
        "cash_hours_spread_distinct_values": int(cash["spread"].round(4).nunique()),
        "all_hours_spread_values": " / ".join(f"{v:g}" for v in sorted(d.loc[ok, "spread"].round(4).dropna().unique())),
        "median_ATR15_cash_hours": round(float(q_ok.loc[q_ok["in_cash"], "atr15"].median()), 2),
        "median_ATR15_all_hours": round(float(q_ok["atr15"].median()), 2),
        "cash_spread_over_median_ATR15_cash": round(float(cash["spread"].round(4).median())
                                                    / float(q_ok.loc[q_ok["in_cash"], "atr15"].median()), 4),
        "main_pause_utc_most_frequent": "; ".join(
            f"{r.last_bar_utc}->{r.first_bar_after_utc} ({r.nights} nights, {r.first_seen}..{r.last_seen})"
            for r in pp.itertuples()),
    })
legs = pd.DataFrame(leg_rows)
legs.to_csv(os.path.join(OUT, "d1_per_leg_table.csv"), index=False)

# ----------------------------------------- 12.3 read-only assertion (US legs)
ny_rows = []
WINDOWS = [("15min", "2025-10-26", "2025-11-02"), ("15min", "2026-03-08", "2026-03-29"),
           ("1min", "2026-10-25", "2026-11-01")]
for s in ("nas100fut", "us30fut", "nas100", "us30"):
    for tf, a, b in WINDOWS:
        d = (m15 if tf == "15min" else m1)[s]
        w = d[(d["time"] >= pd.Timestamp(a, tz="UTC")) & (d["time"] < pd.Timestamp(b, tz="UTC") + pd.Timedelta(days=1))]
        if w.empty:
            ny_rows.append({"series": s, "tf": tf, "window": f"{a}..{b}", "bars": 0})
            continue
        ny = w["time"].dt.tz_convert("America/New_York")
        nyt = ny.dt.hour + ny.dt.minute / 60
        lon = w["time"].dt.tz_convert("Europe/London")
        lot = lon.dt.hour + lon.dt.minute / 60
        want_ny = (nyt >= 9.5) & (nyt < 16.0)
        old_london = (lot >= 14.5) & (lot < 21.0)      # the pre-fix hardcoded London hours
        wk = w[w["wd"] < 5]
        # independent of the label: the largest 15M/1M volume step of each weekday
        if tf == "15min":
            vv = wk.assign(nyt=nyt[wk.index])
            first = vv[np.isclose(vv["nyt"], 9.5)]["volume"].median()
            before = vv[np.isclose(vv["nyt"], 9.25)]["volume"].median()
            hour_before = vv[np.isclose(vv["nyt"], 8.5)]["volume"].median()
        else:
            vv = wk.assign(nyt=nyt[wk.index])
            first = vv[(vv["nyt"] >= 9.5) & (vv["nyt"] < 9.75)].groupby("ldate")["volume"].sum().median()
            before = vv[(vv["nyt"] >= 9.25) & (vv["nyt"] < 9.5)].groupby("ldate")["volume"].sum().median()
            hour_before = vv[(vv["nyt"] >= 8.5) & (vv["nyt"] < 8.75)].groupby("ldate")["volume"].sum().median()
        ny_rows.append({
            "series": s, "tf": tf, "window": f"{a}..{b}", "bars": len(w),
            "in_cash_bars": int(w["in_cash"].sum()),
            "in_cash_ne_NY_0930_1600": int((w["in_cash"].values != want_ny.values).sum()),
            "in_cash_ne_old_London_1430_2100": int((w["in_cash"].values != old_london.values).sum()),
            "median_vol_0930NY_15min": float(first), "median_vol_0915NY_15min": float(before),
            "median_vol_0830NY_15min": float(hour_before),
        })
pd.DataFrame(ny_rows).to_csv(os.path.join(OUT, "d1_ny_session_assertion.csv"), index=False)

# ------------------- volume type: cash CFD volume against its future, by month
vol_rows, chg_rows = [], []
for fut, cash in PAIRS:
    q = 3 if cash == "us30" else 4           # the quantum observed on the cash CFD
    j = m1[fut][["time", "volume", "in_cash"]].merge(
        m1[cash][["time", "volume", "spread"]], on="time", suffixes=("_f", "_c"))
    j["ym"] = j["time"].dt.strftime("%Y-%m")
    for ym, g in j.groupby("ym"):
        gc = g[g["in_cash"]]
        vol_rows.append({
            "pair": f"{fut}<->{cash}", "month": ym, "common_bars": len(g),
            "cash_volume_quantum_tested": q,
            "cash_bars_not_multiple_of_quantum": int((g["volume_c"] % q != 0).sum()),
            "cash_hours_volume_ratio_cash_over_future": round(gc["volume_c"].sum() / max(gc["volume_f"].sum(), 1), 3),
            "all_hours_volume_ratio_cash_over_future": round(g["volume_c"].sum() / max(g["volume_f"].sum(), 1), 3),
            "per_bar_volume_correlation": round(float(g["volume_c"].corr(g["volume_f"])), 4)})
    # the hour at which the cash CFD's volume quantum and second spread value end
    c = m1[cash].copy()
    c["hr"] = c["time"].dt.floor("h")
    c["sp"] = c["spread"].round(4)
    h = c.groupby("hr").agg(off=("volume", lambda v: float((v % q != 0).mean())),
                            n=("volume", "size"), nvals=("sp", "nunique"))
    hh = h[h["n"] >= 30]
    # start of the PERSISTENT change: the hour after the last full hour on quantum
    first_off = hh.index[hh.index > hh[hh["off"] <= 0.3].index.max()].min()
    early = hh[(hh["off"] > 0.3) & (hh.index < first_off)]
    before = c[c["time"] < first_off]
    after = c[c["time"] >= first_off]
    chg_rows.append({
        "series": cash, "volume_quantum_before": q,
        "first_hour_with_over_30pct_bars_off_quantum_utc": str(first_off),
        "bars_off_quantum_before": int((before["volume"] % q != 0).sum()),
        "earlier_hours_off_quantum": "; ".join(str(x)[:13] for x in early.index),
        "share_off_quantum_after": round(float((after["volume"] % q != 0).mean()), 4),
        "spread_values_before": " / ".join(f"{v:g}" for v in sorted(before["sp"].dropna().unique())),
        "spread_values_after": " / ".join(f"{v:g}" for v in sorted(after["sp"].dropna().unique())),
        "share_hours_with_two_spread_values_before": round(float((h.loc[h.index < first_off, "nvals"] > 1).mean()), 4),
        "share_hours_with_two_spread_values_after": round(float((h.loc[h.index >= first_off, "nvals"] > 1).mean()), 4)})
pd.DataFrame(vol_rows).to_csv(os.path.join(OUT, "d1_volume_cash_vs_future_by_month.csv"), index=False)
pd.DataFrame(chg_rows).to_csv(os.path.join(OUT, "d1_cash_feed_change_2026_12_15.csv"), index=False)

manifest = {
    "script": "tools/audit/d1_store_tables.py",
    "lockbox_span_excluded": [LB["boundary_utc"], LB["go_live_utc"]],
    "unspent_sealed_bars_in_store": unspent_total,
    "inputs_sha256": hashes,
    "outputs_sha256": {f: sha(os.path.join(OUT, f)) for f in sorted(os.listdir(OUT))
                       if f.startswith("d1_") and f.endswith(".csv")},
}
json.dump(manifest, open(os.path.join(OUT, "MANIFEST_store_tables.json"), "w"), indent=1)
print("unspent sealed bars in store:", unspent_total)
pd.set_option("display.width", 250, "display.max_columns", 50, "display.max_colwidth", 120)
print(bands.to_string())
print(clock.to_string())
print(pd.DataFrame(cov_rows).drop(columns=["common_span_from", "common_span_to"]).to_string())
print(pd.DataFrame(ba_rows).T.to_string())
print(pd.DataFrame(basis_rows).to_string())
print(pd.DataFrame(ny_rows).to_string())
print(pd.DataFrame(chg_rows).T.to_string())
