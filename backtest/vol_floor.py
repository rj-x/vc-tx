"""Minimum-volatility gate counterfactual (register 137; pre-registered
2026-09-07 from the operator's pivot discovery of 2026-09-05).
OBSERVATIONAL. The register-132 machinery with the predicate INVERTED.

ORIGIN, the fence before the build: an operator pivot cut, post-hoc-
selected BY RESULTS — the backtest half is MOTIVATING, NOT EVIDENTIAL;
evidence reads forward/sealed only. MECHANISM EX-ANTE, scalp-specific:
sub-median volatility cannot travel the 0.5xATR target before costs —
entries there are spread donations; the asymmetric bracket STARVES at
the bottom of the distribution (the mirror of register 130's violence
mechanism at the top).

THE COUNTERFACTUAL: all journal arms replayed in strict fill order,
entries SKIPPED under three predicate forms — pooled-only
(atr_pctl < X), tod-only (atr_pctl_tod < X, the register-134
companion field), and the operator's joint form (BOTH < JOINT_X) —
X in FLOOR_X = {30, 50}, joint fixed at 50: five grid points. A None
percentile NEVER gates. Row-level per registers 102/103: skipped =
foregone; no resurrection of unblocked trades (stated limitation).

PER CELL (variant x leg x window x form x X; ex-lockbox; DISTINCT
PATHS per register 113): the register-132 accounting verbatim via
vol_pause.skip_accounting. FLOORS, the decisive column: B-RANDOM
members under the IDENTICAL gate, SCALP ARMS (the mechanism's
subject); the context ladder prints WITHOUT floors (implementer-
scoped, FLAGGED — as register 132). ENACTMENT, if a cell ever clears
its floor band on forward/sealed tape at measurable n: composes as
vol_gate(min=X) onto specific variant x market combinations — the
register-132 gate-not-clones ruling verbatim; NOTHING changes in any
live recipe here. Weekly under Part C; sealed untouched; twin-run
pinned (tests/test_vol_floor.py). Statistic shapes per 74-B: net
delta vs the member band (floor pattern); counts descriptive.

THE Q-BEVOL JOINT RUNG (register 146; operator observation 2026-11-15;
FLAGGED POST-HOC): one extra cell riding this grid — R-BE on the US
legs, non-overlap sessions, BOTH percentiles ABOVE 95 (the top of the
distribution; this module's other rungs gate the bottom). Origin: an
operator pivot on 12 forward weeks — DISCOVERY TAPE, never evidence.
The cell computes ONLY when its pre-registration (prereg_q_bevol) is in
the counted trial log; the graded statistic reads forward rows from
BEVOL_FROM on, at >= BEVOL_MIN_N qualifying trades per leg; everything
earlier prints as discovery tape beside it. Floors: B-RANDOM members
under the IDENTICAL filter and management. No recipe or gate changes;
the cell never grades itself (rows-confirm).
"""

from engine import dev_slice as _ds
from engine import rng as _rng
import argparse
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from engine.store_loader import in_lockbox_span, lockbox_boundary, zones
from backtest.recipes import (RECIPE_SET_VERSION, RECIPE_SETS,
                              simulate, specialize)
from backtest.signal_points import baseline_fires
from backtest.vol_pause import skip_accounting
from backtest.vol_regime import (SCALP_ARMS, atr_pctl_fn,
                                 atr_pctl_tod_fn, journal_rows)

OUT = os.path.join(ROOT, "reports", "scoreboard")

FLOOR_X = (30, 50)       # register 137: the minimum-gate grid (the
                         # order's own values)
JOINT_X = 50             # register 137: the operator's joint form —
                         # both fields below this

TRIAL_LOG = os.path.join(ROOT, "reports", "lab", "trial_log.jsonl")
BEVOL_PREREG = "prereg_q_bevol"      # register 146: the cell's licence
BEVOL_LEGS = ("nas100fut", "us30fut")
BEVOL_VARIANT = "R-BE"
BEVOL_X = 95             # register 146: both percentiles above this
BEVOL_EXCLUDED_SESSION = "overlap"
BEVOL_FROM = "2026-12-01"   # register 146: graded tape starts here
BEVOL_MIN_N = 30         # register 146: qualifying trades per leg
BEVOL_WEEK_MIN_ROWS = 3  # register 146: a measurable week
BEVOL_POS_WEEKS = 0.70   # register 146: share of positive weeks
# register 147 (operator ruling 2026-11-28; AMENDMENT_q_bevol_winrate_bar):
# clause (a)'s comparator is ONE pooled B-RANDOM book per leg; the bar is
# the BEVOL_BAR_PCTL-th percentile of win rate over BEVOL_BAR_DRAWS draws
# of size N from it, N = the variant's own graded trade count at read time
BEVOL_BAR_DRAWS = 1000
BEVOL_BAR_PCTL = 95
BEVOL_BAR_SEED = 147     # pinned; draws are WITH replacement (implementer
#                          reading, FLAGGED: the ruling does not say, and
#                          a pooled book smaller than N admits no other)
# the random stream of the bar's bootstrap (docs/B_A_DESIGN.md): not
# session-local and not a leg's — the bar is a function of the pool and
# N alone, so the key is (name, BEVOL_BAR_SEED, "", 0)
BEVOL_BAR_STREAM = "vol_floor.bevol_pooled_bar"


def bevol_registered(path=None):
    """True iff the Q-BEVOL pre-registration is in the counted trial
    log — the cell is not computed before it is registered."""
    path = path or TRIAL_LOG
    if not os.path.exists(path):
        return False
    return any(json.loads(l).get("name") == BEVOL_PREREG
               for l in open(path) if l.strip())


def bevol_qualifies(session, pc, pt):
    """Non-overlap, and BOTH percentiles strictly above BEVOL_X. A None
    percentile never qualifies."""
    return (session != BEVOL_EXCLUDED_SESSION
            and pc is not None and pt is not None
            and pc > BEVOL_X and pt > BEVOL_X)


def bevol_split(open_ts):
    return "graded" if str(open_ts)[:10] >= BEVOL_FROM else "discovery"


def bevol_stats(trades):
    """trades: [{"open_ts", "pts"}] already filtered and distinct.
    Per-trade median, win rate, and the positive-week share over
    measurable weeks (>= BEVOL_WEEK_MIN_ROWS rows; a week is positive
    when its net is > 0)."""
    if not trades:
        return {"n": 0, "median": None, "win_rate": None,
                "weeks_measurable": 0, "weeks_positive": 0,
                "pos_week_share": None}
    pts = np.array([t["pts"] for t in trades], float)
    weeks = {}
    for t in trades:
        wk = pd.Timestamp(t["open_ts"]).strftime("%G-W%V")
        weeks.setdefault(wk, []).append(t["pts"])
    meas = {k: v for k, v in weeks.items()
            if len(v) >= BEVOL_WEEK_MIN_ROWS}
    pos = sum(1 for v in meas.values() if sum(v) > 0)
    return {"n": len(trades),
            "median": round(float(np.median(pts)), 2),
            "win_rate": round(float((pts > 0).mean()), 3),
            "net": round(float(pts.sum()), 1),
            "weeks_measurable": len(meas), "weeks_positive": pos,
            "pos_week_share": (round(pos / len(meas), 3)
                               if meas else None)}


def bevol_pooled_bar(pool_pts, n):
    """Register 147: the win-rate bar from the pooled random book —
    the BEVOL_BAR_PCTL-th percentile of win rate over BEVOL_BAR_DRAWS
    seeded draws (with replacement) of size n. None when either side
    is empty."""
    if not pool_pts or not n:
        return None
    wins = (np.asarray(pool_pts, float) > 0).astype(float)
    idx = _rng.integers(BEVOL_BAR_STREAM, BEVOL_BAR_SEED, "", 0, 0,
                        len(wins), size=(BEVOL_BAR_DRAWS, int(n)))
    return round(float(np.percentile(wins[idx].mean(axis=1),
                                     BEVOL_BAR_PCTL)), 3)


def bevol_member_bands(instr):
    """B-RANDOM members replayed under R-BE on this leg, the IDENTICAL
    filter applied — per split, the member range of median and win
    rate (members with zero qualifying trades are counted, not ranged)."""
    from backtest.sessions import session_of
    from backtest.underwater_census import build_instrument
    A = build_instrument(instr)
    env = A["env"]
    p_fn, t_fn = atr_pctl_fn(instr), atr_pctl_tod_fn(instr)
    members = baseline_fires(env, A["engine_events"])["B-RANDOM"]
    gl = zones()["go_live"]
    recipe = specialize(RECIPE_SETS[RECIPE_SET_VERSION][BEVOL_VARIANT],
                        instr)
    per = {"discovery": [], "graded": []}
    pool = {"discovery": [], "graded": []}
    for mf in members:
        got = {"discovery": [], "graded": []}
        for t in simulate(mf, env, recipe, A["spread"]):
            if in_lockbox_span(t["entry_ts"]):
                continue
            ts = pd.Timestamp(t["entry_ts"])
            if ts < gl:
                continue                      # forward tape only
            a = env.atr_at("15min", ts.value)
            if a is None:
                continue
            if bevol_qualifies(session_of(ts), p_fn(ts.value, a),
                               t_fn(ts.value, a)):
                got[bevol_split(ts)].append(
                    {"open_ts": str(ts), "pts": float(t["pts"])})
        for k in per:
            per[k].append(bevol_stats(got[k]))
            pool[k] += [x["pts"] for x in got[k]]   # register 147
    out = {}
    for k, sts in per.items():
        live = [s for s in sts if s["n"]]
        out[k] = {"members": len(sts), "members_with_rows": len(live),
                  "pool_pts": [round(x, 2) for x in pool[k]],
                  "pool_n": len(pool[k]),
                  "pool_win_rate": (round(float(np.mean(
                      [x > 0 for x in pool[k]])), 3) if pool[k]
                      else None),
                  "n_median": (float(np.median([s["n"] for s in live]))
                               if live else 0.0)}
        for f in ("median", "win_rate"):
            v = [s[f] for s in live]
            out[k][f] = ({"min": min(v), "median": round(float(
                np.median(v)), 3), "max": max(v)} if v else None)
    return out


def bevol_cell(rows, bands):
    """The Q-BEVOL readout per leg x split, with the prediction's two
    clauses evaluated ONLY on the graded split at >= BEVOL_MIN_N."""
    out = {}
    for instr in BEVOL_LEGS:
        sel = [r for r in rows
               if r["instrument"] == instr
               and r["variant"] == BEVOL_VARIANT
               and r["window"] == "forward"
               and bevol_qualifies(r["session"], r["atr_pctl"],
                                   r["atr_pctl_tod"])]
        from backtest.per_market_watch import distinct_paths
        ded = distinct_paths(sel)
        leg = {}
        for split in ("discovery", "graded"):
            tr = [r for r in ded if bevol_split(r["open_ts"]) == split]
            st = bevol_stats(tr)
            st["n_rows"] = sum(1 for r in sel
                               if bevol_split(r["open_ts"]) == split)
            band = (bands.get(instr) or {}).get(split)
            st["member_band"] = ({k: v for k, v in band.items()
                                  if k != "pool_pts"} if band else band)
            # register 147: the bar at N = this split's own trade count
            st["win_rate_bar"] = bevol_pooled_bar(
                (band or {}).get("pool_pts"), st["n"])
            if split == "graded":
                if st["n"] < BEVOL_MIN_N:
                    st["status"] = (f"PENDING — {st['n']} of "
                                    f"{BEVOL_MIN_N} qualifying trades")
                else:
                    bar = st["win_rate_bar"]
                    a_ok = bool(st["median"] > 0 and bar is not None
                                and st["win_rate"] > bar)
                    b_ok = bool(st["pos_week_share"] is not None
                                and st["pos_week_share"]
                                >= BEVOL_POS_WEEKS)
                    st["clause_a"] = a_ok
                    st["clause_b"] = b_ok
                    st["status"] = ("CONDITIONS REACHED — rows to the "
                                    "sitting (rows-confirm; nothing "
                                    "grades here)")
            else:
                st["status"] = "DISCOVERY TAPE — never evidence"
            leg[split] = st
        out[instr] = leg
    return out


def gate_grid():
    """The five pre-registered (form, X) grid points."""
    return tuple([("pooled", x) for x in FLOOR_X]
                 + [("tod", x) for x in FLOOR_X]
                 + [("joint", JOINT_X)])


def gated(pc, pt, form, x):
    """True iff the entry is skipped. A None percentile never gates."""
    if form == "pooled":
        return pc is not None and pc < x
    if form == "tod":
        return pt is not None and pt < x
    return (pc is not None and pt is not None
            and pc < x and pt < x)


def gate_cell(rows, form, x):
    """One cell's counterfactual on distinct paths (register-132
    accounting via the shared helper)."""
    return skip_accounting(
        rows, lambda r: gated(r["atr_pctl"], r.get("atr_pctl_tod"),
                              form, x))


def scalp_floor_bands(instr):
    """Member net-delta bands per arm x window x grid point — B-RANDOM
    members replayed under the IDENTICAL gate (the decisive column)."""
    from backtest.underwater_census import build_instrument
    A = build_instrument(instr)
    env = A["env"]
    p_fn, t_fn = atr_pctl_fn(instr), atr_pctl_tod_fn(instr)
    members = baseline_fires(env, A["engine_events"])["B-RANDOM"]
    boundary, gl = lockbox_boundary(), zones()["go_live"]
    grid = gate_grid()
    bands = {}
    for arm in SCALP_ARMS:
        recipe = specialize(RECIPE_SETS[RECIPE_SET_VERSION][arm], instr)
        deltas = {}          # (window, form, x) -> [member net deltas]
        shares = {}
        for mf in members:
            agg = {}
            cnt = {}
            tot = {}
            for t in simulate(mf, env, recipe, A["spread"]):
                if in_lockbox_span(t["entry_ts"]):
                    continue
                ts = pd.Timestamp(t["entry_ts"])
                w = ("backtest" if ts < boundary
                     else "forward" if ts >= gl else None)
                if w is None:
                    continue
                a = env.atr_at("15min", ts.value)
                pc = p_fn(ts.value, a) if a is not None else None
                pt = t_fn(ts.value, a) if a is not None else None
                tot[w] = tot.get(w, 0) + 1
                for form, x in grid:
                    if gated(pc, pt, form, x):
                        k = (w, form, x)
                        agg[k] = agg.get(k, 0.0) - float(t["pts"])
                        cnt[k] = cnt.get(k, 0) + 1
            for w in ("backtest", "forward"):
                for form, x in grid:
                    k = (w, form, x)
                    deltas.setdefault(k, []).append(
                        round(agg.get(k, 0.0), 1))
                    shares.setdefault(k, []).append(
                        round(cnt.get(k, 0) / tot[w], 3)
                        if tot.get(w) else 0.0)
        bands[arm] = {
            f"{w}|{form}|{x}": {"members": len(v),
                                "median": round(float(np.median(v)), 1),
                                "min": round(float(min(v)), 1),
                                "max": round(float(max(v)), 1),
                                "median_skip_share": round(float(
                                    np.median(shares[k])), 3)}
            for k, v in sorted(deltas.items())
            for w, form, x in [k]}
    return bands


def run():
    rows = journal_rows()      # registers 130/134: both fields per row
    strata = {}
    for r in rows:
        strata.setdefault((r["instrument"], r["variant"],
                           r["window"]), []).append(r)
    cells = {}
    for key, rr in sorted(strata.items()):
        for form, x in gate_grid():
            cells["|".join(key) + f"|{form}|{x}"] = \
                gate_cell(rr, form, x)
    floors = {}
    for instr in _ds.legs(("uk100fut", "ger40fut", "nas100fut", "us30fut")):
        print(f"# vol_floor floors: {instr} ...", file=sys.stderr)
        floors[instr] = scalp_floor_bands(instr)
    art = {"floor_x": list(FLOOR_X), "joint_x": JOINT_X,
           "rows_ex_lockbox": len(rows),
           "cells": cells, "scalp_floors": floors}
    if bevol_registered():
        bands = {}
        for instr in BEVOL_LEGS:
            print(f"# vol_floor Q-BEVOL members: {instr} ...",
                  file=sys.stderr)
            bands[instr] = bevol_member_bands(instr)
        art["q_bevol"] = bevol_cell(rows, bands)
    return art


def _emit(art, head):
    L = ["# Minimum-Volatility Gate Counterfactual (GENERATED by "
         "backtest.vol_floor)", "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         f"Engine `{head[:9]}` — OBSERVATIONAL, pre-registered "
         "(register 137; the register-132 machinery, predicate "
         "INVERTED). ORIGIN: an operator pivot cut, post-hoc-selected "
         "BY RESULTS — the backtest half is MOTIVATING, NOT "
         "EVIDENTIAL; evidence reads forward/sealed only. MECHANISM "
         "EX-ANTE, scalp-specific: sub-median volatility cannot "
         "travel the 0.5xATR target before costs — entries there are "
         "spread donations; the bracket STARVES at the bottom of the "
         "distribution (the mirror of register 130's violence at the "
         "top). Entries SKIPPED under pooled-only (atr_pctl < X), "
         "tod-only (atr_pctl_tod < X, register 134), and the joint "
         f"form (both < {JOINT_X}); X in {list(FLOOR_X)}; a None "
         "percentile never gates; row-level per registers 102/103 "
         "(skipped = foregone, no resurrection, stated). DISTINCT "
         "PATHS throughout (register 113). FLOORS: B-RANDOM members "
         "under the identical gate, SCALP ARMS ONLY (the mechanism's "
         "subject; the context ladder prints without floors — "
         "implementer-scoped, FLAGGED). A surviving forward/sealed "
         "cell composes as vol_gate(min=X) — gate-not-clones "
         "(register 132); NOTHING changes in any live recipe. "
         "Ex-lockbox; weekly under Part C.", "",
         "## Scalp arms — the evidence rows (net delta vs the member "
         "band; positive delta = the gate helped)", "",
         "| arm | leg | window | form | X | n (distinct) | skipped "
         "(share) | foregone wins | avoided losses | net Δ | member "
         "band med [min..max] (skip share) | beats band max |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    n_beats = 0
    for key, c in art["cells"].items():
        instr, var, w, form, x = key.split("|")
        if var not in SCALP_ARMS:
            continue
        fb = art["scalp_floors"].get(instr, {}).get(var, {}) \
            .get(f"{w}|{form}|{x}")
        band = (f"{fb['median']} [{fb['min']}..{fb['max']}] "
                f"({fb['median_skip_share']})" if fb else "—")
        beats = ("YES" if fb and c["net_delta"] > fb["max"] else "no"
                 if fb else "—")
        n_beats += beats == "YES"
        L.append(f"| {var} | {instr} | {w} | {form} | {x} "
                 f"| {c['n']} ({c['n_distinct']}) "
                 f"| {c['skipped']} ({c['skip_share']}) "
                 f"| {c['foregone_win_pts']} | {c['avoided_loss_pts']} "
                 f"| {c['net_delta']:+.1f} | {band} | {beats} |")
    L += ["", "## Context ladder (all arms; characterization — no "
          "floors here, stated; full grid in the JSON)", "",
          "| leg | variant | window | form | X | n (distinct) | "
          "skipped (share) | net Δ |",
          "|---|---|---|---|---|---|---|---|"]
    for key, c in art["cells"].items():
        instr, var, w, form, x = key.split("|")
        if var in SCALP_ARMS or c["skipped"] == 0:
            continue
        L.append(f"| {instr} | {var} | {w} | {form} | {x} "
                 f"| {c['n']} ({c['n_distinct']}) "
                 f"| {c['skipped']} ({c['skip_share']}) "
                 f"| {c['net_delta']:+.1f} |")
    L += ["", f"Evidence cells beating their band max: {n_beats}.", ""]
    if "q_bevol" in art:
        L += ["## Q-BEVOL joint rung (register 146 — FLAGGED POST-HOC; "
              "pre-registered as prereg_q_bevol)", "",
              f"{BEVOL_VARIANT} on the US legs, non-overlap sessions, "
              f"atr_pctl > {BEVOL_X} AND atr_pctl_tod > {BEVOL_X} "
              "(native time-of-day slots, register 140). ORIGIN: an "
              "operator pivot on 12 forward weeks — the discovery rows "
              "below are the tape the idea was FOUND on and are never "
              "evidence. PREDICTION, fixed at registration: (a) "
              "per-trade median > 0 and win rate above its B-RANDOM "
              "members under the identical filter and management — "
              "AMENDED at register 147 (operator ruling 2026-11-28; "
              "the original reading, the member maximum, was degenerate "
              "at ~7-9 trades per member): the comparator is ONE "
              "pooled B-RANDOM book per leg and the bar is the "
              f"{BEVOL_BAR_PCTL}th percentile of win rate over "
              f"{BEVOL_BAR_DRAWS} seeded draws of size N from it, N = "
              "the variant's own trade count on that tape at read "
              "time; (b) "
              f">= {int(100 * BEVOL_POS_WEEKS)}% positive weeks over "
              f"measurable weeks (>= {BEVOL_WEEK_MIN_ROWS} rows). "
              f"GRADED on forward tape from {BEVOL_FROM} at >= "
              f"{BEVOL_MIN_N} qualifying trades per leg; sealed days "
              "are absent until their window is spent; rows-confirm "
              "— this page never grades. Distinct paths (register "
              "113). No recipe or gate changes.", "",
              "The discovery row's bar is printed for orientation "
              "only; it grades nothing.", "",
              "| leg | tape | n rows (distinct) | median | win rate | "
              "pooled random book n | pooled win rate | win-rate bar "
              "(p95 at N) | positive weeks | status |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for instr, leg in art["q_bevol"].items():
            for split in ("discovery", "graded"):
                st = leg[split]
                b = st.get("member_band") or {}
                _v = lambda x: "—" if x is None else x
                L.append(
                    f"| {instr} | {split} | {st['n_rows']} ({st['n']}) "
                    f"| {st['median'] if st['n'] else '—'} "
                    f"| {st['win_rate'] if st['n'] else '—'} "
                    f"| {b.get('pool_n', '—')} "
                    f"| {_v(b.get('pool_win_rate'))} "
                    f"| {_v(st.get('win_rate_bar'))} "
                    f"| {st['weeks_positive']} of "
                    f"{st['weeks_measurable']} | {st['status']} |")
        L.append("")
    with open(os.path.join(OUT, "vol_floor.md"), "w") as f:
        f.write("\n".join(L))
    return n_beats


def main():
    ap = argparse.ArgumentParser()
    ap.parse_args()
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    art = {"STAMP": ("OBSERVATIONAL minimum-volatility gate "
                     "counterfactual — pivot-cut origin recorded, "
                     "motivating not evidential; vol_gate(min=X) "
                     "composes, never clones; never validation"),
           "engine_commit": head, **run()}
    with open(os.path.join(OUT, "vol_floor.json"), "w") as f:
        json.dump(art, f, indent=2, default=str)
    n = _emit(art, head)
    print(f"OBSERVATIONAL vol floor -> {OUT}/vol_floor.md "
          f"({n} evidence cells beat their band max)")


if __name__ == "__main__":
    main()
