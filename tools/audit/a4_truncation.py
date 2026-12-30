"""A4 truncation pin (property-based) on the dev slice, leg us30fut.

  venv/bin/python tools/audit/a4_truncation.py run        # everything (about 25 min, 3 processes)
  venv/bin/python tools/audit/a4_truncation.py compare    # re-compare saved bundles
  venv/bin/python tools/audit/a4_truncation.py worker --cut "2026-09-03 14:07:00" --mode closed --out X.json

THE PROPERTY. For a cut time T, the reader fields of every scored unit
that opens before T must be the same whether they are computed on the
dev tape truncated at T or on the full dev tape. A difference means the
field read a bar that had not closed when the unit opened.

HOW THE TAPE IS TRUNCATED. Nothing on disk is touched. The worker
replaces pandas.read_csv by a wrapper: any frame read from clean_finsa/
loses every bar whose CLOSE is after T (close = open stamp + the bar
length; a daily bar is taken to close 22 hours after its label). This
catches every reader, including those that bypass the loader. The
reference ("full") bundle uses T = 2026-09-15 00:00:00, the end of the
dev tape.

TWO MODES.
  closed  the tape holds bars closed at or before T. Units compared:
          fires stamped <= T; journal rows whose entry bar has closed
          (open_ts <= T); conditioning rows stamped <= T.
  strict  as closed, plus the one 1M bar of the leg that OPENS at T,
          flattened to its open price with zero volume (at T only its
          open is known). T is the fill minute of a sampled journal
          trade, so that trade's row exists in the truncated run and
          every reader field of it can be compared. A difference here
          is a field that reads the trade's own entry bar, or a
          higher-timeframe bar that closes after the fill.

WHAT IS COMPUTED, through the modules' own functions (not the campaign):
  fires       SignalWatch fires + scoreboard.event_derived_fires
  journal     trade_layer.run_instrument rows (the B-RANDOM/B-TREND floor
              ensembles are switched off: they produce no journal row)
  enrichment  trade_forensics.enrich_rows on those rows, with
              vol_regime.atr_pctl_fn / atr_pctl_tod_fn and the calendar
  matrix      conditioning_matrix.run_instrument rows (nine dimensions)
  stress      stress_organ.fields_by_day (the day state)
  open_pctl   open_pause.day_open_pctl
  zones       zone_census.build_zones (8 rungs) and
              zone_census_v3.departure_bases (4 rungs)

Audit seed: 20261230. Bundles (10 MB each) under runs/audit_a4/trunc/
(gitignored); plan.json, result.json and differences.csv under
review/A_fixtures/A4/truncation/.
"""

import argparse
import csv
import io
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIX = os.path.join(ROOT, "review", "A_fixtures", "A4", "truncation")
# bundles are about 10 MB each: they live under runs/ (gitignored), and
# only the plan, the result and the differing rows are kept as fixtures
BUN = os.path.join(ROOT, "runs", "audit_a4", "trunc")
PY = os.path.join(ROOT, "venv", "bin", "python")
LEG = "us30fut"
SEED = 20261230
FULL_CUT = "2026-09-15 00:00:00"
DEV_ENV = {"VC_DEV_SLICE": "1", "VC_DEV_LEG": LEG,
           "VC_DEV_SCORED_FROM": "2026-09-01",
           "VC_DEV_SCORED_TO": "2026-09-14",
           "VC_DEV_BOOK_SEEDS": "5", "VC_DEV_NULL_SEEDS": "10",
           "VC_PERIOD_FROM": "2026-07-13",
           "VC_PERIOD_TO": "2026-09-14 23:59:59"}
N_CLOSED, N_STRICT = 24, 10

JOURNAL_READER = ["status", "is_composite", "open_price", "session",
                  "atr_entry", "spread_x_atr", "with_trend", "new_hh",
                  "new_hl", "new_lh", "new_ll", "retest_level"]
ENRICH_READER = ["dow", "hour_utc", "quadrant", "mtf", "h11", "phase",
                 "vwap_band", "vwap_signed", "sequel_class",
                 "in_lockbox_span", "atr_pctl", "atr_pctl_tod",
                 "slot_relabelled"]
MATRIX_READER = ["mtf", "quadrant", "h11", "coil", "va", "phase",
                 "session", "sv", "stress"]
JKEY = ["variant", "sentence_id", "open_ts", "direction"]


# --------------------------------------------------------------------------
# worker
# --------------------------------------------------------------------------

def install_cut(cut, mode):
    import pandas as pd
    T = pd.Timestamp(cut, tz="UTC")
    dur = {"1min": pd.Timedelta(minutes=1), "15min": pd.Timedelta(minutes=15),
           "1h": pd.Timedelta(hours=1), "4h": pd.Timedelta(hours=4),
           "1d": pd.Timedelta(hours=22)}
    orig = pd.read_csv
    clean = os.path.join(ROOT, "clean_finsa") + os.sep

    def read_csv(path, *a, **k):
        df = orig(path, *a, **k)
        p = os.path.abspath(str(path)) if isinstance(path, (str, os.PathLike)) else ""
        if not (p.startswith(clean) and p.endswith(".csv")):
            return df
        slug, tf = os.path.basename(p)[:-4].rsplit("_", 1)
        if tf not in dur:
            return df
        if isinstance(df.index, pd.DatetimeIndex):
            t = df.index
        elif "time" in df.columns:
            t = pd.DatetimeIndex(pd.to_datetime(df["time"], utc=True))
        else:
            raise RuntimeError(f"cannot find the time of {p}")
        keep = (t + dur[tf]) <= T
        if mode == "strict" and slug == LEG and tf == "1min":
            at = t == T
            if at.any():
                df = df.copy()
                o = df.loc[at, "open"] if "open" in df.columns else None
                if o is not None:
                    for c in ("high", "low", "close"):
                        if c in df.columns:
                            df.loc[at, c] = o
                elif "close" in df.columns:
                    # a reader that takes no open column cannot be given
                    # the flat bar: it does not get the bar at all
                    at = at & False
                if "volume" in df.columns:
                    df.loc[at, "volume"] = 0
                keep = keep | at
        return df[keep]
    pd.read_csv = read_csv


def worker(cut, mode, out):
    os.environ.update(DEV_ENV)
    sys.path.insert(0, ROOT)
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    install_cut(cut, mode)
    import numpy as np
    import pandas as pd
    t0 = time.time()
    from backtest import trade_layer as TL
    from backtest import conditioning_matrix as CM
    from backtest import trade_forensics as TF
    from backtest import stress_organ as SO
    from backtest import open_pause as OP
    from backtest import zone_census as Z2
    from backtest import zone_census_v3 as Z3
    from backtest import vol_regime as VR
    from backtest.event_clock import load_calendar
    from backtest.recipes import _spread_median
    from backtest.scoreboard import _replay, event_derived_fires, make_cfg
    from engine.signal_watch import SignalWatch
    from engine.store_loader import lockbox_boundary, zones
    B = {"cut": cut, "mode": mode}
    # fires (unfiltered: every signal, whole dev tape)
    cfg = make_cfg({"session_model.extended_hours": True,
                    "session_model.ladder": True, "debug.structure": True})
    watch = SignalWatch()
    engine, bars, _ = _replay(cfg, LEG, engine_hook=watch.attach)
    fires = watch.fires + event_derived_fires(engine.narrative.events, cfg,
                                              bars, instr=LEG)
    B["fires"] = sorted([str(f["ts"]), f["name"], int(f["dir"])]
                        for f in fires)
    b1 = [x for x in bars[cfg.mtf.execution_tf] if not x.is_stub]
    B["n_1m_bars"] = len(b1)
    B["last_1m_close"] = str(b1[-1].ts)
    del engine, bars, watch
    # journal rows through the trade layer's own function
    TL.baseline_fires = lambda env, events: {}
    rows, _grades, _fs = TL.run_instrument(LEG)
    buf = io.StringIO()
    cols = ["instrument", "status", "variant", "sentence_id", "is_composite",
            "open_ts", "open_price", "close_ts", "close_price", "direction",
            "session", "points", "exit_reason", "duration_min", "atr_entry",
            "spread_x_atr"] + list(TL.TAGS)
    w = csv.DictWriter(buf, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
    buf.seek(0)
    jrows = list(csv.DictReader(buf))          # strings, as a module reads
    # enrichment through trade_forensics' own functions
    A = TF._context_arrays(LEG)
    enr = TF.enrich_rows(jrows, A, _spread_median(LEG), lockbox_boundary(),
                         zones()["go_live"], load_calendar(),
                         VR.atr_pctl_fn(LEG), VR.atr_pctl_tod_fn(LEG),
                         VR.atr_pctl_tod_fn(LEG, tz="UTC"))
    B["journal"] = [{k: (None if v is None else str(v)) for k, v in r.items()}
                    for r in enr]
    del A
    # conditioning matrix rows
    res = CM.run_instrument(LEG)
    B["matrix"] = [{k: str(v) for k, v in r.items()} for r in res["rows"]]
    del res
    # stress day state, open-window percentile
    B["stress"] = {d: v["state"] for d, v in SO.fields_by_day().items()
                   if d >= "2026-07-13"}
    B["open_pctl"] = OP.day_open_pctl(LEG)
    # zones
    k, period = int(cfg.context.swing_k), int(cfg.context.atr_period)
    df4 = Z2.h4_frame(LEG)
    zz = {}
    for mult in Z2.REVERSAL_MULTS:
        for sig in Z2.SIG_SESSIONS:
            zz["v2:" + Z2.rung_name(mult, sig)] = [
                [z["type"], z["level"], z["active_from"],
                 z["invalidated_at"]]
                for z in Z2.build_zones(df4, k, period, mult, sig)]
    for tf in Z3.SOURCE_TFS:
        fr = Z3.source_frame(LEG, tf)
        for mult in Z3.DEPART_MULTS:
            zz["v3:" + Z3.rung_name(tf, mult)] = [
                [z["type"], z["lo"], z["hi"], z["active_from"],
                 z["invalidated_at"]]
                for z in Z3.departure_bases(fr, k, period, mult)]
    B["zones"] = zz
    B["seconds"] = round(time.time() - t0, 1)
    json.dump(B, open(out, "w"))


# --------------------------------------------------------------------------
# plan
# --------------------------------------------------------------------------

def plan():
    """The cut times. Closed mode: for each of the ten weekdays of the
    scored span one minute inside the cash session and one outside it,
    plus four free draws. Strict mode: the fill minutes of ten journal
    rows of the full bundle, five of them forced onto a 15M boundary."""
    import numpy as np
    import pandas as pd
    rs = np.random.RandomState(SEED)
    df = pd.read_csv(os.path.join(ROOT, "clean_finsa", f"{LEG}_1min.csv"),
                     usecols=["time", "in_cash"], parse_dates=["time"])
    df = df[(df["time"] >= "2026-09-01") & (df["time"] < "2026-09-14 21:00")]
    df["day"] = df["time"].dt.strftime("%Y-%m-%d")
    cuts = []
    for d, g in df.groupby("day"):
        if pd.Timestamp(d).dayofweek >= 5:
            continue
        for flag in (True, False):
            pool = g[g["in_cash"] == flag]["time"].tolist()
            if pool:
                cuts.append(pool[rs.randint(len(pool))])
    allt = df["time"].tolist()
    while len(cuts) < N_CLOSED:
        c = allt[rs.randint(len(allt))]
        if c not in cuts:
            cuts.append(c)
    closed = sorted(str(c)[:19] for c in cuts)
    full = json.load(open(os.path.join(BUN, "bundle_full.json")))
    opens = sorted({r["open_ts"] for r in full["journal"]})
    fills = [pd.Timestamp(o) - pd.Timedelta(minutes=1) for o in opens]
    on15 = [f for f in fills if (f.minute + 1) % 15 == 0]
    off15 = [f for f in fills if (f.minute + 1) % 15 != 0]
    strict = [on15[i] for i in rs.choice(len(on15), N_STRICT // 2,
                                         replace=False)] + \
             [off15[i] for i in rs.choice(len(off15), N_STRICT // 2,
                                          replace=False)]
    strict = sorted(str(c)[:19] for c in strict)
    return closed, strict


# --------------------------------------------------------------------------
# compare
# --------------------------------------------------------------------------

def _zones_known(zs, t_ns):
    out = []
    for z in zs:
        act, inv = z[-2], z[-1]
        if act > t_ns:
            continue
        out.append(tuple(z[:-1]) + ((inv if inv is not None and inv <= t_ns
                                     else None),))
    return sorted(out, key=str)


def compare_one(full, tr):
    import pandas as pd
    T = pd.Timestamp(tr["cut"], tz="UTC")
    strict = tr["mode"] == "strict"
    lim = T + pd.Timedelta(minutes=1) if strict else T
    lim_s = str(lim)
    res = {"cut": tr["cut"], "mode": tr["mode"], "seconds": tr["seconds"]}
    diffs = []
    # fires stamped <= T
    T_s = str(T)
    ff = {tuple(f) for f in full["fires"] if f[0] <= T_s}
    ft = {tuple(f) for f in tr["fires"] if f[0] <= T_s}
    res["fires_compared"] = len(ff)
    res["fires_only_full"] = len(ff - ft)
    res["fires_only_truncated"] = len(ft - ff)
    for f in sorted(ff - ft):
        diffs.append(["fires", "|".join(map(str, f)), "(row)", "present",
                      "absent"])
    for f in sorted(ft - ff):
        diffs.append(["fires", "|".join(map(str, f)), "(row)", "absent",
                      "present"])
    # journal rows whose entry bar is in the truncated tape
    def jix(b):
        ix = {}
        for r in b["journal"]:
            if r["open_ts"] <= lim_s:
                ix.setdefault(tuple(r[k] for k in JKEY), []).append(r)
        return ix
    jf, jt = jix(full), jix(tr)
    res["journal_compared"] = sum(map(len, jf.values()))
    res["journal_only_full"] = len(set(jf) - set(jt))
    res["journal_only_truncated"] = len(set(jt) - set(jf))
    for k in sorted(set(jf) - set(jt)):
        diffs.append(["journal", "|".join(k), "(row)", "present", "absent"])
    for k in sorted(set(jt) - set(jf)):
        diffs.append(["journal", "|".join(k), "(row)", "absent", "present"])
    jd = {}
    for k in sorted(set(jf) & set(jt)):
        if len(jf[k]) != len(jt[k]):
            diffs.append(["journal", "|".join(k), "(row count)",
                          len(jf[k]), len(jt[k])])
            continue
        for x, y in zip(jf[k], jt[k]):
            for c in JOURNAL_READER + ENRICH_READER:
                if x.get(c) != y.get(c):
                    jd[c] = jd.get(c, 0) + 1
                    diffs.append(["journal", "|".join(k), c, x.get(c),
                                  y.get(c)])
    res["journal_reader_cells_differing"] = jd
    # at the cut itself (strict): rows that fill at T
    if strict:
        res["journal_rows_filled_at_T"] = sum(
            len(v) for k, v in jf.items() if k[2] == lim_s)
        res["journal_rows_filled_at_T_in_truncated"] = sum(
            len(v) for k, v in jt.items() if k[2] == lim_s)
    # matrix rows
    def mix(b):
        return {(r["name"], r["ts"], r["dir"]): r for r in b["matrix"]
                if r["ts"] <= T_s}
    mf, mt = mix(full), mix(tr)
    res["matrix_compared"] = len(mf)
    res["matrix_only_full"] = len(set(mf) - set(mt))
    res["matrix_only_truncated"] = len(set(mt) - set(mf))
    md = {}
    for k in sorted(set(mf) & set(mt)):
        for c in MATRIX_READER:
            if mf[k].get(c) != mt[k].get(c):
                md[c] = md.get(c, 0) + 1
                diffs.append(["matrix", "|".join(k), c, mf[k].get(c),
                              mt[k].get(c)])
    for k in sorted(set(mf) ^ set(mt)):
        diffs.append(["matrix", "|".join(k), "(row)",
                      "present" if k in mf else "absent",
                      "present" if k in mt else "absent"])
    res["matrix_reader_cells_differing"] = md
    # stress: days before the cut's day, and the cut's own day
    day = str(T.date())
    sd_prior = [d for d in full["stress"] if d < day
                and full["stress"][d] != tr["stress"].get(d)]
    res["stress_days_before_cut_day_compared"] = sum(
        1 for d in full["stress"] if d < day)
    res["stress_days_before_cut_day_differing"] = len(sd_prior)
    res["stress_cut_day"] = {"day": day, "full": full["stress"].get(day),
                             "truncated": tr["stress"].get(day)}
    for d in sd_prior:
        diffs.append(["stress", d, "state", full["stress"][d],
                      tr["stress"].get(d)])
    if full["stress"].get(day) != tr["stress"].get(day):
        diffs.append(["stress", day, "state (the cut's own day)",
                      full["stress"].get(day), tr["stress"].get(day)])
    # open-window percentile: every day present in both must agree
    # (a day counts once its anchor, the native open minus 30 minutes,
    # is at or before T: before that the full tape's value is not yet a
    # reader of anything)
    def anchored(d):
        t0 = (pd.Timestamp(d + " 09:30", tz="America/New_York")
              - pd.Timedelta(minutes=30))
        return t0 <= T
    days_ok = [d for d in full["open_pctl"] if d in tr["open_pctl"]
               and anchored(d)]
    od = [d for d in days_ok
          if full["open_pctl"][d] != tr["open_pctl"][d]]
    res["open_pctl_days_compared"] = len(days_ok)
    res["open_pctl_missing_in_truncated"] = len(
        [d for d in full["open_pctl"] if anchored(d)
         and d not in tr["open_pctl"]])
    res["open_pctl_differing"] = len(od)
    for d in od:
        diffs.append(["open_pctl", d, "pctl", full["open_pctl"][d],
                      tr["open_pctl"][d]])
    # zones as known at T
    zr = {}
    for rung in full["zones"]:
        a = _zones_known(full["zones"][rung], T.value)
        b = _zones_known(tr["zones"][rung], T.value)
        if a != b:
            sa, sb = set(a), set(b)
            zr[rung] = {"only_full": len(sa - sb),
                        "only_truncated": len(sb - sa)}
            for z in sorted(sa - sb, key=str):
                diffs.append(["zones", rung, "zone known at T",
                              json.dumps(_zfmt(z)), "(absent)"])
            for z in sorted(sb - sa, key=str):
                diffs.append(["zones", rung, "zone known at T", "(absent)",
                              json.dumps(_zfmt(z))])
    res["zone_rungs_compared"] = len(full["zones"])
    res["zone_rungs_differing"] = zr
    return res, diffs


def _zfmt(z):
    import pandas as pd
    z = list(z)
    for i in (-2, -1):
        if z[i] is not None:
            z[i] = str(pd.Timestamp(z[i], tz="UTC"))
    return z


LOOK = "look-ahead"
TAPE_END = "tape-end effect"


def cause_of(mode, cut, family, key, field, a, b):
    """Why a difference arises, by rule. `kind` is look-ahead (the full
    tape's value of a unit opened before T used a bar not closed at T) or
    tape-end effect (the full tape's value is causal; the TRUNCATED tape's
    value is what moves, because the code keys something on the last bar
    present)."""
    if family in ("fires", "journal") and field.startswith("(row"):
        if "S0-H16" in key:
            return ("S0-H16 is placed 30 minutes before the LAST cash bar on "
                    "the tape", TAPE_END)
        return ("another sentence's row moved by the S0-H16 row above "
                "(opposing-fire exits; inferred, not traced)", TAPE_END)
    if family == "matrix" and field == "mtf":
        return ("15M trend read from the partial 15M bar the resampler "
                "closes at the tape's last minute", TAPE_END)
    if family in ("stress", "matrix") and "stress" in (field + family):
        return ("stress day state is computed from the whole UTC day", LOOK)
    if family == "zones" and key.startswith("v2"):
        return ("v2 zone activated/retired at the OPEN stamp of the H4 bar "
                "that confirms/breaks it", LOOK)
    if family == "zones":
        return ("v3 zone needs the stamp of the bar after the departure "
                "bar to exist", TAPE_END)
    if field in ("atr_entry", "spread_x_atr", "atr_pctl", "atr_pctl_tod"):
        return ("ATR(15M) lookup keyed on the entry bar's close stamp takes "
                "a 15M bar that closes after the fill", LOOK)
    if field in ("vwap_band", "vwap_signed"):
        return ("VWAP z is the entry bar's own", LOOK)
    return ("unexplained", "unexplained")


def compare():
    full = json.load(open(os.path.join(BUN, "bundle_full.json")))
    plan_ = json.load(open(os.path.join(FIX, "plan.json")))
    out, alld = [], []
    for mode in ("closed", "strict"):
        for c in plan_[mode]:
            p = os.path.join(BUN, f"bundle_{mode}_{c.replace(' ', 'T').replace(':', '')}.json")
            tr = json.load(open(p))
            r, d = compare_one(full, tr)
            out.append(r)
            alld += [[mode, c] + x for x in d]
    alld = [x + list(cause_of(*x)) for x in alld]
    with open(os.path.join(FIX, "differences.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mode", "cut_utc", "family", "key", "field", "full_tape",
                    "truncated_tape", "cause", "kind"])
        w.writerows(alld)
    by_cause = {}
    for x in alld:
        c = by_cause.setdefault(x[7], {"kind": x[8], "cells": 0,
                                       "cuts": set(), "modes": set()})
        c["cells"] += 1
        c["cuts"].add(x[1])
        c["modes"].add(x[0])
    by_cause = {k: {"kind": v["kind"], "cells": v["cells"],
                    "cuts": len(v["cuts"]), "modes": sorted(v["modes"])}
                for k, v in sorted(by_cause.items())}
    summ = {}
    for mode in ("closed", "strict"):
        rr = [r for r in out if r["mode"] == mode]
        fam = {}
        for m, c, family, key, field, a, b, _cause, _kind in alld:
            if m == mode:
                fam.setdefault(f"{family}:{field}", set()).add(c)
        summ[mode] = {
            "cuts": len(rr),
            "fires_compared": sum(r["fires_compared"] for r in rr),
            "journal_rows_compared": sum(r["journal_compared"] for r in rr),
            "matrix_rows_compared": sum(r["matrix_compared"] for r in rr),
            "cuts_with_any_difference": sum(
                1 for r in rr if any(x[0] == mode and x[1] == r["cut"]
                                     for x in alld)),
            "differences_by_family_field": {
                k: {"cells": sum(1 for x in alld if x[0] == mode
                                 and f"{x[2]}:{x[4]}" == k),
                    "cuts": len(v)} for k, v in sorted(fam.items())},
            "mean_seconds_per_cut": round(
                sum(r["seconds"] for r in rr) / max(1, len(rr)), 1)}
    json.dump({"seed": SEED, "leg": LEG, "full_cut": FULL_CUT,
               "full": {"fires": len(full["fires"]),
                        "journal_rows": len(full["journal"]),
                        "matrix_rows": len(full["matrix"]),
                        "n_1m_bars": full["n_1m_bars"],
                        "seconds": full["seconds"]},
               "summary": summ, "by_cause": by_cause, "per_cut": out},
              open(os.path.join(FIX, "result.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))
    print(json.dumps(by_cause, indent=1))


# --------------------------------------------------------------------------
# run
# --------------------------------------------------------------------------

def _spawn(cut, mode, out):
    return subprocess.Popen([PY, os.path.abspath(__file__), "worker",
                             "--cut", cut, "--mode", mode, "--out", out],
                            cwd=ROOT, stdout=subprocess.DEVNULL,
                            stderr=open(out + ".err", "w"))


def run(par=3):
    os.makedirs(FIX, exist_ok=True)
    os.makedirs(BUN, exist_ok=True)
    fp = os.path.join(BUN, "bundle_full.json")
    if not os.path.exists(fp):
        p = _spawn(FULL_CUT, "closed", fp)
        if p.wait():
            raise SystemExit(open(fp + ".err").read()[-2000:])
    closed, strict = plan()
    json.dump({"seed": SEED, "closed": closed, "strict": strict},
              open(os.path.join(FIX, "plan.json"), "w"), indent=1)
    todo = [(c, m, os.path.join(BUN, f"bundle_{m}_{c.replace(' ', 'T').replace(':', '')}.json"))
            for m, cc in (("closed", closed), ("strict", strict)) for c in cc]
    todo = [t for t in todo if not os.path.exists(t[2])]
    running = []
    while todo or running:
        while todo and len(running) < par:
            c, m, o = todo.pop(0)
            running.append((_spawn(c, m, o), o))
        time.sleep(2)
        for p, o in list(running):
            if p.poll() is not None:
                running.remove((p, o))
                if p.returncode:
                    raise SystemExit(o + "\n" + open(o + ".err").read()[-2000:])
    for f in os.listdir(BUN):
        if f.endswith(".err"):        # stderr of workers that exited 0
            os.remove(os.path.join(BUN, f))
    compare()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "compare", "worker", "plan"))
    ap.add_argument("--cut")
    ap.add_argument("--mode", default="closed")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "worker":
        worker(a.cut, a.mode, a.out)
    elif a.cmd == "run":
        run()
    elif a.cmd == "plan":
        print(plan())
    else:
        compare()
