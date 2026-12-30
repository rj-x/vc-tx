"""A3 — Nulls and floors (Programme Plan Stream A; Order 02).

Audit only: nothing is fixed, nothing is registered. Reads the journal
with a plain reader (never through `open_journal`), reads the emitted
scoreboard artifacts, and writes only under review/A_fixtures/A3/.

    venv/bin/python tools/audit/a3_nulls.py            # journal stages
    venv/bin/python tools/audit/a3_nulls.py --draws 200   # quicker

Stages (all run by default, in this order):
  watch    the WATCH selection null: the published construction
           reproduced on its registered seeds, then five alternatives
           beside it; per-cell sessions / fires / effective n
  event    the event-clock null: reproduced, then within-stratum vs
           day-matched; the dev-slice cut (us30fut, 2026-09-01..14)
  census   the census selection null: reproduced, day-matched, and
           with co-fired bars travelling together
  table    one row per current clear (insights.json `clearing`)

The random-book experiments (sections 1 and 2 of the write-up) are in
tools/audit/a3_books.py; they need one engine replay (a3_env.py).

AUDIT SEED 3003: every alternative construction draws from
numpy.random.default_rng([3003, stage, market, construction]). The
registered seeds (0..99, RandomState) are used only to reproduce what
was published.
"""
import argparse
import csv
import hashlib
import json
import os
import pickle
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from engine.store_loader import (in_lockbox_span, lockbox_boundary,  # noqa
                                 zones)

TRADES = os.path.join(ROOT, "reports", "trades.csv")
SB = os.path.join(ROOT, "reports", "scoreboard")
OUT = os.path.join(ROOT, "review", "A_fixtures", "A3")
LEGS = ("uk100fut", "ger40fut", "nas100fut", "us30fut")
AUDIT_SEED = 3003
MIN_CELL_N = 10
TAIL = 0.25
TRACK_MIN_N = 45
SESSION_FLOOR = 20
DEV = ("us30fut", "2026-09-01", "2026-09-14")

NEXT_OPEN_H1 = ("R-H1-OWNCURVE", "R-H1-KNIFE")
DELAY = {"R-H1-DELAY3": 3, "R-H1-DELAY10": 10}
WINDOWED = ("R-H1-CONFIRM", "R-SCALP-H6-REF")
H1_ARMS = ("R-H1-DELAY3", "R-H1-DELAY10", "R-H1-CONFIRM", "R-H1-OWNCURVE",
           "R-H1-KNIFE")
SCALP_ARMS = ("R-SCALP-H6", "R-SCALP-H6-REF")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def write_csv(name, rows, cols=None):
    p = os.path.join(OUT, name)
    cols = cols or (list(rows[0]) if rows else [])
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return p


def write_json(name, obj):
    p = os.path.join(OUT, name)
    json.dump(obj, open(p, "w"), indent=1, sort_keys=True, default=str)
    return p


# ------------------------------------------------------------ the journal

def load_journal():
    """Ex-lockbox journal rows in FILE ORDER (the order every reader's
    permutation indexes), with window, UTC date, the WATCH slot, the
    event-clock tags and the source fire."""
    from backtest.event_clock import load_calendar, spans_high, tag_row
    from backtest.per_market_watch import slot_of
    df = pd.read_csv(TRADES, comment="#", dtype=str, keep_default_na=False)
    n_all = len(df)
    uniq = df["open_ts"].unique()
    lb = {u: in_lockbox_span(u) for u in uniq}
    df = df[~df["open_ts"].map(lb)].copy()
    boundary, gl = lockbox_boundary(), zones()["go_live"]
    t = pd.to_datetime(df["open_ts"], utc=True)
    df["window"] = np.where(t < boundary, "backtest",
                            np.where(t >= gl, "forward", "none"))
    assert (df["window"] != "none").all()
    df["date"] = df["open_ts"].str[:10]
    df["open_ns"] = t.dt.as_unit("ns").astype("int64")
    df["pts"] = df["points"].astype(float)
    df["k1"] = df["open_ts"] + "|" + df["direction"] + "|" + df["points"]
    rel, span = load_calendar()
    cache, hcache = {}, {}
    slots, tags_all = [], []
    for instr, o, c in zip(df["instrument"], df["open_ts"], df["close_ts"]):
        ck = (instr, o)
        if ck not in cache:
            cache[ck] = tag_row({"instrument": instr, "open_ts": o},
                                rel, span)[0]
        tg = dict(cache[ck])
        hk = (o, c)
        if hk not in hcache:
            hcache[hk] = spans_high(o, c, rel, span)
        tg["held:high"] = hcache[hk]
        slots.append(slot_of(tg))
        tags_all.append(tg)
    df["slot"] = slots
    df["_tags"] = tags_all
    df = attach_fire(df)
    df = df.reset_index(drop=True)
    return df, {"journal_rows_all_zones": n_all, "rows_ex_lockbox": len(df),
                "journal_sha256": sha256_of(TRADES)}


def attach_fire(df):
    """The fire a row was entered on, as the journal can show it: a
    leg x minute x direction. For arms that enter at the next 1M open
    it is the entry itself. R-H1-DELAY3 / DELAY10 rows are moved back
    3 / 10 minutes; R-H1-CONFIRM and R-SCALP-H6-REF rows are matched to
    the latest next-open entry on the same sentence and direction 1 to
    10 minutes earlier (their own entry when none is found). This is
    brief A5's reading, simplified; A5 measured its match quality."""
    M = 60_000_000_000
    fire = df["open_ns"].to_numpy().copy()
    plain = ~df["variant"].isin(list(DELAY) + list(WINDOWED))
    for v, k in DELAY.items():
        m = (df["variant"] == v).to_numpy()
        fire[m] -= k * M
    for v in WINDOWED:
        sub = df[df["variant"] == v]
        for (leg, sent, d), g in sub.groupby(
                ["instrument", "sentence_id", "direction"]):
            cand = np.unique(df.loc[
                plain & (df["instrument"] == leg)
                & (df["sentence_id"] == sent) & (df["direction"] == d),
                "open_ns"].to_numpy())
            if not len(cand):
                continue
            o = g["open_ns"].to_numpy()
            i = np.searchsorted(cand, o - M, side="right") - 1
            ok = (i >= 0) & (o - cand[np.maximum(i, 0)] <= 10 * M)
            f = np.where(ok, cand[np.maximum(i, 0)], o)
            fire[df.index.get_indexer(g.index)] = f
    df["fire_ns"] = fire
    df["fire_key"] = (df["instrument"] + "|" + df["fire_ns"].astype(str)
                      + "|" + df["direction"])
    return df


# ------------------------------------- the WATCH cell statistics, fast

def field_stats(cell, pts, path, ncell):
    """Per fake cell, register 113's distinct-path statistics exactly as
    per_market_watch.cell_stats computes them: n_distinct, median
    (2 dp), win rate (3 dp), tail-carried. Arrays are per row; `cell`
    and `path` are integer ids."""
    order = np.lexsort((path, cell))
    c, p = cell[order], path[order]
    keep = np.ones(len(c), bool)
    keep[1:] = (c[1:] != c[:-1]) | (p[1:] != p[:-1])
    idx = order[keep]
    c, v = cell[idx], pts[idx]
    o2 = np.lexsort((v, c))
    c, v = c[o2], v[o2]
    n = np.bincount(c, minlength=ncell)
    start = np.concatenate(([0], np.cumsum(n)[:-1]))
    has = n > 0
    med = np.full(ncell, np.nan)
    lo = start[has] + (n[has] - 1) // 2
    hi = start[has] + n[has] // 2
    med[has] = np.round((v[lo] + v[hi]) / 2.0, 2)
    win = v > 0
    nw = np.bincount(c, weights=win, minlength=ncell)
    gw = np.bincount(c, weights=np.where(win, v, 0.0), minlength=ncell)
    top = np.zeros(ncell)
    top[has] = v[start[has] + n[has] - 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        share = np.where(gw > 0, top / gw, np.inf)
        wr = np.round(np.where(has, nw / np.maximum(n, 1), np.nan), 3)
    tail = share > TAIL
    return n, med, wr, tail


def best_of(cell, pts, path, ncell, keep=None):
    n, med, wr, tail = field_stats(cell, pts, path, ncell)
    ok = (n >= MIN_CELL_N) & ~tail
    if keep is not None:
        keep.append((np.where(ok, wr, -np.inf), np.where(ok, med, -np.inf)))
    if not ok.any():
        return np.nan, np.nan
    return float(wr[ok].max()), float(med[ok].max())


def max_t(null, obs_idx, obs_val):
    """Selection-adjusted reading of a field in which every cell is
    judged against the draws of the SAME cell (same arm, same session
    and slot), so arms with different exit geometry are never compared
    on a raw statistic. Westfall-Young single-step max-T: each cell's
    statistic is standardised by the mean and sd of its own fake cell
    over the draws; the field's best fake is the largest standardised
    value in a draw. null: draws x cells (-inf where the fake cell is
    not rankable in that draw). Returns per observed cell the
    unadjusted p (share of its own cell's draws at or above it) and the
    selection-adjusted p (share of draws whose best standardised fake
    is at or above the cell's standardised value). A max-T is used, not
    a min-p, because with ~500 cells a min-p cannot be resolved at
    1,000 draws."""
    N = null[:, obs_idx].astype(float)
    D = N.shape[0]
    fin = np.isfinite(N)
    Nn = np.where(fin, N, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        mu = np.nanmean(Nn, axis=0)
        sd = np.nanstd(Nn, axis=0, ddof=1)
        ok = (fin.sum(0) >= 30) & (sd > 0)
        Z = (Nn - mu[None, :]) / sd[None, :]
        z_obs = (obs_val - mu) / sd
    Z[:, ~ok] = np.nan
    mx = np.nanmax(np.where(np.isnan(Z), -np.inf, Z), axis=1)
    p_obs = (1 + (np.where(fin, N, -np.inf) >= obs_val[None, :]).sum(0)) \
        / (D + 1.0)
    adj = np.array([(1 + (mx >= z).sum()) / (D + 1.0) if o else np.nan
                    for z, o in zip(z_obs, ok)])
    return p_obs, adj


def p95(x):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    return float(np.percentile(x, 95)) if len(x) else float("inf")


def p95_se(x, reps=200, seed=1):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) < 20:
        return None
    r = np.random.default_rng(seed)
    b = [np.percentile(r.choice(x, len(x)), 95) for _ in range(reps)]
    return float(np.std(b))


def perm_within(rng, group_sorted_base, group):
    """A uniform permutation inside each group: returns `donor` such
    that position base[i] receives the label of donor[i]."""
    donor = np.lexsort((rng.random(len(group)), group))
    return donor


CONSTRUCTIONS = (
    ("A_rows", "published construction: the (variant, session, slot) "
     "label of every row shuffled across all rows of the leg and window"),
    ("B_paths", "the same shuffle after each co-fired group (one arm, "
     "one path key) is collapsed to one row (brief A5's construction B)"),
    ("C_rows_day", "the published shuffle confined to the UTC day: a row "
     "can only receive the label of another row opened the same day"),
    ("D0_rows_keepvariant", "rows keep their own variant; only the "
     "(session, slot) label is shuffled, inside the variant"),
    ("D_fire", "fire level: every fire receives the (session, slot) of "
     "another fire; all rows on a fire travel together and keep their "
     "own variant"),
    ("E_fire_day", "fire level, confined to the UTC day"),
)


def watch_market(g, draws, mi):
    """All constructions on one leg x window. g: the market's rows in
    file order."""
    n = len(g)
    lab_s = (g["variant"] + "|" + g["session"] + "|" + g["slot"])
    lab_u, lab = np.unique(lab_s.to_numpy(), return_inverse=True)
    pts = g["pts"].to_numpy()
    _, path = np.unique(g["k1"].to_numpy(), return_inverse=True)
    _, var = np.unique(g["variant"].to_numpy(), return_inverse=True)
    loc_s = (g["session"] + "|" + g["slot"]).to_numpy()
    loc_u, loc = np.unique(loc_s, return_inverse=True)
    nloc, nvar = len(loc_u), var.max() + 1
    _, day = np.unique(g["date"].to_numpy(), return_inverse=True)
    _, fire = np.unique(g["fire_key"].to_numpy(), return_inverse=True)
    ncell = len(lab_u)

    # observed
    on, omed, owr, otail = field_stats(lab, pts, path, ncell)
    obs = {lab_u[i]: {"n_distinct": int(on[i]), "median": float(omed[i]),
                      "win_rate": float(owr[i]), "tail": bool(otail[i])}
           for i in range(ncell)}
    res = {}

    # A on the registered seeds (reproduction)
    bw, bm = [], []
    for seed in range(100):
        perm = np.random.RandomState(seed).permutation(n)
        w, m = best_of(lab[perm], pts, path, ncell)
        bw.append(w)
        bm.append(m)
    res["A_rows_registered100"] = (np.array(bw), np.array(bm))

    kept = {}

    def run(ci, fn, keep_as=None):
        rng = np.random.default_rng([AUDIT_SEED, 1, mi, ci])
        bw, bm = [], []
        keep = [] if keep_as else None
        for _ in range(draws):
            cell, p_, pa_, nc = fn(rng)
            w, m = best_of(cell, p_, pa_, nc, keep)
            bw.append(w)
            bm.append(m)
        if keep_as:
            kept[keep_as] = (np.array([k[0] for k in keep]),
                             np.array([k[1] for k in keep]))
        return np.array(bw), np.array(bm)

    res["A_rows"] = run(0, lambda r: (lab[r.permutation(n)], pts, path,
                                      ncell))
    # B: collapse (variant, k1) first
    vk = var.astype(np.int64) * (path.max() + 1) + path
    _, first = np.unique(vk, return_index=True)
    first.sort()
    labB, ptsB, pathB = lab[first], pts[first], path[first]
    res["B_paths"] = run(1, lambda r: (labB[r.permutation(len(labB))],
                                       ptsB, pathB, ncell))
    # C: row shuffle within the day
    base_day = np.argsort(day, kind="stable")

    def c_fn(r):
        donor = np.lexsort((r.random(n), day))
        cell = np.empty(n, lab.dtype)
        cell[base_day] = lab[donor]
        return cell, pts, path, ncell
    res["C_rows_day"] = run(2, c_fn)
    # D0: location shuffled within variant, rows
    base_var = np.argsort(var, kind="stable")
    nc2 = nvar * nloc

    def d0_fn(r):
        donor = np.lexsort((r.random(n), var))
        nl = np.empty(n, loc.dtype)
        nl[base_var] = loc[donor]
        return var * nloc + nl, pts, path, nc2
    res["D0_rows_keepvariant"] = run(3, d0_fn)
    # D: fires exchange locations; a fire's location is that of its
    # first row in file order
    fu, ffirst = np.unique(fire, return_index=True)
    floc = loc[ffirst]
    fday = day[ffirst]
    nf = len(fu)

    def d_fn(r):
        nl = floc[r.permutation(nf)][fire]
        return var * nloc + nl, pts, path, nc2
    res["D_fire"] = run(4, d_fn, "D_fire")
    base_fday = np.argsort(fday, kind="stable")

    def e_fn(r):
        donor = np.lexsort((r.random(nf), fday))
        nl_f = np.empty(nf, floc.dtype)
        nl_f[base_fday] = floc[donor]
        return var * nloc + nl_f[fire], pts, path, nc2
    res["E_fire_day"] = run(5, e_fn, "E_fire_day")
    # min-p reading of the two fire-level nulls (each cell against the
    # draws of its own arm x session x slot)
    var_u = np.unique(g["variant"].to_numpy())
    vi = {v: i for i, v in enumerate(var_u)}
    li = {l: i for i, l in enumerate(loc_u)}
    rk = [k for k, o in obs.items()
          if o["n_distinct"] >= MIN_CELL_N and not o["tail"]]
    oidx = np.array([vi[k.split("|", 1)[0]] * nloc + li[k.split("|", 1)[1]]
                     for k in rk])
    for name in ("D_fire", "E_fire_day"):
        for si, stat in enumerate(("win_rate", "median")):
            ov = np.array([obs[k][stat] for k in rk])
            p_obs, adj = max_t(kept[name][si], oidx, ov)
            for k, a, b in zip(rk, p_obs, adj):
                obs[k][f"{name}|{stat}|p"] = float(a)
                obs[k][f"{name}|{stat}|adj_p"] = float(b)
    meta = {"rows": n, "distinct_fires": int(nf),
            "days": int(day.max() + 1), "labels": int(ncell),
            "rows_after_collapse_B": int(len(first))}
    return obs, res, meta


def block_neff(vals, sess, rng, reps=2000):
    """Effective n of a cell's mean by a session-block bootstrap:
    n x (iid variance of the mean / block-bootstrap variance of the
    mean). Whole sessions are resampled with replacement; the mean is
    total over count of the resampled rows."""
    n = len(vals)
    u, inv = np.unique(sess, return_inverse=True)
    D = len(u)
    if D < 2 or n < 2:
        return None
    s = np.bincount(inv, weights=vals, minlength=D)
    c = np.bincount(inv, minlength=D).astype(float)
    var_iid = float(np.var(vals, ddof=1)) / n
    w = rng.multinomial(D, np.full(D, 1.0 / D), size=reps)
    means = (w @ s) / (w @ c)
    vb = float(np.var(means, ddof=1))
    if vb <= 0 or var_iid <= 0:
        return None
    return n * var_iid / vb


def stage_watch(df, draws):
    pub = json.load(open(os.path.join(SB, "per_market_watch.json")))
    rows_cells, rows_null, repro = [], [], []
    summary = {"constructions": dict(CONSTRUCTIONS), "markets": {}}
    for mi, mkey in enumerate(sorted(pub["markets"])):
        leg, win = mkey.split("|")
        g = df[(df["instrument"] == leg) & (df["window"] == win)]
        t0 = time.time()
        obs, res, meta = watch_market(g, draws, mi)
        pm = pub["markets"][mkey]
        thr = {}
        for name, (bw, bm) in res.items():
            thr[name] = (p95(bw), p95(bm))
            rows_null.append({
                "market": mkey, "construction": name, "draws": len(bw),
                "valid_draws": int((~np.isnan(bw)).sum()),
                "best_win_p95": round(thr[name][0], 4),
                "best_win_p95_se": p95_se(bw),
                "best_win_median": round(float(np.nanmedian(bw)), 4),
                "best_median_p95": round(thr[name][1], 3),
                "best_median_p95_se": p95_se(bm),
                "best_median_median": round(float(np.nanmedian(bm)), 3)})
        rw = round(thr["A_rows_registered100"][0], 3)
        rm = round(thr["A_rows_registered100"][1], 2)
        repro.append({"market": mkey, "rows": meta["rows"],
                      "published_rows": pm["rows"],
                      "win_p95_rebuilt": rw,
                      "win_p95_published": pm["null_best_win_p95"],
                      "median_p95_rebuilt": rm,
                      "median_p95_published": pm["null_best_median_p95"]})
        # per cell
        gk = (g["variant"] + "|" + g["session"] + "|" + g["slot"])
        rng = np.random.default_rng([AUDIT_SEED, 2, mi])
        mism = 0
        for c in pm["cells"]:
            key = f"{c['variant']}|{c['session']}|{c['slot']}"
            rr = g[(gk == key).to_numpy()]
            ded = rr.drop_duplicates("k1")
            o = obs[key]
            if (o["n_distinct"] != c["n_distinct"]
                    or abs(o["median"] - c["median"]) > 0.011
                    or abs(o["win_rate"] - c["win_rate"]) > 0.0011
                    or o["tail"] != c["tail_carried"]
                    or len(rr) != c["n"]):
                mism += 1
            v = ded["pts"].to_numpy()
            s = ded["date"].to_numpy()
            row = {"market": mkey, "leg": leg, "window": win,
                   "variant": c["variant"], "session": c["session"],
                   "slot": c["slot"], "rows": c["n"],
                   "distinct_paths": c["n_distinct"],
                   "distinct_fires": int(rr["fire_key"].nunique()),
                   "sessions": int(len(set(s))),
                   "median": c["median"], "win_rate": c["win_rate"],
                   "tail_carried": c["tail_carried"],
                   "pub_beats_win": c["beats_field_null_win"],
                   "pub_beats_median": c["beats_field_null_median"],
                   "passes_45_rows": c["n_distinct"] >= TRACK_MIN_N,
                   "passes_20_sessions": len(set(s)) >= SESSION_FLOOR}
            at = pd.to_numeric(ded["atr_entry"], errors="coerce").to_numpy()
            row["median_atr_units"] = round(float(np.nanmedian(v / at)), 3)
            row["median_atr_at_entry"] = round(float(np.nanmedian(at)), 2)
            ne = block_neff(v, s, rng)
            nw = block_neff((v > 0).astype(float), s, rng)
            row["neff_mean_pts"] = None if ne is None else round(ne, 1)
            row["neff_win"] = None if nw is None else round(nw, 1)
            row["neff_ratio_mean"] = (None if ne is None
                                      else round(ne / len(v), 3))
            row["neff_ratio_win"] = (None if nw is None
                                     else round(nw / len(v), 3))
            for nm_ in ("D_fire", "E_fire_day"):
                for st_, pre_ in (("win_rate", "win"), ("median", "median")):
                    row[f"{pre_}_p_{nm_}"] = (
                        None if f"{nm_}|{st_}|p" not in o
                        else round(o[f"{nm_}|{st_}|p"], 4))
                    row[f"{pre_}_adjp_{nm_}"] = (
                        None if f"{nm_}|{st_}|adj_p" not in o
                        else round(o[f"{nm_}|{st_}|adj_p"], 4))
            for name in res:
                tw, tm = thr[name]
                row[f"win>{name}"] = bool(c["win_rate"] > tw)
                row[f"median>{name}"] = bool(c["median"] > tm)
            rows_cells.append(row)
        summary["markets"][mkey] = {**meta, "cell_mismatches_vs_published":
                                    mism, "seconds": round(time.time() - t0)}
        print(f"  watch {mkey}: {meta['rows']} rows, "
              f"{round(time.time() - t0)}s, repro {rw}/{rm} vs "
              f"{pm['null_best_win_p95']}/{pm['null_best_median_p95']}, "
              f"cell mismatches {mism}", flush=True)
    write_csv("watch_cells.csv", rows_cells)
    write_csv("watch_null_thresholds.csv", rows_null)
    write_csv("watch_reproduction.csv", repro)
    # counts of rankable cells beating each construction
    names = ["A_rows_registered100"] + [c for c, _ in CONSTRUCTIONS]
    counts = []
    for mkey in sorted(pub["markets"]):
        cs = [r for r in rows_cells if r["market"] == mkey
              and not r["tail_carried"]]
        row = {"market": mkey, "rankable_cells": len(cs)}
        for nm in names:
            row[f"win>{nm}"] = sum(r[f"win>{nm}"] for r in cs)
            row[f"median>{nm}"] = sum(r[f"median>{nm}"] for r in cs)
        counts.append(row)
    write_csv("watch_clear_counts.csv", counts)
    summary["all_markets_reproduced"] = all(
        r["win_p95_rebuilt"] == r["win_p95_published"]
        and r["median_p95_rebuilt"] == r["median_p95_published"]
        for r in repro)
    return rows_cells, summary


# ------------------------------------------------------- the event clock

def stage_event(df, draws):
    from backtest import event_clock as ec
    rr, tt = [], []
    for r in df[["instrument", "variant", "open_ts", "close_ts", "window",
                 "pts", "exit_reason", "_tags"]].to_dict("records"):
        rr.append({"instrument": r["instrument"], "variant": r["variant"],
                   "open_ts": r["open_ts"], "close_ts": r["close_ts"],
                   "window": r["window"], "pts": r["pts"],
                   "reason": r["exit_reason"]})
        tt.append(r["_tags"])
    res = ec.cells(rr, tt)
    budget = ec.luck(rr, tt, res)            # registered seeds
    pub = json.load(open(os.path.join(SB, "event_clock.json")))
    pubc = pub["cells"]
    mism = sum(1 for k, v in res.items()
               if v["measurable"] and (
                   pubc.get("|".join(k), {}).get("clears") != v["clears"]
                   or pubc.get("|".join(k), {}).get("null_p95_pp")
                   != v["null_p95_pp"]))
    hits = np.array([ec.hit_of(r) for r in rr])
    date = df["date"].to_numpy()
    k1 = df["k1"].to_numpy()
    strata = {}
    for i, r in enumerate(rr):
        strata.setdefault((r["instrument"], r["variant"], r["window"]),
                          []).append(i)
    strata = {k: np.array(v) for k, v in strata.items()}
    tag_names = sorted({k[3] for k in res})
    memb = {tag: np.array([tg.get(tag) for tg in tt], dtype=object)
            for tag in tag_names}
    keys = sorted(k for k, v in res.items() if v["measurable"])
    out = []
    nullmat_s = np.zeros((len(keys), draws))
    nullmat_d = np.zeros((len(keys), draws))
    for ki, k in enumerate(keys):
        instr, var, w, tag = k
        idx = strata[(instr, var, w)]
        m = memb[tag][idx]
        valid = np.array([x is not None for x in m])
        idx = idx[valid]
        lab = np.array([bool(x) for x in m[valid]])
        h = hits[idx]
        d = date[idx]
        n, n_in, K = len(h), int(lab.sum()), int(h.sum())
        rng = np.random.default_rng([AUDIT_SEED, 3, ki])
        # within-stratum: the in-side hit count is hypergeometric
        x = rng.hypergeometric(K, n - K, n_in, size=draws)
        gs = 100 * (x / n_in - (K - x) / (n - n_in))
        # day-matched: one hypergeometric per day, summed
        du, di = np.unique(d, return_inverse=True)
        nd = np.bincount(di)
        Kd = np.bincount(di, weights=h).astype(int)
        md = np.bincount(di, weights=lab).astype(int)
        mix = (md > 0) & (md < nd)
        xd = np.zeros(draws)
        fixed = int((Kd[md == nd]).sum())
        if mix.any():
            xd = rng.hypergeometric(Kd[mix], nd[mix] - Kd[mix], md[mix],
                                    size=(draws, int(mix.sum()))).sum(1)
        xd = xd + fixed
        gd = 100 * (xd / n_in - (K - xd) / (n - n_in))
        nullmat_s[ki], nullmat_d[ki] = np.abs(gs), np.abs(gd)
        gap = res[k]["hit_gap_pp"]
        ps, pd_ = (float(np.percentile(np.abs(gs), 95)),
                   float(np.percentile(np.abs(gd), 95)))
        in_days = set(d[lab])
        out_days = set(d[~lab])
        out.append({
            "leg": instr, "variant": var, "window": w, "tag": tag,
            "in_rows": n_in, "out_rows": n - n_in,
            "in_paths": int(len(set(k1[idx][lab]))),
            "out_paths": int(len(set(k1[idx][~lab]))),
            "in_days": len(in_days), "out_days": len(out_days),
            "mixed_days": int(mix.sum()),
            "in_rows_on_mixed_days": int(md[mix].sum()),
            "gap_pp": gap,
            "published_null_p95": res[k]["null_p95_pp"],
            "published_clears": res[k]["clears"],
            "stratum_p95": round(ps, 2),
            "stratum_pct": round(100 * float(np.mean(np.abs(gs)
                                                     < abs(gap))), 1),
            "stratum_clears": bool(abs(gap) >= ec.SPLIT_MIN_PP
                                   and abs(gap) > ps),
            "day_p95": round(pd_, 2),
            "day_pct": round(100 * float(np.mean(np.abs(gd)
                                                 < abs(gap))), 1),
            "day_clears": bool(abs(gap) >= ec.SPLIT_MIN_PP
                               and abs(gap) > pd_),
            "passes_20_sessions": min(len(in_days), len(out_days))
            >= SESSION_FLOOR})
    write_csv("event_cells.csv", out)
    # the >= 3-of-4-legs grade: how far the legs' in-side days coincide
    shared = []
    for ckey, cv in pub["candidates"].items():
        if cv["grade"] != "candidate":
            continue
        var, tag = ckey.split("|")
        days = {}
        for leg in cv["clearing"]:
            idx = strata.get((leg, var, "forward"))
            m = memb[tag][idx]
            lab = np.array([x is True for x in m])
            days[leg] = set(date[idx][lab])
        legs = sorted(days)
        union = set().union(*days.values())
        inter = set.intersection(*days.values())
        pair = [len(days[a] & days[b]) / max(1, min(len(days[a]),
                                                    len(days[b])))
                for i, a in enumerate(legs) for b in legs[i + 1:]]
        shared.append({
            "candidate": ckey, "legs_clearing": len(legs),
            "legs": " ".join(legs),
            "in_days_per_leg": " ".join(str(len(days[l])) for l in legs),
            "distinct_days_over_legs": len(union),
            "leg_days_summed": sum(len(v) for v in days.values()),
            "days_common_to_all_clearing_legs": len(inter),
            "mean_pairwise_overlap_of_smaller_leg": round(
                float(np.mean(pair)), 3) if pair else None})
    write_csv("event_candidates_shared_days.csv", shared)
    obs_q = sum(1 for k in keys
                if abs(res[k]["hit_gap_pp"]) >= ec.SPLIT_MIN_PP)
    cs = (nullmat_s >= ec.SPLIT_MIN_PP).sum(0)
    cd = (nullmat_d >= ec.SPLIT_MIN_PP).sum(0)
    summ = {
        "reproduction": {"luck_budget_rebuilt": budget,
                         "luck_budget_published": pub["luck_budget"],
                         "measurable_cells_mismatching_published": mism},
        "draws": draws, "measurable_cells": len(keys),
        "clears_published": sum(r["published_clears"] for r in out),
        "clears_stratum": sum(r["stratum_clears"] for r in out),
        "clears_day_matched": sum(r["day_clears"] for r in out),
        "published_clears_that_fall_day_matched": sum(
            r["published_clears"] and not r["day_clears"] for r in out),
        "clears_day_matched_only": sum(
            r["day_clears"] and not r["published_clears"] for r in out),
        "clears_under_20_sessions": sum(
            r["published_clears"] and not r["passes_20_sessions"]
            for r in out),
        "field_count": {
            "observed_qualifying": obs_q,
            "stratum_null_median": float(np.median(cs)),
            "stratum_null_p95": float(np.percentile(cs, 95)),
            "day_null_median": float(np.median(cd)),
            "day_null_p95": float(np.percentile(cd, 95)),
            "pct_vs_day_null": round(100 * float(np.mean(cd < obs_q)), 1)}}
    # ---- the dev slice: us30fut, opens 2026-09-01..14, same machinery
    leg, a, b = DEV
    sel = ((df["instrument"] == leg) & (df["date"] >= a)
           & (df["date"] <= b)).to_numpy()
    dv = []
    for var in sorted(set(df.loc[sel, "variant"])):
        idx = np.where(sel & (df["variant"] == var).to_numpy())[0]
        for tag in tag_names:
            m = memb[tag][idx]
            valid = np.array([x is not None for x in m])
            ii = idx[valid]
            lab = np.array([bool(x) for x in m[valid]])
            n, n_in = len(ii), int(lab.sum())
            if n_in < ec.MIN_SIDE_N or n - n_in < ec.MIN_SIDE_N:
                continue
            h, d = hits[ii], date[ii]
            K = int(h.sum())
            gap = 100 * (h[lab].mean() - h[~lab].mean())
            rng = np.random.default_rng([AUDIT_SEED, 4, len(dv)])
            x = rng.hypergeometric(K, n - K, n_in, size=draws)
            gs = 100 * (x / n_in - (K - x) / (n - n_in))
            du, di = np.unique(d, return_inverse=True)
            nd = np.bincount(di)
            Kd = np.bincount(di, weights=h).astype(int)
            md = np.bincount(di, weights=lab).astype(int)
            mix = (md > 0) & (md < nd)
            xd = np.zeros(draws)
            if mix.any():
                xd = rng.hypergeometric(
                    Kd[mix], nd[mix] - Kd[mix], md[mix],
                    size=(draws, int(mix.sum()))).sum(1)
            xd = xd + int(Kd[md == nd].sum())
            gd = 100 * (xd / n_in - (K - xd) / (n - n_in))
            dv.append({
                "leg": leg, "variant": var, "tag": tag, "in_rows": n_in,
                "out_rows": n - n_in, "in_days": len(set(d[lab])),
                "days_in_stratum": len(du), "mixed_days": int(mix.sum()),
                "gap_pp": round(float(gap), 1),
                "stratum_p95": round(float(np.percentile(np.abs(gs), 95)),
                                     1),
                "stratum_pct": round(100 * float(np.mean(
                    np.abs(gs) < abs(gap))), 1),
                "day_p95": round(float(np.percentile(np.abs(gd), 95)), 1),
                "day_pct": round(100 * float(np.mean(
                    np.abs(gd) < abs(gap))), 1)})
    for r in dv:
        r["stratum_clears"] = bool(abs(r["gap_pp"]) >= ec.SPLIT_MIN_PP
                                   and abs(r["gap_pp"]) > r["stratum_p95"])
        r["day_clears"] = bool(abs(r["gap_pp"]) >= ec.SPLIT_MIN_PP
                               and abs(r["gap_pp"]) > r["day_p95"])
    write_csv("devslice_event_clock.csv", dv)
    summ["dev_slice"] = {
        "leg": leg, "from": a, "to": b, "cells": len(dv),
        "median_in_days": float(np.median([r["in_days"] for r in dv]))
        if dv else None,
        "clears_stratum": sum(r["stratum_clears"] for r in dv),
        "clears_day": sum(r["day_clears"] for r in dv),
        "clears_both": sum(r["stratum_clears"] and r["day_clears"]
                           for r in dv),
        "median_p95_ratio_day_over_stratum": float(np.median(
            [r["day_p95"] / r["stratum_p95"] for r in dv
             if r["stratum_p95"] > 0])) if dv else None}
    return out, summ


# ------------------------------------------------------------ the census

def stage_census(draws):
    from backtest import per_market_watch as pmw
    pub = json.load(open(os.path.join(SB, "per_market_watch.json")))
    f = pd.read_csv(pmw.CENSUS_FIRES_CSV, dtype=str, keep_default_na=False)
    f = f[f["zone"].isin(["backtest", "forward"])]
    f = f[~f["touched_0p5atr_5b_net_of_spread"].isin(["", "None"])].copy()
    f["v"] = f["touched_0p5atr_5b_net_of_spread"].isin(
        ["True", "1", "1.0"]).astype(float)
    f["date"] = f["fire_ts"].str[:10]
    out, nulls = [], {}
    split_groups = {}
    for c in pub["census_watch"]:
        key = (c["instrument"], c["window"])
        if not c["measurable"]:
            continue
        g = f[(f["instrument"] == key[0]) & (f["zone"] == key[1])]
        if key not in nulls:
            lab_u, lab = np.unique(g["signal"].to_numpy(),
                                   return_inverse=True)
            v = g["v"].to_numpy()
            n = len(v)
            nl = len(lab_u)
            _, day = np.unique(g["date"].to_numpy(), return_inverse=True)
            grp_s = (g["fire_ts"] + "|" + g["direction"]).to_numpy()
            gu, gi = np.unique(grp_s, return_inverse=True)
            gv = np.zeros(len(gu))
            gv[gi] = v
            mixed = int((np.bincount(gi, weights=v) % np.bincount(gi)
                         != 0).sum())
            split_groups[key] = {
                "fires": n, "bars_x_direction": int(len(gu)),
                "groups_with_two_or_more_signals": int(
                    (np.bincount(gi) > 1).sum()),
                "groups_with_mixed_outcome": mixed}

            def best(vv, ll):
                cnt = np.bincount(ll, minlength=nl)
                s = np.bincount(ll, weights=vv, minlength=nl)
                ok = cnt >= pmw.CENSUS_MIN_N
                return (100 * (s[ok] / cnt[ok]).max() if ok.any()
                        else np.nan)
            reg = pmw.census_selection_null(
                list(zip(g["signal"], g["v"])))
            rng = np.random.default_rng(
                [AUDIT_SEED, 5, LEGS.index(key[0]),
                 0 if key[1] == "backtest" else 1])
            a_, d_, t_ = [], [], []
            base = np.argsort(day, kind="stable")
            for _ in range(draws):
                a_.append(best(v, lab[rng.permutation(n)]))
                donor = np.lexsort((rng.random(n), day))
                ll = np.empty(n, lab.dtype)
                ll[base] = lab[donor]
                d_.append(best(v, ll))
                t_.append(best(gv[rng.permutation(len(gu))][gi], lab))
            nulls[key] = {"registered100": p95(reg), "rows": p95(a_),
                          "day": p95(d_), "together": p95(t_)}
        th = nulls[key]
        gs = g[g["signal"] == c["signal"]]
        out.append({
            "leg": key[0], "window": key[1], "signal": c["signal"],
            "n": c["n"], "rebuilt_n": len(gs),
            "sessions": int(gs["date"].nunique()),
            "net_reach_pct": c["net_reach_pct"],
            "published_null_p95": c["null_p95"],
            "rebuilt_null_p95": round(th["registered100"], 1),
            "published_beats": c["beats_field_null"],
            "p95_rows": round(th["rows"], 2),
            "p95_day": round(th["day"], 2),
            "p95_together": round(th["together"], 2),
            "beats_rows": bool(c["net_reach_pct"] > th["rows"]),
            "beats_day": bool(c["net_reach_pct"] > th["day"]),
            "beats_together": bool(c["net_reach_pct"] > th["together"]),
            "passes_20_sessions": gs["date"].nunique() >= SESSION_FLOOR})
    write_csv("census_cells.csv", out)
    summ = {"draws": draws,
            "reproduced_all": all(r["published_null_p95"]
                                  == r["rebuilt_null_p95"] for r in out),
            "co_fired_bars": {"|".join(k): v
                              for k, v in split_groups.items()},
            "published_beats": sum(r["published_beats"] for r in out),
            "beats_day": sum(r["published_beats"] and r["beats_day"]
                             for r in out),
            "beats_together": sum(r["published_beats"]
                                  and r["beats_together"] for r in out),
            "published_beats_under_20_sessions": sum(
                r["published_beats"] and not r["passes_20_sessions"]
                for r in out)}
    return out, summ


# ------------------------------------------------------------- the table

def stage_table(df, wcells, ecells, ccells):
    ins = json.load(open(os.path.join(SB, "insights.json")))
    wk = {(r["market"], r["variant"], r["session"], r["slot"]): r
          for r in wcells}
    ek = {(r["variant"], r["tag"], r["leg"], r["window"]): r
          for r in ecells}
    ck = {(r["leg"], r["window"], r["signal"]): r for r in ccells}
    a5e = {}
    p = os.path.join(ROOT, "review", "A_fixtures", "A5",
                     "demo_split_width_event_clock.csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            a5e[(r["variant"], r["tag"], r["leg"], r["window"])] = r
    a2 = {}
    p = os.path.join(ROOT, "review", "A_fixtures", "A2", "a2_gap.csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            if r["unit"] == "pts":
                a2[r["stratum"]] = r
    S, F = "stands", "falls"

    def sf(b):
        return S if b else F
    rows = []
    for c in ins["clearing"]:
        key, src = c["key"], c["source"]
        row = {"key": key, "source": src, "statistic": c["statistic"],
               "value": c["value"], "n": c.get("n"),
               "n_distinct": c.get("n_distinct"), "sessions": "",
               "current_as_published": S, "current_1000_draws": "",
               "distinct_paths": "", "day_matched": "",
               "fire_level": "", "fire_level_day": "",
               "fire_level_own_arm": "", "fire_level_day_own_arm": "",
               "floor_20_sessions": "", "note": ""}
        nc = "not computed"
        if key.startswith("pmw:"):
            body, stat = key[4:].rsplit(":", 1)
            leg, win, var, sess, slot = body.split("|")
            r = wk.get((f"{leg}|{win}", var, sess, slot))
            pre = "win" if stat == "win_rate" else "median"
            row.update({
                "sessions": r["sessions"],
                "current_1000_draws": sf(r[f"{pre}>A_rows"]),
                "distinct_paths": sf(r[f"{pre}>B_paths"]),
                "day_matched": sf(r[f"{pre}>C_rows_day"]),
                "fire_level": sf(r[f"{pre}>D_fire"]),
                "fire_level_day": sf(r[f"{pre}>E_fire_day"]),
                "fire_level_own_arm": sf(bool(r[f"{pre}_adjp_D_fire"] < 0.05)),
                "fire_level_day_own_arm": sf(bool(
                    r[f"{pre}_adjp_E_fire_day"] < 0.05)),
                "floor_20_sessions": sf(r["passes_20_sessions"]),
                "note": (f"own-arm fire-level p {r[f'{pre}_p_D_fire']}, "
                         f"selection-adjusted "
                         f"{r[f'{pre}_adjp_D_fire']}; "
                         "keep-variant row shuffle: "
                         + sf(r[f"{pre}>D0_rows_keepvariant"])
                         + f"; fires {r['distinct_fires']}; effective n "
                         f"{r['neff_mean_pts']}")})
        elif key.startswith("event:") and key != "event:luck_budget":
            var, tag, leg = key[6:].split("|")
            r = ek.get((var, tag, leg, "forward"))
            a = a5e.get((var, tag, leg, "forward"))
            row.update({
                "n": r["in_rows"], "n_distinct": r["in_paths"],
                "sessions": r["in_days"],
                "current_1000_draws": sf(r["stratum_clears"]),
                "distinct_paths": (sf(a["clears_together"] == "True")
                                   if a else nc + " (tag not in brief "
                                   "A5's run)"),
                "day_matched": sf(r["day_clears"]),
                "fire_level": nc + " (not a selection null; one test "
                                   "per cell)",
                "fire_level_day": nc + " (as left)",
                "floor_20_sessions": sf(r["passes_20_sessions"]),
                "note": f"in-side days {r['in_days']}, days holding both "
                        f"sides {r['mixed_days']}"})
        elif key.startswith("census:"):
            leg, win, sig = key[7:].split("|")
            r = ck.get((leg, win, sig))
            row.update({
                "sessions": r["sessions"],
                "current_1000_draws": sf(r["beats_rows"]),
                "distinct_paths": nc + " (fires, not journal rows; see "
                                       "fire level)",
                "day_matched": sf(r["beats_day"]),
                "fire_level": sf(r["beats_together"]),
                "fire_level_day": nc,
                "floor_20_sessions": sf(r["passes_20_sessions"]),
                "note": "fire level here = signals co-fired on one bar "
                        "and direction share their outcome"})
        elif key.startswith("vol:"):
            var, _b, leg = key[4:].split("|")
            r = a2.get(f"{var}|{leg}|forward")
            if r:
                row.update({
                    "sessions": r["top_days"],
                    "n_distinct": r["top_paths"],
                    "current_1000_draws": nc,
                    "distinct_paths": sf(r["strat_clears"] == "True"),
                    "day_matched": sf(r["dm_clears"] == "True"),
                    "fire_level": nc + " (one arm per stratum)",
                    "fire_level_day": nc,
                    "floor_20_sessions": sf(int(r["top_days"])
                                            >= SESSION_FLOOR),
                    "note": "from brief A2's fixture a2_gap.csv, points "
                            "unit; A2 shows the reading reverses in ATR "
                            "units"})
        else:
            why = {
                "narrative_survey.md": "rows are engine follow-through "
                "events, not in the journal or any row file",
                "zone_anatomy.md": "unit is the 1M bar; needs the store "
                "and the zone registry",
                "journal_survey.md": "pooled-leg sentence cells against "
                "member-median floors; member books not stored",
                "scalp_tp_ladder.md (via WATCH hand-offs)": "rung rows "
                "are per-fire re-simulations, not journal rows",
                "scalp_risk_grid.md": "grid rows are re-simulations, not "
                "journal rows",
                "h6_refinement.md": "field count over census splits; "
                "not rebuilt",
                "event_clock.md": "field count; see event_summary "
                "field_count (day-matched count null computed)",
            }.get(src, "not rebuilt")
            for k in ("current_1000_draws", "distinct_paths", "day_matched",
                      "fire_level", "fire_level_day", "fire_level_own_arm",
                      "fire_level_day_own_arm", "floor_20_sessions"):
                row[k] = f"{nc} ({why})"
        for k in ("fire_level_own_arm", "fire_level_day_own_arm"):
            if row[k] == "":
                row[k] = nc + " (WATCH field only)"
        rows.append(row)
    write_csv("clears_table.csv", rows)
    # each WATCH clear beside its own arm's unconditional statistic in
    # the same leg and window (distinct paths inside the arm)
    arm, armx = {}, {}
    for (leg, win, var), g in df.groupby(["instrument", "window",
                                          "variant"]):
        v = g.drop_duplicates("k1")["pts"].to_numpy()
        arm[(leg, win, var)] = (round(float((v > 0).mean()), 3),
                                round(float(np.median(v)), 2), len(v))
        gd = g.drop_duplicates("k1")
        at = pd.to_numeric(gd["atr_entry"], errors="coerce")
        armx[(leg, win, var)] = (
            round(float(np.nanmedian(gd["pts"] / at)), 3),
            round(float(np.nanmedian(at)), 2))
    own = []
    for c in ins["clearing"]:
        if not c["key"].startswith("pmw:"):
            continue
        body, stat = c["key"][4:].rsplit(":", 1)
        leg, win, var, sess, slot = body.split("|")
        a = arm[(leg, win, var)]
        r = wk[(f"{leg}|{win}", var, sess, slot)]
        pre = "win" if stat == "win_rate" else "median"
        own.append({"key": c["key"], "variant": var, "statistic": stat,
                    "cell_value": c["value"],
                    "arm_value_same_leg_window": a[0] if stat == "win_rate"
                    else a[1], "arm_paths": a[2],
                    "cell_paths": r["distinct_paths"],
                    "cell_sessions": r["sessions"],
                    "published_field_null_p95": None,
                    "cell_median_atr_units": r["median_atr_units"],
                    "arm_median_atr_units": armx[(leg, win, var)][0],
                    "cell_median_atr_at_entry": r["median_atr_at_entry"],
                    "arm_median_atr_at_entry": armx[(leg, win, var)][1],
                    "own_arm_fire_p": r[f"{pre}_p_D_fire"],
                    "own_arm_fire_adj_p": r[f"{pre}_adjp_D_fire"],
                    "arm_value_alone_beats_published_null": None})
    pubm = json.load(open(os.path.join(SB, "per_market_watch.json")))[
        "markets"]
    for o in own:
        leg, win = o["key"][4:].split("|")[:2]
        m = pubm[f"{leg}|{win}"]
        t = (m["null_best_win_p95"] if o["statistic"] == "win_rate"
             else m["null_best_median_p95"])
        o["published_field_null_p95"] = t
        o["arm_value_alone_beats_published_null"] = bool(
            o["arm_value_same_leg_window"] > t)
    write_csv("watch_clears_vs_own_arm.csv", own)
    cols = ("current_as_published", "current_1000_draws", "distinct_paths",
            "day_matched", "fire_level", "fire_level_day",
            "fire_level_own_arm", "fire_level_day_own_arm", "floor_20_sessions")
    by = {}
    for r in rows:
        b = by.setdefault(r["source"], {"clears": 0, **{
            c: {"stands": 0, "falls": 0, "not computed": 0} for c in cols}})
        b["clears"] += 1
        for c in cols:
            v = r[c]
            b[c]["stands" if v == S else "falls" if v == F
                 else "not computed"] += 1
    tot = {"clears": len(rows), **{c: {
        k: sum(b[c][k] for b in by.values())
        for k in ("stands", "falls", "not computed")} for c in cols}}
    # stands under every computed alternative
    def all_std(r):
        vals = [r[c] for c in cols[1:] if r[c] in (S, F)]
        return bool(vals) and all(v == S for v in vals)
    tot["computed_on_at_least_one_alternative"] = sum(
        1 for r in rows if any(r[c] in (S, F) for c in cols[1:]))
    tot["stands_on_every_alternative_computed"] = sum(
        1 for r in rows if all_std(r))
    return rows, {"by_source": by, "total": tot}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--stages", default="watch,event,census,table")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    stages = a.stages.split(",")
    t0 = time.time()
    df, jm = load_journal()
    print(f"journal: {jm} ({round(time.time() - t0)}s)", flush=True)
    summary = {"journal": jm, "audit_seed": AUDIT_SEED, "draws": a.draws,
               "head": os.popen(f"git -C {ROOT} rev-parse HEAD"
                                ).read().strip()}
    cdir = os.environ.get("A3_CACHE") or os.path.join(
        __import__("tempfile").gettempdir(), "a3_cache")
    os.makedirs(cdir, exist_ok=True)
    cache = os.path.join(cdir, "a3_stage_cache.pkl")
    st = pickle.load(open(cache, "rb")) if os.path.exists(cache) else {}
    if "watch" in stages:
        st["watch"] = stage_watch(df, a.draws)
    if "event" in stages:
        st["event"] = stage_event(df, a.draws)
        print("  event:", json.dumps(st["event"][1])[:600], flush=True)
    if "census" in stages:
        st["census"] = stage_census(a.draws)
        print("  census:", json.dumps(st["census"][1])[:400], flush=True)
    pickle.dump(st, open(cache, "wb"))
    if "table" in stages:
        rows, tsum = stage_table(df, st["watch"][0], st["event"][0],
                                 st["census"][0])
        summary["table"] = tsum
    summary["watch"] = st["watch"][1]
    summary["event"] = st["event"][1]
    summary["census"] = st["census"][1]
    # floors and effective n over the WATCH field
    wc = st["watch"][0]
    f45 = [r for r in wc if r["passes_45_rows"]]
    summary["floors_watch_cells"] = {
        "measurable_cells": len(wc),
        "pass_45_distinct_paths": len(f45),
        "pass_45_but_under_20_sessions": sum(
            not r["passes_20_sessions"] for r in f45),
        "pass_20_sessions": sum(r["passes_20_sessions"] for r in wc),
        "by_window": {w: {
            "cells": sum(r["window"] == w for r in wc),
            "pass_45": sum(r["window"] == w and r["passes_45_rows"]
                           for r in wc),
            "pass_45_under_20_sessions": sum(
                r["window"] == w and r["passes_45_rows"]
                and not r["passes_20_sessions"] for r in wc),
            "pass_20_sessions": sum(r["window"] == w
                                    and r["passes_20_sessions"]
                                    for r in wc)}
            for w in ("backtest", "forward")}}
    rat = np.array([r["neff_ratio_mean"] for r in wc
                    if r["neff_ratio_mean"] is not None])
    ratw = np.array([r["neff_ratio_win"] for r in wc
                     if r["neff_ratio_win"] is not None])
    q = lambda x: {f"p{p}": round(float(np.percentile(x, p)), 3)
                   for p in (5, 25, 50, 75, 95)}
    summary["effective_n_watch_cells"] = {
        "cells_with_estimate": int(len(rat)),
        "ratio_neff_over_n_mean_pts": q(rat),
        "ratio_neff_over_n_win": q(ratw),
        "cells_with_ratio_below_half_mean_pts": int((rat < 0.5).sum()),
        "cells_45_paths_with_neff_below_45": sum(
            1 for r in wc if r["passes_45_rows"]
            and r["neff_mean_pts"] is not None
            and r["neff_mean_pts"] < TRACK_MIN_N)}
    write_json("summary.json", summary)
    print(f"done in {round(time.time() - t0)}s")


if __name__ == "__main__":
    main()
