"""A3 helper — one engine replay of a leg, cached.

Rebuilds what `backtest/trade_layer.py: run_instrument` builds before it
simulates (the 1M arrays, per-rung ATR, EOD flags, narrative event
streams, the de-duplicated signal fires, the leg's spread constant) and
pickles it, so the A3 book experiments do not replay the engine again.
Read-only on the campaign: nothing under reports/ or runs/ is written,
and the journal is never opened through `open_journal`.

    venv/bin/python tools/audit/a3_env.py --leg us30fut \
        --tape-to "2026-12-24 18:13:59"

`--tape-to` cuts the store at the journal's tape (the store has moved
on since); it is the loader's own VC_PERIOD_TO choke point.
"""
import argparse
import os
import pickle
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))


def cache_dir():
    d = os.environ.get("A3_CACHE") or os.path.join(
        tempfile.gettempdir(), "a3_cache")
    os.makedirs(d, exist_ok=True)
    return d


def cache_path(leg, tag="full"):
    return os.path.join(cache_dir(), f"a3_env_{leg}_{tag}.pkl")


def build(leg, tape_from=None, tape_to=None):
    if tape_from:
        os.environ["VC_PERIOD_FROM"] = tape_from
    if tape_to:
        os.environ["VC_PERIOD_TO"] = tape_to
    sys.path.insert(0, ROOT)
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import numpy as np
    import pandas as pd
    from backtest import trade_layer as tl
    from backtest.conditioning_matrix import _FeatRecorder, quadrant_of
    from backtest.recipes import _spread_median, build_env
    from backtest.scoreboard import _replay, event_derived_fires, make_cfg
    from backtest.signal_points import baseline_fires
    from engine.signal_watch import AGNOSTIC_ROWS, SignalWatch
    from engine.store_loader import is_sealed

    # --- the same set-up as trade_layer.run_instrument (lines 196-262) ---
    cfg = make_cfg({"session_model.extended_hours": True,
                    "session_model.ladder": True,
                    "debug.structure": True})
    watch = SignalWatch()
    feats_rec = _FeatRecorder()

    def _hook(engine):
        watch.attach(engine)
        feats_rec.attach(engine)
    engine, bars, _ = _replay(cfg, leg, engine_hook=_hook)
    env = build_env(leg, cfg, bars)
    _b1m = [x for x in bars[cfg.mtf.execution_tf] if not x.is_stub]
    narr = {"opposing_effort": [], "absorption_event": [],
            "opposing_signal_fire": []}
    _h3_ts = {f["ts"].value for f in watch.fires
              if f["name"] == f"S0-H{3}"}
    for x in _b1m:
        fm = feats_rec.map.get(x.ts.value)
        if not fm:
            continue
        q = quadrant_of(fm[0], fm[1], cfg.labels.wide_spread_pctile,
                        cfg.labels.high_volume_mult)
        close_ns = x.ts.value + 60_000_000_000
        cd = 1 if x.close > x.open else (-1 if x.close < x.open else 0)
        if q == "wide-loud" and cd != 0:
            narr["opposing_effort"].append((close_ns, cd))
        if q == "narrow-loud" or x.ts.value in _h3_ts:
            narr["absorption_event"].append((close_ns, 0))
    flips, prev = [], 0
    for e in engine.narrative.events:
        if e["type"] == "PHASE_EVAL" and e.get("tf") == "1min":
            t = e.get("trend", 0)
            if t != prev and t != 0:
                flips.append((pd.Timestamp(e["ts"]).value, t))
            prev = t
    narr["trend_flip"] = sorted(flips)
    label_events = sorted(
        (pd.Timestamp(e["ts"]).value, e.get("structural"), e.get("label"))
        for e in engine.narrative.events
        if e["type"] == "LABEL" and e.get("tf") == "1min")
    fires = watch.fires + event_derived_fires(engine.narrative.events,
                                              cfg, bars, instr=leg)
    fires = [f for f in fires
             if f["name"] not in AGNOSTIC_ROWS and not is_sealed(f["ts"])]
    fires = tl.dedup_fires(fires)
    members = baseline_fires(env, engine.narrative.events)["B-RANDOM"]
    return {
        "leg": leg, "tape_from": tape_from, "tape_to": tape_to,
        "arrs": (env.ts, env.o, env.h, env.l, env.c),
        "atr_by_tf": env.atr_by_tf, "rung": env.rung, "eod": env.eod,
        "narr": narr, "label_events": label_events,
        "fires": [(f["ts"].value, int(f["dir"]), f["name"]) for f in fires],
        "brandom": [[(f["ts"].value, int(f["dir"])) for f in m]
                    for m in members],
        "spread": _spread_median(leg),
        "exec_window": int(cfg.execution.window),
        "close_pos_trigger": float(cfg.execution.close_pos_trigger),
    }


def load(leg, tag="full"):
    """-> (env, pack). env is a backtest.recipes.Env."""
    sys.path.insert(0, ROOT)
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    from backtest.recipes import Env
    pack = pickle.load(open(cache_path(leg, tag), "rb"))
    env = Env(pack["arrs"], pack["atr_by_tf"], pack["rung"], pack["eod"],
              dict(pack["narr"]))
    env.leg = leg
    return env, pack


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--leg", default="us30fut")
    ap.add_argument("--tape-from", default=None)
    ap.add_argument("--tape-to", default="2026-12-24 18:13:59")
    ap.add_argument("--tag", default="full")
    a = ap.parse_args()
    pack = build(a.leg, a.tape_from, a.tape_to)
    p = cache_path(a.leg, a.tag)
    pickle.dump(pack, open(p, "wb"), protocol=4)
    print(f"{p}: {len(pack['arrs'][0])} 1M bars, {len(pack['fires'])} fires, "
          f"{len(pack['brandom'])} B-RANDOM members "
          f"({len(pack['brandom'][0])} fires in the first), spread "
          f"{pack['spread']}")


if __name__ == "__main__":
    main()
