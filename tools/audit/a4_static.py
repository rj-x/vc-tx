"""A4 static anchor checks on the main tree's store and journal.

  venv/bin/python tools/audit/a4_static.py [vwap] [zones] [stress] [roll] [h16] [atr] [rollfields]

Each check writes its own files under review/A_fixtures/A4/static/ and
prints its counts. With no argument all seven run (about five minutes).
The journal is read directly (not through the journal door); nothing in
the main tree is written outside review/.

vwap    trades_enriched.csv `vwap_band` / `vwap_signed`: is the VWAP z the
        fire bar's (closed before the fill) or the entry bar's (closes one
        minute after the fill)?
zones   zone_census (v2) activates a zone at the OPEN stamp of the H4 bar
        whose high/low confirms it, and retires it at the OPEN stamp of the
        bar whose CLOSE breaks it; zone_census_v3 retires likewise. Journal
        rows whose in-zone flag changes when both are moved to the bar's
        close.
stress  the day state of the stress organ, computed with the store cut at
        12:00 UTC of each day against the state the artifact carries.
roll    the roll detector with the basis cut 30 minutes after each
        December 2026 hop.
h16     S0-H16 fires whose stamp is not the scheduled close minus 30
        minutes (the fire is placed from the session's last bar).
rollfields  the reader fields that carry the unmasked December 2026 hop:
        ATR(15M) and atr_pctl of rows entered while the 14-bar ATR holds the
        hop bar, the Q-BEVOL qualifier, and S0-H16's direction next day.
atr     journal rows stamped on a quarter-hour, where the ATR(15M) lookup
        keyed on the entry bar's close stamp takes a 15M bar that closes one
        minute after the fill.
"""

import csv
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
OUT = os.path.join(ROOT, "review", "A_fixtures", "A4", "static")
LEGS = ("uk100fut", "ger40fut", "nas100fut", "us30fut")
MIN = 60_000_000_000
H = 60 * MIN


def journal(cols, enriched=False):
    p = os.path.join(ROOT, "reports", "trades_enriched.csv" if enriched
                     else "trades.csv")
    return pd.read_csv(p, comment="#", usecols=cols, low_memory=False)


def m1(leg, cols=("time", "close")):
    return pd.read_csv(os.path.join(ROOT, "clean_finsa", f"{leg}_1min.csv"),
                       usecols=list(cols), parse_dates=["time"])


def wcsv(name, df):
    df.to_csv(os.path.join(OUT, name), index=False)


# ---------------------------------------------------------------- vwap
def vwap():
    from backtest.vwap_census import _band, _vwap_frame
    j = journal(["instrument", "variant", "sentence_id", "open_ts",
                 "direction", "vwap_band", "vwap_signed"], enriched=True)
    j["t"] = pd.to_datetime(j["open_ts"], utc=True)
    out, samples = [], []
    for leg in LEGS:
        vf = _vwap_frame(leg)
        z = vf["z"][vf["sigma"] == vf["sigma"]]
        g = j[(j["instrument"] == leg)
              & ~j["vwap_band"].isin(["unclassified"])].copy()
        # store bars are open-stamped. Entry bar opens at open_ts - 1 min
        # (the fill); the fire bar is the one before it.
        z_entry = z.reindex(g["t"] - pd.Timedelta(minutes=1)).to_numpy()
        z_fire = z.reindex(g["t"] - pd.Timedelta(minutes=2)).to_numpy()
        d = g["direction"].to_numpy()

        def lab(zz):
            band = np.array(["no-vwap" if x != x else _band(x) for x in zz],
                            dtype=object)
            sg = np.array(["no-vwap" if x != x else
                           ("away" if x * dd > 0 else "toward")
                           for x, dd in zip(zz, d)], dtype=object)
            return band, sg
        be, se = lab(z_entry)
        bf, sf = lab(z_fire)
        jb, js = g["vwap_band"].to_numpy(), g["vwap_signed"].to_numpy()
        eq_entry = (jb == be) & (js == se)
        eq_fire = (jb == bf) & (js == sf)
        differ = (be != bf) | (se != sf)
        out.append({"leg": leg, "journal_rows": len(g),
                    "rows_with_a_vwap_label": int((jb != "no-vwap").sum()),
                    "label_equals_entry_bar_reading": int(eq_entry.sum()),
                    "label_equals_fire_bar_reading": int(eq_fire.sum()),
                    "rows_where_the_two_readings_differ": int(differ.sum()),
                    "of_those_journal_carries_entry_bar_reading":
                        int((differ & eq_entry).sum()),
                    "of_those_journal_carries_fire_bar_reading":
                        int((differ & eq_fire).sum()),
                    "band_differs": int((be != bf).sum()),
                    "signed_differs": int((se != sf).sum())})
        s = g[differ & eq_entry].head(25).copy()
        ix = np.nonzero(np.asarray(differ & eq_entry))[0][:25]
        s["z_fire_bar"] = np.round(z_fire[ix], 3)
        s["z_entry_bar"] = np.round(z_entry[ix], 3)
        s["band_fire_bar"], s["signed_fire_bar"] = bf[ix], sf[ix]
        samples.append(s.drop(columns=["t"]))
    wcsv("vwap_anchor_counts.csv", pd.DataFrame(out))
    wcsv("vwap_anchor_sample_rows.csv", pd.concat(samples))
    print(pd.DataFrame(out).to_string(index=False))


# --------------------------------------------------------------- zones
def _bar_close(ts, nominal):
    nxt = np.append(ts[1:], np.iinfo(np.int64).max)
    return np.minimum(ts + nominal, nxt)


def zones():
    from backtest import zone_census as Z2
    from backtest import zone_census_v3 as Z3
    j = journal(["instrument", "variant", "sentence_id", "open_ts",
                 "direction", "atr_entry"])
    j["t"] = pd.to_datetime(j["open_ts"], utc=True)
    k, period = 3, 14        # config context.swing_k, context.atr_period
    out, zrows, v3rows = [], [], []
    for leg in LEGS:
        g = j[(j["instrument"] == leg) & j["atr_entry"].notna()].copy()
        px = m1(leg).set_index("time")["close"]
        g["px"] = px.reindex(g["t"] - pd.Timedelta(minutes=1)).to_numpy()
        g = g[g["px"].notna()]
        ts = g["t"].dt.as_unit("ns").astype("int64").to_numpy()
        cl = g["px"].to_numpy()
        atr = g["atr_entry"].to_numpy(float)
        stamps = g["open_ts"].to_numpy()
        # ---- v2
        df4 = Z2.h4_frame(leg)
        t4 = df4["time"].dt.as_unit("ns").astype("int64").to_numpy()
        c4 = _bar_close(t4, 4 * H)
        close_of = dict(zip(t4.tolist(), c4.tolist()))
        for mult in Z2.REVERSAL_MULTS:
            zs = Z2.build_zones(df4, k, period, mult, None)
            fixed = [dict(z, active_from=close_of[z["active_from"]],
                          invalidated_at=(None if z["invalidated_at"] is None
                                          else close_of[z["invalidated_at"]]))
                     for z in zs]
            a = Z2.tag_bars(ts, cl, atr, zs) >= 0
            b = Z2.tag_bars(ts, cl, atr, fixed) >= 0
            diff = a != b
            out.append({"leg": leg, "census": "v2 (reversal zones, H4)",
                        "rung": Z2.rung_name(mult, None), "zones": len(zs),
                        "journal_rows": len(g),
                        "rows_in_zone_as_coded": int(a.sum()),
                        "rows_in_zone_anchored_at_bar_close": int(b.sum()),
                        "rows_whose_flag_changes": int(diff.sum()),
                        "in_as_coded_out_at_close": int((a & ~b).sum()),
                        "out_as_coded_in_at_close": int((~a & b).sum()),
                        "distinct_entry_stamps_changing":
                            int(len(set(stamps[diff])))})
            if mult == Z2.REVERSAL_MULTS[0]:
                for z in zs[-12:]:
                    zrows.append({
                        "leg": leg, "rung": Z2.rung_name(mult, None),
                        "type": z["type"], "level": z["level"],
                        "active_from_as_coded_utc":
                            str(pd.Timestamp(z["active_from"], tz="UTC")),
                        "confirming_h4_bar_closes_utc":
                            str(pd.Timestamp(close_of[z["active_from"]],
                                             tz="UTC")),
                        "invalidated_at_as_coded_utc":
                            (str(pd.Timestamp(z["invalidated_at"], tz="UTC"))
                             if z["invalidated_at"] else ""),
                        "invalidating_h4_bar_closes_utc":
                            (str(pd.Timestamp(close_of[z["invalidated_at"]],
                                              tz="UTC"))
                             if z["invalidated_at"] else "")})
        # ---- v3
        for tf, nominal in (("1d", 22 * H), ("4h", 4 * H)):
            fr = Z3.source_frame(leg, tf)
            tt = fr["time"].dt.as_unit("ns").astype("int64").to_numpy()
            cc = (tt + nominal) if tf == "1d" else _bar_close(tt, nominal)
            close3 = dict(zip(tt.tolist(), cc.tolist()))
            for mult in Z3.DEPART_MULTS:
                zs = Z3.departure_bases(fr, k, period, mult)
                fixed = [dict(z, invalidated_at=(
                    None if z["invalidated_at"] is None
                    else close3[z["invalidated_at"]])) for z in zs]
                pos = {int(v): i for i, v in enumerate(tt.tolist())}
                for z in [z for z in zs if z["invalidated_at"]][-4:]:
                    q = pos[z["invalidated_at"]]
                    v3rows.append({
                        "leg": leg, "rung": Z3.rung_name(tf, mult),
                        "type": z["type"], "lo": z["lo"], "hi": z["hi"],
                        "invalidated_at_as_coded_utc":
                            str(pd.Timestamp(z["invalidated_at"], tz="UTC")),
                        "that_bar_open_stamp_utc": str(fr["time"].iloc[q]),
                        "that_bar_close_price": float(fr["close"].iloc[q]),
                        "that_bar_closes_utc":
                            str(pd.Timestamp(close3[z["invalidated_at"]],
                                             tz="UTC")),
                        "previous_bar_close_price":
                            float(fr["close"].iloc[q - 1])})
                a = Z3.tag_bars_v3(ts, cl, zs) >= 0
                b = Z3.tag_bars_v3(ts, cl, fixed) >= 0
                diff = a != b
                out.append({"leg": leg,
                            "census": "v3 (departure bases)",
                            "rung": Z3.rung_name(tf, mult),
                            "zones": len(zs), "journal_rows": len(g),
                            "rows_in_zone_as_coded": int(a.sum()),
                            "rows_in_zone_anchored_at_bar_close":
                                int(b.sum()),
                            "rows_whose_flag_changes": int(diff.sum()),
                            "in_as_coded_out_at_close": int((a & ~b).sum()),
                            "out_as_coded_in_at_close": int((~a & b).sum()),
                            "distinct_entry_stamps_changing":
                                int(len(set(stamps[diff])))})
    wcsv("zone_anchor_counts.csv", pd.DataFrame(out))
    wcsv("zone_anchor_v2_last_zones.csv", pd.DataFrame(zrows))
    wcsv("zone_anchor_v3_invalidations.csv", pd.DataFrame(v3rows))
    print(pd.DataFrame(out).drop(columns=["census"]).to_string(index=False))


# -------------------------------------------------------------- stress
def stress():
    from backtest import stress_organ as SO
    full = SO.fields_by_day.__wrapped__()
    days = sorted(d for d in full if d >= "2026-07-13")
    orig = SO._feed_frame
    rows = []
    for d in days:
        cut = pd.Timestamp(d + " 12:00", tz="UTC")

        def cutframe(slug, _cut=cut):
            df = pd.read_csv(os.path.join(ROOT, "clean_finsa",
                                          f"{slug}_1h.csv"),
                             usecols=["time", "close"], parse_dates=["time"])
            df = df[df["time"] + pd.Timedelta(hours=1) <= _cut].copy()
            df["date"] = df["time"].dt.strftime("%Y-%m-%d")
            df["lr"] = np.log(df["close"]).diff()
            return df
        SO._feed_frame = cutframe
        part = SO.fields_by_day.__wrapped__()
        rows.append({"utc_day": d, "state_in_artifact": full[d]["state"],
                     "state_from_bars_closed_by_1200utc":
                         (part[d]["state"] if d in part else "(none)"),
                     "alarms_in_artifact": full[d]["alarms"],
                     "alarms_at_1200utc":
                         (part[d]["alarms"] if d in part else ""),
                     "rvol_pctile_artifact": full[d]["rvol_pctile"],
                     "rvol_pctile_at_1200utc":
                         (part[d]["rvol_pctile"] if d in part else ""),
                     "corr_pctile_artifact": full[d]["corr_pctile"],
                     "corr_pctile_at_1200utc":
                         (part[d]["corr_pctile"] if d in part else ""),
                     "prior_days_identical": all(
                         part.get(x, {}).get("state") == full[x]["state"]
                         for x in full if x < d)})
    SO._feed_frame = orig
    df = pd.DataFrame(rows)
    df["differs"] = df["state_in_artifact"] \
        != df["state_from_bars_closed_by_1200utc"]
    wcsv("stress_state_at_noon.csv", df)
    j = journal(["instrument", "open_ts"])
    j["day"] = j["open_ts"].str[:10]
    j["before_noon"] = j["open_ts"].str[11:16] < "12:00"
    bad = set(df[df["differs"]]["utc_day"])
    print(f"stress: {len(df)} covered days from 2026-07-13; state at 12:00 "
          f"UTC differs from the artifact's on {int(df['differs'].sum())} "
          f"({int((df['state_from_bars_closed_by_1200utc'] == '(none)').sum())}"
          f" have no state at noon); earlier days always identical: "
          f"{bool(df['prior_days_identical'].all())}")
    print("journal rows opened before 12:00 UTC on a covered day:",
          int((j["before_noon"] & j["day"].isin(set(df['utc_day']))).sum()),
          "; of those on a day whose state differs at noon:",
          int((j["before_noon"] & j["day"].isin(bad)).sum()))
    json.dump({"covered_days": len(df),
               "days_state_differs_at_noon": int(df["differs"].sum()),
               "journal_rows_before_noon_on_covered_days":
                   int((j["before_noon"]
                        & j["day"].isin(set(df["utc_day"]))).sum()),
               "journal_rows_before_noon_on_differing_days":
                   int((j["before_noon"] & j["day"].isin(bad)).sum())},
              open(os.path.join(OUT, "stress_state_at_noon.json"), "w"),
              indent=1)


# ---------------------------------------------------------------- roll
def roll():
    import roll_detect as RD
    rows = []
    for fut, (cash, _o) in RD.LEGS.items():
        basis = (RD._close(fut) - RD._close(cash)).dropna()
        full = RD.detect(basis, "2026-12-10", "2026-12-23")
        for r in full:
            hop = pd.Timestamp(r["first_post_roll_bar_open"])
            for mins in (1, 30, 59, 60, 61, 120):
                cutb = basis[basis.index <= hop + pd.Timedelta(minutes=mins)]
                got = RD.detect(cutb, "2026-12-10", "2026-12-23")
                rows.append({"leg": fut,
                             "declared_at_printed": r["declared_at"],
                             "first_post_roll_bar_open":
                                 r["first_post_roll_bar_open"],
                             "basis_cut_minutes_after_hop_bar": mins,
                             "common_bars_after_hop_in_cut":
                                 int((cutb.index > hop).sum()),
                             "detector_declares_on_cut_tape": bool(got)})
        if not full:
            rows.append({"leg": fut, "declared_at_printed": "(not declared)",
                         "first_post_roll_bar_open": "",
                         "basis_cut_minutes_after_hop_bar": "",
                         "common_bars_after_hop_in_cut": "",
                         "detector_declares_on_cut_tape": False})
    df = pd.DataFrame(rows)
    wcsv("roll_detector_truncation.csv", df)
    print(df.to_string(index=False))


# ----------------------------------------------------------------- h16
def h16():
    import store as store_mod
    from backtest.scoreboard import h16_fires
    j = journal(["instrument", "variant", "sentence_id", "open_ts"])
    j = j[j["sentence_id"] == "S0-H16"]
    rows = []
    for leg in LEGS:
        fires, _c = h16_fires(leg)
        a, b = store_mod.SESSIONS[leg]
        tz = store_mod.SESSION_TZ.get(leg, store_mod.LONDON)
        jl = j[j["instrument"] == leg]
        jcount = jl.groupby(jl["open_ts"].str[:10]).size().to_dict()
        for f in fires:
            loc = f["ts"].tz_convert(tz)
            sched = pd.Timestamp(year=loc.year, month=loc.month, day=loc.day,
                                 hour=int(b), minute=int(round((b % 1) * 60)),
                                 tz=tz) - pd.Timedelta(minutes=30)
            if f["ts"] != sched.tz_convert("UTC"):
                rows.append({"leg": leg, "native_date": str(loc.date()),
                             "fire_stamp_utc": str(f["ts"]),
                             "scheduled_close_minus_30_utc":
                                 str(sched.tz_convert("UTC")),
                             "minutes_early": int(
                                 (sched.tz_convert("UTC") - f["ts"])
                                 .total_seconds() // 60),
                             "journal_rows_S0-H16_that_utc_date":
                                 jcount.get(str(f["ts"].date()), 0)})
        print(leg, "S0-H16 fires:", len(fires))
    df = pd.DataFrame(rows)
    wcsv("h16_fire_anchor.csv", df)
    print(df.to_string(index=False))


# ----------------------------------------------------------------- atr
def atr():
    j = journal(["instrument", "variant", "open_ts", "atr_entry"])
    m = j["open_ts"].str[14:16].astype(int)
    j["on_quarter_hour"] = (m % 15 == 0) & j["atr_entry"].notna()
    g = j.groupby("instrument").agg(journal_rows=("open_ts", "size"),
                                    rows_stamped_on_a_quarter_hour=(
                                        "on_quarter_hour", "sum"))
    g["share_pct"] = (100 * g["rows_stamped_on_a_quarter_hour"]
                      / g["journal_rows"]).round(2)
    wcsv("atr_quarter_hour_rows.csv", g.reset_index())
    print(g.to_string())


# ---------------------------------------------------------- rollfields
HOPS = {"uk100fut": ("2026-12-16 21:30", 21.0),
        "ger40fut": ("2026-12-16 21:30", 204.2),
        "nas100fut": ("2026-12-16 23:00", 262.8),
        "us30fut": ("2026-12-16 23:00", 371.3)}     # DATA.md, December 2026


def rollfields():
    """Which READER fields carry the unmasked December 2026 hop."""
    import store as store_mod
    from backtest.zone_census import atr_series
    j = journal(["instrument", "variant", "sentence_id", "open_ts",
                 "close_ts", "direction", "session", "atr_entry", "atr_pctl",
                 "atr_pctl_tod"], enriched=True)
    j["t"] = pd.to_datetime(j["open_ts"], utc=True)
    j["c"] = pd.to_datetime(j["close_ts"], utc=True)
    rows, bars = [], []
    for leg, (hop_s, step) in HOPS.items():
        hop = pd.Timestamp(hop_s, tz="UTC")
        g = j[j["instrument"] == leg]
        # the store's 15M series, as vol_regime reads it
        f15 = pd.read_csv(os.path.join(ROOT, "clean_finsa",
                                       f"{leg}_15min.csv"),
                          usecols=["time", "high", "low", "close"],
                          parse_dates=["time"])
        a15 = atr_series(f15["high"].to_numpy(), f15["low"].to_numpy(),
                         f15["close"].to_numpy(), 14)
        f15["atr14"] = a15
        k = int((f15["time"] < hop).sum())
        for i in range(k - 2, k + 16):
            bars.append({"leg": leg, "bar_open_utc": str(f15["time"].iloc[i]),
                         "high": f15["high"].iloc[i],
                         "low": f15["low"].iloc[i],
                         "close": f15["close"].iloc[i],
                         "atr14_store_15m": round(float(a15[i]), 2),
                         "first_post_hop_bar": i == k})
        end = f15["time"].iloc[min(k + 13, len(f15) - 1)] \
            + pd.Timedelta(minutes=15)
        w = g[(g["t"] > hop) & (g["t"] <= end)]
        prior = g[(g["t"] > hop - pd.Timedelta(days=1))
                  & (g["t"] <= end - pd.Timedelta(days=1))]
        be = w[(w["variant"] == "R-BE") & (w["session"] != "overlap")
               & (w["atr_pctl"] > 95) & (w["atr_pctl_tod"] > 95)]
        # S0-H16 on the first session after the hop
        tz = store_mod.SESSION_TZ.get(leg, store_mod.LONDON)
        m = pd.read_csv(os.path.join(ROOT, "clean_finsa", f"{leg}_1min.csv"),
                        usecols=["time", "close", "in_cash"],
                        parse_dates=["time"]).set_index("time")
        cash = m[m["in_cash"]]
        day = pd.DatetimeIndex(cash.index).tz_convert(tz).strftime("%Y-%m-%d")
        c16, c17 = cash[day == "2026-12-16"], cash[day == "2026-12-17"]
        first = c17[c17.index < c17.index[0] + pd.Timedelta(minutes=30)]
        r_open = float(first["close"].iloc[-1] - c16["close"].iloc[-1])
        rows.append({
            "leg": leg, "hop_bar_open_utc": hop_s, "step_pts": step,
            "journal_rows_open_across_the_hop":
                int(((g["t"] <= hop) & (g["c"] > hop)).sum()),
            "atr_window_end_utc": str(end)[:16],
            "journal_rows_entered_while_atr14_holds_the_hop": len(w),
            "median_atr_entry_those_rows":
                round(float(w["atr_entry"].median()), 2) if len(w) else "",
            "median_atr_entry_same_clock_window_day_before":
                round(float(prior["atr_entry"].median()), 2)
                if len(prior) else "",
            "share_atr_pctl_ge_95_those_rows":
                round(float((w["atr_pctl"] >= 95).mean()), 3)
                if len(w) else "",
            "share_atr_pctl_ge_95_day_before":
                round(float((prior["atr_pctl"] >= 95).mean()), 3)
                if len(prior) else "",
            "R-BE_non_overlap_rows_both_pctl_gt_95_in_window": len(be),
            "journal_rows_after_hop_to_tape_end":
                int((g["t"] > hop).sum()),
            "h16_first_window_return_2026-12-17_as_coded": round(r_open, 1),
            "h16_first_window_return_less_the_step": round(r_open - step, 1),
            "h16_direction_as_coded": int(np.sign(r_open)),
            "h16_direction_less_the_step": int(np.sign(r_open - step))})
    wcsv("roll_reader_fields.csv", pd.DataFrame(rows))
    wcsv("roll_15m_bars_at_hop.csv", pd.DataFrame(bars))
    print(pd.DataFrame(rows).T.to_string())


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    todo = sys.argv[1:] or ["vwap", "zones", "stress", "roll", "h16", "atr",
                            "rollfields"]
    for name in todo:
        print(f"\n==== {name} ====")
        globals()[name]()
