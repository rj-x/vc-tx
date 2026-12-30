"""A2 — Units and statistics: register 130 re-read under "nulls, not units".

Stream A brief A2 (docs/PROGRAMME_PLAN.md). READ-ONLY audit script: it
reads the journal, the 15M store (through backtest.vol_regime's own
percentile function), the emitted vol_regime.json and one A0 fixture,
and writes ONLY under review/A_fixtures/A2/. It fixes nothing and
registers nothing.

What it does
------------
1. Rebuilds register 130's strata exactly as backtest/vol_regime.py
   defines them: four legs; every variant in the journal; rows opening
   in the lockbox span dropped (engine.store_loader.in_lockbox_span's
   boundaries); window = backtest (open < lockbox boundary) or forward
   (open >= go-live); atr_entry present; atr_pctl from
   vol_regime.atr_pctl_fn; bucket from vol_regime.bucket_of; stratum =
   (variant, leg, window); distinct paths per register 113 (path key
   open_ts|direction|points, first occurrence kept).
   The journal is read with a plain csv reader, NOT through
   backtest.journal_io.open_journal, because that door writes
   reports/lab/journal_reads.json and this brief may not write there.
2. Checks the rebuild against reports/scoreboard/vol_regime.json (every
   cell's n / n_distinct / median / win rate / net, every gate's gap and
   null p95) -> a2_reproduction.csv.
3. Per bucket per stratum, in POINTS and in ATR-AT-ENTRY units
   (points / atr_entry, per row): n rows, distinct paths, distinct UTC
   days; median; win rate; expectancy term; worst ISO week; tail-carry
   on both sides -> a2_bucket_stats.csv.
4. Each bucket statistic against two nulls, both on distinct paths:
   DAY  — bucket labels permuted within each UTC day of the stratum;
   STRAT — bucket labels permuted across the whole stratum.
5. Register 130's own statistic (the rest's median minus the top
   bucket's) in both units against three nulls -> a2_gap.csv.
6. The row file (one row per journal row used) and a manifest.

Seeds (AUDIT seeds, not registered ones)
----------------------------------------
AUDIT_SEED = 1302. Every permutation stream is
numpy.random.default_rng([AUDIT_SEED, scheme, crc32(stratum key)]),
scheme 1 = DAY, 2 = STRAT, 3 = day-matched gap, 4 = cut sensitivity.
N_PERM = 1000 draws per stream. The reproduction of the emitted null
uses vol_regime's own registered seeds (NULL_SEEDS, 0..99) and
RandomState, verbatim.

Run:  venv/bin/python tools/audit/a2_units.py
"""

import csv
import gzip
import hashlib
import io
import json
import os
import sys
import zlib

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

import backtest.vol_regime as vr                      # noqa: E402
from engine.store_loader import in_lockbox_span, zones  # noqa: E402

OUT = os.path.join(ROOT, "review", "A_fixtures", "A2")
TRADES = os.path.join(ROOT, "reports", "trades.csv")
VOLJSON = os.path.join(ROOT, "reports", "scoreboard", "vol_regime.json")
BOOK = os.path.join(ROOT, "tests", "fixtures", "A0",
                    "brandom_book_us30fut_seed60.csv")

AUDIT_SEED = 1302
N_PERM = 1000
BUCKETS = ("<50", "50-80", "80-95", ">=95")
TOP = 3
MIN_N = vr.MIN_TOP_N            # 10, the module's measurability floor
ROLL_NOTE_FROM = "2026-12-16"   # plan section 12 item 4: tape past this
                                # date carries the roll-contamination note
HEADLINE = ("R-SCALP-H6", "R-SCALP-H6-REF", "R-OP2")
STATS = ("median", "win", "exp", "worst_week", "tc_win", "tc_loss")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rng_for(scheme, key):
    return np.random.default_rng(
        [AUDIT_SEED, scheme, zlib.crc32(key.encode())])


# ------------------------------------------------------------- the rows

def load_rows():
    """Journal rows exactly as vol_regime.journal_rows keeps them."""
    z = zones()
    boundary, gl = z["working_end"], z["go_live"]
    with open(TRADES) as f:
        lines = [l for l in f if not l.startswith("#")]
    recs = list(csv.DictReader(lines))
    df = pd.DataFrame(recs)
    df.insert(0, "journal_row", np.arange(len(df)))   # 0-based data row
    t = pd.to_datetime(df["open_ts"], utc=True)
    lock = (t >= boundary) & (t < gl)
    # the vectorised span must be the shared helper's span
    rs = np.random.RandomState(AUDIT_SEED)
    for i in rs.choice(len(df), 3000, replace=False):
        assert bool(lock.iloc[i]) == in_lockbox_span(df["open_ts"].iloc[i])
    keep = (df["instrument"].isin(vr.INSTRUMENTS) & ~lock
            & ~df["atr_entry"].isin(["", "None"]))
    n_lock = int((df["instrument"].isin(vr.INSTRUMENTS) & lock).sum())
    df = df[keep].copy()
    t = t[keep]
    df["window"] = np.where(t < boundary, "backtest", "forward")
    df["pts"] = df["points"].astype(float)
    df["atr"] = df["atr_entry"].astype(float)
    assert (df["atr"] > 0).all()
    df["pts_atr"] = df["pts"] / df["atr"]
    ns = t.dt.as_unit("ns").astype("int64").to_numpy()
    pct = np.empty(len(df))
    for leg in vr.INSTRUMENTS:
        f = vr.atr_pctl_fn(leg)
        ix = np.flatnonzero((df["instrument"] == leg).to_numpy())
        atr = df["atr"].to_numpy()
        for i in ix:
            v = f(int(ns[i]), float(atr[i]))
            pct[i] = np.nan if v is None else v
    df["atr_pctl"] = pct
    df["bucket"] = [vr.bucket_of(p) for p in pct]
    df["day_utc"] = df["open_ts"].str[:10]
    iso = t.dt.isocalendar()
    df["iso_week"] = (iso["year"].astype(str) + "-W"
                      + iso["week"].astype(str).str.zfill(2)).to_numpy()
    df["path_key"] = (df["open_ts"] + "|" + df["direction"] + "|"
                      + df["points"])
    df["stratum"] = df["variant"] + "|" + df["instrument"] + "|" + df["window"]
    df["distinct_kept"] = (~df.duplicated(["stratum", "path_key"])).astype(int)
    return df.reset_index(drop=True), n_lock


# ------------------------------------------------------- the statistics

def stats(v, w, nw):
    """The six statistics of one bucket in one unit.
    v: per-path values; w: per-path week index; nw: number of weeks.
    win = share > 0; loss = share < 0 (a zero is neither).
    exp = win x median(win) - loss x median(|loss|).
    worst_week = the lowest ISO-week sum among weeks holding a path.
    tc_win = largest win / gross win; tc_loss = largest loss / gross loss.
    """
    n = len(v)
    if n == 0:
        return (np.nan,) * 6
    pos, neg = v[v > 0], v[v < 0]
    win, loss = len(pos) / n, len(neg) / n
    exp = ((win * np.median(pos) if len(pos) else 0.0)
           - (loss * np.median(-neg) if len(neg) else 0.0))
    ws = np.bincount(w, weights=v, minlength=nw)
    wc = np.bincount(w, minlength=nw)
    worst = ws[wc > 0].min()
    tcw = pos.max() / pos.sum() if len(pos) else np.nan
    tcl = neg.min() / neg.sum() if len(neg) else np.nan
    return (float(np.median(v)), win, exp, float(worst), tcw, tcl)


def day_perm(lab, day, rng):
    """Labels permuted within each day. `day` integer-coded."""
    base = np.argsort(day, kind="stable")
    order = np.lexsort((rng.random(len(lab)), day))
    out = np.empty_like(lab)
    out[base] = lab[order]
    return out


def gap(x, lab):
    """Register 130's degradation: rest median minus top median; nan when
    either side holds fewer than MIN_N distinct paths."""
    top = lab == TOP
    if top.sum() < MIN_N or (~top).sum() < MIN_N:
        return np.nan
    return float(np.median(x[~top]) - np.median(x[top]))


def null_summary(obs, null):
    null = null[~np.isnan(null)]
    if obs is None or np.isnan(obs) or len(null) == 0:
        return {"p05": None, "p50": None, "p95": None, "pct": None,
                "pct_le": None, "hi": None, "lo": None}
    p05, p50, p95 = np.percentile(null, [5, 50, 95])
    return {"p05": float(p05), "p50": float(p50), "p95": float(p95),
            "pct": round(100 * float(np.mean(null < obs)), 1),
            "pct_le": round(100 * float(np.mean(null <= obs)), 1),
            "hi": bool(obs > p95), "lo": bool(obs < p05)}


# ------------------------------------------- reproduction of the emission

def emitted_null(x_path, pid, lab_rows, rounded):
    """vol_regime.stratum_null re-expressed on arrays: labels permuted
    over ROWS with the registered seeds, distinct paths taken inside
    each fake cell. rounded=True applies the module's 2-dp rounding
    (points); False leaves the medians unrounded (the ATR unit, as
    backtest/row_review.py does)."""
    out = []
    for seed in vr.NULL_SEEDS:
        perm = np.random.RandomState(seed).permutation(len(lab_rows))
        fake = lab_rows[perm]
        top = np.unique(pid[fake == TOP])
        rest = np.unique(pid[fake != TOP])
        if len(top) < MIN_N or len(rest) < MIN_N:
            out.append(np.nan)
            continue
        mt, mr = np.median(x_path[top]), np.median(x_path[rest])
        if rounded:
            out.append(round(round(float(mr), 2) - round(float(mt), 2), 2))
        else:
            out.append(float(mr - mt))
    return np.array(out, float)


def reproduce(df, art):
    """Compare the rebuild with the emitted vol_regime.json."""
    rows = []
    for key, d in df.groupby("stratum", sort=True):
        var, leg, w = key.split("|")
        for b in BUCKETS:
            sel = d[d["bucket"] == b]
            if not len(sel):
                continue
            ded = sel[sel["distinct_kept"] == 1]["pts"].to_numpy()
            mine = {"n": len(sel), "n_distinct": len(ded),
                    "net": round(float(ded.sum()), 1),
                    "median": round(float(np.median(ded)), 2),
                    "win_rate": round(float((ded > 0).mean()), 3)}
            em = art["cells"].get("|".join((leg, var, w, b)))
            for f, v in mine.items():
                ev = None if em is None else em.get(f)
                rows.append({"kind": "cell", "key": f"{key}|{b}",
                             "field": f, "rebuilt": v, "emitted": ev,
                             "match": ev is not None
                             and abs(v - ev) < 1e-9})
    return rows


# ------------------------------------------------------------- the engine

def run_stratum(key, d):
    """All per-bucket statistics, both nulls, and the gap readings for
    one stratum. d: the stratum's journal rows (bucket never None)."""
    lab_rows = d["bucket"].map({b: i for i, b in enumerate(BUCKETS)}) \
        .to_numpy()
    pid_rows = pd.factorize(d["path_key"])[0]
    k = d[d["distinct_kept"] == 1]
    assert len(k) == pid_rows.max() + 1
    # a path key carries one bucket and one ATR (checked, not assumed)
    assert d.groupby("path_key")["bucket"].nunique().max() == 1
    assert d.groupby("path_key")["atr"].nunique().max() == 1
    lab = k["bucket"].map({b: i for i, b in enumerate(BUCKETS)}).to_numpy()
    day = pd.factorize(k["day_utc"])[0]
    wk_lab, wk_names = pd.factorize(k["iso_week"])
    nw = len(wk_names)
    X = {"pts": k["pts"].to_numpy(), "atr": k["pts_atr"].to_numpy()}
    n_rows = np.bincount(lab_rows, minlength=4)

    # observed
    obs = {}
    for b in range(4):
        m = lab == b
        for u, x in X.items():
            obs[(b, u)] = stats(x[m], wk_lab[m], nw)
    # which week is the worst one
    worst_name = {}
    for b in range(4):
        m = lab == b
        for u, x in X.items():
            if m.sum():
                ws = np.bincount(wk_lab[m], weights=x[m], minlength=nw)
                wc = np.bincount(wk_lab[m], minlength=nw)
                ws[wc == 0] = np.inf
                worst_name[(b, u)] = wk_names[int(np.argmin(ws))]

    # nulls on distinct paths
    nulls = {}
    gap_null = {}
    for scheme, name in ((1, "day"), (2, "strat")):
        rng = rng_for(scheme, key)
        acc = {(b, u): np.empty((N_PERM, 6)) for b in range(4) for u in X}
        g = {u: np.empty(N_PERM) for u in X}
        for i in range(N_PERM):
            fake = (day_perm(lab, day, rng) if name == "day"
                    else lab[rng.permutation(len(lab))])
            for b in range(4):
                m = fake == b
                for u, x in X.items():
                    acc[(b, u)][i] = stats(x[m], wk_lab[m], nw)
            for u, x in X.items():
                g[u][i] = gap(x, fake)
        nulls[name] = acc
        gap_null[name] = g

    # day structure per bucket
    days_all = pd.Series(day)
    bucket_rows = []
    kinds_per_day = pd.crosstab(day, lab)
    for b in range(4):
        m = lab == b
        if n_rows[b] == 0:
            continue
        own_days = np.unique(day[m])
        mixed = [dd for dd in own_days
                 if (kinds_per_day.loc[dd] > 0).sum() > 1]
        on_mixed = int(np.isin(day[m], mixed).sum())
        for u in X:
            o = obs[(b, u)]
            rec = {"stratum": key, "bucket": BUCKETS[b], "unit": u,
                   "n_rows": int(n_rows[b]), "n_paths": int(m.sum()),
                   "n_days": int(len(own_days)),
                   "n_days_shared": int(len(mixed)),
                   "paths_on_shared_days": on_mixed,
                   "worst_week_label": worst_name.get((b, u))}
            for j, s in enumerate(STATS):
                rec[s] = o[j]
                for nn in ("day", "strat"):
                    ns_ = null_summary(o[j], nulls[nn][(b, u)][:, j])
                    for f in ("p05", "p50", "p95", "pct", "pct_le",
                              "hi", "lo"):
                        rec[f"{s}_{nn}_{f}"] = ns_[f]
            rec["measurable"] = bool(m.sum() >= MIN_N)
            bucket_rows.append(rec)

    # register 130's own statistic, three nulls, two units
    gap_rows = []
    top_days = np.unique(day[lab == TOP])
    dm = np.isin(day, top_days)
    x_path = {"pts": k["pts"].to_numpy(), "atr": k["pts_atr"].to_numpy()}
    cut = (k["day_utc"] < ROLL_NOTE_FROM).to_numpy()
    for u, x in X.items():
        g_obs = gap(x, lab)
        rec = {"stratum": key, "unit": u,
               "top_paths": int((lab == TOP).sum()),
               "rest_paths": int((lab != TOP).sum()),
               "top_days": int(len(top_days)),
               "stratum_days": int(len(np.unique(day))),
               "rest_paths_on_top_days": int((dm & (lab != TOP)).sum()),
               "gap": None if np.isnan(g_obs) else g_obs}
        # (a) the emitted null: rows permuted, registered seeds
        en = emitted_null(x_path[u], pid_rows, lab_rows, rounded=(u == "pts"))
        s = null_summary(g_obs, en)
        rec.update({"emitted_p95": s["p95"], "emitted_pct": s["pct"],
                    "emitted_clears": s["hi"]})
        # (b) the same construction on distinct paths, audit seeds
        s = null_summary(g_obs, gap_null["strat"][u])
        rec.update({"strat_p95": s["p95"], "strat_pct": s["pct"],
                    "strat_clears": s["hi"]})
        # (c) within-day permutation, whole stratum
        s = null_summary(g_obs, gap_null["day"][u])
        rec.update({"day_p95": s["p95"], "day_pct": s["pct"],
                    "day_clears": s["hi"]})
        # (d) day-matched: only days holding a top-bucket path; labels
        #     permuted within the day (row_review.day_matched/day_null)
        g_dm = gap(x[dm], lab[dm])
        rng = rng_for(3, key + "|" + u)
        nd = np.array([gap(x[dm], day_perm(lab[dm], day[dm], rng))
                       for _ in range(N_PERM)]) if not np.isnan(g_dm) \
            else np.array([])
        s = null_summary(g_dm, nd)
        rec.update({"dm_gap": None if np.isnan(g_dm) else g_dm,
                    "dm_p95": s["p95"], "dm_pct": s["pct"],
                    "dm_clears": s["hi"]})
        # (e) the same day-matched reading on opens before the roll note
        c = dm & cut
        g_c = gap(x[c], lab[c])
        rng = rng_for(4, key + "|" + u)
        nc = np.array([gap(x[c], day_perm(lab[c], day[c], rng))
                       for _ in range(N_PERM)]) if not np.isnan(g_c) \
            else np.array([])
        s = null_summary(g_c, nc)
        rec.update({"dm_cut_gap": None if np.isnan(g_c) else g_c,
                    "dm_cut_p95": s["p95"], "dm_cut_pct": s["pct"],
                    "dm_cut_clears": s["hi"],
                    "dm_cut_top_paths": int((c & (lab == TOP)).sum())})
        gap_rows.append(rec)
    return bucket_rows, gap_rows


# ------------------------------------------------------------- the book

def random_book(df):
    """The A0 fixture book (B-RANDOM seed 60, us30fut, replayed under
    R-SCALP-H6) beside the arm it shares management with. Points only:
    the fixture carries no ATR at entry."""
    z = zones()
    b = pd.read_csv(BOOK)
    t = pd.to_datetime(b["entry_ts"], utc=True)
    b = b[t >= z["go_live"]].copy()
    t = t[t >= z["go_live"]]
    iso = t.dt.isocalendar()
    wk = pd.factorize(iso["year"].astype(str) + "-W"
                      + iso["week"].astype(str).str.zfill(2))[0]
    out = []
    s = stats(b["pts"].to_numpy(float), wk, wk.max() + 1)
    out.append({"book": "B-RANDOM seed 60 (A0 fixture), R-SCALP-H6 "
                        "management, us30fut, forward", "n": len(b),
                **dict(zip(STATS, s))})
    for arm in ("R-SCALP-H6", "R-SCALP-H6-REF"):
        d = df[(df["stratum"] == f"{arm}|us30fut|forward")
               & (df["distinct_kept"] == 1)]
        wk = pd.factorize(d["iso_week"])[0]
        s = stats(d["pts"].to_numpy(), wk, wk.max() + 1)
        out.append({"book": f"{arm}, us30fut, forward, all buckets",
                    "n": len(d), **dict(zip(STATS, s))})
    return out


def cost_share(df):
    """What each unit still carries, per bucket (headline arms, forward,
    distinct paths): the median ATR at entry (the points unit's scale),
    the journal's own spread_x_atr (the fixed per-trade spread as a
    share of ATR — the ATR unit's residue), and for target exits the
    fixed shortfall 0.5 x ATR - points."""
    out = []
    d = df[(df["distinct_kept"] == 1) & (df["window"] == "forward")
           & df["variant"].isin(HEADLINE)]
    for (var, leg), g in d.groupby(["variant", "instrument"], sort=True):
        for b in BUCKETS:
            x = g[g["bucket"] == b]
            if not len(x):
                continue
            tg = x[x["exit_reason"] == "target"]
            sxa = pd.to_numeric(x["spread_x_atr"], errors="coerce")
            out.append({
                "variant": var, "instrument": leg, "bucket": b,
                "n_paths": len(x),
                "median_atr_entry": float(x["atr"].median()),
                "median_spread_x_atr": float(sxa.median()),
                "n_target_exits": len(tg),
                "median_target_shortfall_pts":
                    float((0.5 * tg["atr"] - tg["pts"]).median())
                    if len(tg) else None})
    return out


# -------------------------------------------------------------- writing

def write_csv(name, rows, cols=None):
    cols = cols or list(rows[0].keys())
    path = os.path.join(OUT, name)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: ("" if r.get(c) is None else
                            (f"{r[c]:.6g}" if isinstance(r[c], float)
                             else r[c])) for c in cols})
    return path


def write_rows(df):
    cols = ["journal_row", "instrument", "variant", "sentence_id", "window",
            "open_ts", "close_ts", "direction", "session", "exit_reason",
            "points", "atr_entry", "points_atr", "atr_pctl", "bucket",
            "day_utc", "iso_week", "path_key", "distinct_kept"]
    d = df.assign(points_atr=df["pts_atr"].round(6))
    buf = io.StringIO()
    d.to_csv(buf, columns=cols, index=False, lineterminator="\n")
    path = os.path.join(OUT, "a2_rows.csv.gz")
    with open(path, "wb") as raw:                    # mtime 0: byte-stable
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0,
                           filename="") as g:
            g.write(buf.getvalue().encode())
    return path


def f(v, fmt="+.2f"):
    return "—" if v is None or (isinstance(v, float) and np.isnan(v)) \
        else format(v, fmt)


def tables(bstats, gaps, book, repro, meta, cost):
    B = {(r["stratum"], r["bucket"], r["unit"]): r for r in bstats}
    G = {(r["stratum"], r["unit"]): r for r in gaps}
    L = ["# A2 tables (GENERATED by tools/audit/a2_units.py — do not edit)",
         "", f"Journal sha256 `{meta['journal_sha'][:12]}`; "
         f"{meta['rows_used']} rows used; audit seed {AUDIT_SEED}; "
         f"{N_PERM} permutations per null.", ""]

    L += ["## T1. Register 130's statistic (rest median minus top-bucket "
          "median), forward window, both units, each null", "",
          "| arm | leg | top paths (days) | gap pts | emitted p95 | clears "
          "| gap xATR | row-null p95 | clears | day-matched gap pts | p95 "
          "| clears | day-matched gap xATR | p95 | clears |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for var in HEADLINE:
        for leg in vr.INSTRUMENTS:
            key = f"{var}|{leg}|forward"
            p, a = G.get((key, "pts")), G.get((key, "atr"))
            if p is None:
                continue
            yn = lambda v: "—" if v is None else ("YES" if v else "no")
            L.append(
                f"| {var} | {leg} | {p['top_paths']} ({p['top_days']}) "
                f"| {f(p['gap'])} | {f(p['emitted_p95'])} "
                f"| {yn(p['emitted_clears'])} "
                f"| {f(a['gap'], '+.3f')} | {f(a['emitted_p95'], '+.3f')} "
                f"| {yn(a['emitted_clears'])} "
                f"| {f(p['dm_gap'])} | {f(p['dm_p95'])} "
                f"| {yn(p['dm_clears'])} "
                f"| {f(a['dm_gap'], '+.3f')} | {f(a['dm_p95'], '+.3f')} "
                f"| {yn(a['dm_clears'])} |")

    L += ["", "## T2. Per bucket, points and ATR-at-entry side by side "
          "(forward window; distinct paths)", "",
          "pct = percentile of the observed value in the bucket's own "
          "within-day permutation null (share of draws strictly below).",
          "",
          "| arm | leg | bucket | rows / paths / days | median pts | xATR "
          "| pct pts | pct xATR | win | pct | exp pts | xATR | pct pts "
          "| pct xATR | worst week pts | xATR | tail-carry win pts | xATR "
          "| tail-carry loss pts | xATR |",
          "|" + "---|" * 20]
    for var in HEADLINE:
        for leg in vr.INSTRUMENTS:
            key = f"{var}|{leg}|forward"
            for b in BUCKETS:
                p, a = B.get((key, b, "pts")), B.get((key, b, "atr"))
                if p is None:
                    continue
                ww = (f"{f(p['worst_week'], '+.1f')} ({p['worst_week_label']})",
                      f"{f(a['worst_week'], '+.2f')} ({a['worst_week_label']})")
                L.append(
                    f"| {var} | {leg} | {b} "
                    f"| {p['n_rows']} / {p['n_paths']} / {p['n_days']} "
                    f"| {f(p['median'])} | {f(a['median'], '+.3f')} "
                    f"| {f(p['median_day_pct'], '.1f')} "
                    f"| {f(a['median_day_pct'], '.1f')} "
                    f"| {f(100 * p['win'], '.1f')}% "
                    f"| {f(p['win_day_pct'], '.1f')} "
                    f"| {f(p['exp'])} | {f(a['exp'], '+.3f')} "
                    f"| {f(p['exp_day_pct'], '.1f')} "
                    f"| {f(a['exp_day_pct'], '.1f')} "
                    f"| {ww[0]} | {ww[1]} "
                    f"| {f(p['tc_win'], '.3f')} | {f(a['tc_win'], '.3f')} "
                    f"| {f(p['tc_loss'], '.3f')} | {f(a['tc_loss'], '.3f')} |")

    L += ["", "## T3. Days each bucket sits on, and the two nulls beside "
          "each other (forward; median; null p05 / p95)", "",
          "| arm | leg | bucket | paths | days | days shared with another "
          "bucket | paths on shared days | median pts | stratum null "
          "p05..p95 | day null p05..p95 | median xATR | stratum null "
          "p05..p95 | day null p05..p95 |",
          "|" + "---|" * 13]
    for var in HEADLINE:
        for leg in vr.INSTRUMENTS:
            key = f"{var}|{leg}|forward"
            for b in BUCKETS:
                p, a = B.get((key, b, "pts")), B.get((key, b, "atr"))
                if p is None:
                    continue
                L.append(
                    f"| {var} | {leg} | {b} | {p['n_paths']} "
                    f"| {p['n_days']} | {p['n_days_shared']} "
                    f"| {p['paths_on_shared_days']} "
                    f"| {f(p['median'])} "
                    f"| {f(p['median_strat_p05'])}..{f(p['median_strat_p95'])} "
                    f"| {f(p['median_day_p05'])}..{f(p['median_day_p95'])} "
                    f"| {f(a['median'], '+.3f')} "
                    f"| {f(a['median_strat_p05'], '+.3f')}.."
                    f"{f(a['median_strat_p95'], '+.3f')} "
                    f"| {f(a['median_day_p05'], '+.3f')}.."
                    f"{f(a['median_day_p95'], '+.3f')} |")

    L += ["", "## T4. The random book beside the arm (us30fut, forward, "
          "points)", "",
          "| book | n | median | win | exp | worst week | tail-carry win "
          "| tail-carry loss |", "|---|---|---|---|---|---|---|---|"]
    for r in book:
        L.append(f"| {r['book']} | {r['n']} | {f(r['median'])} "
                 f"| {f(100 * r['win'], '.1f')}% | {f(r['exp'])} "
                 f"| {f(r['worst_week'], '+.1f')} | {f(r['tc_win'], '.3f')} "
                 f"| {f(r['tc_loss'], '.3f')} |")
    L += ["", "## T5. What each unit still carries (forward, distinct "
          "paths)", "",
          "| arm | leg | bucket | paths | median ATR at entry | median "
          "spread / ATR | target exits | median 0.5xATR minus points on "
          "target exits |", "|---|---|---|---|---|---|---|---|"]
    for r in cost:
        L.append(f"| {r['variant']} | {r['instrument']} | {r['bucket']} "
                 f"| {r['n_paths']} | {f(r['median_atr_entry'], '.2f')} "
                 f"| {f(r['median_spread_x_atr'], '.3f')} "
                 f"| {r['n_target_exits']} "
                 f"| {f(r['median_target_shortfall_pts'], '.2f')} |")
    L.append("")
    path = os.path.join(OUT, "a2_tables.md")
    with open(path, "w") as fh:
        fh.write("\n".join(L))
    return path


def agreement(bstats, gaps):
    """Where the two units agree and where they do not."""
    B = {}
    for r in bstats:
        B.setdefault((r["stratum"], r["bucket"]), {})[r["unit"]] = r
    out = {"cells_measurable": 0}
    dis = []
    for (key, b), d in sorted(B.items()):
        p, a = d["pts"], d["atr"]
        if not p["measurable"]:
            continue
        out["cells_measurable"] += 1
        for s in ("median", "exp", "worst_week", "tc_win", "tc_loss"):
            sign = (np.sign(p[s]) != np.sign(a[s])) if s in (
                "median", "exp") else False
            for nn in ("day", "strat"):
                hi = p[f"{s}_{nn}_hi"] != a[f"{s}_{nn}_hi"]
                lo = p[f"{s}_{nn}_lo"] != a[f"{s}_{nn}_lo"]
                for kind, flag in (("above_p95", hi), ("below_p05", lo)):
                    kk = f"{s}|{nn}|{kind}"
                    out[kk] = out.get(kk, 0) + int(bool(flag))
                    if flag:
                        dis.append({"stratum": key, "bucket": b, "stat": s,
                                    "null": nn, "kind": kind,
                                    "pts": p[s], "atr": a[s],
                                    "pts_pct": p[f"{s}_{nn}_pct"],
                                    "atr_pct": a[f"{s}_{nn}_pct"]})
            if sign:
                kk = f"{s}|sign"
                out[kk] = out.get(kk, 0) + 1
                dis.append({"stratum": key, "bucket": b, "stat": s,
                            "null": "", "kind": "sign", "pts": p[s],
                            "atr": a[s], "pts_pct": None, "atr_pct": None})
            if s == "worst_week" and \
                    p["worst_week_label"] != a["worst_week_label"]:
                out["worst_week|different_week"] = out.get(
                    "worst_week|different_week", 0) + 1
    G = {}
    for r in gaps:
        G.setdefault(r["stratum"], {})[r["unit"]] = r
    gs = {"strata_measurable": 0, "sign_differs": 0}
    for key, d in sorted(G.items()):
        p, a = d["pts"], d["atr"]
        if p["gap"] is None:
            continue
        gs["strata_measurable"] += 1
        gs["sign_differs"] += int(np.sign(p["gap"]) != np.sign(a["gap"]))
        for nn in ("emitted", "strat", "day", "dm", "dm_cut"):
            for u, r in (("pts", p), ("atr", a)):
                kk = f"clears|{nn}|{u}"
                gs[kk] = gs.get(kk, 0) + int(bool(r[f"{nn}_clears"]))
            kk = f"clears_differs|{nn}"
            gs[kk] = gs.get(kk, 0) + int(bool(p[f"{nn}_clears"])
                                         != bool(a[f"{nn}_clears"]))
    return out, gs, dis


def main():
    os.makedirs(OUT, exist_ok=True)
    df, n_lock = load_rows()
    art = json.load(open(VOLJSON))
    assert df["bucket"].notna().all() or True
    unmeasured = int(df["bucket"].isna().sum())
    used = df[df["bucket"].notna()].reset_index(drop=True)

    repro = reproduce(used, art)
    bstats, gaps = [], []
    strata = sorted(used["stratum"].unique())
    for i, key in enumerate(strata):
        d = used[used["stratum"] == key]
        b, g = run_stratum(key, d)
        bstats += b
        gaps += g
        print(f"[{i + 1}/{len(strata)}] {key} rows={len(d)}", flush=True)

    # gates against the emission
    for r in gaps:
        if r["unit"] != "pts":
            continue
        em = art["gates"].get(r["stratum"])
        if em is None:
            continue
        for fld, mine in (("median_gap", None if r["gap"] is None
                           else round(r["gap"], 2)),
                          ("null_p95", None if r["emitted_p95"] is None
                           else round(r["emitted_p95"], 2)),
                          ("clears", bool(r["emitted_clears"]))):
            ev = em.get(fld)
            ok = (mine == ev) if (mine is None or ev is None
                                  or isinstance(mine, bool)) \
                else abs(mine - ev) < 0.011
            repro.append({"kind": "gate", "key": r["stratum"], "field": fld,
                          "rebuilt": mine, "emitted": ev, "match": ok})
    book = random_book(used)
    agree, gsum, dis = agreement(bstats, gaps)
    cost = cost_share(used)

    meta = {"journal_sha": sha256(TRADES), "rows_used": len(used)}
    outs = [write_rows(used),
            write_csv("a2_bucket_stats.csv", bstats),
            write_csv("a2_gap.csv", gaps),
            write_csv("a2_reproduction.csv", repro),
            write_csv("a2_unit_disagreements.csv", dis or [
                {"stratum": "", "bucket": "", "stat": "", "null": "",
                 "kind": "", "pts": "", "atr": "", "pts_pct": "",
                 "atr_pct": ""}]),
            write_csv("a2_random_book.csv", book),
            write_csv("a2_cost_share.csv", cost),
            tables(bstats, gaps, book, repro, meta, cost)]
    summary = {
        "rows_ex_lockbox": len(df), "rows_unmeasured_pctl": unmeasured,
        "rows_used": len(used), "rows_in_lockbox_dropped": n_lock,
        "emitted_rows_ex_lockbox": art["rows_ex_lockbox"],
        "strata": len(strata),
        "distinct_paths": int(used["distinct_kept"].sum()),
        "reproduction": {
            "checks": len(repro),
            "mismatches": sum(1 for r in repro if not r["match"]),
            "cell_checks": sum(1 for r in repro if r["kind"] == "cell"),
            "gate_checks": sum(1 for r in repro if r["kind"] == "gate")},
        "unit_agreement_buckets": agree, "unit_agreement_gap": gsum,
        "tape": {"first_open": used["open_ts"].min(),
                 "last_open": used["open_ts"].max()}}
    p = os.path.join(OUT, "a2_summary.json")
    with open(p, "w") as fh:
        json.dump(summary, fh, indent=1, sort_keys=True, default=str)
    outs.append(p)
    man = {"built_by": "tools/audit/a2_units.py",
           "audit_seed": AUDIT_SEED, "n_perm": N_PERM,
           "registered_seeds_used_for_reproduction":
               [int(s) for s in vr.NULL_SEEDS],
           "inputs": {os.path.relpath(x, ROOT): sha256(x)
                      for x in [TRADES, VOLJSON, BOOK,
                                os.path.join(ROOT, "lockbox.json"),
                                os.path.join(ROOT, "backtest",
                                             "vol_regime.py")]
                      + [os.path.join(ROOT, "clean_finsa",
                                      f"{leg}_15min.csv")
                         for leg in vr.INSTRUMENTS]},
           "outputs": {os.path.relpath(x, ROOT): sha256(x) for x in outs}}
    with open(os.path.join(OUT, "MANIFEST.json"), "w") as fh:
        json.dump(man, fh, indent=1, sort_keys=True)
    print(json.dumps(summary["reproduction"]), flush=True)
    print(json.dumps(gsum, indent=1), flush=True)


if __name__ == "__main__":
    main()
