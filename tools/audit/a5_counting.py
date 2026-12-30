"""A5 — Distinct paths and counting (Programme Plan, Stream A).

Recount fixtures per arm family: rows, distinct paths under register
113's key as each reader implements it, distinct fires, distinct
sessions, and how far sibling arms repeat one another. Plus three small
demonstrations of how counts enter the current nulls and floors.

READ-ONLY on the repository: reads reports/trades.csv, lockbox.json and
data/macro_releases.csv directly (never through
backtest.journal_io.open_journal, which records a read in
reports/lab/journal_reads.json). Writes only under review/A_fixtures/A5/.

Run:  venv/bin/python tools/audit/a5_counting.py            (everything)
      venv/bin/python tools/audit/a5_counting.py --no-null  (skip the
          WATCH selection-null demonstrations, the slow steps)
      --deep-seeds N  seeds for the A/B comparison with standard errors
          (default 1000, about ten minutes; 0 skips it)

Deterministic: no clock, no unseeded randomness; outputs are sorted.
"""

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from engine.store_loader import in_lockbox_span, lockbox_boundary, zones  # noqa: E402

TRADES = os.path.join(ROOT, "reports", "trades.csv")
LOCKBOX = os.path.join(ROOT, "lockbox.json")
CALENDAR = os.path.join(ROOT, "data", "macro_releases.csv")
OUT = os.path.join(ROOT, "review", "A_fixtures", "A5")

LEGS = ("uk100fut", "ger40fut", "nas100fut", "us30fut")
WINDOWS = ("backtest", "forward")

# The four arm families the order names. Sources: backtest/trade_layer.py
# (VARIANTS, H1_VARIANTS, SCALP_VARIANTS) and docs/VARIANTS.md.
FAMILIES = {
    "H1": ("R-H1-DELAY3", "R-H1-DELAY10", "R-H1-CONFIRM",
           "R-H1-OWNCURVE", "R-H1-KNIFE"),
    "SCALP": ("R-SCALP-H6", "R-SCALP-H6-REF"),
    "NEXIT": ("R-NEXIT-EARLY", "R-NEXIT-FULL", "R-NEXIT-SENT"),
    "OP2SET": ("R-OP2", "R-BE", "R-ARM15", "R-NOTRAIL"),
}
FAMILY_OF_ARM = {a: f for f, arms in FAMILIES.items() for a in arms}

# The named leg-week of the row-level fixtures (the A0 fixture pack's
# row export uses the same leg-week).
SAMPLE_LEG = "us30fut"
SAMPLE_WEEK = "2026-W50"

MIN_NS = 60_000_000_000
# entry offset in 1M bars past the fire bar, per H1 arm (recipes.py
# entry_offset_bars + the standard next-open entry)
H1_ENTRY_LAG_MIN = {"R-H1-OWNCURVE": 1, "R-H1-KNIFE": 1,
                    "R-H1-DELAY3": 4, "R-H1-DELAY10": 11}
CONFIRM_WINDOW_MIN = 10        # config execution.window, checked below
GAP_TOLERANCE_MIN = 90         # a bar gap between fire and entry


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------ journal

def load_journal():
    """Ex-lockbox journal rows in FILE ORDER with window, UTC date, ISO
    week, and the two path keys the readers use. Strings stay strings:
    the readers build their key from the CSV's own text."""
    df = pd.read_csv(TRADES, comment="#", dtype=str, keep_default_na=False)
    df["file_row"] = np.arange(len(df))
    n_all = len(df)
    full = df[["instrument", "variant", "sentence_id", "open_ts",
               "direction"]].copy()
    uniq = df["open_ts"].unique()
    lb = {u: in_lockbox_span(u) for u in uniq}
    df["in_lockbox"] = df["open_ts"].map(lb)
    n_lock = int(df["in_lockbox"].sum())
    df = df[~df["in_lockbox"]].copy()
    boundary, gl = lockbox_boundary(), zones()["go_live"]
    t = pd.to_datetime(df["open_ts"], utc=True)
    df["window"] = np.where(t < boundary, "backtest",
                            np.where(t >= gl, "forward", "none"))
    assert (df["window"] != "none").all()
    assert set(df["instrument"]) <= set(LEGS), set(df["instrument"])
    df["date"] = df["open_ts"].str[:10]
    iso = t.dt.isocalendar()
    df["week"] = (iso["year"].astype(str) + "-W"
                  + iso["week"].astype(str).str.zfill(2))
    df["open_ns"] = t.dt.as_unit("ns").astype("int64")
    # K1: per_market_watch.journal_rows / row_review.path_key /
    #     vol_regime / open_pause / zone_census_v3 / sealed_read /
    #     fund_stop_census / program_status — open_ts|direction|points
    df["k1"] = df["open_ts"] + "|" + df["direction"] + "|" + df["points"]
    # K2: last_hour_cut.cut — (open_ts, close_ts, direction)
    df["k2"] = df["open_ts"] + "|" + df["close_ts"] + "|" + df["direction"]
    # the fire as the journal can see it: entry minute x direction
    df["entry"] = df["open_ts"] + "|" + df["direction"]
    df["family"] = df["variant"].map(FAMILY_OF_ARM)
    assert df["family"].notna().all(), "a journal variant is in no family"
    return df, {"journal_rows_all_zones": n_all, "lockbox_rows": n_lock,
                "rows_ex_lockbox": len(df)}, full


# ----------------------------------------------- source fires (H1, scalp)

def kept_fires(full, signal, transformed_arms):
    """The sentence's fires AS THE JOURNAL SHOWS THEM: every (leg,
    direction, minute) at which an arm that enters at the next 1M open
    took the sentence — any family, any zone — moved back one minute to
    the fire bar. The arms named in transformed_arms (delayed, confirmed
    or refined entries) are excluded from the anchor set. A fire that no
    next-open arm traded is invisible here; R-NEXIT-EARLY and -FULL take
    every fire any other next-open arm takes, so little can hide.
    -> {leg: {dir: sorted ns array}}"""
    f = full[(full["sentence_id"] == signal)
             & ~full["variant"].isin(transformed_arms)]
    ns = (pd.to_datetime(f["open_ts"], utc=True).dt.as_unit("ns")
          .astype("int64") - MIN_NS)
    out = {}
    for (leg, d), g in ns.groupby([f["instrument"], f["direction"]]):
        out.setdefault(leg, {})[d] = np.array(sorted(set(g.tolist())),
                                              dtype="int64")
    return out


def _latest_at_or_before(arr, ns, tol_min):
    i = int(np.searchsorted(arr, ns, side="right")) - 1
    if i < 0 or ns - arr[i] > tol_min * MIN_NS:
        return None
    return int(arr[i])


def _pick(cands, used):
    """Several kept fires could own this entry: the earliest one this
    arm has not already traded, else the latest."""
    for c in cands:
        if int(c) not in used:
            return int(c)
    return int(cands[-1])


def source_fire_h1(row, fires, used):
    """(source fire ns or None, how) for one H1-family row."""
    arr = fires.get(row["instrument"], {}).get(row["direction"])
    if arr is None or not len(arr):
        return None, "no-fire-stream"
    o = int(row["open_ns"])
    if row["variant"] in H1_ENTRY_LAG_MIN:
        nominal = o - H1_ENTRY_LAG_MIN[row["variant"]] * MIN_NS
        i = int(np.searchsorted(arr, nominal))
        if i < len(arr) and arr[i] == nominal:
            return nominal, "exact"
        s = _latest_at_or_before(arr, nominal, GAP_TOLERANCE_MIN)
        return (s, "bar-gap") if s is not None else (None, "unmatched")
    # R-H1-CONFIRM: entry = next open after the confirming print c;
    # the print lies in (fire, fire + window].
    c = o - MIN_NS
    lo = int(np.searchsorted(arr, c - CONFIRM_WINDOW_MIN * MIN_NS,
                             side="left"))
    hi = int(np.searchsorted(arr, c, side="left"))
    if hi > lo:
        return _pick(arr[lo:hi], used), ("exact" if hi - lo == 1
                                         else "confirm-multi")
    s = _latest_at_or_before(arr, c - MIN_NS, GAP_TOLERANCE_MIN)
    return (s, "bar-gap") if s is not None else (None, "unmatched")


def source_fire_scalp(row, fires, used):
    arr = fires.get(row["instrument"], {}).get(row["direction"])
    if arr is None or not len(arr):
        return None, "no-fire-stream"
    trig = int(row["open_ns"]) - MIN_NS
    if row["variant"] == "R-SCALP-H6":
        i = int(np.searchsorted(arr, trig))
        if i < len(arr) and arr[i] == trig:
            return trig, "exact"
        s = _latest_at_or_before(arr, trig, GAP_TOLERANCE_MIN)
        return (s, "bar-gap") if s is not None else (None, "unmatched")
    # -REF: refined trigger bar in [fire + 1, fire + window] (r2_experiment
    # .refine; fallback = enter at the window's end)
    lo = int(np.searchsorted(arr, trig - CONFIRM_WINDOW_MIN * MIN_NS,
                             side="left"))
    hi = int(np.searchsorted(arr, trig, side="left"))
    if hi > lo:
        return _pick(arr[lo:hi], used), ("exact" if hi - lo == 1
                                         else "refine-multi")
    s = _latest_at_or_before(arr, trig, GAP_TOLERANCE_MIN)
    return (s, "bar-gap") if s is not None else (None, "unmatched")


def attach_source(df, full):
    """source_ns / source_how on H1 and SCALP rows (None elsewhere: in
    the other two families every arm enters at the next open, so the
    entry minute IS the fire)."""
    h1f = kept_fires(full, "S0-H1", ("R-H1-DELAY3", "R-H1-DELAY10",
                                     "R-H1-CONFIRM"))
    scf = kept_fires(full, "S0-H6", ("R-SCALP-H6-REF",))
    src = np.full(len(df), -1, dtype="int64")
    how = np.array([""] * len(df), dtype=object)
    cols = df[["instrument", "direction", "open_ns", "variant",
               "family"]].to_dict("records")
    order = sorted(range(len(cols)), key=lambda i: (cols[i]["open_ns"], i))
    used = {}
    for i in order:
        r = cols[i]
        u = used.setdefault((r["instrument"], r["variant"],
                             r["direction"]), set())
        if r["family"] == "H1":
            s, h = source_fire_h1(r, h1f, u)
        elif r["family"] == "SCALP":
            s, h = source_fire_scalp(r, scf, u)
        else:
            continue
        src[i] = -1 if s is None else s
        how[i] = h
        if s is not None:
            u.add(int(s))
    df["source_ns"] = src
    df["source_how"] = how
    df["source_fire_ts"] = np.where(
        src >= 0, pd.to_datetime(src, utc=True).astype(str), "")
    # the grouping key "one market event": the reconstructed fire where
    # entries are transformed, the entry minute elsewhere
    df["event"] = np.where(
        df["family"].isin(["H1", "SCALP"]),
        np.where(src >= 0, "F|" + df["source_fire_ts"] + "|"
                 + df["direction"], "U|" + df["entry"]),
        "E|" + df["entry"])
    return {"S0-H1": h1f, "S0-H6": scf}


# ------------------------------------------------------------------ recount

def _count(g, keys):
    return int(len(g.drop_duplicates(keys)))


def recount_family(df, fam):
    """One row per leg x window x arm, plus the family pooled (arm =
    FAMILY) and the legs pooled (leg = ALL)."""
    arms = FAMILIES[fam]
    d = df[df["family"] == fam]
    # sibling tests, computed once at family scope within leg
    for col, key in (("n_arms_entry", "entry"), ("n_arms_path", "k1"),
                     ("n_arms_event", "event")):
        d = d.join(d.groupby(["instrument", key])["variant"].nunique()
                   .rename(col), on=["instrument", key])
    out = []
    for leg in LEGS + ("ALL",):
        dl = d if leg == "ALL" else d[d["instrument"] == leg]
        for w in WINDOWS:
            dw = dl[dl["window"] == w]
            per_arm = []
            for arm in arms:
                g = dw[dw["variant"] == arm]
                rec = {
                    "family": fam, "leg": leg, "window": w, "arm": arm,
                    "rows": len(g),
                    # readers' scope: within arm x leg (session and slot
                    # are functions of leg and open_ts, so the finer
                    # cells of the WATCH page sum to the same count)
                    "paths_k1": _count(g, ["instrument", "k1"]),
                    "paths_k2": _count(g, ["instrument", "k2"]),
                    "paths_k1_family_scope": _count(g, ["instrument", "k1"]),
                    "entries": _count(g, ["instrument", "entry"]),
                    "events": _count(g, ["instrument", "event"]),
                    "sessions": _count(g, ["instrument", "date"]),
                    "weeks": _count(g, ["week"]),
                    "rows_sibling_same_entry": int((g["n_arms_entry"] > 1).sum()),
                    "rows_sibling_same_path": int((g["n_arms_path"] > 1).sum()),
                    "rows_sibling_same_event": int((g["n_arms_event"] > 1).sum()),
                }
                per_arm.append(rec)
                out.append(rec)
            out.append({
                "family": fam, "leg": leg, "window": w, "arm": "FAMILY",
                "rows": len(dw),
                # what the readers produce when the family's cells are
                # added up: each arm dedups on its own
                "paths_k1": sum(r["paths_k1"] for r in per_arm),
                "paths_k2": sum(r["paths_k2"] for r in per_arm),
                # the same key with the scope widened to the family
                "paths_k1_family_scope": _count(dw, ["instrument", "k1"]),
                "entries": _count(dw, ["instrument", "entry"]),
                "events": _count(dw, ["instrument", "event"]),
                "sessions": _count(dw, ["instrument", "date"]),
                "weeks": _count(dw, ["week"]),
                "rows_sibling_same_entry": int((dw["n_arms_entry"] > 1).sum()),
                "rows_sibling_same_path": int((dw["n_arms_path"] > 1).sum()),
                "rows_sibling_same_event": int((dw["n_arms_event"] > 1).sum()),
            })
    for r in out:
        n = r["rows"]
        r["dup_rows_within_arm"] = r["rows"] - r["paths_k1"]
        r["share_dup_within_arm"] = round(r["dup_rows_within_arm"] / n, 4) if n else ""
        for k in ("same_entry", "same_path", "same_event"):
            r[f"share_sibling_{k}"] = (
                round(r[f"rows_sibling_{k}"] / n, 4) if n else "")
        r["rows_per_session"] = round(n / r["sessions"], 2) if r["sessions"] else ""
        r["rows_per_event"] = round(n / r["events"], 2) if r["events"] else ""
    return out, d


def pairwise(d, fam):
    """Arm A's rows that have the identical path (K1) / the same entry /
    the same event in arm B, per window, legs pooled."""
    out = []
    arms = FAMILIES[fam]
    for w in WINDOWS:
        dw = d[d["window"] == w]
        sets = {a: {k: set(zip(g["instrument"], g[k]))
                    for k in ("k1", "entry", "event")}
                for a, g in ((a, dw[dw["variant"] == a]) for a in arms)}
        for a in arms:
            ga = dw[dw["variant"] == a]
            for b in arms:
                if a == b:
                    continue
                rec = {"family": fam, "window": w, "arm_a": a, "arm_b": b,
                       "rows_a": len(ga)}
                for k, nm in (("k1", "identical_path"), ("entry", "same_entry"),
                              ("event", "same_event")):
                    n = sum(1 for x in zip(ga["instrument"], ga[k])
                            if x in sets[b][k])
                    rec[f"rows_a_{nm}_in_b"] = n
                    rec[f"share_{nm}"] = round(n / len(ga), 4) if len(ga) else ""
                out.append(rec)
    return out, ["family", "window", "arm_a", "arm_b", "rows_a",
                 "rows_a_identical_path_in_b", "share_identical_path",
                 "rows_a_same_entry_in_b", "share_same_entry",
                 "rows_a_same_event_in_b", "share_same_event"]


RECOUNT_COLS = [
    "family", "leg", "window", "arm", "rows", "paths_k1", "paths_k2",
    "paths_k1_family_scope", "entries", "events", "sessions", "weeks",
    "dup_rows_within_arm", "share_dup_within_arm",
    "rows_sibling_same_entry", "share_sibling_same_entry",
    "rows_sibling_same_path", "share_sibling_same_path",
    "rows_sibling_same_event", "share_sibling_same_event",
    "rows_per_session", "rows_per_event"]


def write_csv(path, rows, cols):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore",
                           lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def leg_week_rows(d, fam):
    """The named leg-week, row level: which rows collapse under the rule
    as implemented (within arm), and which repeat a sibling arm."""
    g = d[(d["instrument"] == SAMPLE_LEG) & (d["week"] == SAMPLE_WEEK)].copy()
    g = g.sort_values("file_row")
    # per_market_watch.distinct_paths keeps the FIRST occurrence in
    # reader order = file order, within the cell (arm x leg x window ...)
    g["k1_rank_in_arm"] = g.groupby(["variant", "k1"]).cumcount()
    g["k1_group_size_in_arm"] = g.groupby(["variant", "k1"])["k1"].transform("size")
    g["collapses_under_113"] = np.where(g["k1_rank_in_arm"] > 0, "COLLAPSED", "kept")
    g["k2_rank_in_arm"] = g.groupby(["variant", "k2"]).cumcount()
    g["collapses_under_k2"] = np.where(g["k2_rank_in_arm"] > 0, "COLLAPSED", "kept")
    g["k1_rank_in_family"] = g.groupby("k1").cumcount()
    g["would_collapse_family_scope"] = np.where(
        g["k1_rank_in_family"] > 0, "COLLAPSED", "kept")
    g["sibling_arms_same_entry"] = g["n_arms_entry"] - 1
    g["sibling_arms_same_path"] = g["n_arms_path"] - 1
    g["sibling_arms_same_event"] = g["n_arms_event"] - 1
    g = g.sort_values(["open_ts", "direction", "variant", "file_row"])
    cols = ["file_row", "instrument", "window", "week", "variant",
            "sentence_id", "open_ts", "direction", "close_ts", "points",
            "exit_reason", "session", "k1", "k1_group_size_in_arm",
            "collapses_under_113", "collapses_under_k2",
            "would_collapse_family_scope", "sibling_arms_same_entry",
            "sibling_arms_same_path", "source_fire_ts", "source_how",
            "sibling_arms_same_event"]
    return g[cols].to_dict("records"), cols


# -------------------------------------------- H1: "ten fires x five arms"

def h1_matrix(d, df, fires, leg, week):
    """One row per kept S0-H1 fire of the leg-week; one column block per
    arm: the arm's row on that fire, or why there is none as far as the
    journal shows it."""
    arms = FAMILIES["H1"]
    g = d[(d["instrument"] == leg)]
    allarms = df[(df["instrument"] == leg) & (df["sentence_id"] == "S0-H1")
                 & ~df["variant"].isin(("R-H1-DELAY3", "R-H1-DELAY10",
                                        "R-H1-CONFIRM"))]
    rows = []
    kept = []
    for dr, arr in sorted(fires.get(leg, {}).items()):
        for ns in arr:
            ts = pd.Timestamp(int(ns), tz="UTC")
            wk = "%d-W%02d" % ts.isocalendar()[:2]
            if wk == week:
                kept.append((int(ns), dr))
    in_week_src = set()
    for ns, dr in sorted(kept):
        rec = {"leg": leg, "week": week,
               "fire_ts": str(pd.Timestamp(ns, tz="UTC")), "direction": dr}
        n = 0
        for arm in arms:
            m = g[(g["variant"] == arm) & (g["source_ns"] == ns)
                  & (g["direction"] == dr)]
            if len(m):
                r = m.iloc[0]
                n += 1
                rec[arm] = (f"{r['open_ts'][11:16]} {r['points']} "
                            f"{r['exit_reason']}")
                in_week_src.add((ns, dr))
            else:
                rec[arm] = ""
        rec["arms_trading_this_fire"] = n
        rec["next_open_arms_any_family"] = int(len(set(
            allarms[(allarms["open_ns"] == ns + MIN_NS)
                    & (allarms["direction"] == dr)]["variant"])))
        pts = {m_ for arm in arms for m_ in
               g[(g["variant"] == arm) & (g["source_ns"] == ns)
                 & (g["direction"] == dr)]["points"].tolist()}
        rec["distinct_points_values"] = len(pts)
        rows.append(rec)
    # rows of the week whose source fire could not be placed on a kept
    # fire of the week (a fire late in the previous week, or unmatched)
    wk_rows = g[g["week"] == week]
    stray = wk_rows[~wk_rows.apply(
        lambda r: (int(r["source_ns"]), r["direction"]) in set(kept), axis=1)]
    cols = ["leg", "week", "fire_ts", "direction"] + list(arms) + [
        "arms_trading_this_fire", "distinct_points_values",
        "next_open_arms_any_family"]
    return rows, cols, len(wk_rows), len(stray)


def h1_structure(d):
    """How many of the five arms trade each reconstructed fire, per leg
    x window — the 'ten fires x five managements' picture in numbers."""
    out = []
    for leg in LEGS + ("ALL",):
        dl = d if leg == "ALL" else d[d["instrument"] == leg]
        for w in WINDOWS:
            dw = dl[(dl["window"] == w) & (dl["source_ns"] >= 0)]
            per = dw.groupby(["instrument", "event"])["variant"].nunique()
            rec = {"leg": leg, "window": w, "rows": len(dl[dl["window"] == w]),
                   "rows_with_source_fire": len(dw),
                   "source_fires_traded": int(len(per))}
            for k in range(1, 6):
                rec[f"fires_traded_by_{k}_arms"] = int((per == k).sum())
            rec["mean_arms_per_fire"] = (round(float(per.mean()), 3)
                                         if len(per) else "")
            rec["sessions"] = _count(dl[dl["window"] == w],
                                     ["instrument", "date"])
            out.append(rec)
    cols = ["leg", "window", "rows", "rows_with_source_fire",
            "source_fires_traded"] + [f"fires_traded_by_{k}_arms"
                                      for k in range(1, 6)] + [
        "mean_arms_per_fire", "sessions"]
    return out, cols


def sentence_all_arms(df, sentence):
    """The alternative reading: every journal arm that trades the
    sentence's fires, not only the family named after it."""
    d = df[df["sentence_id"] == sentence]
    out = []
    for w in WINDOWS:
        dw = d[d["window"] == w]
        for arm in sorted(dw["variant"].unique()):
            g = dw[dw["variant"] == arm]
            out.append({"sentence": sentence, "window": w, "arm": arm,
                        "family": FAMILY_OF_ARM[arm], "rows": len(g),
                        "entries": _count(g, ["instrument", "entry"]),
                        "sessions": _count(g, ["instrument", "date"])})
        out.append({"sentence": sentence, "window": w, "arm": "ALL-ARMS",
                    "family": "", "rows": len(dw),
                    "entries": _count(dw, ["instrument", "entry"]),
                    "sessions": _count(dw, ["instrument", "date"])})
    return out, ["sentence", "window", "arm", "family", "rows", "entries",
                 "sessions"]


# --------------------------------------------------- null-site inventory

def null_sites():
    """Every RandomState call under backtest/ with its enclosing def —
    the inventory the report's null table is keyed on."""
    out = []
    bdir = os.path.join(ROOT, "backtest")
    for fn in sorted(os.listdir(bdir)):
        if not fn.endswith(".py"):
            continue
        # the committed text, not the working tree: other work may be
        # editing backtest/ while this runs
        got = subprocess.run(["git", "show", f"HEAD:backtest/{fn}"],
                             cwd=ROOT, capture_output=True, text=True)
        if got.returncode != 0:
            continue                     # untracked file
        lines = got.stdout.split("\n")
        cur = ""
        for i, ln in enumerate(lines, 1):
            s = ln.lstrip()
            if ln.startswith("def "):
                cur = s[4:].split("(")[0]
            if "RandomState(" in ln and not s.startswith("#") \
                    and "numpy RandomState" not in ln:
                out.append({"module": "backtest/" + fn, "line": i,
                            "function": cur, "code": s.strip()})
    return out, ["module", "line", "function", "code"]


# ------------------------------- demonstration 1: the WATCH selection null

def watch_rows(df):
    """per_market_watch.journal_rows(), rebuilt without the recording
    door: same fields, same order (file order)."""
    from backtest.event_clock import load_calendar, tag_row
    from backtest.per_market_watch import slot_of
    rel, span = load_calendar()
    cache = {}
    out = []
    for r in df.sort_values("file_row")[
            ["instrument", "variant", "session", "window", "open_ts",
             "direction", "points", "week", "close_ts", "exit_reason",
             "sentence_id"]].to_dict("records"):
        ck = (r["instrument"], r["open_ts"])
        if ck not in cache:
            cache[ck] = tag_row(r, rel, span)[0]
        tags = cache[ck]
        out.append({"instrument": r["instrument"], "variant": r["variant"],
                    "session": r["session"], "window": r["window"],
                    "slot": slot_of(tags), "pts": float(r["points"]),
                    "week": r["week"],
                    "path": f"{r['open_ts']}|{r['direction']}|{r['points']}",
                    "_tags": tags, "_reason": r["exit_reason"],
                    "_open_ts": r["open_ts"], "_close_ts": r["close_ts"]})
    return out


def demo_watch_null(wrows):
    """The WATCH page's selection null (per_market_watch.selection_null,
    the production function, called unchanged) on two inputs per market:
      A  the journal rows, as the page calls it;
      B  the same rows with every co-fired group (same cell, same path
         key) collapsed to its first row BEFORE the permutation, so a
         group travels as one unit.
    Also: how often a co-fired group is split across fake cells under A.
    """
    from backtest import per_market_watch as pmw
    by = {}
    for r in wrows:
        by.setdefault((r["instrument"], r["window"]), []).append(r)
    published = {}
    pj = os.path.join(ROOT, "reports", "scoreboard", "per_market_watch.json")
    if os.path.exists(pj):
        published = json.load(open(pj)).get("markets", {})
    out, cells_out = [], []
    for key in sorted(by):
        rows = by[key]
        lab = lambda r: (r["variant"], r["session"], r["slot"])  # noqa: E731
        seen, units = set(), []
        for r in rows:
            k = (lab(r), r["path"])
            if k in seen:
                continue
            seen.add(k)
            units.append(r)
        field = {}
        for r in rows:
            field.setdefault(lab(r), []).append(r)
        obs = {c: pmw.cell_stats(v) for c, v in field.items()}
        meas = {c: s for c, s in obs.items()
                if s["n_distinct"] >= pmw.MIN_CELL_N}
        a_wr, a_md = pmw.selection_null(rows)
        b_wr, b_md = pmw.selection_null(units)
        # split diagnostics under A, first 10 seeds, same permutation
        labels = [lab(r) for r in rows]
        grp = {}
        for i, r in enumerate(rows):
            grp.setdefault((lab(r), r["path"]), []).append(i)
        multi = [ix for ix in grp.values() if len(ix) > 1]
        split, fake_distinct, fake_rankable = [], [], []
        for seed in pmw.NULL_SEEDS[:10]:
            perm = np.random.RandomState(seed).permutation(len(labels))
            newlab = [None] * len(rows)
            cells = {}
            for i, j in enumerate(perm):
                newlab[i] = labels[j]
                cells.setdefault(labels[j], set()).add(rows[i]["path"])
            split.append(sum(1 for ix in multi
                             if len({newlab[i] for i in ix}) > 1))
            fake_distinct.append(sum(len(v) for v in cells.values()))
            fake_rankable.append(sum(1 for v in cells.values()
                                     if len(v) >= pmw.MIN_CELL_N))
        pa_w, pa_m = pmw.null_p95(a_wr), pmw.null_p95(a_md)
        pb_w, pb_m = pmw.null_p95(b_wr), pmw.null_p95(b_md)
        pub = published.get("|".join(key), {})
        rec = {
            "leg": key[0], "window": key[1], "rows": len(rows),
            "units_distinct": len(units),
            "cofired_groups": len(multi),
            "rows_in_cofired_groups": sum(len(ix) for ix in multi),
            "groups_split_mean_10seeds": round(float(np.mean(split)), 1),
            "share_groups_split": (round(float(np.mean(split)) / len(multi), 4)
                                   if multi else ""),
            "observed_field_distinct": sum(s["n_distinct"] for s in obs.values()),
            "fake_field_distinct_A_mean": round(float(np.mean(fake_distinct)), 1),
            "observed_measurable_cells": len(meas),
            "fake_measurable_cells_A_mean": round(float(np.mean(fake_rankable)), 1),
            "A_best_win_p95": round(pa_w, 4), "B_best_win_p95": round(pb_w, 4),
            "A_best_win_mean": round(float(np.nanmean(a_wr)), 4),
            "B_best_win_mean": round(float(np.nanmean(b_wr)), 4),
            "A_best_median_p95": round(pa_m, 3), "B_best_median_p95": round(pb_m, 3),
            "A_best_median_mean": round(float(np.nanmean(a_md)), 3),
            "B_best_median_mean": round(float(np.nanmean(b_md)), 3),
            "A_best_win_sd": round(float(np.nanstd(a_wr)), 4),
            "B_best_win_sd": round(float(np.nanstd(b_wr)), 4),
            "A_best_median_sd": round(float(np.nanstd(a_md)), 3),
            "B_best_median_sd": round(float(np.nanstd(b_md)), 3),
            "published_best_win_p95": pub.get("null_best_win_p95", ""),
            "published_best_median_p95": pub.get("null_best_median_p95", ""),
            "cells_beat_win_A": sum(1 for s in meas.values() if s["win_rate"] > pa_w),
            "cells_beat_win_B": sum(1 for s in meas.values() if s["win_rate"] > pb_w),
            "cells_beat_median_A": sum(1 for s in meas.values() if s["median"] > pa_m),
            "cells_beat_median_B": sum(1 for s in meas.values() if s["median"] > pb_m),
            "published_cells_beat_win": (sum(
                c["beats_field_null_win"] for c in pub["cells"]) if pub else ""),
            "published_cells_beat_median": (sum(
                c["beats_field_null_median"] for c in pub["cells"]) if pub else ""),
        }
        out.append(rec)
        for c, s in sorted(meas.items()):
            fa = (s["win_rate"] > pa_w, s["median"] > pa_m)
            fb = (s["win_rate"] > pb_w, s["median"] > pb_m)
            if fa != fb:
                cells_out.append({
                    "leg": key[0], "window": key[1], "variant": c[0],
                    "session": c[1], "slot": c[2], "n": s["n"],
                    "n_distinct": s["n_distinct"], "win_rate": s["win_rate"],
                    "median": s["median"],
                    "beats_win_A": fa[0], "beats_win_B": fb[0],
                    "beats_median_A": fa[1], "beats_median_B": fb[1]})
    return out, list(out[0].keys()), cells_out, [
        "leg", "window", "variant", "session", "slot", "n", "n_distinct",
        "win_rate", "median", "beats_win_A", "beats_win_B",
        "beats_median_A", "beats_median_B"]


def demo_watch_null_deep(wrows, n_seeds):
    """The same A / B comparison at n_seeds seeds (the page runs 100),
    with a bootstrap standard error on each p95, so a difference between
    the two constructions can be told from the null's own Monte-Carlo
    error. pmw.NULL_SEEDS is replaced IN THIS PROCESS ONLY."""
    from backtest import per_market_watch as pmw
    keep = pmw.NULL_SEEDS
    pmw.NULL_SEEDS = tuple(range(n_seeds))
    by = {}
    for r in wrows:
        by.setdefault((r["instrument"], r["window"]), []).append(r)

    def p95_se(x):
        x = x[~np.isnan(x)]
        rs = np.random.RandomState(0)
        b = [np.percentile(x[rs.randint(0, len(x), len(x))], 95)
             for _ in range(500)]
        return float(np.percentile(x, 95)), float(np.std(b))
    out = []
    try:
        for key in sorted(by):
            rows = by[key]
            seen, units = set(), []
            for r in rows:
                k = (r["variant"], r["session"], r["slot"], r["path"])
                if k not in seen:
                    seen.add(k)
                    units.append(r)
            a_wr, a_md = pmw.selection_null(rows)
            b_wr, b_md = pmw.selection_null(units)
            rec = {"leg": key[0], "window": key[1], "seeds": n_seeds,
                   "rows": len(rows), "units_distinct": len(units)}
            for nm, a, b in (("win", a_wr, b_wr), ("median", a_md, b_md)):
                pa, sa = p95_se(a)
                pb, sb = p95_se(b)
                rec.update({
                    f"A_{nm}_mean": round(float(np.nanmean(a)), 4),
                    f"B_{nm}_mean": round(float(np.nanmean(b)), 4),
                    f"A_{nm}_sd": round(float(np.nanstd(a)), 4),
                    f"B_{nm}_sd": round(float(np.nanstd(b)), 4),
                    f"A_{nm}_p95": round(pa, 4), f"A_{nm}_p95_se": round(sa, 4),
                    f"B_{nm}_p95": round(pb, 4), f"B_{nm}_p95_se": round(sb, 4),
                    f"{nm}_p95_B_minus_A": round(pb - pa, 4),
                    f"{nm}_p95_diff_in_se": (round((pb - pa) / float(
                        np.hypot(sa, sb)), 2) if np.hypot(sa, sb) else ""),
                    f"A_{nm}_p95_first100": round(float(np.nanpercentile(
                        a[:100], 95)), 4),
                    # how far the page's own 100-seed p95 can move: the
                    # spread of the p95 across ten disjoint 100-seed blocks
                    f"A_{nm}_p95_block_min": round(float(min(
                        np.nanpercentile(a[i:i + 100], 95)
                        for i in range(0, n_seeds - 99, 100))), 4),
                    f"A_{nm}_p95_block_max": round(float(max(
                        np.nanpercentile(a[i:i + 100], 95)
                        for i in range(0, n_seeds - 99, 100))), 4)})
            out.append(rec)
    finally:
        pmw.NULL_SEEDS = keep
    return out, list(out[0].keys())


# ------- demonstration 2b: the event-clock luck budget, rows vs distinct

def demo_event_clock_luck(wrows):
    """event_clock.cells / luck / candidates (the production functions,
    unchanged) on (A) the journal rows as the page reads them and (B)
    the same rows with co-fired duplicates (same leg, arm, path key)
    removed first. A reproduces the page's luck budget if the journal
    and calendar are the ones it was emitted on."""
    from backtest import event_clock as ec
    rel, span = ec.load_calendar()

    def build(rows):
        rr, tt = [], []
        for r in rows:
            rr.append({"instrument": r["instrument"], "variant": r["variant"],
                       "open_ts": r["_open_ts"], "close_ts": r["_close_ts"],
                       "window": r["window"], "pts": r["pts"],
                       "reason": r["_reason"]})
            t = dict(r["_tags"])
            t["held:high"] = ec.spans_high(r["_open_ts"], r["_close_ts"],
                                           rel, span)
            tt.append(t)
        return rr, tt

    seen, ded = set(), []
    for r in wrows:
        k = (r["instrument"], r["variant"], r["path"])
        if k not in seen:
            seen.add(k)
            ded.append(r)
    out = {}
    cellrows = []
    res_by = {}
    for name, rows in (("A_rows", wrows), ("B_distinct", ded)):
        rr, tt = build(rows)
        res = ec.cells(rr, tt)
        budget = ec.luck(rr, tt, res)
        cand = ec.candidates(res)
        grades = {}
        for v in cand.values():
            grades[v["grade"]] = grades.get(v["grade"], 0) + 1
        out[name] = {
            "rows": len(rr), "luck_budget": budget,
            "cells_clearing": sum(1 for v in res.values()
                                  if v.get("clears")),
            "cells_clearing_forward": sum(
                1 for k, v in res.items() if v.get("clears")
                and k[2] == "forward"),
            "candidate_grades": dict(sorted(grades.items())),
            "candidates": sorted(k for k, v in cand.items()
                                 if v["grade"] == "candidate"),
            "glints": sorted(k for k, v in cand.items()
                             if v["grade"] == "glint")}
        res_by[name] = res
    pj = os.path.join(ROOT, "reports", "scoreboard", "event_clock.json")
    if os.path.exists(pj):
        j = json.load(open(pj))
        out["published"] = {
            "luck_budget": j.get("luck_budget"),
            "journal_rows_ex_lockbox": j.get("journal_rows_ex_lockbox"),
            "cells_clearing": sum(1 for v in j.get("cells", {}).values()
                                  if v.get("clears")),
            "candidates": sorted(k for k, v in j.get("candidates", {}).items()
                                 if v["grade"] == "candidate"),
            "glints": sorted(k for k, v in j.get("candidates", {}).items()
                             if v["grade"] == "glint")}
    for k in sorted(set(res_by["A_rows"]) | set(res_by["B_distinct"])):
        a = res_by["A_rows"].get(k, {})
        b = res_by["B_distinct"].get(k, {})
        if bool(a.get("clears")) != bool(b.get("clears")):
            cellrows.append({
                "leg": k[0], "variant": k[1], "window": k[2], "tag": k[3],
                "A_in_n": a.get("in", {}).get("n"),
                "A_out_n": a.get("out", {}).get("n"),
                "A_gap_pp": a.get("hit_gap_pp"),
                "A_null_p95_pp": a.get("null_p95_pp"),
                "A_clears": bool(a.get("clears")),
                "B_in_n": b.get("in", {}).get("n"),
                "B_out_n": b.get("out", {}).get("n"),
                "B_gap_pp": b.get("hit_gap_pp"),
                "B_null_p95_pp": b.get("null_p95_pp"),
                "B_clears": bool(b.get("clears"))})
    out["cells_whose_clear_flips"] = len(cellrows)
    out["flips_with_identical_rows_in_A_and_B"] = sum(
        1 for c in cellrows if c["A_in_n"] == c["B_in_n"]
        and c["A_out_n"] == c["B_out_n"])
    out["measurable_on_rows_only"] = [
        {"cell": "|".join(k), "in_rows": a["in"]["n"],
         "out_rows": a["out"]["n"],
         "in_distinct": res_by["B_distinct"].get(k, {}).get("in", {}).get("n"),
         "out_distinct": res_by["B_distinct"].get(k, {}).get("out", {}).get("n"),
         "gap_pp_rows": a["hit_gap_pp"], "clears_on_page": bool(a.get("clears"))}
        for k, a in sorted(res_by["A_rows"].items())
        if a["measurable"]
        and not res_by["B_distinct"].get(k, {}).get("measurable")]
    return out, cellrows, ["leg", "variant", "window", "tag", "A_in_n",
                           "A_out_n", "A_gap_pp", "A_null_p95_pp",
                           "A_clears", "B_in_n", "B_out_n", "B_gap_pp",
                           "B_null_p95_pp", "B_clears"]


# --- demonstration 2c: one null, duplicates split vs travelling together

def demo_split_width(wrows, draws=2000):
    """The cleanest test of what splitting does to a null's width. Per
    event-clock cell (leg, arm, window, tag), the SAME statistic (the
    in-minus-out hit-rate gap on rows, as event_clock computes it) under
    two label permutations with the same number of draws:
      SPLIT     in/out labels permuted over ROWS (event_clock.luck's
                construction): co-fired duplicates get independent labels;
      TOGETHER  labels permuted over distinct paths; every row of a
                co-fired group carries its group's label.
    Own random stream (numpy Generator, seeded per cell), so the two
    columns differ only in the construction. Design-effect prediction
    for the in-side mean: sd ratio = sqrt(sum w^2 / sum w), w = rows per
    path."""
    from backtest.event_clock import (MIN_SIDE_N, REACH_REASONS,
                                      SCALP_ARMS, SPLIT_MIN_PP)
    cells = {}
    for r in wrows:
        hit = (r["_reason"] in REACH_REASONS if r["variant"] in SCALP_ARMS
               else r["pts"] > 0)
        for tag, val in r["_tags"].items():
            if val is None:
                continue
            cells.setdefault((r["instrument"], r["variant"], r["window"],
                              tag), []).append((r["path"], bool(val), hit))
    out = []
    for ci, key in enumerate(sorted(cells)):
        rows = cells[key]
        n = len(rows)
        lab = np.array([x[1] for x in rows])
        h = np.array([x[2] for x in rows], dtype=float)
        n_in = int(lab.sum())
        if n_in < MIN_SIDE_N or n - n_in < MIN_SIDE_N:
            continue
        ids = {}
        pid = np.array([ids.setdefault(x[0], len(ids)) for x in rows])
        m = len(ids)
        w = np.bincount(pid, minlength=m).astype(float)
        wh = np.bincount(pid, weights=h, minlength=m)
        in_paths = int(len(set(pid[lab])))
        tot_h = float(h.sum())
        obs = 100 * (h[lab].mean() - h[~lab].mean())
        rg = np.random.Generator(np.random.PCG64(770000 + ci))
        a = np.empty(draws)
        c = np.empty(draws)
        for k in range(draws):
            sel = rg.choice(n, n_in, replace=False, shuffle=False)
            hi = h[sel].sum()
            a[k] = 100 * (hi / n_in - (tot_h - hi) / (n - n_in))
            sp = rg.choice(m, in_paths, replace=False, shuffle=False)
            ni, hi = w[sp].sum(), wh[sp].sum()
            c[k] = (100 * (hi / ni - (tot_h - hi) / (n - ni))
                    if 0 < ni < n else 0.0)
        pa = float(np.percentile(np.abs(a), 95))
        pc = float(np.percentile(np.abs(c), 95))
        out.append({
            "leg": key[0], "variant": key[1], "window": key[2],
            "tag": key[3], "family": FAMILY_OF_ARM[key[1]],
            "rows": n, "paths": m, "in_rows": n_in, "in_paths": in_paths,
            "dup_share": round(1 - m / n, 4),
            "predicted_sd_ratio": round(float(np.sqrt((w ** 2).sum()
                                                      / w.sum())), 4),
            "gap_pp": round(float(obs), 2),
            "split_sd": round(float(a.std()), 3),
            "together_sd": round(float(c.std()), 3),
            "sd_ratio": round(float(c.std() / a.std()), 4) if a.std() else "",
            "split_p95_abs": round(pa, 2), "together_p95_abs": round(pc, 2),
            "p95_ratio": round(pc / pa, 4) if pa else "",
            "clears_split": bool(abs(obs) >= SPLIT_MIN_PP and abs(obs) > pa),
            "clears_together": bool(abs(obs) >= SPLIT_MIN_PP
                                    and abs(obs) > pc)})
    by = {}
    for r in out:
        b = by.setdefault(r["family"], [])
        b.append(r)
    summ = {"draws": draws, "cells": len(out), "by_family": {}}
    for fam, rr in sorted(by.items()):
        summ["by_family"][fam] = {
            "cells": len(rr),
            "median_dup_share": round(float(np.median(
                [r["dup_share"] for r in rr])), 4),
            "median_sd_ratio_together_over_split": round(float(np.median(
                [r["sd_ratio"] for r in rr])), 4),
            "median_predicted_sd_ratio": round(float(np.median(
                [r["predicted_sd_ratio"] for r in rr])), 4),
            "median_p95_ratio": round(float(np.median(
                [r["p95_ratio"] for r in rr])), 4),
            "clears_split": sum(r["clears_split"] for r in rr),
            "clears_together": sum(r["clears_together"] for r in rr),
            "clear_under_split_only": sum(
                r["clears_split"] and not r["clears_together"] for r in rr),
            "clear_under_together_only": sum(
                r["clears_together"] and not r["clears_split"] for r in rr)}
    return out, list(out[0].keys()), summ


# ---------------- demonstration 2: the event-clock floor counts raw rows

def demo_event_clock_floor(wrows):
    """event_clock.cells() counts rows; its measurability floor is
    MIN_SIDE_N rows each side. Recount each (leg, variant, window, tag)
    cell's sides on distinct paths (K1) and list cells that pass the
    floor on rows but not on distinct paths, and the hit-rate gap both
    ways."""
    from backtest.event_clock import (MIN_SIDE_N, REACH_REASONS,
                                      SCALP_ARMS, SPLIT_MIN_PP)
    cells = {}
    for r in wrows:
        hit = (r["_reason"] in REACH_REASONS if r["variant"] in SCALP_ARMS
               else r["pts"] > 0)
        for tag, val in r["_tags"].items():
            if val is None:
                continue
            c = cells.setdefault((r["instrument"], r["variant"],
                                  r["window"], tag), {"in": [], "out": []})
            c["in" if val else "out"].append((r["path"], hit))
    out = []
    for key in sorted(cells):
        c = cells[key]
        rec = {"leg": key[0], "variant": key[1], "window": key[2],
               "tag": key[3], "family": FAMILY_OF_ARM[key[1]]}
        for side in ("in", "out"):
            rows = c[side]
            ded = list(dict(rows).items())      # one hit value per path
            rec[f"{side}_rows"] = len(rows)
            rec[f"{side}_distinct"] = len(ded)
            rec[f"{side}_hit_rows"] = (round(float(np.mean(
                [h for _p, h in rows])), 4) if rows else "")
            rec[f"{side}_hit_distinct"] = (round(float(np.mean(
                [h for _p, h in ded])), 4) if ded else "")
        rec["measurable_on_rows"] = (rec["in_rows"] >= MIN_SIDE_N
                                     and rec["out_rows"] >= MIN_SIDE_N)
        rec["measurable_on_distinct"] = (rec["in_distinct"] >= MIN_SIDE_N
                                         and rec["out_distinct"] >= MIN_SIDE_N)
        if rec["measurable_on_rows"]:
            rec["gap_pp_rows"] = round(100 * (rec["in_hit_rows"]
                                              - rec["out_hit_rows"]), 1)
        else:
            rec["gap_pp_rows"] = ""
        if rec["measurable_on_distinct"]:
            rec["gap_pp_distinct"] = round(100 * (rec["in_hit_distinct"]
                                                  - rec["out_hit_distinct"]), 1)
        else:
            rec["gap_pp_distinct"] = ""
        rec["qualifies_on_rows"] = (rec["gap_pp_rows"] != ""
                                    and abs(rec["gap_pp_rows"]) >= SPLIT_MIN_PP)
        rec["qualifies_on_distinct"] = (
            rec["gap_pp_distinct"] != ""
            and abs(rec["gap_pp_distinct"]) >= SPLIT_MIN_PP)
        out.append(rec)
    cols = list(out[0].keys())
    summ = {
        "cells": len(out),
        "measurable_on_rows": sum(r["measurable_on_rows"] for r in out),
        "measurable_on_distinct": sum(r["measurable_on_distinct"] for r in out),
        "pass_floor_on_rows_only": sum(
            r["measurable_on_rows"] and not r["measurable_on_distinct"]
            for r in out),
        "qualify_10pp_on_rows": sum(r["qualifies_on_rows"] for r in out),
        "qualify_10pp_on_distinct": sum(r["qualifies_on_distinct"] for r in out),
        "qualify_on_rows_not_on_distinct": sum(
            r["qualifies_on_rows"] and not r["qualifies_on_distinct"]
            for r in out),
        "qualify_on_distinct_not_on_rows": sum(
            r["qualifies_on_distinct"] and not r["qualifies_on_rows"]
            for r in out),
        "min_side_n": MIN_SIDE_N, "split_min_pp": SPLIT_MIN_PP}
    return out, cols, summ


# ------- demonstration 3: zone census v3 — the null's floor reads raw n

def demo_zone_v3_floor():
    """zone_census_v3.journal_null admits a fake cell at s['n'] >=
    MIN_CELL_N (raw rows); the observed cell is admitted at n_distinct
    >= MIN_CELL_N. Planted rows: one variant, 12 in-zone rows that are 6
    paths twice. Observed: not measurable. Null: rankable every seed."""
    try:
        from backtest import zone_census_v3 as z
    except Exception as e:                       # pragma: no cover
        return {"ran": False, "error": repr(e)}
    rows2 = []
    for i in range(6):                   # equal wins: not tail-carried
        for _dup in range(2):
            rows2.append({"variant": "R-X", "pts": 1.0,
                          "week": "2026-W40", "st": "in",
                          "path": f"2026-10-01 10:0{i}:00+00:00|1|1.0"})
    md2, wr2 = z.journal_null(rows2, ["in"] * 12)
    s2 = z.cell_stats(rows2)
    return {"ran": True, "MIN_CELL_N": z.MIN_CELL_N,
            "plant": "12 in-zone rows = 6 distinct paths, each twice",
            "observed_cell": {"n": s2["n"], "n_distinct": s2["n_distinct"],
                              "admitted_by_observed_test (n_distinct >= MIN_CELL_N)":
                                  bool(s2["n_distinct"] >= z.MIN_CELL_N)},
            "null_seeds": int(len(md2)),
            "null_seeds_with_a_rankable_cell (n >= MIN_CELL_N)":
                int((~np.isnan(md2)).sum()),
            "null_best_median_values": sorted({float(x) for x in md2
                                               if not np.isnan(x)}),
            "source_lines": {
                "null": "backtest/zone_census_v3.py journal_null: "
                        "`ok = [s for s in ok if s[\"n\"] >= MIN_CELL_N and "
                        "not s[\"tail_carried\"]]`",
                "observed": "backtest/zone_census_v3.py run_instrument: "
                            "`if st == \"in\" and s[\"n_distinct\"] >= "
                            "MIN_CELL_N:`"}}


# -------- demonstration 4: strata of the base-arm nulls hold duplicates

def demo_base_arm_strata(df):
    """capture_study / underwater_census permute labels over the
    R-NOTRAIL slice within family x session strata and count rows.
    Rows vs distinct paths inside those strata (legs separate, windows
    pooled as the modules do)."""
    try:
        from backtest.underwater_census import BASE_VARIANT, FAMILY_OF
    except Exception as e:                       # pragma: no cover
        return [], [], {"ran": False, "error": repr(e)}
    d = df[df["variant"] == BASE_VARIANT].copy()
    d["sfam"] = d["sentence_id"].map(lambda s: FAMILY_OF.get(s, "other"))
    out = []
    for (leg, fam, sess), g in sorted(d.groupby(
            ["instrument", "sfam", "session"])):
        out.append({"leg": leg, "sentence_family": fam, "session": sess,
                    "rows": len(g), "paths_k1": g["k1"].nunique(),
                    "dup_rows": len(g) - g["k1"].nunique()})
    tot_r = sum(r["rows"] for r in out)
    tot_p = sum(r["paths_k1"] for r in out)
    return out, ["leg", "sentence_family", "session", "rows", "paths_k1",
                 "dup_rows"], {
        "ran": True, "base_variant": BASE_VARIANT, "strata": len(out),
        "rows": tot_r, "distinct_paths_within_strata": tot_p,
        "duplicate_rows_within_strata": tot_r - tot_p,
        "share": round((tot_r - tot_p) / tot_r, 4) if tot_r else None,
        "distinct_paths_arm_x_leg": int(
            d.drop_duplicates(["instrument", "k1"]).shape[0])}


# ------ demonstration 5: register 130's stratum null, rows vs paths

A2_ROWS = os.path.join(ROOT, "review", "A_fixtures", "A2", "a2_rows.csv.gz")


def demo_vol_regime_null(df):
    """vol_regime.stratum_null (the production function, registered
    seeds) per stratum on (A) the rows as emitted and (B) the rows
    collapsed to distinct paths first. Volatility buckets come from
    brief A2's row fixture (it rebuilt them with vol_regime's own
    percentile function); the join is checked row by row against this
    brief's journal read. Answers A2's finding 9 ("verify: rerun the
    path-level null on the 100 registered seeds")."""
    if not os.path.exists(A2_ROWS):
        return [], [], {"ran": False, "why": "A2 row fixture absent"}
    from backtest import vol_regime as vr
    from backtest.per_market_watch import distinct_paths
    a2 = pd.read_csv(A2_ROWS, dtype=str, keep_default_na=False)
    a2["journal_row"] = a2["journal_row"].astype(int)
    m = df.merge(a2[["journal_row", "open_ts", "points", "variant",
                     "bucket"]], left_on="file_row", right_on="journal_row",
                 how="left", suffixes=("", "_a2"))
    ok = ((m["open_ts"] == m["open_ts_a2"]) & (m["points"] == m["points_a2"])
          & (m["variant"] == m["variant_a2"]))
    if not bool(ok.all()):
        return [], [], {"ran": False, "why": "A2 fixture does not match "
                        "this journal read", "rows_matching": int(ok.sum()),
                        "rows": len(m)}
    pub = {}
    pj = os.path.join(ROOT, "reports", "scoreboard", "vol_regime.json")
    if os.path.exists(pj):
        pub = json.load(open(pj)).get("gates", {})
    strata = {}
    for r in m.sort_values("file_row")[
            ["instrument", "variant", "window", "bucket", "points",
             "exit_reason", "k1"]].to_dict("records"):
        if r["bucket"] in ("", "None"):
            continue
        strata.setdefault((r["variant"], r["instrument"], r["window"]),
                          []).append({
            "bucket": r["bucket"], "pts": float(r["points"]),
            "stopped": r["exit_reason"].startswith("stop"),
            "path": r["k1"]})
    out = []
    for key in sorted(strata):
        rows = strata[key]
        gap, _sg, ct, cr = vr.degradation(rows)
        rec = {"variant": key[0], "leg": key[1], "window": key[2],
               "family": FAMILY_OF_ARM[key[0]], "rows": len(rows),
               "paths": len(distinct_paths(rows)),
               "top_rows": ct["n"], "top_paths": ct["n_distinct"],
               "gap": gap}
        if gap is not None:
            for nm, rr in (("A", rows), ("B", distinct_paths(rows))):
                null = vr.stratum_null(rr)
                v = null[~np.isnan(null)]
                p95 = float(np.percentile(v, 95)) if len(v) else None
                rec[f"{nm}_null_p95"] = None if p95 is None else round(p95, 2)
                rec[f"{nm}_null_sd"] = round(float(np.std(v)), 3) if len(v) else None
                rec[f"{nm}_valid_seeds"] = int(len(v))
                rec[f"{nm}_clears"] = bool(p95 is not None and gap > p95)
        g = pub.get("|".join(key), {})
        rec["published_null_p95"] = g.get("null_p95", "")
        rec["published_clears"] = g.get("clears", "")
        out.append(rec)
    meas = [r for r in out if r["gap"] is not None]
    summ = {
        "ran": True, "strata": len(out), "measurable": len(meas),
        "A_reproduces_published_p95": sum(
            1 for r in meas if r["published_null_p95"] != ""
            and r["published_null_p95"] is not None
            and abs(r["A_null_p95"] - r["published_null_p95"]) < 0.011),
        "published_measurable": sum(1 for g in pub.values()
                                    if g.get("measurable")),
        "clears_A": sum(r["A_clears"] for r in meas),
        "clears_B": sum(r["B_clears"] for r in meas),
        "clear_flips": [f"{r['variant']}|{r['leg']}|{r['window']}"
                        for r in meas if r["A_clears"] != r["B_clears"]],
        "strata_with_duplicates": sum(1 for r in meas
                                      if r["rows"] != r["paths"]),
        "median_sd_ratio_B_over_A_where_duplicates": (round(float(np.median(
            [r["B_null_sd"] / r["A_null_sd"] for r in meas
             if r["rows"] != r["paths"] and r["A_null_sd"]])), 4)),
        "B_p95_above_A": sum(1 for r in meas if r["rows"] != r["paths"]
                             and r["B_null_p95"] > r["A_null_p95"]),
        "B_p95_below_A": sum(1 for r in meas if r["rows"] != r["paths"]
                             and r["B_null_p95"] < r["A_null_p95"]),
        "a2_rows_sha256": sha256_of(A2_ROWS)}
    cols = ["variant", "leg", "window", "family", "rows", "paths",
            "top_rows", "top_paths", "gap", "A_null_p95", "B_null_p95",
            "A_null_sd", "B_null_sd", "A_valid_seeds", "B_valid_seeds",
            "A_clears", "B_clears", "published_null_p95",
            "published_clears"]
    return out, cols, summ


# ---------------------------------------------------------------- markdown

def md_table(rows, cols, heads=None):
    heads = heads or cols
    L = ["| " + " | ".join(heads) + " |",
         "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        L.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-null", action="store_true",
                    help="skip the WATCH selection-null demonstrations")
    ap.add_argument("--deep-seeds", type=int, default=1000,
                    help="seeds for the A/B comparison with standard "
                         "errors (0 = skip; the page itself runs 100)")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    outputs = []

    def emit_csv(name, rows, cols):
        p = os.path.join(OUT, name)
        write_csv(p, rows, cols)
        outputs.append(p)
        return p

    def emit_json(name, obj):
        p = os.path.join(OUT, name)
        with open(p, "w") as f:
            json.dump(obj, f, indent=1, sort_keys=True, default=str)
            f.write("\n")
        outputs.append(p)

    df, load_stats, full = load_journal()
    fires = attach_source(df, full)
    import yaml
    cfg = yaml.safe_load(open(os.path.join(ROOT, "config.yaml")))
    assert int(cfg["execution"]["window"]) == CONFIRM_WINDOW_MIN, \
        cfg["execution"]["window"]

    tables = ["# A5 recount tables (GENERATED by tools/audit/a5_counting.py)",
              ""]
    summary = {"load": load_stats,
               "sample_leg_week": f"{SAMPLE_LEG} {SAMPLE_WEEK}",
               "families": {k: list(v) for k, v in FAMILIES.items()}}

    # source-fire reconstruction quality
    q = (df[df["family"].isin(["H1", "SCALP"])]
         .groupby(["variant", "source_how"]).size().reset_index(name="rows"))
    emit_csv("source_fire_match_quality.csv", q.to_dict("records"),
             ["variant", "source_how", "rows"])

    fam_frames = {}
    head_rows = []
    for fam in FAMILIES:
        rec, d = recount_family(df, fam)
        fam_frames[fam] = d
        emit_csv(f"recount_{fam}.csv", rec, RECOUNT_COLS)
        pw, pw_cols = pairwise(d, fam)
        emit_csv(f"pairwise_{fam}.csv", pw, pw_cols)
        lw, lw_cols = leg_week_rows(d, fam)
        emit_csv(f"legweek_{fam}_{SAMPLE_LEG}_{SAMPLE_WEEK}.csv", lw, lw_cols)
        summary.setdefault("legweek", {})[fam] = {
            "rows": len(lw),
            "collapsed_under_113": sum(r["collapses_under_113"] == "COLLAPSED"
                                       for r in lw),
            "collapsed_under_k2": sum(r["collapses_under_k2"] == "COLLAPSED"
                                      for r in lw),
            "would_collapse_family_scope": sum(
                r["would_collapse_family_scope"] == "COLLAPSED" for r in lw),
            "rows_with_sibling_same_entry": sum(
                r["sibling_arms_same_entry"] > 0 for r in lw),
            "rows_with_sibling_same_event": sum(
                r["sibling_arms_same_event"] > 0 for r in lw)}
        pooled = [r for r in rec if r["leg"] == "ALL"]
        head_rows += [r for r in pooled if r["arm"] == "FAMILY"]
        tables += [f"## {fam} — legs pooled", ""]
        tables += md_table(pooled, [
            "window", "arm", "rows", "paths_k1", "paths_k2",
            "paths_k1_family_scope", "entries", "events", "sessions",
            "share_dup_within_arm", "share_sibling_same_entry",
            "share_sibling_same_path", "share_sibling_same_event"]) + [""]
        tables += [f"## {fam} — per leg, family pooled", ""]
        tables += md_table([r for r in rec if r["arm"] == "FAMILY"
                            and r["leg"] != "ALL"], [
            "leg", "window", "rows", "paths_k1", "paths_k1_family_scope",
            "entries", "events", "sessions", "rows_per_session",
            "rows_per_event"]) + [""]
        # arm x leg cells against the two floors program_status prints:
        # 45 (read here on distinct paths) and 20 distinct sessions
        cl = [r for r in rec if r["leg"] != "ALL" and r["arm"] != "FAMILY"]
        for w in WINDOWS:
            cw = [r for r in cl if r["window"] == w]
            summary.setdefault("arm_leg_cells_vs_floors", {})[f"{fam}|{w}"] = {
                "cells": len(cw),
                "sessions_min": min(r["sessions"] for r in cw),
                "sessions_max": max(r["sessions"] for r in cw),
                "cells_under_20_sessions": sum(r["sessions"] < 20 for r in cw),
                "cells_with_45_paths_and_under_20_sessions": sum(
                    r["paths_k1"] >= 45 and r["sessions"] < 20 for r in cw)}
        # K1 vs K2 disagreement, any cell
        diff = [r for r in rec if r["paths_k1"] != r["paths_k2"]]
        summary.setdefault("k1_vs_k2_cells_differing", {})[fam] = len(diff)
    tables = tables[:2] + ["## Headline — family pooled, legs pooled", ""] \
        + md_table(head_rows, [
            "family", "window", "rows", "paths_k1", "paths_k1_family_scope",
            "entries", "events", "sessions", "rows_per_session",
            "rows_per_event", "share_sibling_same_entry",
            "share_sibling_same_path", "share_sibling_same_event"]) + [""] \
        + tables[2:]
    summary["headline"] = head_rows

    # H1 structure
    hs, hs_cols = h1_structure(fam_frames["H1"])
    emit_csv("h1_arms_per_fire.csv", hs, hs_cols)
    tables += ["## H1 — how many of the five arms trade each fire", ""] \
        + md_table(hs, hs_cols) + [""]
    hm, hm_cols, wk_n, stray = h1_matrix(fam_frames["H1"], df, fires["S0-H1"],
                                         SAMPLE_LEG, SAMPLE_WEEK)
    emit_csv(f"h1_fire_matrix_{SAMPLE_LEG}_{SAMPLE_WEEK}.csv", hm, hm_cols)
    summary["h1_matrix"] = {
        "kept_fires_in_week": len(hm), "family_rows_in_week": wk_n,
        "rows_not_on_a_kept_fire_of_the_week": stray,
        "fires_traded_by_no_arm": sum(r["arms_trading_this_fire"] == 0
                                      for r in hm),
        "fires_traded_by_all_five": sum(r["arms_trading_this_fire"] == 5
                                        for r in hm)}
    tables += [f"## H1 — fire matrix, {SAMPLE_LEG} {SAMPLE_WEEK} "
               "(cell = entry HH:MM, points, exit reason)", ""] \
        + md_table(hm, hm_cols[2:]) + [""]
    sa, sa_cols = sentence_all_arms(df, "S0-H1")
    emit_csv("h1_sentence_all_arms.csv", sa, sa_cols)
    tables += ["## S0-H1 across every journal arm (the alternative reading)",
               ""] + md_table(sa, sa_cols) + [""]

    # whole-journal checks used by the report
    d_ = df
    within = d_.groupby(["instrument", "variant", "entry"])["points"].nunique()
    summary["same_arm_same_entry_different_points"] = {
        fam: int((within[within.index.get_level_values(1).isin(arms)] > 1).sum())
        for fam, arms in FAMILIES.items()}
    summary["journal_totals"] = {
        "rows": len(df),
        "paths_k1_arm_scope": int(df.drop_duplicates(
            ["instrument", "variant", "k1"]).shape[0]),
        "paths_k1_journal_scope": int(df.drop_duplicates(
            ["instrument", "k1"]).shape[0]),
        "entries_journal_scope": int(df.drop_duplicates(
            ["instrument", "entry"]).shape[0]),
        "sessions": int(df.drop_duplicates(["instrument", "date"]).shape[0])}

    # journal_survey's strata (sentence x session, legs pooled; variant
    # labels shuffled): rows whose identical path (same leg, sentence,
    # entry, direction, points) also sits under another variant
    tw = df.groupby(["instrument", "sentence_id", "k1"])["variant"] \
           .transform("nunique")
    summary["same_sentence_identical_path_in_another_variant"] = {
        "rows": int((tw > 1).sum()),
        "share": round(float((tw > 1).mean()), 4),
        "distinct_leg_sentence_path": int(df.drop_duplicates(
            ["instrument", "sentence_id", "k1"]).shape[0])}
    # R-NOTRAIL duplicates inside leg x session (capture_study's
    # regime-gap strata)
    nt = df[df["variant"] == "R-NOTRAIL"]
    summary["notrail_leg_session"] = {
        "rows": len(nt), "paths_k1": int(nt.drop_duplicates(
            ["instrument", "k1"]).shape[0])}
    # per sentence x variant strata (trade_forensics.separators): rows
    # whose path key also sits in another sentence's stratum of the
    # same variant and leg
    ts_ = df.groupby(["instrument", "variant", "k1"])["sentence_id"] \
            .transform("nunique")
    summary["path_in_several_sentence_strata_same_variant"] = {
        "rows": int((ts_ > 1).sum()),
        "share": round(float((ts_ > 1).mean()), 4)}

    ns, ns_cols = null_sites()
    emit_csv("null_sites.csv", ns, ns_cols)
    summary["randomstate_sites"] = len(ns)

    z = demo_zone_v3_floor()
    emit_json("demo_zone_v3_null_floor.json", z)
    ba, ba_cols, ba_s = demo_base_arm_strata(df)
    if ba:
        emit_csv("demo_base_arm_strata.csv", ba, ba_cols)
    summary["base_arm_strata"] = ba_s

    wrows = watch_rows(df)
    ec, ec_cols, ec_s = demo_event_clock_floor(wrows)
    emit_csv("demo_event_clock_floor.csv", ec, ec_cols)
    summary["event_clock_floor"] = ec_s
    by_fam = {}
    for r in ec:
        b = by_fam.setdefault(r["family"], {"cells": 0, "rows_only": 0,
                                            "q_rows": 0, "q_distinct": 0})
        b["cells"] += 1
        b["rows_only"] += int(r["measurable_on_rows"]
                              and not r["measurable_on_distinct"])
        b["q_rows"] += int(r["qualifies_on_rows"])
        b["q_distinct"] += int(r["qualifies_on_distinct"])
    summary["event_clock_floor_by_family"] = by_fam

    el, el_cells, el_cols = demo_event_clock_luck(wrows)
    emit_json("demo_event_clock_luck.json", el)
    emit_csv("demo_event_clock_luck_flips.csv", el_cells, el_cols)
    summary["event_clock_luck"] = {
        k: ({kk: vv for kk, vv in v.items()
             if kk not in ("candidates", "glints")}
            if isinstance(v, dict) else v) for k, v in el.items()}

    if not args.no_null:
        sw, sw_cols, sw_s = demo_split_width(wrows)
        emit_csv("demo_split_width_event_clock.csv", sw, sw_cols)
        summary["split_width_event_clock"] = sw_s
        vn, vn_cols, vn_s = demo_vol_regime_null(df)
        if vn:
            emit_csv("demo_vol_regime_null.csv", vn, vn_cols)
        summary["vol_regime_null"] = vn_s

    if not args.no_null and args.deep_seeds:
        dn, dn_cols = demo_watch_null_deep(wrows, args.deep_seeds)
        emit_csv("demo_watch_selection_null_deep.csv", dn, dn_cols)

    if not args.no_null:
        wn, wn_cols, wc, wc_cols = demo_watch_null(wrows)
        emit_csv("demo_watch_selection_null.csv", wn, wn_cols)
        emit_csv("demo_watch_selection_null_flips.csv", wc, wc_cols)
        summary["watch_null"] = wn
        tables += ["## WATCH selection null — A (rows, as implemented) vs "
                   "B (co-fired groups travel as one)", ""] \
            + md_table(wn, [
                "leg", "window", "rows", "units_distinct", "cofired_groups",
                "share_groups_split", "A_best_win_p95", "B_best_win_p95",
                "published_best_win_p95", "A_best_median_p95",
                "B_best_median_p95", "published_best_median_p95",
                "cells_beat_win_A", "cells_beat_win_B",
                "cells_beat_median_A", "cells_beat_median_B"]) + [""]

    emit_json("summary.json", summary)
    p = os.path.join(OUT, "tables.md")
    with open(p, "w") as f:
        f.write("\n".join(tables) + "\n")
    outputs.append(p)

    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    code_read = ["backtest/per_market_watch.py", "backtest/row_review.py",
                 "backtest/zone_census_v3.py", "backtest/event_clock.py",
                 "backtest/last_hour_cut.py", "backtest/program_status.py",
                 "backtest/trade_layer.py", "backtest/recipes.py",
                 "backtest/underwater_census.py", "engine/store_loader.py",
                 "config.yaml", "tools/audit/a5_counting.py"]
    manifest = {
        "brief": "A5 — Distinct paths and counting",
        "generator": "tools/audit/a5_counting.py"
                     + (" --no-null" if args.no_null else "")
                     + f" --deep-seeds {args.deep_seeds}",
        "repo_head": head,
        "tracked_files_modified_in_working_tree": subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=ROOT, capture_output=True, text=True).stdout.split("\n")[:-1],
        "inputs": {os.path.relpath(p_, ROOT): sha256_of(p_)
                   for p_ in (TRADES, LOCKBOX, CALENDAR)},
        "code_read": {p_: sha256_of(os.path.join(ROOT, p_))
                      for p_ in code_read},
        "outputs": {os.path.relpath(p_, ROOT): sha256_of(p_)
                    for p_ in sorted(outputs)}}
    with open(os.path.join(OUT, "MANIFEST.json"), "w") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({k: v for k, v in summary.items()
                      if k not in ("headline", "watch_null", "legweek",
                                   "families")}, indent=1,
                     default=str))
    print(f"wrote {len(outputs) + 1} files under "
          f"{os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
