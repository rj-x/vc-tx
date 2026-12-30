"""A7 clean-room re-derivation (Programme Plan, Stream A, item A7).

Re-derives three published numbers from raw one-minute bars and reports
MATCH / MISMATCH with the differing quantities:

  1. HARVEST ROW  R-BE x us30fut, ISO week 2026-W50 (entry stamps
     2026-12-07 00:00Z .. 2026-12-14 00:00Z exclusive), against the
     journal reports/trades.csv and reports/weekly_summary.csv.
  2. CENSUS CELL  bar-persistence census, us30fut x S0-H6 x forward x
     whole: reach of 0.5 x ATR(15M) within 5 one-minute bars, gross and
     net of spread (reports/scoreboard/bar_persistence.json).
  3. MATRIX CELL  register 130 top bucket, us30fut x R-BE x forward x
     atr_pctl >= 95 (reports/scoreboard/vol_regime.json), plus the
     stratum's rest-minus-top median gap and its permutation p95.

IMPORTS: standard library, numpy, pandas only. Nothing from engine/,
backtest/ or scripts/. Rules were read in the documents and the source
and re-implemented here; each rule below cites where it was read.

INPUTS READ
  clean_finsa/us30fut_1min.csv            raw 1M bars (open-stamped, UTC)
  lockbox.json                            zone boundaries
  reports/scoreboard/bar_persistence_fires.csv
        fire timestamps, signal names and directions ONLY (the signal
        logic itself is not re-derived; see review/A7_cleanroom.md)
  reports/trades.csv                      (matrix cell) entry stamps and
        directions of the R-BE rows; everything else only for comparison
  published artifacts                     only for the final comparison

Run:  venv/bin/python tools/cleanroom/rederive.py
"""

import csv
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(HERE, "output")

INSTR = "us30fut"
MIN = 60_000_000_000                      # one minute in ns

# The published artifacts were emitted on tape through this 1M bar
# (open stamp). Source: tests/fixtures/A0/MANIFEST.json
# store_last_1m_bar.us30fut; the journal's last close stamp is one
# minute later. The store has since grown; bars after it are dropped.
TAPE_LAST_BAR_OPEN = "2026-12-24 18:13:00+00:00"

WEEK_LO = pd.Timestamp("2026-12-07", tz="UTC").value   # ISO 2026-W50
WEEK_HI = pd.Timestamp("2026-12-14", tz="UTC").value
WEEK_LABEL = "2026-W50"

# --- rules, with the place each was read -------------------------------
ATR_PERIOD = 14          # config.yaml context.atr_period
STOP_ATR = 2.5           # docs/VARIANTS.md R-BE stage 1/2: 2.5 x ATR(15min)
BE_ARM_ATR = 1.5         # docs/VARIANTS.md R-BE: until MFE reaches +1.5 x ATR
BE_OFFSET = 0.0          # docs/VARIANTS.md R-BE stage 2: stop to entry
DEDUP_MIN = 5            # backtest/trade_layer.py REFIRE_DEDUP_BARS
#                          (= engine/signal_watch.py H17_SEQUEL_WINDOW)
NATIVE_TZ = "America/New_York"   # DATA.md / scripts/store.py SESSION_TZ
NATIVE_CLOSE_H = 16.0            # scripts/store.py SESSIONS[us30fut]
CENSUS_SIGNAL = "S0-H6"
CENSUS_ATR_K = 0.5       # backtest/bar_persistence.py ATR_LADDER
CENSUS_BARS = 5          # backtest/bar_persistence.py HORIZONS
TRAIL_SESSIONS = 20      # register 130 / backtest/vol_regime.py
TOP_EDGE = 95.0          # register 130 bucket edge
MIN_PCTL_VALUES = 50     # backtest/vol_regime.py atr_pctl_fn
MIN_TOP_N = 10           # backtest/vol_regime.py MIN_TOP_N
NULL_SEEDS = range(100)  # backtest/per_market_watch.py NULL_SHUFFLES


def p(*a):
    return os.path.join(ROOT, *a)


# ======================================================================
# bars
# ======================================================================
class Tape:
    """1M bars. `stamp` = bar CLOSE time (open + 1 min): the journal's
    and the fire ledgers' time axis (docs/VARIANTS.md, TIMESTAMP
    CONVENTION, register 131). `topen` = the store's open stamp."""

    def __init__(self):
        df = pd.read_csv(p("clean_finsa", f"{INSTR}_1min.csv"),
                         usecols=["time", "open", "high", "low", "close",
                                  "spread", "in_cash"])
        t = pd.to_datetime(df["time"], utc=True)
        df = df[t <= pd.Timestamp(TAPE_LAST_BAR_OPEN)].reset_index(drop=True)
        t = pd.to_datetime(df["time"], utc=True)
        if str(t.iloc[-1]) != TAPE_LAST_BAR_OPEN:
            raise SystemExit("tape cutoff bar not in the store")
        if not t.is_monotonic_increasing or t.duplicated().any():
            raise SystemExit("1M store not strictly increasing")
        self.idx = pd.DatetimeIndex(t)
        self.topen = self.idx.as_unit("ns").asi8
        self.stamp = self.topen + MIN
        self.o = df["open"].to_numpy(float)
        self.h = df["high"].to_numpy(float)
        self.l = df["low"].to_numpy(float)
        self.c = df["close"].to_numpy(float)
        self.spread = df["spread"].to_numpy(float)
        self.in_cash = df["in_cash"].to_numpy(bool)
        self.n = len(df)
        # cost: ONE flat number per instrument = median per-bar spread of
        # in-cash bars over the whole tape, 2dp
        # (backtest/recipes.py _spread_median; charged once per trade)
        self.flat_spread = round(float(np.nanmedian(
            self.spread[self.in_cash])), 2)


def bars15(tape):
    """15M bars built from 1M bars: one bar per UTC quarter-hour that
    holds at least one 1M bar (DATA.md: 1M bars rebuild 15M bars exactly
    under label='left'). `full` = all fifteen minutes present. The
    engine's own resampler (engine/resample.py) anchors blocks at 21:30
    London per trading day; 21:30 London is a UTC quarter-hour in both
    clock regimes, so the blocks are the same quarter-hours. Returns
    arrays: block open (ns), last 1M close stamp (ns), o, h, l, c, n."""
    blk = tape.topen // (15 * MIN)
    edges = np.flatnonzero(np.diff(blk)) + 1
    starts = np.concatenate(([0], edges))
    ends = np.concatenate((edges, [tape.n]))
    out = {"open_ns": blk[starts] * 15 * MIN,
           "last_stamp": tape.stamp[ends - 1],
           "o": tape.o[starts],
           "h": np.maximum.reduceat(tape.h, starts),
           "l": np.minimum.reduceat(tape.l, starts),
           "c": tape.c[ends - 1],
           "n": ends - starts}
    out["full"] = out["n"] == 15
    return out


def atr_series(h, l, c, period=ATR_PERIOD):
    """Simple ATR: mean of the last `period` true ranges; the first
    bar's TR is high - low; NaN until `period` bars exist
    (backtest/scoreboard.py _atr15; backtest/zone_census.py atr_series —
    the same arithmetic in both)."""
    tr = np.empty(len(h))
    tr[0] = h[0] - l[0]
    pc = c[:-1]
    tr[1:] = np.maximum(h[1:] - l[1:],
                        np.maximum(np.abs(h[1:] - pc), np.abs(l[1:] - pc)))
    cs = np.concatenate(([0.0], np.cumsum(tr)))
    out = np.full(len(h), np.nan)
    out[period - 1:] = (cs[period:] - cs[:-period]) / period
    # exact windowed mean (avoid cumulative-sum drift at 2dp boundaries)
    for i in range(period - 1, len(h)):
        out[i] = tr[i - period + 1:i + 1].sum() / period
    return out


class AtrMap:
    """ATR(15M) keyed by the 15M bar's close stamp; lookup = the latest
    key <= t (backtest/recipes.py Env.atr_at)."""

    def __init__(self, b15, include_partial):
        sel = np.ones(len(b15["n"]), bool) if include_partial \
            else b15["full"]
        a = atr_series(b15["h"][sel], b15["l"][sel], b15["c"][sel])
        ok = ~np.isnan(a)
        self.keys = b15["last_stamp"][sel][ok]
        self.vals = a[ok]

    def at(self, t_ns):
        i = int(np.searchsorted(self.keys, t_ns, side="right")) - 1
        return float(self.vals[i]) if i >= 0 else None


# ======================================================================
# clocks
# ======================================================================
def session_of(stamp_ns):
    """World-clock partition (backtest/sessions.py docstring, register
    37): london [08:00 London, 09:30 NY) / overlap [09:30 NY, 16:30
    London) / ny_only [16:30 London, 16:00 NY) / dead [16:00 NY, 09:00
    Tokyo) / asia [09:00 Tokyo, 08:00 London)."""
    t = pd.Timestamp(int(stamp_ns), tz="UTC")
    lon, ny, tyo = (t.tz_convert(z) for z in
                    ("Europe/London", "America/New_York", "Asia/Tokyo"))
    lm, nm, tm = (x.hour * 60 + x.minute for x in (lon, ny, tyo))
    if lm >= 480 and nm < 570:
        return "london"
    if 570 <= nm < 960:
        return "overlap" if lm < 990 else "ny_only"
    if tm >= 540 and lm < 480:
        return "asia"
    return "dead"


def eod_flags(tape, on_close_stamp):
    """Honest-fill rule 4 (backtest/recipes.py docstring): EOD flat at
    the instrument's NATIVE session close (16:00 New York for us30fut).
    A bar is the day's last when its clock time is before 16:00 and the
    next bar's is at/after 16:00, or on another native date, or absent.

    on_close_stamp=True  — AS CODED (backtest/recipes.py _eod_flags):
        the clock time tested is the bar's CLOSE stamp, so the flagged
        bar is the one that opens 15:58 and closes 15:59; the exit is
        its close, at 15:59.
    on_close_stamp=False — AS DOCUMENTED: the clock time tested is the
        bar's open, so the flagged bar opens 15:59 and closes 16:00; the
        exit is at the native close."""
    ns = tape.stamp if on_close_stamp else tape.topen
    loc = pd.to_datetime(ns, utc=True).tz_convert(NATIVE_TZ)
    lt = np.asarray(loc.hour + loc.minute / 60.0)
    day = np.asarray(loc.year * 10000 + loc.month * 100 + loc.day)
    nxt_lt = np.concatenate((lt[1:], [99.0]))
    nxt_day = np.concatenate((day[1:], [-1]))
    return (lt < NATIVE_CLOSE_H) & ((nxt_lt >= NATIVE_CLOSE_H)
                                    | (nxt_day != day))


def zones():
    j = json.load(open(p("lockbox.json")))
    return (pd.Timestamp(j["boundary_utc"]).value,
            pd.Timestamp(j["go_live_utc"]).value)


# ======================================================================
# fires (taken from the engine's fire ledger: timestamps + directions)
# ======================================================================
def load_fires():
    out = []
    with open(p("reports", "scoreboard", "bar_persistence_fires.csv")) as f:
        for k, r in enumerate(csv.DictReader(f)):
            if r["instrument"] != INSTR:
                continue
            out.append({"k": k, "name": r["signal"],
                        "ts": pd.Timestamp(r["fire_ts"]).value,
                        "dir": int(r["direction"]),
                        "pub_gross": r["touched_0p5atr_5b"],
                        "pub_net": r["touched_0p5atr_5b_net_of_spread"],
                        "pub_atr": r["atr15_at_fire"]})
    return out


def dedup(fires):
    """Register 77 clause 4 (backtest/trade_layer.py dedup_fires): same
    sentence, same direction, within DEDUP_MIN minutes of the last KEPT
    fire = one trade (the first)."""
    out, last = [], {}
    for f in sorted(fires, key=lambda x: x["ts"]):
        key = (f["name"], f["dir"])
        prev = last.get(key)
        if prev is not None and f["ts"] - prev <= DEDUP_MIN * MIN:
            continue
        last[key] = f["ts"]
        out.append(f)
    return out


# ======================================================================
# 1. harvest: R-BE
# ======================================================================
def simulate_rbe(fires, tape, atr, eod, atr_at_fill_open=False):
    """R-BE on one sentence's fires (docs/VARIANTS.md R-BE; honest-fill
    rules and bar loop order from backtest/recipes.py):

      entry    open of the 1M bar after the fire bar (register 93)
      stop     entry -/+ 2.5 x ATR(15M) resolved at entry, static
      arming   once the SETTLED favourable excursion (highs/lows of
               completed bars since the fill, the entry bar included)
               reaches 1.5 x ATR, the stop moves to entry from the NEXT
               bar; it never moves back
      per bar  (a) open at/through the stop -> exit at the open
               ('stop_gap', rule 2); (b) low/high touches the stop ->
               exit at the stop level ('stop'); (c) EOD bar -> exit at
               its close ('eod', rule 4); else carry on
      one position per sentence: a fire whose entry bar is at or before
               the previous trade's exit bar is skipped
      net      (exit - entry) x dir - flat spread

    atr_at_fill_open=False — AS CODED: ATR = latest 15M bar whose close
        stamp <= the entry bar's CLOSE stamp (the journal's open_ts).
    atr_at_fill_open=True  — information at the fill: latest 15M bar
        closed at or before the entry bar's OPEN."""
    st, o, h, l, c = tape.stamp, tape.o, tape.h, tape.l, tape.c
    n = tape.n
    trades, open_until = [], -1
    for f in sorted(fires, key=lambda x: x["ts"]):
        fi = int(np.searchsorted(st, f["ts"], side="right")) - 1
        ei = fi + 1
        if fi < 0 or ei >= n or ei <= open_until:
            continue
        d = f["dir"]
        entry = o[ei]
        a0 = atr.at(tape.topen[ei] if atr_at_fill_open else st[ei])
        if a0 is None:
            # no ATR yet: the engine would run with no stop at all;
            # never occurs inside the scored tape (asserted by caller)
            continue
        stop0 = entry - d * STOP_ATR * a0
        stop = stop0
        fav = -np.inf
        armed_at = None
        reason = px = None
        j = ei
        while j < n:
            if armed_at is None and fav >= BE_ARM_ATR * a0:
                armed_at = j
                be = entry + d * BE_OFFSET
                stop = max(stop, be) if d == 1 else min(stop, be)
            if (d == 1 and o[j] <= stop) or (d == -1 and o[j] >= stop):
                px, reason = o[j], "stop_gap"
                break
            if (d == 1 and l[j] <= stop) or (d == -1 and h[j] >= stop):
                px, reason = stop, "stop"
                break
            if eod[j]:
                px, reason = c[j], "eod"
                break
            fav = max(fav, (h[j] - entry) if d == 1 else (entry - l[j]))
            j += 1
        if px is None:
            j = n - 1
            px, reason = c[j], "end_of_data"
        gross = (px - entry) * d
        trades.append({
            "sentence": f["name"], "fire_ts": f["ts"], "dir": d,
            "ei": ei, "xi": j, "entry_ts": int(st[ei]),
            "entry": float(entry), "atr": a0, "stop0": float(stop0),
            "be_from_ts": None if armed_at is None else int(st[armed_at]),
            "exit_ts": int(st[j]), "exit": float(px), "reason": reason,
            "gross": float(gross),
            "pts": round(float(gross - tape.flat_spread), 2),
            # side quantity: the measured per-bar spread (DATA.md: "cost
            # model uses measured per-bar spreads") — half at the entry
            # bar, half at the exit bar
            "pts_perbar_spread": round(float(
                gross - 0.5 * (tape.spread[ei] + tape.spread[j])), 2),
            "session": session_of(st[ei])})
        open_until = j
    return trades


def run_harvest(fires, tape, atr, eod, **kw):
    out = []
    for name in sorted({f["name"] for f in fires}):
        out += simulate_rbe([f for f in fires if f["name"] == name],
                            tape, atr, eod, **kw)
    return out


def load_journal():
    j = pd.read_csv(p("reports", "trades.csv"), comment="#")
    j = j[(j["instrument"] == INSTR) & (j["variant"] == "R-BE")].copy()
    j["open_ns"] = pd.to_datetime(j["open_ts"], utc=True) \
        .dt.as_unit("ns").astype("int64")
    j["close_ns"] = pd.to_datetime(j["close_ts"], utc=True) \
        .dt.as_unit("ns").astype("int64")
    return j.reset_index(drop=True)


def ts_s(ns):
    return None if ns is None else str(pd.Timestamp(int(ns), tz="UTC"))[:16]


def compare_trades(mine, jrows):
    """Trade-by-trade, key = (sentence, entry stamp, direction)."""
    jm = {(r.sentence_id, int(r.open_ns), int(r.direction)): r
          for r in jrows.itertuples()}
    mm = {(t["sentence"], t["entry_ts"], t["dir"]): t for t in mine}
    matched = sorted(set(jm) & set(mm))
    missing = sorted(set(jm) - set(mm))      # in journal, not re-derived
    extra = sorted(set(mm) - set(jm))        # re-derived, not in journal
    diffs = []
    for k in matched:
        r, t = jm[k], mm[k]
        d = {}
        if abs(r.open_price - t["entry"]) > 1e-6:
            d["entry_price"] = (r.open_price, t["entry"])
        if int(r.close_ns) != t["exit_ts"]:
            d["exit_ts"] = (ts_s(r.close_ns), ts_s(t["exit_ts"]))
        if abs(r.close_price - t["exit"]) > 1e-6:
            d["exit_price"] = (round(r.close_price, 4), round(t["exit"], 4))
        if r.exit_reason != t["reason"]:
            d["exit_reason"] = (r.exit_reason, t["reason"])
        if abs(r.points - t["pts"]) > 0.0101:
            d["net_points"] = (r.points, t["pts"])
        if abs(r.atr_entry - round(t["atr"], 2)) > 0.0051:
            d["atr_entry"] = (r.atr_entry, round(t["atr"], 2))
        if r.session != t["session"]:
            d["session"] = (r.session, t["session"])
        if d:
            diffs.append({"sentence": k[0], "entry_ts": ts_s(k[1]),
                          "dir": k[2], "differs": d})
    return {"journal_rows": len(jm), "rederived_rows": len(mm),
            "matched": len(matched), "missing": len(missing),
            "extra": len(extra), "matched_with_differences": len(diffs),
            "missing_rows": [{"sentence": k[0], "entry_ts": ts_s(k[1]),
                              "dir": k[2], "journal_points":
                              float(jm[k].points)} for k in missing],
            "extra_rows": [{"sentence": k[0], "entry_ts": ts_s(k[1]),
                            "dir": k[2], "rederived_points": mm[k]["pts"]}
                           for k in extra],
            "difference_rows": diffs}


def agg(pts):
    a = np.asarray(pts, float)
    if not len(a):
        return {"n": 0, "net": 0.0, "median": None, "win_rate": None}
    return {"n": int(len(a)), "net": round(float(a.sum()), 1),
            "median": round(float(np.median(a)), 2),
            "win_rate": round(float((a > 0).mean()), 3)}


def in_week(ns):
    return WEEK_LO <= ns < WEEK_HI


def harvest_item(tape, fires, b15):
    """The named leg-week plus, as texture, the whole tape."""
    deduped = dedup(fires)
    atr_live = AtrMap(b15, include_partial=False)   # recipes._rung_data:
    #                                 stub 15M bars excluded from the ATR
    eod_coded = eod_flags(tape, on_close_stamp=True)
    eod_doc = eod_flags(tape, on_close_stamp=False)
    jr = load_journal()
    jw = jr[(jr["open_ns"] >= WEEK_LO) & (jr["open_ns"] < WEEK_HI)]

    coded = run_harvest(deduped, tape, atr_live, eod_coded)
    cw = [t for t in coded if in_week(t["entry_ts"])]
    cmp_week = compare_trades(cw, jw)
    cmp_all = compare_trades(coded, jr)

    # published weekly rows (reports/weekly_summary.csv), per sentence
    wk_pub = {}
    with open(p("reports", "weekly_summary.csv")) as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            if (r["instrument"], r["variant"], r["iso_week"]) == (
                    INSTR, "R-BE", WEEK_LABEL):
                wk_pub[r["sentence_id"]] = (
                    int(r["trades"]), int(r["winners"]), int(r["losers"]),
                    float(r["net_points"]))
    # backtest/trade_layer.py emit(): winners' points and losers' points
    # are summed separately in entry order; net = round(won + lost, 1)
    wk_mine = {}
    for t in sorted(cw, key=lambda t: (t["sentence"], t["entry_ts"])):
        c = wk_mine.setdefault(t["sentence"], [0, 0, 0, 0.0, 0.0])
        c[0] += 1
        if t["pts"] > 0:
            c[1] += 1
            c[3] += t["pts"]
        elif t["pts"] < 0:
            c[2] += 1
            c[4] += t["pts"]
    weekly = []
    for s in sorted(set(wk_pub) | set(wk_mine)):
        a = wk_pub.get(s)
        b = wk_mine.get(s)
        b = None if b is None else (b[0], b[1], b[2],
                                    round(b[3] + b[4], 1))
        weekly.append({"sentence": s, "published": a, "rederived": b,
                       "match": a is not None and b is not None
                       and a[:3] == b[:3] and abs(a[3] - b[3]) < 0.051})

    # alternative conventions (each changes ONE thing vs as-coded)
    def alt(label, trades):
        w = [t for t in trades if in_week(t["entry_ts"])]
        km = {(t["sentence"], t["entry_ts"], t["dir"]): t for t in cw}
        ka = {(t["sentence"], t["entry_ts"], t["dir"]): t for t in w}
        changed = [k for k in set(km) & set(ka)
                   if abs(km[k]["pts"] - ka[k]["pts"]) > 0.0101
                   or km[k]["exit_ts"] != ka[k]["exit_ts"]]
        return {"convention": label, "week": agg([t["pts"] for t in w]),
                "week_rows_only_as_coded": len(set(km) - set(ka)),
                "week_rows_only_alternative": len(set(ka) - set(km)),
                "week_common_rows_changed": len(changed),
                "week_net_minus_as_coded": round(
                    sum(t["pts"] for t in w) - sum(t["pts"] for t in cw), 1),
                "whole_tape": agg([t["pts"] for t in trades]),
                "whole_tape_net_minus_as_coded": round(
                    sum(t["pts"] for t in trades)
                    - sum(t["pts"] for t in coded), 1)}
    alts = [
        alt("EOD flat at the native close (bar opening 15:59 NY, exit "
            "16:00) instead of one bar earlier",
            run_harvest(deduped, tape, atr_live, eod_doc)),
        alt("ATR(15M) from bars closed at the fill (entry bar's open) "
            "instead of at the entry bar's close",
            run_harvest(deduped, tape, atr_live, eod_coded,
                        atr_at_fill_open=True)),
        alt("ATR(15M) over every 15M bar, partial ones included (the "
            "census's ATR) instead of full bars only",
            run_harvest(deduped, tape, AtrMap(b15, True), eod_coded)),
    ]
    # how many as-coded entries read a 15M bar that closes with the
    # entry minute (ATR differs between fill-open and fill-close lookup)
    look = [t for t in coded
            if atr_live.at(tape.topen[t["ei"]]) != t["atr"]]
    lookw = [t for t in look if in_week(t["entry_ts"])]
    # cost side quantity: flat spread vs the bars' own spread
    def cost(trs):
        flat = sum(t["pts"] for t in trs)
        own = sum(t["pts_perbar_spread"] for t in trs)
        out_cash = sum(1 for t in trs if not tape.in_cash[t["ei"]])
        return {"n": len(trs), "entries_outside_cash_hours": out_cash,
                "net_flat_spread": round(flat, 1),
                "net_per_bar_spread": round(own, 1),
                "difference": round(own - flat, 1),
                "median_flat": agg([t["pts"] for t in trs])["median"],
                "median_per_bar": agg([t["pts_perbar_spread"]
                                       for t in trs])["median"]}
    eod_rows = [t for t in cw if t["reason"] == "eod"]
    eod_clock = sorted({pd.Timestamp(t["exit_ts"], tz="UTC")
                        .tz_convert(NATIVE_TZ).strftime("%H:%M")
                        for t in eod_rows})
    ok = (cmp_week["missing"] == 0 and cmp_week["extra"] == 0
          and cmp_week["matched_with_differences"] == 0
          and all(w["match"] for w in weekly))
    return {
        "name": f"R-BE x {INSTR} x {WEEK_LABEL} (entry stamps "
                f"2026-12-07 00:00Z to 2026-12-14 00:00Z exclusive)",
        "verdict": "MATCH" if ok else "MISMATCH",
        "fires_source": "reports/scoreboard/bar_persistence_fires.csv "
                        "(timestamps, names, directions)",
        "fires_us30fut": len(fires), "fires_after_dedup": len(deduped),
        "flat_spread_charged": tape.flat_spread,
        "week": {"published": agg(jw["points"]),
                 "rederived": agg([t["pts"] for t in cw]),
                 "published_exit_reasons":
                     jw["exit_reason"].value_counts().to_dict(),
                 "rederived_exit_reasons":
                     pd.Series([t["reason"] for t in cw])
                     .value_counts().to_dict(),
                 "rederived_be_armed": sum(
                     1 for t in cw if t["be_from_ts"] is not None),
                 "comparison": cmp_week,
                 "weekly_summary_rows": weekly},
        "whole_tape_texture": {
            "published": agg(jr["points"]),
            "rederived": agg([t["pts"] for t in coded]),
            "comparison": {k: v for k, v in cmp_all.items()
                           if not k.endswith("_rows")},
            "first_rows": {k: cmp_all[k][:10] for k in
                           ("missing_rows", "extra_rows",
                            "difference_rows")}},
        "eod_exit_native_clock_times_in_week": eod_clock,
        "alternative_conventions": alts,
        "atr_reads_bar_closing_with_entry_minute": {
            "whole_tape": len(look), "of": len(coded),
            "week": len(lookw), "of_week": len(cw),
            "examples": [{"sentence": t["sentence"],
                          "entry_ts": ts_s(t["entry_ts"]),
                          "atr_as_coded": round(t["atr"], 2),
                          "atr_at_fill": round(
                              atr_live.at(tape.topen[t["ei"]]), 2)}
                         for t in lookw[:8]]},
        "cost_flat_vs_per_bar": {"week": cost(cw),
                                 "whole_tape": cost(coded)},
        "rederived_week_trades": [
            {"sentence": t["sentence"], "dir": t["dir"],
             "fire_ts": ts_s(t["fire_ts"]), "entry_ts": ts_s(t["entry_ts"]),
             "entry": t["entry"], "atr": round(t["atr"], 4),
             "stop": round(t["stop0"], 4),
             "be_from": ts_s(t["be_from_ts"]),
             "exit_ts": ts_s(t["exit_ts"]), "exit": round(t["exit"], 6),
             "reason": t["reason"], "net": t["pts"]} for t in cw],
    }, coded


# ======================================================================
# 2. census cell
# ======================================================================
def census_item(tape, fires, b15):
    """backtest/bar_persistence.py persistence(): per fire, entry = open
    of the next 1M bar; a0 = ATR(15M) at the fire bar's close stamp;
    favourable extreme over the entry bar and the next four (5 bars) by
    highs (long) / lows (short) against the entry; gross reach = extreme
    >= 0.5 x a0; net reach = extreme >= 0.5 x a0 + flat spread. Cell =
    share of fires, forward window = fire stamp >= go_live
    (lockbox.json). Sealed windows: both scheduled ones on this tape
    (2026-09, 2026-12) are spent (engine/store_loader.py SPENT_SEALED),
    so no fire is dropped."""
    _, go_live = zones()
    st = tape.stamp
    pub = json.load(open(p("reports", "scoreboard",
                           "bar_persistence.json")))
    res = [r for r in pub["results"] if r["instrument"] == INSTR][0]
    pc = res["signals"][CENSUS_SIGNAL]["forward"]["whole"]
    pcell = pc["reach_pct"]["atr_0.5"][str(CENSUS_BARS)]
    out = {}
    for label, inc in (("atr_incl_partial_15m_bars", True),
                       ("atr_full_15m_bars_only", False)):
        atr = AtrMap(b15, include_partial=inc)
        n = g = nn = 0
        rowdiff, atrdiff = [], 0
        for f in fires:
            if f["name"] != CENSUS_SIGNAL or f["ts"] < go_live:
                continue
            i = int(np.searchsorted(st, f["ts"], side="right")) - 1
            ei = i + 1
            if i < 0 or ei >= tape.n:
                continue
            a0 = atr.at(st[i])
            if a0 is None:
                continue
            d = f["dir"]
            hi = min(ei + CENSUS_BARS, tape.n)
            ext = (tape.h[ei:hi].max() - tape.o[ei]) if d == 1 \
                else (tape.o[ei] - tape.l[ei:hi].min())
            gross = bool(ext >= CENSUS_ATR_K * a0)
            net = bool(ext >= CENSUS_ATR_K * a0 + tape.flat_spread)
            n += 1
            g += gross
            nn += net
            if abs(float(f["pub_atr"]) - a0) > 0.00006:
                atrdiff += 1
            if str(gross) != f["pub_gross"] or str(net) != f["pub_net"]:
                rowdiff.append({
                    "fire_ts": ts_s(f["ts"]), "dir": d,
                    "published": (f["pub_gross"], f["pub_net"],
                                  float(f["pub_atr"])),
                    "rederived": (gross, net, round(a0, 4)),
                    "extreme_pts": round(float(ext), 2)})
        out[label] = {"n": n,
                      "gross_pct": round(100 * g / n, 1),
                      "net_pct": round(100 * nn / n, 1),
                      "fires_with_different_atr": atrdiff,
                      "fires_with_different_reach_flag": len(rowdiff),
                      "different_rows": rowdiff[:12]}
    a = out["atr_incl_partial_15m_bars"]
    ok = (a["n"] == pcell["n"] and a["gross_pct"] == pcell["gross"]
          and a["net_pct"] == pcell["net"])
    return {"name": f"bar-persistence census: {INSTR} x {CENSUS_SIGNAL} x "
                    f"forward x whole, reach 0.5xATR(15M) within "
                    f"{CENSUS_BARS} bars",
            "verdict": "MATCH" if ok else "MISMATCH",
            "published": {"n": pcell["n"], "gross_pct": pcell["gross"],
                          "net_pct": pcell["net"],
                          "spread_pts": res["spread_pts"]},
            "rederived_as_coded": a,
            "rederived_harvest_atr": out["atr_full_15m_bars_only"],
            "partial_15m_bars_on_tape": int((~b15["full"]).sum()),
            "of_15m_bars": int(len(b15["full"]))}


# ======================================================================
# 3. matrix cell (register 130)
# ======================================================================
class Pctl:
    """atr_pctl (register 130; backtest/vol_regime.py atr_pctl_fn):
    percentile of ATR(15M)-at-entry within the instrument's own 15M ATR
    values over the trailing TRAIL_SESSIONS sessions. As coded: the 15M
    series is the store's clock-aligned one (every quarter-hour with
    data), a 'session' is a London calendar date of the bar's open (the
    store's ldate), and a 15M bar counts when its close (open + 15 min)
    is <= the entry stamp. Here the 15M series is rebuilt from 1M bars.

    strictly_before_fill=True counts only 15M bars closed at or before
    the entry bar's OPEN (entry stamp - 1 min)."""

    def __init__(self, b15):
        self.atr = atr_series(b15["h"], b15["l"], b15["c"])
        self.close_ns = b15["open_ns"] + 15 * MIN
        ld = pd.to_datetime(b15["open_ns"], utc=True) \
            .tz_convert("Europe/London")
        day = np.asarray(ld.year * 10000 + ld.month * 100 + ld.day)
        self.sess = np.concatenate(([0], np.cumsum(np.diff(day) != 0)))

    def at(self, entry_ns, atr_entry, strictly_before_fill=False):
        t = entry_ns - MIN if strictly_before_fill else entry_ns
        j = int(np.searchsorted(self.close_ns, t, side="right"))
        if j == 0 or atr_entry is None:
            return None
        lo = self.sess[j - 1] - TRAIL_SESSIONS + 1
        a = int(np.searchsorted(self.sess, lo, side="left"))
        v = self.atr[a:j]
        v = v[~np.isnan(v)]
        if len(v) < MIN_PCTL_VALUES:
            return None
        return round(100 * float(np.mean(v <= atr_entry)), 1)


def cell_stats(rows):
    """backtest/vol_regime.py cell(): distinct paths (register 113: the
    first row per entry stamp | direction | points), then n, stop rate,
    net, median, win rate."""
    seen, ded = set(), []
    for r in rows:
        if r["path"] in seen:
            continue
        seen.add(r["path"])
        ded.append(r)
    pts = np.array([r["pts"] for r in ded], float)
    return {"n": len(rows), "n_distinct": len(ded),
            "stop_rate": round(float(np.mean([r["stopped"] for r in ded])),
                               3) if ded else None,
            "net": round(float(pts.sum()), 1) if len(pts) else None,
            "median": round(float(np.median(pts)), 2) if len(pts) else None,
            "win_rate": round(float((pts > 0).mean()), 3)
            if len(pts) else None}


def degradation(rows):
    top = [r for r in rows if r["top"]]
    rest = [r for r in rows if not r["top"]]
    ct, cr = cell_stats(top), cell_stats(rest)
    if ct["n_distinct"] < MIN_TOP_N or cr["n_distinct"] < MIN_TOP_N:
        return None, None, ct, cr
    return (round(cr["median"] - ct["median"], 2),
            round(ct["stop_rate"] - cr["stop_rate"], 3), ct, cr)


def gate(rows):
    gap, sgap, ct, cr = degradation(rows)
    out = {"median_gap": gap, "stop_rate_gap": sgap,
           "top_n_distinct": ct["n_distinct"],
           "rest_n_distinct": cr["n_distinct"]}
    if gap is None:
        return out
    labs = [r["top"] for r in rows]
    null = []
    for seed in NULL_SEEDS:
        perm = np.random.RandomState(seed).permutation(len(labs))
        g = degradation([dict(r, top=labs[k])
                         for r, k in zip(rows, perm)])[0]
        if g is not None:
            null.append(g)
    null = np.array(null, float)
    p95 = float(np.percentile(null, 95)) if len(null) else None
    out.update({"null_p95": None if p95 is None else round(p95, 2),
                "pct_vs_null": round(100 * float(np.mean(null < gap)), 1)
                if len(null) else None,
                "clears": bool(p95 is not None and gap > p95)})
    return out


def matrix_item(tape, b15, coded_trades):
    boundary, go_live = zones()
    pc = Pctl(b15)
    atr_live = AtrMap(b15, include_partial=False)
    pub = json.load(open(p("reports", "scoreboard", "vol_regime.json")))
    key = f"{INSTR}|R-BE|forward|>=95"
    pcell = pub["cells"][key]
    pgate = pub["gates"][f"R-BE|{INSTR}|forward"]
    jr = load_journal()
    fwd = jr[jr["open_ns"] >= go_live]

    def build(source, strict=False, own_atr_unrounded=False):
        rows = []
        if source == "journal":
            # journal entry stamps + directions; ATR-at-entry re-derived
            # from 1M bars (rounded to 2dp, as the journal prints it,
            # unless own_atr_unrounded); points and exit reason are the
            # journal's
            for r in fwd.itertuples():
                a = atr_live.at(int(r.open_ns))
                a_use = a if own_atr_unrounded else round(a, 2)
                pct = pc.at(int(r.open_ns), a_use, strict)
                rows.append({"key": (r.sentence_id, int(r.open_ns),
                                     int(r.direction)),
                             "pct": pct, "pts": float(r.points),
                             "stopped": r.exit_reason.startswith("stop"),
                             "path": f"{r.open_ts}|{r.direction}"
                                     f"|{r.points}",
                             "atr": a, "atr_pub": float(r.atr_entry)})
        else:
            # fully re-derived: this script's own R-BE trades (item 1)
            order = sorted((t for t in coded_trades
                            if t["entry_ts"] >= go_live),
                           key=lambda t: (t["sentence"], t["entry_ts"]))
            for t in order:
                pct = pc.at(t["entry_ts"], round(t["atr"], 2), strict)
                rows.append({"key": (t["sentence"], t["entry_ts"],
                                     t["dir"]),
                             "pct": pct, "pts": t["pts"],
                             "stopped": t["reason"].startswith("stop"),
                             "path": f"{t['entry_ts']}|{t['dir']}"
                                     f"|{t['pts']}",
                             "atr": t["atr"], "atr_pub": None})
        rows = [dict(r, top=r["pct"] >= TOP_EDGE) for r in rows
                if r["pct"] is not None]
        return rows

    def cellof(rows):
        return cell_stats([r for r in rows if r["top"]])

    rj = build("journal")
    rm = build("mine")
    rs = build("journal", strict=True)
    ru = build("journal", own_atr_unrounded=True)
    cj, cm = cellof(rj), cellof(rm)
    gj = gate(rj)
    top_j = {r["key"] for r in rj if r["top"]}
    top_s = {r["key"] for r in rs if r["top"]}
    top_u = {r["key"] for r in ru if r["top"]}
    atr_bad = [r for r in rj if abs(round(r["atr"], 2) - r["atr_pub"])
               > 0.0051]

    # per-row percentile check against the one place the engine prints
    # atr_pctl per row: the A0 leg-week export (R-OP2 and R-BE rows of
    # us30fut W50). Entry stamps from that file; ATR and percentile from
    # 1M bars.
    fx = pd.read_csv(p("tests", "fixtures", "A0",
                       "row_export_us30fut_2026W50.csv"))
    fx = fx[fx["atr_pctl"].notna()]
    fdiff, fmax, ftop = [], 0.0, 0
    for r in fx.itertuples():
        ns = pd.Timestamp(r.open_ts).value
        a = round(atr_live.at(ns), 2)
        mine = pc.at(ns, a)
        dlt = abs(mine - r.atr_pctl)
        fmax = max(fmax, dlt)
        if (mine >= TOP_EDGE) != (r.atr_pctl >= TOP_EDGE):
            ftop += 1
        if dlt > 0.051:
            fdiff.append({"variant": r.variant, "sentence": r.sentence_id,
                          "open_ts": r.open_ts[:16],
                          "published": r.atr_pctl, "rederived": mine})
    # cross-check of the rebuilt 15M series against the provider's 15M
    # file (a data file; not an engine output) over the 1M span
    s15 = pd.read_csv(p("clean_finsa", f"{INSTR}_15min.csv"),
                      usecols=["time", "high", "low", "close"])
    s15["ns"] = pd.to_datetime(s15["time"], utc=True) \
        .dt.as_unit("ns").astype("int64")
    s15 = s15[(s15["ns"] >= b15["open_ns"][1])
              & (s15["ns"] <= b15["open_ns"][-2])].set_index("ns")
    mine15 = pd.DataFrame({"h": b15["h"], "l": b15["l"], "c": b15["c"],
                           "full": b15["full"]}, index=b15["open_ns"])
    both = s15.join(mine15, how="inner")
    bad15 = both[(abs(both["high"] - both["h"]) > 1e-6)
                 | (abs(both["low"] - both["l"]) > 1e-6)
                 | (abs(both["close"] - both["c"]) > 1e-6)]
    cross = {"provider_15m_bars_in_span": int(len(s15)),
             "rebuilt_15m_bars_in_span": int(
                 ((mine15.index >= b15["open_ns"][1])
                  & (mine15.index <= b15["open_ns"][-2])).sum()),
             "common": int(len(both)),
             "common_with_different_high_low_close": int(len(bad15)),
             "of_which_partial_in_1m": int((~bad15["full"]).sum()),
             "only_in_provider": int(len(s15.index.difference(
                 mine15.index))),
             "only_in_rebuilt": int(len(mine15.index[
                 (mine15.index >= b15["open_ns"][1])
                 & (mine15.index <= b15["open_ns"][-2])]
                 .difference(s15.index)))}
    # what a 'session' is in the trailing window
    ld = pd.to_datetime(b15["open_ns"], utc=True).tz_convert("Europe/London")
    per_day = pd.Series(1, index=ld.strftime("%Y-%m-%d")).groupby(
        level=0).sum()
    wd = pd.to_datetime(per_day.index).dayofweek
    sess_note = {"london_dates_on_tape": int(len(per_day)),
                 "of_which_sundays": int((wd == 6).sum()),
                 "median_15m_bars_weekday_date": float(
                     per_day[wd < 5].median()),
                 "median_15m_bars_sunday_date": float(
                     per_day[wd == 6].median())}
    ok = all(cj[k] == pcell[k] for k in pcell)
    ok_gate = all(gj.get(k) == pgate.get(k) for k in
                  ("median_gap", "stop_rate_gap", "top_n_distinct",
                   "rest_n_distinct", "null_p95", "pct_vs_null", "clears"))
    return {
        "name": f"register 130 top bucket: {key} "
                f"(reports/scoreboard/vol_regime.json)",
        "verdict": "MATCH" if (ok and ok_gate) else "MISMATCH",
        "cell": {"published": pcell,
                 "rederived_membership_from_1m_journal_points": cj,
                 "rederived_fully_own_trades": cm},
        "stratum_gate_R-BE_us30fut_forward": {
            "published": {k: pgate.get(k) for k in
                          ("median_gap", "stop_rate_gap", "top_n_distinct",
                           "rest_n_distinct", "null_p95", "pct_vs_null",
                           "clears")},
            "rederived": gj},
        "forward_rows": int(len(fwd)), "rows_with_percentile": len(rj),
        "atr_entry_rederived_vs_journal_rows_differing": len(atr_bad),
        "row_export_percentile_check": {
            "rows": int(len(fx)), "rows_differing_by_more_than_0.05":
                len(fdiff), "max_abs_difference": round(fmax, 2),
            "top_bucket_membership_flips": ftop,
            "first_differences": fdiff[:10]},
        "alternative_strictly_before_fill": {
            "what": "15M bars counted only when closed at or before the "
                    "entry bar's open (as coded, a 15M bar closing with "
                    "the entry minute is in the distribution)",
            "cell": cellof(rs),
            "membership_added": len(top_s - top_j),
            "membership_removed": len(top_j - top_s),
            "rows_with_any_percentile_change": sum(
                1 for a, b in zip(rj, rs) if a["pct"] != b["pct"])},
        "alternative_unrounded_atr": {
            "what": "ATR-at-entry compared unrounded (as coded the "
                    "journal's 2dp value is compared with unrounded 15M "
                    "ATR values)",
            "cell": cellof(ru),
            "membership_added": len(top_u - top_j),
            "membership_removed": len(top_j - top_u)},
        "rebuilt_15m_vs_provider_15m": cross,
        "session_definition": sess_note,
    }


# ======================================================================
# report
# ======================================================================
def render(res):
    L = ["A7 clean-room re-derivation — output of tools/cleanroom/"
         "rederive.py",
         f"tape: clean_finsa/{INSTR}_1min.csv through open stamp "
         f"{TAPE_LAST_BAR_OPEN} ({res['tape']['bars']} bars from "
         f"{res['tape']['first_bar_open']}); flat spread "
         f"{res['tape']['flat_spread']}", ""]
    h, c, m = res["harvest"], res["census"], res["matrix"]
    L += ["VERDICTS",
          f"  1 harvest row  {h['verdict']:9s} {h['name']}",
          f"  2 census cell  {c['verdict']:9s} {c['name']}",
          f"  3 matrix cell  {m['verdict']:9s} {m['name']}", ""]
    w = h["week"]
    cp = w["comparison"]
    L += ["1. HARVEST ROW", f"  fires: {h['fires_source']}; "
          f"{h['fires_us30fut']} us30fut fires, {h['fires_after_dedup']} "
          "after the 5-minute re-fire rule",
          f"  week published : {w['published']}  exits "
          f"{w['published_exit_reasons']}",
          f"  week re-derived: {w['rederived']}  exits "
          f"{w['rederived_exit_reasons']}  (stop moved to entry on "
          f"{w['rederived_be_armed']} trades)",
          f"  trade by trade : journal {cp['journal_rows']}, re-derived "
          f"{cp['rederived_rows']}, matched {cp['matched']}, missing "
          f"{cp['missing']}, extra {cp['extra']}, matched with a "
          f"differing quantity {cp['matched_with_differences']}"]
    for k in ("missing_rows", "extra_rows", "difference_rows"):
        for r in cp[k][:20]:
            L.append(f"    {k[:-5]}: {r}")
    nm = sum(1 for x in w["weekly_summary_rows"] if x["match"])
    L.append(f"  weekly_summary.csv: {nm} of "
             f"{len(w['weekly_summary_rows'])} sentence rows match "
             "(trades, winners, losers, net)")
    for x in w["weekly_summary_rows"]:
        if not x["match"]:
            L.append(f"    differs: {x}")
    t = h["whole_tape_texture"]
    L += [f"  whole tape (texture): published {t['published']}",
          f"                        re-derived {t['rederived']}",
          f"                        {t['comparison']}"]
    for k, v in t["first_rows"].items():
        for r in v:
            L.append(f"    {k[:-5]}: {r}")
    L += ["  EOD exits in the week leave at native clock time(s): "
          f"{h['eod_exit_native_clock_times_in_week']}",
          "  alternative conventions (one change each, against the "
          "as-coded re-derivation):"]
    for a in h["alternative_conventions"]:
        L += [f"    - {a['convention']}",
              f"        week {a['week']}  net change "
              f"{a['week_net_minus_as_coded']:+}; rows changed "
              f"{a['week_common_rows_changed']}, dropped "
              f"{a['week_rows_only_as_coded']}, new "
              f"{a['week_rows_only_alternative']}",
              f"        whole tape {a['whole_tape']}  net change "
              f"{a['whole_tape_net_minus_as_coded']:+}"]
    k = h["atr_reads_bar_closing_with_entry_minute"]
    L += [f"  entries whose ATR reads a 15M bar closing with the entry "
          f"minute: week {k['week']} of {k['of_week']}; whole tape "
          f"{k['whole_tape']} of {k['of']}"]
    for r in k["examples"]:
        L.append(f"    {r}")
    for lab in ("week", "whole_tape"):
        L.append(f"  cost, {lab}: {h['cost_flat_vs_per_bar'][lab]}")
    L += ["", "2. CENSUS CELL",
          f"  published            : {c['published']}",
          f"  re-derived (as coded): "
          f"{ {k: v for k, v in c['rederived_as_coded'].items() if k != 'different_rows'} }"]
    for r in c["rederived_as_coded"]["different_rows"]:
        L.append(f"    differs: {r}")
    L += [f"  with the harvest's ATR (full 15M bars only): "
          f"{ {k: v for k, v in c['rederived_harvest_atr'].items() if k != 'different_rows'} }",
          f"  partial 15M bars on tape: {c['partial_15m_bars_on_tape']} "
          f"of {c['of_15m_bars']}", "", "3. MATRIX CELL"]
    for k, v in m["cell"].items():
        L.append(f"  {k:45s}: {v}")
    g = m["stratum_gate_R-BE_us30fut_forward"]
    L += [f"  stratum gate published : {g['published']}",
          f"  stratum gate re-derived: {g['rederived']}",
          f"  forward rows {m['forward_rows']}, with a percentile "
          f"{m['rows_with_percentile']}; ATR-at-entry differing from the "
          f"journal's on "
          f"{m['atr_entry_rederived_vs_journal_rows_differing']} rows",
          f"  per-row percentile vs the A0 row export: "
          f"{ {k: v for k, v in m['row_export_percentile_check'].items() if k != 'first_differences'} }"]
    for r in m["row_export_percentile_check"]["first_differences"]:
        L.append(f"    differs: {r}")
    for k in ("alternative_strictly_before_fill",
              "alternative_unrounded_atr"):
        L.append(f"  {k}: { {a: b for a, b in m[k].items() if a != 'what'} }")
    L += [f"  rebuilt 15M vs provider 15M: "
          f"{m['rebuilt_15m_vs_provider_15m']}",
          f"  'session' in the trailing window: {m['session_definition']}",
          ""]
    return "\n".join(L)


def main():
    tape = Tape()
    b15 = bars15(tape)
    fires = load_fires()
    harvest, coded = harvest_item(tape, fires, b15)
    res = {"tape": {"bars": tape.n,
                    "first_bar_open": str(tape.idx[0]),
                    "last_bar_open": str(tape.idx[-1]),
                    "flat_spread": tape.flat_spread},
           "harvest": harvest,
           "census": census_item(tape, fires, b15),
           "matrix": matrix_item(tape, b15, coded)}
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "rederive.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    txt = render(res)
    with open(os.path.join(OUT_DIR, "rederive.txt"), "w") as f:
        f.write(txt + "\n")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
