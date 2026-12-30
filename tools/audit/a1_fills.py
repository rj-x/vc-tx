"""A1 — Fills and costs (Programme Plan, Stream A; instrument audit brief).

    venv/bin/python tools/audit/a1_fills.py

Read-only against the repository. Reads
  tests/fixtures/A0/stop_trades_forward.csv   the 604 forward stop exits
  tests/fixtures/A0/MANIFEST.json
  reports/trades.csv                          the journal (futures-referenced)
  clean_finsa/<leg>_1min.csv                  the 1M store, four futures legs
  data/macro_releases.csv                     the scheduled release calendar
  lockbox.json                                zone boundaries
and writes every output under review/A_fixtures/A1/ (CSV/JSON, with a
MANIFEST.json of sha256 per input and output). Deterministic: no clock, no
random draw, no network. It re-prices nothing in place and changes no
registered number; every alternative fill is a column beside the journal's.

Conventions priced on the 604 (net points per trade; everything except the
named convention held at the journal's registered behaviour):
  registered            the journal's `points`
  stop_level            stop filled at the stop level (= registered for
                        `stop`; `stop_gap` rows keep their gapped open,
                        because the journal does not record the level)
  stop_close            stop filled at the stop bar's close
  stop_extreme          stop filled at the stop bar's adverse extreme
  wrong_side_own        the flat per-leg cost constant replaced by half the
                        entry bar's own spread plus half the stop bar's own
                        spread (buy at ask, sell at bid, off the mid bars)
  wrong_side_added      the same two half-spreads charged ON TOP of the
                        registered constant (an upper bound: double charge)
  release_slip_any      adverse extreme where the stop bar opens on the
                        minute of a High row of the calendar, any currency
  release_slip_home     adverse extreme only where that row's currency is
                        the leg's home set (HOME_CCY below)
  cost_x0.5 .. cost_x2  the registered constant times {0.5, 1, 1.5, 2}
"""
import hashlib
import json
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "review", "A_fixtures", "A1")
FIX = os.path.join(ROOT, "tests", "fixtures", "A0", "stop_trades_forward.csv")
FIX_MAN = os.path.join(ROOT, "tests", "fixtures", "A0", "MANIFEST.json")
JOURNAL = os.path.join(ROOT, "reports", "trades.csv")
CAL = os.path.join(ROOT, "data", "macro_releases.csv")
LOCKBOX = os.path.join(ROOT, "lockbox.json")
LEGS = ("uk100fut", "ger40fut", "nas100fut", "us30fut")
MIN = 60_000_000_000

# Copied from scripts/store.py (SESSIONS / SESSION_TZ) so this script does
# not import the engine: cash session in instrument-local hours.
SESSIONS = {"uk100fut": (8.0, 16.5), "ger40fut": (9.0, 17.5),
            "nas100fut": (9.5, 16.0), "us30fut": (9.5, 16.0)}
SESSION_TZ = {"uk100fut": "Europe/London", "ger40fut": "Europe/Berlin",
              "nas100fut": "America/New_York", "us30fut": "America/New_York"}
# "Home set" (a label coined here): the release currencies taken as
# relevant to a leg for the narrower release-minute rule. "All" always counts.
HOME_CCY = {"uk100fut": {"GBP", "USD", "All"}, "ger40fut": {"EUR", "USD", "All"},
            "nas100fut": {"USD", "All"}, "us30fut": {"USD", "All"}}
MULTS = (0.5, 1.0, 1.5, 2.0)
CONVENTIONS = (["registered", "stop_level", "stop_close", "stop_extreme",
                "wrong_side_own", "wrong_side_added", "release_slip_any",
                "release_slip_home"] + [f"cost_x{m:g}" for m in MULTS])


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def ns(series):
    return pd.to_datetime(series, utc=True).dt.as_unit("ns").astype("int64")


def load_store(leg):
    df = pd.read_csv(os.path.join(ROOT, "clean_finsa", f"{leg}_1min.csv"),
                     usecols=["time", "open", "high", "low", "close",
                              "spread", "in_cash"])
    t = pd.to_datetime(df["time"], utc=True)
    df["t_ns"] = t.dt.as_unit("ns").astype("int64")
    loc = t.dt.tz_convert(SESSION_TZ[leg])
    df["lhour"] = loc.dt.hour + loc.dt.minute / 60.0
    df["ldate"] = loc.dt.strftime("%Y-%m-%d")
    df["lwd"] = loc.dt.weekday
    df["in_cash"] = df["in_cash"].astype(str).str.lower() == "true"
    return df.set_index("t_ns", drop=False)


def attach(tr, store, key_ns, prefix, cols):
    """Join store bar columns onto trades by leg and bar-open stamp."""
    vals = {c: np.full(len(tr), None, dtype=object) for c in cols}
    for leg in LEGS:
        m = (tr["instrument"] == leg).values
        if not m.any():
            continue
        sub = store[leg].reindex(tr.loc[m, key_ns].values)
        for c in cols:
            vals[c][m] = sub[c].values
    for c in cols:
        if c in ("ldate", "in_cash"):
            tr[prefix + c] = vals[c]
        else:
            tr[prefix + c] = pd.to_numeric(pd.Series(vals[c], index=tr.index),
                                           errors="coerce")
    return tr


def iso_week(ts_series):
    iso = pd.to_datetime(ts_series, utc=True).dt.isocalendar()
    return iso["year"].astype(str) + "-W" + iso["week"].astype(str).str.zfill(2)


def summarise(tr):
    rows = []
    for conv in CONVENTIONS:
        for leg in LEGS + ("ALL",):
            g = tr if leg == "ALL" else tr[tr["instrument"] == leg]
            v = g[conv]
            wk = v.groupby(g["iso_week"]).sum()
            rows.append({"convention": conv, "leg": leg, "n": int(len(v)),
                         "net": round(float(v.sum()), 1),
                         "delta_vs_registered": round(float(
                             v.sum() - g["registered"].sum()), 1),
                         "median": round(float(v.median()), 2),
                         "win_rate": round(float((v > 0).mean()), 4),
                         "worst_iso_week": wk.idxmin(),
                         "worst_week_net": round(float(wk.min()), 1)})
    return pd.DataFrame(rows)


def write_csv(df, name):
    p = os.path.join(OUT, name)
    df.to_csv(p, index=False, lineterminator="\n")
    return p


def main():
    os.makedirs(OUT, exist_ok=True)
    checks = {}
    store = {leg: load_store(leg) for leg in LEGS}
    zones = json.load(open(LOCKBOX))
    go_live = pd.Timestamp(zones["go_live_utc"]).value
    lock_lo = pd.Timestamp(zones["boundary_utc"]).value

    # ------------------------------------------------------------ journal
    j = pd.read_csv(JOURNAL, comment="#")
    j["implied_cost"] = ((j["close_price"] - j["open_price"]) * j["direction"]
                         - j["points"])
    cost = {}
    for leg in LEGS:
        ic = j.loc[j["instrument"] == leg, "implied_cost"]
        cost[leg] = float(ic.round(1).mode().iloc[0])
        checks.setdefault("cost_constant", {})[leg] = {
            "implied_from_journal": cost[leg],
            "journal_rows": int(len(ic)),
            "max_abs_deviation_from_constant": round(float(
                (ic - cost[leg]).abs().max()), 4)}
    # the constant as the code computes it (recipes._spread_median): median
    # of the 1M `spread` over every in_cash bar of the WHOLE store file
    fman = json.load(open(FIX_MAN))
    # Aggregates here are taken EX-LOCKBOX-SPAN (plan rule 2 (iii)): bars
    # between lockbox.json boundary_utc and go_live_utc are counted, never
    # aggregated. Both sealed windows on this tape (2026-09, 2026-12) are
    # spent (engine/store_loader.py SPENT_SEALED), so they are ordinary tape.
    agg = {}
    for leg in LEGS:
        s = store[leg]
        lock = (s["t_ns"] >= lock_lo) & (s["t_ns"] < go_live)
        agg[leg] = s[~lock]
        cash = agg[leg][agg[leg]["in_cash"]]
        tape = cash[cash["t_ns"] <= pd.Timestamp(
            "2026-12-24 23:59", tz="UTC").value]
        checks["cost_constant"][leg].update({
            "store_median_in_cash_ex_lockbox": round(float(
                cash["spread"].median()), 2),
            "store_median_in_cash_ex_lockbox_through_2026-12-24": round(float(
                tape["spread"].median()), 2),
            "in_cash_bars_ex_lockbox": int(len(cash)),
            "in_cash_bars_inside_lockbox_span_read_by_recipes_spread_median":
                int((lock & s["in_cash"]).sum()),
            "store_median_all_hours_ex_lockbox": round(float(
                agg[leg]["spread"].median()), 2),
            "store_mean_all_hours_ex_lockbox": round(float(
                agg[leg]["spread"].mean()), 3),
            "distinct_spread_values_ex_lockbox": sorted(
                agg[leg]["spread"].round(1).unique().tolist())})
    checks["journal_sha256_now"] = sha(JOURNAL)
    checks["journal_sha256_in_A0_manifest"] = fman["journal_sha256"]
    checks["journal_matches_A0_manifest"] = (
        checks["journal_sha256_now"] == fman["journal_sha256"])
    checks["fixture_sha256_matches_A0_manifest"] = (
        sha(FIX) == fman["fixtures"]["stop_trades_forward.csv"]["sha256"])

    # ----------------------------------------------------------- calendar
    cal = pd.read_csv(CAL)
    cal["min_ns"] = (ns(cal["utc_time"]) // MIN) * MIN
    high = cal[cal["impact"] == "High"]
    by_min = high.groupby("min_ns").agg(
        currencies=("currency", lambda s: "|".join(sorted(set(s)))),
        names=("name", lambda s: " ; ".join(s))).reset_index()
    cal_ccy = {int(r.min_ns): set(r.currencies.split("|"))
               for r in by_min.itertuples()}
    cal_name = {int(r.min_ns): r.names for r in by_min.itertuples()}
    checks["calendar"] = {
        "rows": int(len(cal)), "high_rows": int(len(high)),
        "distinct_high_minutes": int(len(by_min)),
        "rows_not_on_a_whole_minute": int(
            (ns(cal["utc_time"]) % MIN != 0).sum()),
        "first": cal["utc_time"].min(), "last": cal["utc_time"].max(),
        "impact_values": sorted(cal["impact"].unique().tolist())}

    # ------------------------------------------------------------ the 604
    tr = pd.read_csv(FIX)
    tr.insert(0, "row_id", range(len(tr)))
    tr["entry_bar_ns"] = ns(tr["open_ts"]) - MIN     # journal stamps = bar CLOSE
    tr["stop_bar_ns"] = ns(tr["stop_bar_open_ts"])
    checks["stop_bar_is_close_ts_minus_1min"] = bool(
        (tr["stop_bar_ns"] == ns(tr["close_ts"]) - MIN).all())
    attach(tr, store, "entry_bar_ns", "e_", ["open", "spread", "in_cash", "lhour"])
    attach(tr, store, "stop_bar_ns", "s_",
           ["open", "high", "low", "close", "spread", "in_cash", "lhour"])
    tr["cost_registered"] = tr["instrument"].map(cost)
    d = tr["direction"]
    entry, c = tr["open_price"], tr["cost_registered"]
    worst = np.where(d > 0, tr["bar_low"], tr["bar_high"])
    tr["stop_adverse_extreme"] = worst
    tr["registered"] = tr["points"]
    tr["stop_level"] = tr["points"]
    tr["stop_close"] = ((tr["bar_close"] - entry) * d - c).round(2)
    tr["stop_extreme"] = ((worst - entry) * d - c).round(2)
    half = (tr["e_spread"] + tr["bar_spread"]) / 2.0
    tr["own_spread_cost"] = half
    tr["wrong_side_own"] = (tr["points"] + c - half).round(2)
    tr["wrong_side_added"] = (tr["points"] - half).round(2)
    tr["release_ccy"] = [("|".join(sorted(cal_ccy[t])) if t in cal_ccy else "")
                         for t in tr["stop_bar_ns"]]
    tr["release_name"] = [cal_name.get(t, "") for t in tr["stop_bar_ns"]]
    tr["on_release_any"] = tr["release_ccy"] != ""
    tr["on_release_home"] = [bool(cal_ccy.get(t, set()) & HOME_CCY[leg])
                             for t, leg in zip(tr["stop_bar_ns"],
                                               tr["instrument"])]
    tr["release_slip_any"] = np.where(tr["on_release_any"],
                                      tr["stop_extreme"], tr["points"])
    tr["release_slip_home"] = np.where(tr["on_release_home"],
                                       tr["stop_extreme"], tr["points"])
    for m in MULTS:
        tr[f"cost_x{m:g}"] = (tr["points"] + (1.0 - m) * c).round(2)
    tr["iso_week"] = iso_week(tr["open_ts"])
    tr["stop_bar_range"] = tr["bar_high"] - tr["bar_low"]
    tr["extreme_minus_level_pts"] = ((worst - tr["close_price"]) * d).round(2)

    # reconciliation of the fixture against the store and the journal
    stop = tr["exit_reason"] == "stop"
    gap = tr["exit_reason"] == "stop_gap"
    eps = 1e-6
    checks["fixture"] = {
        "rows": int(len(tr)),
        "exit_reason": tr["exit_reason"].value_counts().to_dict(),
        "per_leg": tr["instrument"].value_counts().to_dict(),
        "distinct_leg_x_stop_bar": int(
            tr[["instrument", "stop_bar_ns"]].drop_duplicates().shape[0]),
        "distinct_leg_x_entry_x_stop_bar_x_dir": int(tr[[
            "instrument", "entry_bar_ns", "stop_bar_ns", "direction"]]
            .drop_duplicates().shape[0]),
        "entry_bar_found_in_store": int(tr["e_open"].notna().sum()),
        "entry_price_equals_store_open_of_entry_bar": int(
            ((tr["e_open"] - tr["open_price"]).abs() < eps).sum()),
        "stop_bar_found_in_store": int(tr["s_open"].notna().sum()),
        "fixture_bar_equals_current_store_bar": int((
            ((tr["s_open"] - tr["bar_open"]).abs() < eps)
            & ((tr["s_high"] - tr["bar_high"]).abs() < eps)
            & ((tr["s_low"] - tr["bar_low"]).abs() < eps)
            & ((tr["s_close"] - tr["bar_close"]).abs() < eps)
            & ((tr["s_spread"] - tr["bar_spread"]).abs() < eps)).sum()),
        "side_column_barclose_equals_bar_close": int(
            ((tr["stop_fill_barclose"] - tr["bar_close"]).abs() < eps).sum()),
        "side_column_worst_equals_adverse_extreme": int(
            ((tr["stop_fill_worst"] - worst).abs() < eps).sum()),
        "stop_rows_level_inside_bar_range": int((
            stop & (tr["close_price"] >= tr["bar_low"] - eps)
            & (tr["close_price"] <= tr["bar_high"] + eps)).sum()),
        "stop_rows": int(stop.sum()),
        "stop_gap_rows_fill_equals_bar_open": int(
            (gap & ((tr["close_price"] - tr["bar_open"]).abs() < eps)).sum()),
        "stop_gap_rows": int(gap.sum()),
        "entry_and_stop_in_same_bar": int(
            (tr["entry_bar_ns"] == tr["stop_bar_ns"]).sum()),
        "entry_bar_in_cash": int((tr["e_in_cash"] == True).sum()),  # noqa: E712
        "stop_bar_in_cash": int((tr["s_in_cash"] == True).sum()),  # noqa: E712
        "on_release_any": int(tr["on_release_any"].sum()),
        "on_release_home": int(tr["on_release_home"].sum()),
        "bar_close_kinder_than_level": int(
            ((tr["bar_close"] - tr["close_price"]) * d > eps).sum()),
        "extreme_minus_level_pts_sum": round(float(
            tr["extreme_minus_level_pts"].sum()), 1),
        "registered_net": round(float(tr["points"].sum()), 1),
        "stop_bar_spread_gt_constant": int((tr["bar_spread"] > c + eps).sum()),
        "entry_bar_spread_gt_constant": int((tr["e_spread"] > c + eps).sum()),
        "own_spread_cost_gt_constant": int((half > c + eps).sum()),
    }
    per_leg_spread = []
    for leg in LEGS:
        g = tr[tr["instrument"] == leg]
        per_leg_spread.append({
            "leg": leg, "n": len(g), "registered_cost_constant": cost[leg],
            "entry_bar_spread_median": g["e_spread"].median(),
            "entry_bar_spread_max": g["e_spread"].max(),
            "stop_bar_spread_median": g["bar_spread"].median(),
            "stop_bar_spread_p90": g["bar_spread"].quantile(0.9),
            "stop_bar_spread_max": g["bar_spread"].max(),
            "own_spread_cost_mean": round(g["own_spread_cost"].mean(), 3),
            "own_spread_cost_sum": round(g["own_spread_cost"].sum(), 1),
            "registered_cost_sum": round(g["cost_registered"].sum(), 1),
            "stop_bar_range_median": round(g["stop_bar_range"].median(), 1),
            "stop_bar_range_over_stop_bar_spread_median": round(
                (g["stop_bar_range"] / g["bar_spread"]).median(), 1),
            "entries_outside_cash_hours": int((g["e_in_cash"] != True).sum()),  # noqa: E712
            "stops_outside_cash_hours": int((g["s_in_cash"] != True).sum())})  # noqa: E712
    outputs = []
    keep = (["row_id", "instrument", "variant", "sentence_id", "open_ts",
             "close_ts", "stop_bar_open_ts", "direction", "session",
             "exit_reason", "open_price", "close_price", "bar_open",
             "bar_high", "bar_low", "bar_close", "bar_spread", "e_spread",
             "e_in_cash", "s_in_cash", "cost_registered", "own_spread_cost",
             "stop_adverse_extreme", "extreme_minus_level_pts",
             "on_release_any", "on_release_home", "release_ccy",
             "release_name", "iso_week"] + CONVENTIONS)
    outputs.append(write_csv(tr[keep], "a1_trades_by_convention.csv"))
    summ = summarise(tr)
    outputs.append(write_csv(summ, "a1_summary_table.csv"))
    outputs.append(write_csv(pd.DataFrame(per_leg_spread),
                             "a1_spread_at_fills_604.csv"))
    # rows that contradict "fixture bar = store bar" or the entry rule
    bad = tr[~((tr["e_open"] - tr["open_price"]).abs() < eps)
             | ~((tr["s_close"] - tr["bar_close"]).abs() < eps)]
    outputs.append(write_csv(bad[[
        "row_id", "instrument", "variant", "open_ts", "open_price", "e_open",
        "stop_bar_open_ts", "bar_close", "s_close"]],
        "a1_fixture_vs_store_mismatches.csv"))

    # the fixture against the journal now on disk
    key = ["instrument", "variant", "sentence_id", "open_ts"]
    jp = j[j["stop_fill_barclose"].notna()
           & (ns(j["open_ts"]) >= go_live)]
    mj = jp.merge(tr[key + ["row_id", "points"]], on=key, how="outer",
                  suffixes=("", "_fixture"), indicator=True)
    checks["fixture_vs_journal_on_disk"] = {
        "journal_forward_rows_with_side_columns": int(len(jp)),
        "in_both": int((mj["_merge"] == "both").sum()),
        "in_both_points_equal": int(((mj["_merge"] == "both") & (
            (mj["points"] - mj["points_fixture"]).abs() < eps)).sum()),
        "journal_only": int((mj["_merge"] == "left_only").sum()),
        "fixture_only": int((mj["_merge"] == "right_only").sum())}
    outputs.append(write_csv(
        mj.loc[mj["_merge"] != "both", key + [
            "close_ts", "direction", "open_price", "close_price", "points",
            "exit_reason", "stop_fill_barclose", "stop_fill_worst", "_merge"]],
        "a1_journal_rows_not_in_fixture.csv"))
    # the 604 by release
    byrel = tr.groupby(["release_ccy", "release_name"]).agg(
        n=("row_id", "size"), stop_bars=("stop_bar_ns", "nunique"),
        registered=("registered", "sum"), stop_close=("stop_close", "sum"),
        stop_extreme=("stop_extreme", "sum")).reset_index()
    byrel["delta_extreme"] = byrel["stop_extreme"] - byrel["registered"]
    outputs.append(write_csv(byrel.sort_values("delta_extreme").round(1),
                             "a1_604_by_release.csv"))

    # ------------------------------------- time-of-day spread table (store)
    tod = []
    for leg in LEGS:
        s = agg[leg].copy()
        s["lh"] = np.floor(s["lhour"]).astype(int)
        for lh, g in s.groupby("lh"):
            tod.append({
                "leg": leg, "local_tz": SESSION_TZ[leg], "local_hour": lh,
                "bars": len(g), "share_in_cash": round(g["in_cash"].mean(), 3),
                "spread_median": g["spread"].median(),
                "spread_mean": round(g["spread"].mean(), 3),
                "spread_p90": g["spread"].quantile(0.9),
                "spread_max": g["spread"].max(),
                "registered_cost_constant": cost[leg],
                "median_over_constant": round(
                    g["spread"].median() / cost[leg], 2)})
    outputs.append(write_csv(pd.DataFrame(tod), "a1_spread_time_of_day.csv"))
    # spread on High-release minute bars and the two minutes after
    rel_sp = []
    mins = np.array(sorted(cal_ccy))
    for leg in LEGS:
        s = agg[leg]
        for off in (-1, 0, 1, 2):
            g = s.reindex(mins + off * MIN).dropna(subset=["spread"])
            rel_sp.append({
                "leg": leg, "bar_offset_min_from_release": off,
                "bars_found": len(g),
                "spread_median": g["spread"].median(),
                "spread_p90": g["spread"].quantile(0.9),
                "spread_max": g["spread"].max(),
                "range_median": round((g["high"] - g["low"]).median(), 1),
                "range_p90": round((g["high"] - g["low"]).quantile(0.9), 1),
                "registered_cost_constant": cost[leg]})
    outputs.append(write_csv(pd.DataFrame(rel_sp),
                             "a1_spread_on_release_minutes.csv"))

    # --------------------------------------- forward journal census (no re-pricing)
    j["open_ns"] = ns(j["open_ts"])
    j["close_ns"] = ns(j["close_ts"])
    fw = j[j["open_ns"] >= go_live].copy()
    fw["entry_bar_ns"] = fw["open_ns"] - MIN
    fw["exit_bar_ns"] = fw["close_ns"] - MIN
    attach(fw, store, "entry_bar_ns", "e_",
           ["open", "spread", "in_cash", "lhour", "ldate", "lwd"])
    attach(fw, store, "exit_bar_ns", "x_",
           ["open", "high", "low", "close", "spread", "in_cash", "lhour",
            "ldate"])
    fw["cost_registered"] = fw["instrument"].map(cost)
    fw["own_spread_cost"] = (fw["e_spread"] + fw["x_spread"]) / 2.0
    fw["entry_ok"] = (fw["e_open"] - fw["open_price"]).abs() < eps
    px = fw["close_price"]
    fw["exit_at_bar_close"] = (fw["x_close"] - px).abs() < eps
    fw["exit_at_bar_open"] = (fw["x_open"] - px).abs() < eps
    fw["exit_in_bar_range"] = (px >= fw["x_low"] - eps) & (px <= fw["x_high"] + eps)
    conf = fw.groupby(["instrument", "exit_reason"]).agg(
        n=("points", "size"),
        registered_net=("points", "sum"),
        entry_bar_found=("e_open", lambda s: int(s.notna().sum())),
        entry_equals_bar_open=("entry_ok", "sum"),
        exit_bar_found=("x_open", lambda s: int(s.notna().sum())),
        exit_equals_bar_close=("exit_at_bar_close", "sum"),
        exit_equals_bar_open=("exit_at_bar_open", "sum"),
        exit_inside_bar_range=("exit_in_bar_range", "sum"),
        exit_bar_spread_median=("x_spread", "median"),
        exit_bar_spread_p90=("x_spread", lambda s: s.quantile(0.9)),
        exit_bar_in_cash=("x_in_cash", lambda s: int((s == True).sum())),  # noqa: E712
    ).reset_index()
    conf["registered_net"] = conf["registered_net"].round(1)
    outputs.append(write_csv(conf, "a1_forward_fill_conformance.csv"))
    checks["forward_journal"] = {
        "rows": int(len(fw)),
        "exit_reason": fw["exit_reason"].value_counts().to_dict(),
        "entry_bar_missing_from_store": int(fw["e_open"].isna().sum()),
        "entry_not_equal_bar_open": int(
            (~fw["entry_ok"] & fw["e_open"].notna()).sum()),
        "exit_bar_missing_from_store": int(fw["x_open"].isna().sum())}
    nonconf = fw[(~fw["entry_ok"]) | fw["x_open"].isna()
                 | (fw["exit_reason"].isin(["eod", "narrative", "end_of_data"])
                    & ~fw["exit_at_bar_close"])
                 | (fw["exit_reason"].isin(["stop_gap", "target_gap"])
                    & ~fw["exit_at_bar_open"])
                 | (fw["exit_reason"].isin(["stop", "target"])
                    & ~fw["exit_in_bar_range"])]
    outputs.append(write_csv(nonconf[[
        "instrument", "variant", "sentence_id", "open_ts", "open_price",
        "e_open", "close_ts", "close_price", "exit_reason", "x_open",
        "x_high", "x_low", "x_close"]].head(2000),
        "a1_forward_fill_nonconforming_rows.csv"))
    checks["forward_journal"]["nonconforming_rows"] = int(len(nonconf))

    # EOD-flat exits
    eod = fw[fw["exit_reason"] == "eod"].copy()
    eod["minutes_before_session_close"] = [
        round((SESSIONS[leg][1] - lh) * 60) if lh == lh else None
        for leg, lh in zip(eod["instrument"], eod["x_lhour"])]
    eod_rows = []
    for leg in LEGS:
        g = eod[eod["instrument"] == leg]
        mb = g["minutes_before_session_close"]
        eod_rows.append({
            "leg": leg, "forward_trades": int((fw["instrument"] == leg).sum()),
            "eod_exits": len(g),
            "eod_share": round(len(g) / max(1, (fw["instrument"] == leg).sum()), 4),
            "exit_equals_store_close_of_exit_bar": int(g["exit_at_bar_close"].sum()),
            "exit_bar_is_last_minute_before_session_close": int((mb == 1).sum()),
            "exit_bar_earlier_than_last_minute": int((mb > 1).sum()),
            "exit_bar_at_or_after_session_close": int((mb <= 0).sum()),
            "distinct_exit_bars": int(g["exit_bar_ns"].nunique()),
            "registered_net": round(g["points"].sum(), 1),
            "registered_cost_constant": cost[leg],
            "exit_bar_spread_median": g["x_spread"].median(),
            "exit_bar_spread_p90": g["x_spread"].quantile(0.9),
            "exit_bar_spread_max": g["x_spread"].max(),
            "eod_exits_entered_on_an_earlier_local_date": int(
                (g["e_ldate"] != g["x_ldate"]).sum())})
    outputs.append(write_csv(pd.DataFrame(eod_rows), "a1_eod_census.csv"))
    # where the EOD exit bar sits relative to the session close: the bar's
    # OPEN stamp, in minutes before the close (1 = the last cash minute)
    outputs.append(write_csv(
        eod.groupby(["instrument", "minutes_before_session_close"])
        .agg(eod_exits=("points", "size"), local_dates=("x_ldate", "nunique"),
             first_date=("x_ldate", "min"), last_date=("x_ldate", "max"),
             registered_net=("points", "sum"))
        .reset_index().round(1), "a1_eod_exit_minute.csv"))

    # holds across a local calendar date (overnight) — counts only
    fw["overnight"] = fw["e_ldate"].notna() & fw["x_ldate"].notna() \
        & (fw["e_ldate"] != fw["x_ldate"])
    fw["nights"] = (pd.to_datetime(fw["x_ldate"]) - pd.to_datetime(fw["e_ldate"])).dt.days
    fw["entry_out_of_cash"] = fw["e_in_cash"] != True  # noqa: E712
    fw["entry_after_session_close"] = [
        (lh >= SESSIONS[leg][1]) if lh == lh else False
        for leg, lh in zip(fw["instrument"], fw["e_lhour"])]
    # holds through a market closure: a gap of more than 30 minutes between
    # consecutive store bars inside [entry bar, exit bar)
    fw["crosses_closure"] = False
    fw["crosses_weekend"] = False
    for leg in LEGS:
        t = store[leg]["t_ns"].values
        step = np.diff(t)
        g30 = t[:-1][step > 30 * MIN]
        g2d = t[:-1][step > 40 * 60 * MIN]
        m = (fw["instrument"] == leg).values
        a, b = fw.loc[m, "entry_bar_ns"].values, fw.loc[m, "exit_bar_ns"].values
        fw.loc[m, "crosses_closure"] = (
            np.searchsorted(g30, b, "left") - np.searchsorted(g30, a, "left")) > 0
        fw.loc[m, "crosses_weekend"] = (
            np.searchsorted(g2d, b, "left") - np.searchsorted(g2d, a, "left")) > 0
    on = fw.groupby("instrument").agg(
        forward_trades=("points", "size"),
        registered_net=("points", "sum"),
        entries_outside_cash_hours=("entry_out_of_cash", "sum"),
        net_of_entries_outside_cash_hours=(
            "points", lambda s: s[fw.loc[s.index, "entry_out_of_cash"]].sum()),
        entries_after_session_close_local=("entry_after_session_close", "sum"),
        held_across_a_local_date=("overnight", "sum"),
        net_of_held_across_a_local_date=(
            "points", lambda s: s[fw.loc[s.index, "overnight"]].sum()),
        held_two_or_more_dates=("nights", lambda s: int((s >= 2).sum())),
        held_through_a_closure_gt_30min=("crosses_closure", "sum"),
        net_of_held_through_a_closure=(
            "points", lambda s: s[fw.loc[s.index, "crosses_closure"]].sum()),
        held_through_a_closure_gt_40h=("crosses_weekend", "sum"),
        net_of_held_through_a_closure_gt_40h=(
            "points", lambda s: s[fw.loc[s.index, "crosses_weekend"]].sum()),
        max_duration_min=("duration_min", "max"),
        own_spread_cost_sum=("own_spread_cost", "sum"),
        registered_cost_sum=("cost_registered", "sum"),
        own_spread_cost_missing=("own_spread_cost", lambda s: int(s.isna().sum())),
    ).reset_index().rename(columns={"instrument": "leg"})
    on["own_minus_registered_cost"] = (
        on["own_spread_cost_sum"] - on["registered_cost_sum"])
    outputs.append(write_csv(on.round(1), "a1_forward_overnight_and_cost_census.csv"))
    by_reason = fw[fw["overnight"]].groupby(["instrument", "variant", "exit_reason"]).agg(
        n=("points", "size"), registered_net=("points", "sum"),
        median_duration_min=("duration_min", "median")).reset_index().round(1)
    outputs.append(write_csv(by_reason, "a1_forward_overnight_holds_by_arm.csv"))
    # per-bar spread cost vs the constant, forward journal, by session label
    sc = fw.groupby(["instrument", "session"]).agg(
        n=("points", "size"), registered_net=("points", "sum"),
        registered_cost_sum=("cost_registered", "sum"),
        own_spread_cost_sum=("own_spread_cost", "sum"),
        entry_spread_median=("e_spread", "median"),
        exit_spread_median=("x_spread", "median")).reset_index()
    sc["own_minus_registered_cost"] = (
        sc["own_spread_cost_sum"] - sc["registered_cost_sum"])
    sc["net_at_own_spread"] = sc["registered_net"] - sc["own_minus_registered_cost"]
    outputs.append(write_csv(sc.round(1), "a1_forward_cost_by_session.csv"))
    # per arm x leg: the cost multiplier bracket and the own-spread cost
    arm = fw.groupby(["variant", "instrument"]).agg(
        n=("points", "size"), registered_net=("points", "sum"),
        registered_cost_sum=("cost_registered", "sum"),
        own_spread_cost_sum=("own_spread_cost", "sum")).reset_index()
    for m in MULTS:
        arm[f"net_cost_x{m:g}"] = (arm["registered_net"]
                                   + (1 - m) * arm["registered_cost_sum"])
    arm["net_at_own_spread"] = (arm["registered_net"] + arm["registered_cost_sum"]
                                - arm["own_spread_cost_sum"])
    arm["sign_flips_inside_cost_bracket"] = (
        np.sign(arm["net_cost_x0.5"]) != np.sign(arm["net_cost_x2"]))
    arm["sign_flips_at_own_spread"] = (
        np.sign(arm["registered_net"]) != np.sign(arm["net_at_own_spread"]))
    outputs.append(write_csv(arm.round(1), "a1_forward_cost_bracket_by_arm.csv"))
    checks["forward_journal"].update({
        "arm_x_leg_cells": int(len(arm)),
        "cells_sign_flip_inside_cost_bracket": int(
            arm["sign_flips_inside_cost_bracket"].sum()),
        "cells_sign_flip_at_own_spread": int(
            arm["sign_flips_at_own_spread"].sum())})

    # stop exits one or two minutes AFTER a High-release minute (not priced
    # by the side columns; counted here, forward window)
    st = fw[fw["exit_reason"].isin(["stop", "stop_gap"])].copy()
    relset = set(cal_ccy)
    post = []
    for off in (0, 1, 2):
        m = st["exit_bar_ns"].map(lambda t: (t - off * MIN) in relset)
        g = st[m]
        w = np.where(g["direction"] > 0, g["x_low"], g["x_high"])
        for leg in LEGS:
            k = (g["instrument"] == leg).values
            gg = g[k]
            post.append({
                "leg": leg, "stop_bar_minutes_after_release": off,
                "stop_exits": len(gg),
                "registered_net": round(gg["points"].sum(), 1),
                "delta_at_adverse_extreme": round(float(
                    ((w[k] - gg["close_price"]) * gg["direction"]).sum()), 1)})
    outputs.append(write_csv(pd.DataFrame(post),
                             "a1_forward_stops_near_release.csv"))

    # ------------------------------------------------------------ manifest
    cj = os.path.join(OUT, "a1_checks.json")
    json.dump(checks, open(cj, "w"), indent=1, sort_keys=True, default=str)
    outputs.append(cj)
    inputs = [FIX, FIX_MAN, JOURNAL, CAL, LOCKBOX] + [
        os.path.join(ROOT, "clean_finsa", f"{leg}_1min.csv") for leg in LEGS]
    man = {"built_by": "tools/audit/a1_fills.py",
           "script_sha256": sha(os.path.abspath(__file__)),
           "inputs": {os.path.relpath(p, ROOT): sha(p) for p in inputs},
           "store_last_1m_bar": {leg: str(pd.Timestamp(
               int(store[leg]["t_ns"].iloc[-1]), tz="UTC")) for leg in LEGS},
           "outputs": {os.path.relpath(p, ROOT): sha(p) for p in outputs}}
    json.dump(man, open(os.path.join(OUT, "MANIFEST.json"), "w"), indent=1,
              sort_keys=True)
    print(summ.to_string(index=False))
    print(json.dumps(checks, indent=1, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
