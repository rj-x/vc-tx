#!/usr/bin/env python3
"""A6 oracle tapes: synthetic replacements for clean_finsa/ (review/A_ORACLE.md).

    venv/bin/python tools/oracle/make_tapes.py --out runs/oracle_tapes
    venv/bin/python tools/oracle/make_tapes.py --out runs/oracle_tapes \
        --only walk_planted --plant review/A_fixtures/A6/PLANT.json

Tapes (one directory each, laid over clean_finsa/ by
`backtest.run dev|start --tape-dir`):

  walk          matched-volatility random walk per futures leg
  walk_planted  the same walk plus the plant registered in PLANT.json
                (written only when --plant is given)
  signflip      the real tape reflected in log price
  reversed      the real tape with bar returns in reverse order inside
                each provider day

Every tape holds all five timeframe files of the four futures legs and
their cash twins (40 files). Only open/high/low/close and the derived
`extreme` flag change; time, volume, spread, vol_ok, lwall, ltime, ldate,
in_cash (and n_bars, cash_frac on 4h) are copied from the real file as
text, byte for byte.

Deterministic: the only randomness is numpy's PCG64 seeded from SEED and
the (leg, timeframe) position. Reads clean_finsa/ only; imports nothing
from the engine.
"""

import argparse
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEAN = os.path.join(ROOT, "clean_finsa")
FIX = os.path.join(ROOT, "review", "A_fixtures", "A6")

SEED = 20270106                      # pinned; printed on every run
PAIRS = (("uk100fut", "uk100"), ("ger40fut", "ger40"),
         ("nas100fut", "nas100"), ("us30fut", "us30"))
TFS = ("1min", "15min", "1h", "4h", "1d")
TF_MIN = {"1min": 1, "15min": 15, "1h": 60, "4h": 240, "1d": 1440}
PX = ("open", "high", "low", "close")
DECIMALS = 1                         # every store price carries one decimal
DAY_SHIFT = pd.Timedelta(hours=2)    # provider day: 22:00 UTC -> 22:00 UTC,
#                                      labelled by the date it ends on
#                                      (measured: the real 1d bar equals the
#                                      1M bars of that window on every leg)
MIN_SESSION_RETURNS = 5
DAILY_VOL_WINDOW = 21                # centred, bars; daily-only history


# ---------------------------------------------------------------- real files

class Real:
    """One clean_finsa file: the text frame (written back untouched but
    for prices) and the parsed arrays."""

    def __init__(self, slug, tf):
        self.slug, self.tf = slug, tf
        self.path = os.path.join(CLEAN, f"{slug}_{tf}.csv")
        self.text = pd.read_csv(self.path, dtype=str, keep_default_na=False)
        self.t = pd.DatetimeIndex(pd.to_datetime(
            self.text["time"], utc=True)).as_unit("ns")
        self.px = self.text[list(PX)].astype(float).to_numpy()
        self.ldate = self.text["ldate"].to_numpy()
        self.n = len(self.text)
        ns = self.t.asi8
        self.dt_min = np.concatenate(([np.nan], np.diff(ns) / 6e10))
        if tf == "1d":
            self.contig = np.ones(self.n, bool)     # daily bars have no gap
        else:
            self.contig = self.dt_min == TF_MIN[tf]
        self.contig[0] = False
        self.day = (self.t + DAY_SHIFT).normalize().asi8   # provider day


_cache = {}


def real(slug, tf):
    if (slug, tf) not in _cache:
        _cache[(slug, tf)] = Real(slug, tf)
    return _cache[(slug, tf)]


def extreme_flag(close):
    """scripts/store.py's rule, recomputed on the tape's own closes."""
    r = pd.Series(np.log(close)).diff()
    s = r.rolling(500, min_periods=100).std()
    with np.errstate(invalid="ignore", divide="ignore"):
        return ((r / s).abs() > 12).fillna(False).to_numpy()


def tidy(px):
    """Round to the store's precision and make each bar a legal bar."""
    px = np.round(px, DECIMALS)
    px[:, 1] = np.maximum(px[:, 1], np.maximum(px[:, 0], px[:, 3]))
    px[:, 2] = np.minimum(px[:, 2], np.minimum(px[:, 0], px[:, 3]))
    return px


def write(rf, px, out_dir):
    df = rf.text.copy()
    for k, name in enumerate(PX):
        df[name] = px[:, k]
    df["extreme"] = np.where(extreme_flag(px[:, 3]), "True", "False")
    path = os.path.join(out_dir, f"{rf.slug}_{rf.tf}.csv")
    tmp = path + ".tmp"
    df.to_csv(tmp, index=False)
    os.replace(tmp, path)
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    return {"sha256": h, "rows": int(len(df))}


# --------------------------------------------------------------- aggregation

def coarse_keys(slug, tf, fine_t):
    """The key of the `tf` bar each finer bar belongs to (int64 ns of the
    coarse bar's own timestamp), as the store builds that timeframe."""
    if tf in ("15min", "1h"):
        return fine_t.floor(tf).asi8
    if tf == "1d":
        return (fine_t + DAY_SHIFT).normalize().asi8
    if tf == "4h":
        # store.py groups 1h bars into blocks anchored on the cash open and
        # stamps each block with its first 1h bar: block membership is read
        # off the real 4h index
        edges = real(slug, "4h").t.asi8
        pos = np.searchsorted(edges, fine_t.asi8, side="right") - 1
        out = np.where(pos >= 0, edges[np.clip(pos, 0, None)], -1)
        return out
    raise ValueError(tf)


def aggregate(slug, tf, fine_t, fine_px):
    """(mask over the real `tf` rows that have finer bars, their OHLC)."""
    rf = real(slug, tf)
    keys = coarse_keys(slug, tf, fine_t)
    g = pd.DataFrame({"k": keys, "o": fine_px[:, 0], "h": fine_px[:, 1],
                      "l": fine_px[:, 2], "c": fine_px[:, 3]}).groupby(
        "k", sort=True).agg(o=("o", "first"), h=("h", "max"),
                            l=("l", "min"), c=("c", "last"))
    a = g.reindex(rf.t.asi8)
    mask = a["o"].notna().to_numpy()
    return mask, a.to_numpy()


FINER = {"15min": "1min", "1h": "15min", "4h": "1h", "1d": "1h"}


def build_stack(slug, native, splice):
    """Make the five files of a slug mutually consistent.

    native(tf) -> (px, gap) for every row of the real `tf` file, built at
    that timeframe; gap[i] is the log step from the previous close to bar
    i's open that the construction intends. Wherever finer bars exist the
    coarse bar is REPLACED by their aggregate (15min<-1min, 1h<-15min,
    4h<-1h, 1d<-1h). With splice=True the native stretches (history older
    than the finer feed, and isolated bars the finer feed lacks) are
    shifted in log price so the level is continuous into the aggregated
    stretch that follows them."""
    out = {}
    px, _ = native("1min")
    out["1min"] = tidy(px)
    for tf in ("15min", "1h", "4h", "1d"):
        rf = real(slug, tf)
        fin = real(slug, FINER[tf])
        mask, agg = aggregate(slug, tf, fin.t, out[FINER[tf]])
        px, gap = native(tf)
        px = px.copy()
        if splice and mask.any():
            lp = np.log(px)
            la = np.log(np.where(mask[:, None], agg, 1.0))
            # runs of native rows; each run is anchored on the aggregated
            # bar that FOLLOWS it (the leading history), else on the one
            # before it (a trailing run)
            idx = np.flatnonzero(~mask)
            if len(idx):
                runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
                for run in runs:
                    a, b = run[0], run[-1]
                    if b + 1 < rf.n:
                        shift = (la[b + 1, 0] - gap[b + 1]) - lp[b, 3]
                    else:
                        shift = (la[a - 1, 3] + gap[a]) - lp[a, 0]
                    lp[run] += shift
            px = np.exp(lp)
        px[mask] = agg[mask]
        out[tf] = tidy(px)
    return out


# ---------------------------------------------------------------- (a) walk

def walk_native(slug, tf, rng):
    """A driftless Gaussian walk on the real file's own bars.

    Bar i moves open->close by sigma_s * z_i, sigma_s being the real
    tape's root-mean-square close-to-close log return over the CONTIGUOUS
    bars (previous bar exactly one bar-length earlier) of the bar's
    session (`ldate`); z is rescaled inside each session so the synthetic
    RMS equals the real one exactly. A bar that follows a time gap opens
    at the previous close times the REAL gap step (real open / real
    previous close): pauses, weekends and contract rolls stay where the
    calendar has them, which keeps the real futures-minus-cash basis free
    of steps the cash twin never had. Wicks are exponential draws scaled
    per session so the mean (high-low)/close equals the real session's.
    Daily bars (no session of their own) use a centred 21-bar RMS and the
    same range rule over the same window."""
    rf = real(slug, tf)
    o, h, l, c = rf.px.T
    lc = np.log(c)
    rcc = np.concatenate(([0.0], np.diff(lc)))
    gap = np.where(rf.contig, 0.0,
                   np.concatenate(([0.0], np.log(o[1:] / c[:-1]))))
    gap[0] = 0.0
    z = rng.standard_normal(rf.n)
    eu, ed = rng.exponential(size=rf.n), rng.exponential(size=rf.n)
    rel_rng = (h - l) / c
    if tf == "1d":
        r2 = pd.Series(rcc ** 2)
        r2.iloc[0] = np.nan
        sig = np.sqrt(r2.rolling(DAILY_VOL_WINDOW, center=True,
                                 min_periods=5).mean()).bfill().ffill().to_numpy()
        a = sig * z
        tgt = pd.Series(rel_rng).rolling(DAILY_VOL_WINDOW, center=True,
                                         min_periods=5).mean().to_numpy()
        wick_k = np.maximum(tgt - np.abs(np.expm1(a)), 0.0) / 2.0
        k_bar = wick_k                       # E[eu+ed] = 2
    else:
        s = pd.Series(rf.ldate)
        ok = pd.Series(rf.contig)
        n_ok = ok.groupby(s).transform("sum").to_numpy()
        ms_real = (pd.Series(np.where(rf.contig, rcc ** 2, 0.0))
                   .groupby(s).transform("sum").to_numpy())
        ms_z = (pd.Series(np.where(rf.contig, z ** 2, 0.0))
                .groupby(s).transform("sum").to_numpy())
        good = n_ok >= MIN_SESSION_RETURNS
        with np.errstate(invalid="ignore", divide="ignore"):
            sig = np.where(good, np.sqrt(ms_real / np.maximum(n_ok, 1)), np.nan)
            zs = np.where(good, np.sqrt(np.maximum(n_ok, 1) / ms_z), 1.0)
        sig = pd.Series(sig).ffill().bfill().to_numpy()   # thin sessions
        a = sig * z * zs
        body = np.abs(np.expm1(a))
        need = (pd.Series(rel_rng).groupby(s).transform("sum").to_numpy()
                - pd.Series(body).groupby(s).transform("sum").to_numpy())
        have = pd.Series(eu + ed).groupby(s).transform("sum").to_numpy()
        k_bar = np.maximum(need, 0.0) / have
    lclose = np.cumsum(gap + a)
    lopen = lclose - a
    # level: the first bar opens at the real first open (re-anchored by
    # build_stack for the coarse history)
    base = np.log(o[0]) - lopen[0]
    lopen, lclose = lopen + base, lclose + base
    op, cl = np.exp(lopen), np.exp(lclose)
    hi = np.maximum(op, cl) + k_bar * eu * cl
    lo = np.minimum(op, cl) - k_bar * ed * cl
    return np.column_stack([op, hi, lo, cl]), gap


def cash_native(fut, cash, fut_px, tf):
    """Cash twin: synthetic future minus the real future-minus-cash
    difference, field by field, on the bars both files hold; a cash bar
    the future's file lacks takes the close difference of the latest
    earlier common bar (the first one, before any)."""
    rf, rc = real(fut, tf), real(cash, tf)
    pos = pd.Index(rf.t.asi8).get_indexer(rc.t.asi8)
    hit = pos >= 0
    px = np.empty_like(rc.px)
    px[hit] = fut_px[pos[hit]] - (rf.px[pos[hit]] - rc.px[hit])
    d_close = np.full(rc.n, np.nan)
    d_close[hit] = fut_px[pos[hit], 3] - rf.px[pos[hit], 3]
    d_close = pd.Series(d_close).ffill().bfill().to_numpy()
    px[~hit] = rc.px[~hit] + d_close[~hit, None]
    if (px <= 0).any():
        raise SystemExit(f"cash twin {cash}/{tf}: non-positive price")
    lo = np.log(px[:, 0])
    gap = np.concatenate(([0.0], lo[1:] - np.log(px[:-1, 3])))
    return px, gap


def make_walk(out_dir, plant=None):
    files, valid = {}, {}
    for li, (fut, cash) in enumerate(PAIRS):
        def nat(tf, _fut=fut, _li=li):
            rng = np.random.default_rng([SEED, _li, TFS.index(tf)])
            px, gap = walk_native(_fut, tf, rng)
            if plant and tf == "1min" and _fut == plant["leg"]:
                px = apply_plant(_fut, px, plant)
            return px, gap
        fstack = build_stack(fut, nat, splice=True)
        cstack = build_stack(
            cash, lambda tf: cash_native(fut, cash, fstack[tf], tf),
            splice=False)
        for slug, stack in ((fut, fstack), (cash, cstack)):
            for tf in TFS:
                files[f"{slug}_{tf}.csv"] = write(real(slug, tf), stack[tf],
                                                  out_dir)
            valid[slug] = check_stack(slug, stack)
        valid[fut].update(walk_validation(fut, fstack, out_dir, bool(plant)))
        valid[cash]["basis_close_max_abs_diff_1min"] = basis_check(
            fut, cash, fstack, cstack)
    return files, valid


# ------------------------------------------------------------ (b) the plant

def apply_plant(slug, px, plant):
    """Add the registered drift to the 1M walk: for each listed fire a
    move of X * ATR points in the fire's direction, in N equal steps on
    the closes of the N 1M bars that start with the entry bar (the bar
    after the fire bar). The entry bar's open is not moved, so a
    next-open entry is filled at the walk's own price. The level reached
    is kept: every later price is shifted by the same constant, and
    returns outside those N bars are the walk's own. Fires closer than N
    bars stack."""
    rf = real(slug, "1min")
    ns = rf.t.asi8
    shift_close = np.zeros(rf.n)
    n_bars = int(plant["N_bars_1min"])
    used = 0
    for f in plant["fires"]:
        # the entry bar: the first 1M bar opening after the fire bar
        t = pd.Timestamp(f["entry_bar_ts"]).value
        i0 = int(np.searchsorted(ns, t, side="left"))
        if i0 >= rf.n:
            continue
        size = plant["X_atr"] * float(f["atr_points"]) * int(f["dir"])
        ramp = np.zeros(rf.n)
        j = np.arange(i0, min(i0 + n_bars, rf.n))
        ramp[j] = size * (j - i0 + 1) / n_bars
        ramp[min(i0 + n_bars, rf.n):] = size
        shift_close += ramp
        used += 1
    shift_open = np.concatenate(([0.0], shift_close[:-1]))
    out = px.copy()
    out[:, 0] += shift_open
    out[:, 3] += shift_close
    out[:, 1] = np.maximum(px[:, 1] + np.maximum(shift_open, shift_close),
                           np.maximum(out[:, 0], out[:, 3]))
    out[:, 2] = np.minimum(px[:, 2] + np.minimum(shift_open, shift_close),
                           np.minimum(out[:, 0], out[:, 3]))
    plant["_applied"] = used
    return out


# ------------------------------------------------------------ (c1) signflip

def make_signflip(out_dir):
    """p' = K^2 / p on every file as it stands (open and close reflect,
    high and low swap). K is one constant per futures/cash pair: the
    median real 1M close of the future. Each file is reflected directly,
    so the tape keeps whatever relation the real files have to each
    other."""
    files, valid = {}, {}
    for fut, cash in PAIRS:
        K = float(np.median(real(fut, "1min").px[:, 3]))
        for slug in (fut, cash):
            worst = 0.0
            for tf in TFS:
                rf = real(slug, tf)
                p = rf.px
                px = np.column_stack([K * K / p[:, 0], K * K / p[:, 2],
                                      K * K / p[:, 1], K * K / p[:, 3]])
                px = tidy(px)
                worst = max(worst, float(np.abs(
                    np.log(px[:, 3]) + np.log(p[:, 3]) - 2 * np.log(K)).max()))
                files[f"{slug}_{tf}.csv"] = write(rf, px, out_dir)
            valid[slug] = {"K": K, "max_abs_log_error_close": worst,
                           "legal_bars": True}
    return files, valid


def make_signflip_linear(out_dir):
    """DIAGNOSTIC beside `signflip`, not asked for by the order: the
    linear reflection p' = 2K - p on every file as it stands (high and
    low swap). K is one constant per pair, the median real 1M close of
    the future rounded to a multiple of 4 points. Point distances, the
    0.1 tick and any fixed price grid whose step divides 4 map onto
    themselves, which the log reflection cannot do; it separates what the
    engine does asymmetrically from what the log reflection distorts."""
    files, valid = {}, {}
    for fut, cash in PAIRS:
        K = 4.0 * round(float(np.median(real(fut, "1min").px[:, 3])) / 4.0)
        for slug in (fut, cash):
            lo = np.inf
            for tf in TFS:
                rf = real(slug, tf)
                p = rf.px
                px = tidy(np.column_stack([2 * K - p[:, 0], 2 * K - p[:, 2],
                                           2 * K - p[:, 1], 2 * K - p[:, 3]]))
                lo = min(lo, float(px.min()))
                files[f"{slug}_{tf}.csv"] = write(rf, px, out_dir)
            if lo <= 0:
                raise SystemExit(f"{slug}: non-positive price")
            valid[slug] = {"K": K, "min_price": lo, "legal_bars": True}
    return files, valid


def make_identity(out_dir):
    """CONTROL, not an oracle tape: the real prices passed through this
    script's reader and writer unchanged. A run on it must reproduce a
    run on the store itself; that shows the writer and the --tape-dir
    overlay add nothing of their own."""
    files, valid = {}, {}
    for fut, cash in PAIRS:
        for slug in (fut, cash):
            same = True
            for tf in TFS:
                rf = real(slug, tf)
                files[f"{slug}_{tf}.csv"] = write(rf, rf.px.copy(), out_dir)
                a = pd.read_csv(os.path.join(out_dir, f"{slug}_{tf}.csv"))
                b = pd.read_csv(rf.path)
                same = same and a.equals(b)
            valid[slug] = {"parsed_frames_equal_real": bool(same)}
    return files, valid


# ------------------------------------------------------------ (c2) reversed

def reversed_native(slug, tf):
    """Reverse the ORDER of returns inside each provider day (22:00 UTC to
    22:00 UTC, the window of the store's daily bar), signs kept.

    Inside a unit with real bars 1..n the log-price path is point-
    reflected about its own midpoint: P'(t) = P_start * P_end / P(T - t),
    P_start being the real close of the previous unit and P_end the real
    close of this one. Bar j therefore takes real bar n+1-j with
    open' = A/close, close' = A/open, high' = A/low, low' = A/high,
    A = P_start * P_end. Every unit starts and ends on the real level, so
    the units chain without a seam and the real open gap of the day
    reappears at the day's end, inside the same pause. The clock, the
    session calendar, volume and spread are not moved."""
    rf = real(slug, tf)
    o, h, l, c = rf.px.T
    day = rf.day if tf != "1d" else np.arange(rf.n)
    last = pd.Series(c).groupby(day).transform("last").to_numpy()
    # previous unit's real close, per row
    u_first = np.concatenate(([True], day[1:] != day[:-1]))
    prev_close = np.concatenate(([o[0]], c[:-1]))
    p_start = pd.Series(np.where(u_first, prev_close, np.nan)).ffill().to_numpy()
    A = p_start * last
    # source row: mirror position inside the unit
    start = pd.Series(np.arange(rf.n)).groupby(day).transform("first").to_numpy()
    end = pd.Series(np.arange(rf.n)).groupby(day).transform("last").to_numpy()
    src = start + end - np.arange(rf.n)
    px = np.column_stack([A / c[src], A / l[src], A / h[src], A / o[src]])
    lo_ = np.log(px[:, 0])
    gap = np.concatenate(([0.0], lo_[1:] - np.log(px[:-1, 3])))
    return px, gap


def make_reversed(out_dir):
    files, valid = {}, {}
    for fut, cash in PAIRS:
        for slug in (fut, cash):
            stack = build_stack(slug, lambda tf, _s=slug: reversed_native(_s, tf),
                                splice=False)
            for tf in TFS:
                files[f"{slug}_{tf}.csv"] = write(real(slug, tf), stack[tf],
                                                  out_dir)
            valid[slug] = check_stack(slug, stack)
            valid[slug].update(reversed_validation(slug, stack))
    return files, valid


# ---------------------------------------------------------------- validation

def check_stack(slug, stack):
    """Legal bars, positive prices, and each coarse file equal to the
    aggregate of the finer one wherever the finer one has bars."""
    out = {"legal_bars": True, "min_price": None, "consistency": {}}
    lo = np.inf
    for tf in TFS:
        px = stack[tf]
        lo = min(lo, float(px.min()))
        ok = ((px[:, 1] >= np.maximum(px[:, 0], px[:, 3]) - 1e-9)
              & (px[:, 2] <= np.minimum(px[:, 0], px[:, 3]) + 1e-9)).all()
        out["legal_bars"] = bool(out["legal_bars"] and ok)
    out["min_price"] = lo
    for tf in ("15min", "1h", "4h", "1d"):
        fin = real(slug, FINER[tf])
        mask, agg = aggregate(slug, tf, fin.t, stack[FINER[tf]])
        same = np.isclose(stack[tf][mask], agg[mask], atol=1e-9).all(axis=1)
        out["consistency"][f"{tf}<-{FINER[tf]}"] = {
            "rows": int(len(mask)), "aggregated": int(mask.sum()),
            "native": int((~mask).sum()),
            "aggregated_exact": int(same.sum())}
    # 15min against 1min directly at the join of the two histories
    return out


def lag1(x):
    x = x - x.mean()
    return float((x[1:] * x[:-1]).sum() / (x * x).sum())


def walk_validation(slug, stack, out_dir, planted):
    rf = real(slug, "1min")
    px = stack["1min"]
    r_real = np.concatenate(([0.0], np.diff(np.log(rf.px[:, 3]))))
    r_syn = np.concatenate(([0.0], np.diff(np.log(px[:, 3]))))
    df = pd.DataFrame({"ldate": rf.ldate, "ok": rf.contig,
                       "rr": r_real ** 2, "rs": r_syn ** 2,
                       "rng_real": (rf.px[:, 1] - rf.px[:, 2]) / rf.px[:, 3],
                       "rng_syn": (px[:, 1] - px[:, 2]) / px[:, 3]})
    d = df[df.ok].groupby("ldate").agg(n=("rr", "size"), rr=("rr", "mean"),
                                       rs=("rs", "mean"))
    g = df.groupby("ldate").agg(bars=("rr", "size"),
                                rng_real=("rng_real", "mean"),
                                rng_syn=("rng_syn", "mean"))
    t = g.join(d)
    t["vol_real_bp"] = 1e4 * np.sqrt(t.rr)
    t["vol_syn_bp"] = 1e4 * np.sqrt(t.rs)
    t["vol_ratio"] = t.vol_syn_bp / t.vol_real_bp
    t["range_real_bp"] = 1e4 * t.rng_real
    t["range_syn_bp"] = 1e4 * t.rng_syn
    t["range_ratio"] = t.range_syn_bp / t.range_real_bp
    t = t[["bars", "n", "vol_real_bp", "vol_syn_bp", "vol_ratio",
           "range_real_bp", "range_syn_bp", "range_ratio"]].rename(
        columns={"n": "contiguous_returns"})
    if not planted:
        os.makedirs(FIX, exist_ok=True)
        t.round(4).to_csv(os.path.join(FIX, f"walk_session_vol_{slug}.csv"))
    full = t[t.contiguous_returns >= MIN_SESSION_RETURNS]
    c = rf.contig
    return {
        "sessions": int(len(t)),
        "sessions_matched": int(len(full)),
        "vol_ratio_min_median_max": [round(float(x), 4) for x in (
            full.vol_ratio.min(), full.vol_ratio.median(),
            full.vol_ratio.max())],
        "range_ratio_min_median_max": [round(float(x), 4) for x in (
            full.range_ratio.min(), full.range_ratio.median(),
            full.range_ratio.max())],
        "lag1_autocorr_1min_synthetic": round(lag1(r_syn[c]), 5),
        "lag1_autocorr_1min_real": round(lag1(r_real[c]), 5),
        "lag1_two_sigma": round(2 / np.sqrt(c.sum()), 5),
        "mean_return_1min_synthetic_bp": round(float(1e4 * r_syn[c].mean()), 5),
        "total_log_move_synthetic": round(float(np.log(px[-1, 3] / px[0, 0])), 4),
        "total_log_move_real": round(float(np.log(rf.px[-1, 3] / rf.px[0, 0])), 4),
    }


def basis_check(fut, cash, fstack, cstack):
    rf, rc = real(fut, "1min"), real(cash, "1min")
    pos = pd.Index(rf.t.asi8).get_indexer(rc.t.asi8)
    hit = pos >= 0
    b_real = rf.px[pos[hit], 3] - rc.px[hit, 3]
    b_syn = fstack["1min"][pos[hit], 3] - cstack["1min"][hit, 3]
    return round(float(np.abs(b_real - b_syn).max()), 4)


def reversed_validation(slug, stack):
    """Inside every provider day the synthetic 1M open->close log returns
    are the real ones in reverse order; the day's last close differs from
    the real one only by the relocated open gap."""
    rf = real(slug, "1min")
    px = stack["1min"]
    a_real = np.log(rf.px[:, 3] / rf.px[:, 0])
    a_syn = np.log(px[:, 3] / px[:, 0])
    start = pd.Series(np.arange(rf.n)).groupby(rf.day).transform("first").to_numpy()
    end = pd.Series(np.arange(rf.n)).groupby(rf.day).transform("last").to_numpy()
    src = start + end - np.arange(rf.n)
    err = float(np.abs(a_syn - a_real[src]).max())
    rd, sd = real(slug, "1d"), stack["1d"]
    return {"max_abs_error_reversed_bar_return_1min": err,
            "one_tick_in_log": float(10 ** -DECIMALS / rf.px[:, 3].min()),
            "daily_open_equals_previous_real_close_frac": round(float(np.mean(
                np.isclose(sd[1:, 0], rd.px[:-1, 3], atol=0.051))), 4),
            "lag1_autocorr_1min_synthetic": round(lag1(np.diff(np.log(
                px[:, 3]))[rf.contig[1:]]), 5),
            "lag1_autocorr_1min_real": round(lag1(np.diff(np.log(
                rf.px[:, 3]))[rf.contig[1:]]), 5)}


# ---------------------------------------------------------------------- main

CONSTRUCTION = {
    "walk": walk_native.__doc__,
    "walk_planted": (walk_native.__doc__ or "") + "\n\nPLANT: "
    + (apply_plant.__doc__ or ""),
    "signflip": make_signflip.__doc__,
    "reversed": reversed_native.__doc__,
    "identity": make_identity.__doc__,
    "signflip_linear": make_signflip_linear.__doc__,
}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default=None,
                    help="comma list of tapes (default: walk, signflip, "
                         "reversed; walk_planted needs --plant)")
    ap.add_argument("--plant", default=None,
                    help="PLANT.json (written before the planted run)")
    ap.add_argument("--plant-key", default="plant",
                    help="which entry of PLANT.json to apply")
    ap.add_argument("--name", default=None,
                    help="directory name of the planted tape "
                         "(default walk_planted)")
    a = ap.parse_args(argv)
    print(f"SEED = {SEED}")
    want = (a.only.split(",") if a.only else ["walk", "signflip", "reversed"])
    out_root = a.out if os.path.isabs(a.out) else os.path.join(ROOT, a.out)
    os.makedirs(FIX, exist_ok=True)
    man_path = os.path.join(FIX, "tapes.json")
    man = json.load(open(man_path)) if os.path.exists(man_path) else {}
    man["seed"] = SEED
    man["generator"] = "tools/oracle/make_tapes.py"
    man.setdefault("tapes", {})
    for name in want:
        plant = None
        dname = name
        if name == "walk_planted":
            if not a.plant:
                raise SystemExit("walk_planted needs --plant PLANT.json")
            plant = dict(json.load(open(a.plant))[a.plant_key])
            dname = a.name or name
        d = os.path.join(out_root, dname)
        os.makedirs(d, exist_ok=True)
        if name in ("walk", "walk_planted"):
            files, valid = make_walk(d, plant)
        elif name == "signflip":
            files, valid = make_signflip(d)
        elif name == "reversed":
            files, valid = make_reversed(d)
        elif name == "identity":
            files, valid = make_identity(d)
        elif name == "signflip_linear":
            files, valid = make_signflip_linear(d)
        else:
            raise SystemExit(f"unknown tape {name}")
        rec = {"directory": os.path.relpath(d, ROOT),
               "construction": " ".join((CONSTRUCTION[name] or "").split()),
               "seed": SEED if name.startswith("walk") else None,
               "real_tape_last_bar": {
                   f: str(real(f, "1min").t[-1]) for f, _ in PAIRS},
               "files": files, "validation": valid}
        if plant:
            rec["plant"] = {k: v for k, v in plant.items() if k != "fires"}
            rec["plant"]["fires_applied"] = plant.get("_applied")
            rec["plant"]["source"] = f"{a.plant}#{a.plant_key}"
        man["tapes"][dname] = rec
        print(f"{dname}: {len(files)} files -> {os.path.relpath(d, ROOT)}")
        for slug, v in valid.items():
            print("  ", slug, json.dumps(
                {k: x for k, x in v.items() if k != "consistency"}))
    json.dump(man, open(man_path, "w"), indent=1, sort_keys=True)
    print(f"manifest: {os.path.relpath(man_path, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
