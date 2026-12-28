"""Conditioning-matrix census (register 52; pre-registered
prereg_conditioning_matrix). OBSERVATIONAL. Confirmation testing done
STATE-CONDITIONED per the co-fire lesson: every live signal's fires split
by standing context-state dimensions; full fire counts preserved (never
time-coincidence).

Dimensions per fire bar: MTF-ALIGNMENT (register 79, external advice
operator-relayed: fire direction vs the 1M and 15M phase trackers —
"pullback" = counter-1M + with-15M; STATED QUESTION: does the pullback
conjunction lift the fade family, H14 first? Front door on lift; bar-
population bases use the close-direction proxy, the register-71/73
convention, stated) · effort×result QUADRANT (register 66: spread
wide/narrow at labels.wide_spread_pctile vs the time-matched rel_spread
percentile · volume loud/quiet at labels.high_volume_mult vs rel_volume's
time-matched baseline — the existing founding conventions, cited, no new
thresholds; "narrow"/"quiet" = below the wide/loud cuts) · H11 position
(node/gap/neither) · coil-state
preceding (proxy RATIFIED as flagged, 2026-08-28 sitting, register
88: trailing 30-bar 1M range-sum <= p20 of its trailing-day
distribution; organ #3 is the eventual instrument) · H13 value-area
geometry (inside/edge/outside; edge = within one bucket of a band edge) ·
1M phase (trending/ranging) · session.

GRADING (mandatory, per register 47 + the VWAP re-cut): hits are
EPISODE-BEGINS-AFTER-FIRE; each cell's lift reads against its OWN
state-conditioned base (the episode-hit rate of ALL bars in that state).
Single-digit cells UNMEASURABLE. Any surviving lift -> composite proposal
via the front door; nothing auto-minted.
"""

from engine import dev_slice as _ds
import argparse
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from engine.signal_watch import (AGNOSTIC_ROWS, H11_BUCKET_PTS,
                                 H13_VALUE_AREA_PCT, SignalWatch)
from engine.store_loader import (is_sealed, lockbox_boundary,
                                 sealed_mask, zones)
from backtest.location_census import _Profile
from backtest.sessions import sessions_of_index
from backtest.scoreboard import (PROVISIONAL_INSTRS, PROVISIONAL_STAMP,
                                 _payoff, _replay, build_moves,
                                 event_derived_fires, make_cfg)

OUT = os.path.join(ROOT, "reports", "scoreboard")

COIL_WINDOW = 30      # RATIFIED as flagged (register 88)
COIL_PCTILE = 0.20    # RATIFIED as flagged (register 88)


class _FeatRecorder:
    """Per-1M-bar (rel_spread_pct, rel_volume) capture — the engine's own
    time-matched instruments (register 66: rel_volume's time-matched
    baseline is the existing correct instrument; no new primitive)."""

    def __init__(self):
        self.map = {}

    def attach(self, engine):
        orig = engine.exec_pipe.on_close

        def observed(bar, ctx_tf=None, signal_ctx=None):
            out = orig(bar, ctx_tf=ctx_tf, signal_ctx=signal_ctx)
            if out is not None and not bar.is_stub:
                feats = out[0]
                if feats.valid:
                    self.map[bar.ts.value] = (feats.rel_spread_pct,
                                              feats.rel_volume)
            return out
        engine.exec_pipe.on_close = observed


def quadrant_of(rs, rv, wide_pctile, loud_mult):
    if rs is None or rv is None:
        return "unclassified"
    return (("wide" if rs >= wide_pctile else "narrow") + "-"
            + ("loud" if rv >= loud_mult else "quiet"))


class _VATracker:
    """H13 value-area geometry per bar: inside/edge/outside (trailing
    profile, ratified config; edge = within one bucket of a band edge)."""

    def __init__(self):
        self._p = _Profile()
        self._agg_order = self._p._order
        self._va = None

    def feed(self, bar):
        prof = self._p
        prev_sid = prof._sid
        prof.feed(bar)
        if prof._sid != prev_sid and prev_sid is not None:
            agg = {}
            for sid in prof._order[-5:]:
                for b, v in prof._profiles.get(sid, {}).items():
                    agg[b] = agg.get(b, 0) + v
            if len(agg) >= 10:
                total = sum(agg.values())
                poc = max(agg, key=agg.get)
                lo = hi = poc
                vol = agg[poc]
                while vol < H13_VALUE_AREA_PCT * total:
                    up, dn = hi + H11_BUCKET_PTS, lo - H11_BUCKET_PTS
                    uv, dv = agg.get(up, 0.0), agg.get(dn, 0.0)
                    if uv <= 0 and dv <= 0:
                        break
                    if uv >= dv:
                        hi, vol = up, vol + uv
                    else:
                        lo, vol = dn, vol + dv
                self._va = (lo - H11_BUCKET_PTS / 2, hi + H11_BUCKET_PTS / 2)
            else:
                self._va = None
        if self._va is None:
            return None
        val, vah = self._va
        c = bar.close
        if val <= c <= vah:
            return ("edge" if (c - val <= H11_BUCKET_PTS
                               or vah - c <= H11_BUCKET_PTS) else "inside")
        return "outside"


ROWS_FILE = "conditioning_matrix_rows.csv"
ROW_COLS = ["instrument", "window", "name", "ts", "dir", "hit_either",
            "hit_directional"]


def cells_from_rows(rows, dims):
    """Rebuild every cell's n / hits / hits_dir from the row file — the
    rows-confirm pin (register 152): the matrix and its rows are one
    count. rows: dicts as written; dims: the dimension column names."""
    out = {}
    for r in rows:
        for dim in dims:
            k = "|".join((r["name"], r["window"], dim, r[dim]))
            c = out.setdefault((r["instrument"], k), [0, 0, 0])
            c[0] += 1
            c[1] += int(r["hit_either"])
            c[2] += int(r["hit_directional"])
    return out


def run_instrument(instr):
    cfg = make_cfg({"session_model.extended_hours": True,
                    "session_model.ladder": True,
                    "debug.structure": True})
    watch = SignalWatch()
    rec = _FeatRecorder()

    def _hook(engine):
        watch.attach(engine)
        rec.attach(engine)
    engine, bars, _ = _replay(cfg, instr, engine_hook=_hook)
    qual, eps, series, _d = build_moves(
        bars[cfg.mtf.execution_tf], bars[cfg.mtf.signal_tf],
        cfg.context.atr_period)
    ts, cl, _segs = series
    b1m = [x for x in bars[cfg.mtf.execution_tf] if not x.is_stub]
    n = len(b1m)
    # episode-start-forward hit per bar
    ep_starts = np.array(sorted(e["start"].value for e in eps))

    def ep_hit(t_ns):
        j = np.searchsorted(ep_starts, t_ns, side="left")
        return bool(j < len(ep_starts)
                    and ep_starts[j] <= t_ns + 3_600_000_000_000)
    hits_all = np.array([ep_hit(t) for t in ts])
    # register 152 (sitting 2026-12-21, ruling 1a): the DIRECTIONAL hit
    # beside the registered either-direction one — an episode in the
    # fire's own direction begins within the same forward hour
    ep_dir = {d: np.array(sorted(e["start"].value for e in eps
                                 if e["dir"] == d)) for d in (1, -1)}

    def ep_hit_dir(t_ns, d):
        st = ep_dir.get(int(d), np.zeros(0))
        j = np.searchsorted(st, t_ns, side="left")
        return bool(j < len(st) and st[j] <= t_ns + 3_600_000_000_000)
    # state arrays per bar
    prof, vat = _Profile(), _VATracker()
    h11 = np.array([prof.feed(x) or "unclassified" for x in b1m],
                   dtype=object)
    va = np.array([vat.feed(x) or "unclassified" for x in b1m],
                  dtype=object)
    rng = np.array([x.high - x.low for x in b1m])
    rsum = pd.Series(rng).rolling(COIL_WINDOW).sum()
    thr = rsum.rolling(480, min_periods=100).quantile(COIL_PCTILE).shift(1)
    coil = np.where((rsum <= thr).fillna(False).to_numpy(), "coil",
                    "no-coil")
    trend_map = {}
    trend15_map = {}
    prev = 0
    for e in engine.narrative.events:
        if e["type"] == "PHASE_EVAL" and e.get("tf") == "1min":
            trend_map[pd.Timestamp(e["ts"]).value] = e.get("trend", 0)
        elif e["type"] == "PHASE_EVAL" and e.get("tf") == "15min":
            trend15_map[pd.Timestamp(e["ts"]).value] = e.get("trend", 0)
    phase = np.array(["trending" if trend_map.get(t, 0) != 0 else "ranging"
                      for t in ts], dtype=object)
    t1_arr = np.array([trend_map.get(t, 0) for t in ts])
    t15_keys = np.array(sorted(trend15_map))
    t15_vals = np.array([trend15_map[k] for k in sorted(trend15_map)])

    def _t15_at(t_ns):
        j = np.searchsorted(t15_keys, t_ns, side="right") - 1
        return int(t15_vals[j]) if j >= 0 else 0

    def mtf_of(d, t1, t15):
        """register 79: fire-relative MTF alignment; 'pullback' =
        counter-1M + with-15M (the stated question's conjunction)."""
        if d == 0 or t15 == 0:
            return "no-15M-trend"
        with15 = (d * t15) > 0
        if t1 == 0:
            return "with-15M-flat-1M" if with15 else "against-15M"
        with1 = (d * t1) > 0
        if with15 and with1:
            return "with-both"
        if with15 and not with1:
            return "pullback"
        if not with15 and with1:
            return "counter-15M"
        return "against-both"
    op_arr = np.array([x.open for x in b1m])
    closedir = np.sign(np.array(cl) - op_arr).astype(int)
    t15_arr = np.array([_t15_at(t) for t in ts])
    mtf_proxy = np.array([mtf_of(int(closedir[i]), int(t1_arr[i]),
                                 int(t15_arr[i]))
                          for i in range(len(ts))], dtype=object)
    sess = sessions_of_index(pd.DatetimeIndex(ts, tz="UTC"))
    quad = np.array([quadrant_of(*rec.map.get(t, (None, None)),
                                 cfg.labels.wide_spread_pctile,
                                 cfg.labels.high_volume_mult)
                     for t in ts], dtype=object)
    # organ #4 (register 119): session signed-volume sign — the
    # "absorber's direction" vocabulary, from the same bars
    from backtest.signed_volume import sv_session
    vol_arr = np.array([x.volume for x in b1m], dtype=float)
    svs = sv_session(op_arr, np.asarray(cl, dtype=float), vol_arr, ts)
    sv = np.where(svs > 0, "positive",
                  np.where(svs < 0, "negative", "flat")).astype(object)
    # cross-asset stress state (register 123): per-UTC-day conditioning
    # dimension from the stress organ; uncovered days stay their own
    # state value (excluded from nothing, conflated with nothing)
    from backtest.stress_organ import day_state
    st_map = day_state()
    daystr = pd.DatetimeIndex(pd.to_datetime(ts, utc=True)) \
        .strftime("%Y-%m-%d")
    stress = np.array([st_map.get(d, "uncovered") for d in daystr],
                      dtype=object)
    DIMS = {"mtf": mtf_proxy, "quadrant": quad, "h11": h11,
            "coil": coil, "va": va, "phase": phase, "session": sess,
            "sv": sv, "stress": stress}
    fires = watch.fires + event_derived_fires(engine.narrative.events, cfg,
                                              bars)
    fires = [f for f in fires
             if f["name"] not in AGNOSTIC_ROWS and not is_sealed(f["ts"])]
    boundary, gl = lockbox_boundary(), zones()["go_live"]
    win = pd.Timedelta(minutes=60)
    idx60 = np.searchsorted(ts, ts + 3_600_000_000_000, side="left")
    valid60 = idx60 < len(ts)
    drift60 = np.full(len(ts), np.nan)
    drift60[valid60] = cl[np.minimum(idx60, len(ts) - 1)][valid60] \
        - cl[valid60]
    out = {"instrument": instr,
           "status": ("provisional" if instr in PROVISIONAL_INSTRS
                      else "canonical"),
           "quadrant_base_rates": {},
           "coil_proxy_flag": ("trailing 30-bar range-sum <= p20 of "
                               "trailing day — RATIFIED as flagged, "
                               "register 88; organ #3 eventual"),
           # registers 119/123: the field size is STATED wherever cells
           # are read — this field carries no permutation null yet
           # (recorded), so the size is the reader's only price tag
           "field": {"dims": len(DIMS),
                     "dim_values": {d: sorted(set(map(str, a)))
                                    for d, a in DIMS.items()}},
           "cells": {}, "rows": []}
    for w_lo, w_hi, w in ((pd.Timestamp.min.tz_localize("UTC"), boundary,
                           "backtest"),
                          (gl, pd.Timestamp.max.tz_localize("UTC"),
                           "forward")):
        # register 151: sealed bars leave the state-conditioned bases
        # (their fires were already dropped; their outcomes were not)
        wmask = (ts >= w_lo.value) & (ts < w_hi.value) & ~sealed_mask(ts)
        # state-conditioned bases per dimension value
        bases = {}
        for dim, arr in DIMS.items():
            for val in np.unique(arr[wmask]):
                m = wmask & (arr == val)
                bases[(dim, val)] = (round(100 * float(hits_all[m].mean()),
                                           1) if m.any() else None)
        # register 66: standalone quadrant base-rate table — frequency,
        # episode-begin rate, forward drift, per quadrant x session; all
        # four quadrants reported symmetrically
        qtab = {}
        nw = int(wmask.sum())
        sess_arr = np.asarray(sess, dtype=object)
        for qv in ("wide-loud", "wide-quiet", "narrow-loud",
                   "narrow-quiet"):
            for sv in list(np.unique(sess_arr[wmask])) + ["whole"]:
                m = wmask & (quad == qv)
                if sv != "whole":
                    m = m & (sess_arr == sv)
                if not m.any():
                    continue
                dr = drift60[m]
                dr = dr[~np.isnan(dr)]
                qtab[f"{qv}|{sv}"] = {
                    "n_bars": int(m.sum()),
                    "freq_pct": round(100 * float(m.sum()) / nw, 1),
                    "episode_begin_pct": round(
                        100 * float(hits_all[m].mean()), 1),
                    "fwd_drift_60m_mean_pts": (round(float(dr.mean()), 2)
                                               if len(dr) else None)}
        out["quadrant_base_rates"][w] = qtab
        for f in fires:
            if not (w_lo <= f["ts"] < w_hi):
                continue
            i = np.searchsorted(ts, f["ts"].value, side="right") - 1
            if i < 0:
                continue
            h = ep_hit(ts[i])
            hd = ep_hit_dir(ts[i], f["dir"])
            row = {"instrument": instr, "window": w, "name": f["name"],
                   "ts": str(f["ts"]), "dir": int(f["dir"]),
                   "hit_either": int(h), "hit_directional": int(hd)}
            for dim, arr in DIMS.items():
                val = arr[i]
                if dim == "mtf":
                    val = mtf_of(int(f["dir"]), int(t1_arr[i]),
                                 int(t15_arr[i]))
                key = (f["name"], w, dim, str(val))
                c = out["cells"].setdefault("|".join(key), {
                    "n": 0, "hits": 0, "hits_dir": 0, "fires": [],
                    "state_base_pct": bases.get((dim, val))})
                c["n"] += 1
                c["hits"] += int(h)
                c["hits_dir"] += int(hd)
                c["fires"].append(f)
                row[dim] = str(val)
            out["rows"].append(row)
    # finalize: precision, lift, payoff
    final = {}
    for key, c in out["cells"].items():
        pay = _payoff(c["fires"], ts, cl, win)
        pct = round(100 * c["hits"] / c["n"], 1) if c["n"] else None
        final[key] = {
            "n": c["n"], "hits": c["hits"], "pct": pct,
            # descriptive: no directional base is computed (register 152)
            "hits_dir": c["hits_dir"],
            "pct_dir": (round(100 * c["hits_dir"] / c["n"], 1)
                        if c["n"] else None),
            "state_base_pct": c["state_base_pct"],
            "lift_pp": (round(pct - c["state_base_pct"], 1)
                        if pct is not None
                        and c["state_base_pct"] is not None else None),
            "unmeasurable": c["n"] < 10,
            "payoff_net": pay["net_pts"] if pay else None,
            "payoff_median": pay["median_per_fire"] if pay else None}
    out["cells"] = final
    return out


def _emit(results, head):
    L = ["# Conditioning-Matrix Census (GENERATED)", "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         f"Engine `{head[:9]}` — OBSERVATIONAL, pre-registered "
         "(prereg_conditioning_matrix). STATE-conditioned confirmation "
         "testing: hits are EPISODE-BEGINS-AFTER-FIRE; every cell's lift "
         "reads against its OWN state-conditioned base. Coil dimension is "
         "a proxy RATIFIED as flagged (register 88). Cells n<10 UNMEASURABLE "
         "(omitted here; full grid in the JSON). Surviving lift -> "
         "composite proposal via front door only. FIELD SIZE STATED "
         "(registers 119/123): the sv (organ #4 signed-volume sign) and "
         "stress (cross-asset state) dimensions joined 2026-08-31; the "
         "matrix field carries NO permutation null yet — the printed "
         "dim/value counts are the reader's price tag; any surviving "
         "lift is best-of-a-stated-field.", ""]
    for res in results:
        inst = res["instrument"]
        fld = res.get("field", {})
        nvals = sum(len(v) for v in fld.get("dim_values", {}).values())
        L += [f"## {inst} ({res['status'].upper()}; field "
              f"{fld.get('dims', '?')} dims / {nvals} state values / "
              f"{len(res['cells'])} cells emitted)"]
        if res["status"] == "provisional":
            L += [f"> {PROVISIONAL_STAMP}"]
        L += ["", f"### {inst} — quadrant base rates (register 66; "
              "whole-window rows; full session grid in the JSON)", "",
              "> Effort×result 2×2 at the FOUNDING conventions (cited: "
              "labels.wide_spread_pctile=80 on the time-matched "
              "rel_spread percentile; labels.high_volume_mult=1.5 on "
              "time-matched rel_volume). All four quadrants reported "
              "symmetrically. CONTEXT NOTE (not a focus): existing "
              "families map to three quadrants — wide-loud (climax "
              "family), wide-quiet (effortless family), narrow-quiet "
              "(the ND/NS family) — narrow-loud (effort without result: "
              "the absorption fingerprint) has no hypothesis family. "
              "Any minting FOLLOWS THE LIFT, not the map — front door "
              "only.", "",
              "| quadrant | window | freq % | episode-begin % | fwd "
              "drift 60m (pts) | n |", "|---|---|---|---|---|---|"]
        for qv in ("wide-loud", "wide-quiet", "narrow-loud",
                   "narrow-quiet"):
            for w in ("backtest", "forward"):
                c = res.get("quadrant_base_rates", {}).get(w, {}) \
                    .get(f"{qv}|whole")
                if not c:
                    L.append(f"| {qv} | {w} | — | — | — | — |")
                    continue
                L.append(f"| {qv} | {w} | {c['freq_pct']} "
                         f"| {c['episode_begin_pct']} "
                         f"| {c['fwd_drift_60m_mean_pts']} "
                         f"| {c['n_bars']} |")
        L.append("")
        L += ["", "Precision and lift are the registered EITHER-direction "
              "hit against the state's own base. The directional column "
              "(an episode in the fire's own direction) is descriptive "
              "— it has no matched base (register 152). Every cell "
              f"reproduces from `{ROWS_FILE}`.", "",
              "| signal | window | dim | state | n | precision "
              "| state base | lift | directional hit | payoff net/med |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        rows = [(k.split("|"), v) for k, v in res["cells"].items()
                if not v["unmeasurable"] and v["lift_pp"] is not None]
        rows.sort(key=lambda r: -abs(r[1]["lift_pp"]))
        for (name, w, dim, val), v in rows[:60]:
            L.append(f"| {name} | {w} | {dim} | {val} | {v['n']} "
                     f"| {v['pct']}% | {v['state_base_pct']}% "
                     f"| {v['lift_pp']:+.1f}pp "
                     f"| {v['pct_dir']}% "
                     f"| {v['payoff_net']}/{v['payoff_median']} |")
        if len(rows) > 60:
            L.append(f"| … | | | | | | | ({len(rows) - 60} more "
                     f"measurable cells in the JSON) | | |")
        L.append("")
    with open(os.path.join(OUT, "conditioning_matrix.md"), "w") as f:
        f.write("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instr", nargs="*",
                    default=_ds.legs(["uk100fut", "ger40fut", "nas100fut", "us30fut"]))
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    results, rows = [], []
    for instr in a.instr:
        print(f"# conditioning_matrix: {instr} ...", file=sys.stderr)
        res = run_instrument(instr)
        for c in res["cells"].values():
            c.pop("fires", None)
        rows += res.pop("rows")
        results.append(res)
    # register 152: the row file every cell is reproducible from — one
    # row per graded fire, both hit flags, its value on every dimension
    import csv
    cols = ROW_COLS + list(results[0]["field"]["dim_values"]) \
        if results else ROW_COLS
    with open(os.path.join(OUT, ROWS_FILE), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        wr.writeheader()
        wr.writerows(rows)
    art = {"STAMP": ("OBSERVATIONAL conditioning matrix — pre-registered; "
                     "state-conditioned; never validation"),
           "engine_commit": head, "results": results}
    with open(os.path.join(OUT, "conditioning_matrix.json"), "w") as f:
        json.dump(art, f, indent=2, default=str)
    _emit(results, head)
    print(f"OBSERVATIONAL matrix -> {OUT}/conditioning_matrix.md")


if __name__ == "__main__":
    main()
