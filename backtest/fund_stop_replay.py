"""Q-FUND Stage 2 — one cell, an engine replay, DESCRIPTIVE ONLY
(register 154; operator ruling 2026-12-22 item 6).

The one cell Stage 1 made eligible: us30fut x R-NOTRAIL x forward at
the 50% rung. Sizing SIZE_ATR_PCT = 10% of fund per ATR(15M), FLAGGED —
so the fund stop sits at 50 / 10 = 5 x ATR(15M) from entry, against the
arm's registered 2.5 x ATR(15M). The registered stop is replaced; all
other management is unchanged (R-NOTRAIL has none: no target, no
trail, flat at end of day).

12 exceedance trades: far below the 45-row floor. NO GRADE. Nothing
proposes. Q-FUND closes as a finding after this page unless the
operator registers a successor.

    venv/bin/python -m backtest.fund_stop_replay
"""

import copy
import json
import os
import subprocess

import numpy as np
import pandas as pd

from engine.store_loader import in_lockbox_span, zones
from backtest.fund_stop_census import FUND_NOTIONAL, TRIAL_LOG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_MD = os.path.join(ROOT, "reports", "fund_stop_stage2.md")
OUT_JSON = os.path.join(ROOT, "reports", "fund_stop_stage2.json")
RULING = "RULING_q_fund_stage2_open"    # the counted licence
LEG, ARM, WINDOW = "us30fut", "R-NOTRAIL", "forward"
SIZE_ATR_PCT = 10                       # % of fund per ATR — FLAGGED
RUNG = 50                               # % of fund
FUND_STOP_ATR = RUNG / SIZE_ATR_PCT     # 5.0 x ATR(15M)


def licensed(path=None):
    for line in open(path or TRIAL_LOG):
        if json.loads(line).get("name") == RULING:
            return True
    return False


def fund_recipe(recipe, mult=FUND_STOP_ATR):
    """The registered recipe with its stop replaced by mult x ATR(15M);
    everything else untouched. Refuses a recipe that is not a single
    plain ATR stop (the swap would not be 'all else unchanged')."""
    r = copy.deepcopy(recipe)
    st = r["stages"]
    if len(st) != 1 or len(st[0]["stop"]) != 1 \
            or st[0]["stop"][0][0] != "atr":
        raise ValueError("fund_recipe: expected one plain ATR stop")
    _kind, _m, tf = st[0]["stop"][0]
    st[0]["stop"] = [("atr", float(mult), tf)]
    return r


def fund_pct(pts, atr, size=SIZE_ATR_PCT):
    """Points -> % of the fund at `size` % per ATR."""
    return pts / atr * size


def path_stats(A, t):
    """MAE to exit for one simulated trade, in points, on the bars from
    the entry bar to the exit bar inclusive (the journal's measure —
    register 131: fill-anchored)."""
    ts = A["ts"]
    ei = int(np.searchsorted(ts, pd.Timestamp(t["entry_ts"]).value))
    xj = int(np.searchsorted(
        ts, ts[ei] + int(round(t["duration_min"] * 60e9))))
    xj = min(xj, len(ts) - 1)
    hh, ll = A["h"][ei:xj + 1], A["l"][ei:xj + 1]
    adv = (t["entry"] - ll) if t["dir"] == 1 else (hh - t["entry"])
    return (float(max(0.0, adv.max())) if len(adv) else 0.0,
            str(pd.Timestamp(ts[xj], tz="UTC")))


def run():
    if not licensed():
        raise SystemExit(f"Q-FUND Stage 2 refused: {RULING} is not in the "
                         "trial log (Stage 2 opens by operator ruling).")
    from backtest.recipes import (RECIPE_SET_VERSION, RECIPE_SETS,
                                  simulate, specialize)
    from backtest.trade_layer import dedup_fires
    from backtest.underwater_census import build_instrument
    A = build_instrument(LEG)
    env, gl = A["env"], zones()["go_live"]
    fires = dedup_fires([
        {"ts": pd.Timestamp(v, tz="UTC"), "dir": d, "name": name}
        for name, lst in A["undeduped"].items() for v, d in lst])
    reg = specialize(RECIPE_SETS[RECIPE_SET_VERSION][ARM], LEG)
    wide = fund_recipe(reg)
    books = {}
    for label, recipe in (("registered", reg), ("fund", wide)):
        out = {}
        for name in sorted({f["name"] for f in fires}):
            nf = [f for f in fires if f["name"] == name]
            for t in simulate(nf, env, recipe, A["spread"]):
                if in_lockbox_span(t["entry_ts"]) \
                        or pd.Timestamp(t["entry_ts"]) < gl:
                    continue
                a = env.atr_at("15min", pd.Timestamp(t["entry_ts"]).value)
                if not a:
                    continue
                mae, exit_ts = path_stats(A, t)
                out[(name, t["fire_ts"], t["dir"])] = {
                    "sentence": name, "entry_ts": t["entry_ts"],
                    "exit_ts": exit_ts, "dir": t["dir"],
                    "reason": t["reason"], "pts": t["pts"], "atr": a,
                    "mae_atr": round(mae / a, 3),
                    "pts_atr": round(t["pts"] / a, 3),
                    "fund_pct": round(fund_pct(t["pts"], a), 1)}
        books[label] = out
    exceed = sorted(k for k, t in books["registered"].items()
                    if fund_pct(t["mae_atr"] * t["atr"], t["atr"]) >= RUNG)
    rows = [{"key": list(k), "registered": books["registered"][k],
             "fund": books["fund"].get(k)} for k in exceed]

    def tot(book):
        seen, pts, fp = set(), [], []
        for t in book.values():                 # distinct paths (reg 113)
            p = (t["entry_ts"], t["dir"], t["pts"])
            if p in seen:
                continue
            seen.add(p)
            pts.append(t["pts"])
            fp.append(t["fund_pct"])
        pts, fp = np.array(pts), np.array(fp)
        return {"n": len(book), "n_distinct": len(pts),
                "net_pts": round(float(pts.sum()), 1),
                "net_fund_pct": round(float(fp.sum()), 1),
                "median_pts": round(float(np.median(pts)), 2),
                "win_rate": round(float((pts > 0).mean()), 3),
                "worst_fund_pct": round(float(fp.min()), 1),
                "stops": sum(t["reason"].startswith("stop")
                             for t in book.values())}
    return {"STAMP": ("DESCRIPTIVE ONLY — Q-FUND Stage 2, one cell "
                      "(register 154); 12 trades, below the 45-row "
                      "floor; no grade; nothing proposes"),
            "cell": f"{LEG}|{ARM}|{WINDOW}", "size_atr_pct": SIZE_ATR_PCT,
            "rung": RUNG, "fund_stop_atr": FUND_STOP_ATR,
            "fund_notional": FUND_NOTIONAL, "rows": rows,
            "arm": {k: tot(v) for k, v in books.items()}}


def _emit(art, head):
    L = ["# Q-FUND Stage 2 — one cell, descriptive only (GENERATED by "
         "backtest.fund_stop_replay)", "",
         "Terms: [docs/GLOSSARY.md](../docs/GLOSSARY.md).", "",
         f"Engine `{head[:9]}` — register 154 (operator ruling "
         f"2026-12-22). Cell: {LEG} x {ARM} x {WINDOW}, the {RUNG}% rung. "
         f"Sizing {SIZE_ATR_PCT}% of fund per ATR(15M), FLAGGED; fund "
         f"{FUND_NOTIONAL:,}, no compounding. The fund stop therefore "
         f"sits {FUND_STOP_ATR:g} x ATR(15M) from entry; the arm's "
         "registered stop is 2.5 x ATR(15M). An engine replay of the "
         "arm's own fires with only the stop replaced. "
         f"**{len(art['rows'])} exceedance trades — below the 45-row "
         "floor. NO GRADE; nothing proposes.**", "",
         "## The exceedance trades — registered stop beside the fund "
         "stop", "",
         "MAE to exit is measured on the bars from entry to exit "
         "inclusive, in ATR(15M) at entry. Net in % of fund = points / "
         f"ATR x {SIZE_ATR_PCT}.", "",
         "| sentence | entry (UTC) | dir | registered: exit | reason "
         "| MAE to exit | net pts | net % fund | fund stop: exit "
         "| reason | MAE to exit | net pts | net % fund |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in art["rows"]:
        a, b = r["registered"], r["fund"]
        left = (f"| {a['sentence']} | {a['entry_ts'][:16]} | {a['dir']:+d} "
                f"| {a['exit_ts'][5:16]} | {a['reason']} "
                f"| {a['mae_atr']:.2f} ATR | {a['pts']:+.1f} "
                f"| {a['fund_pct']:+.1f}% ")
        if b is None:
            L.append(left + "| no trade (fire blocked by an open "
                     "position) | — | — | — | — |")
        else:
            L.append(left + f"| {b['exit_ts'][5:16]} | {b['reason']} "
                     f"| {b['mae_atr']:.2f} ATR | {b['pts']:+.1f} "
                     f"| {b['fund_pct']:+.1f}% |")
    L += ["", "## The whole arm on the forward tape, both stops "
          "(distinct paths; orientation only)", "",
          "| stop | trades (distinct) | stopped out | net pts | net % "
          "fund | median pts | win rate | worst trade, % fund |",
          "|---|---|---|---|---|---|---|---|"]
    for lab, name in (("registered", "registered 2.5 x ATR"),
                      ("fund", f"fund {FUND_STOP_ATR:g} x ATR")):
        t = art["arm"][lab]
        L.append(f"| {name} | {t['n']} ({t['n_distinct']}) | {t['stops']} "
                 f"| {t['net_pts']:+.1f} | {t['net_fund_pct']:+.1f}% "
                 f"| {t['median_pts']} | {t['win_rate']} "
                 f"| {t['worst_fund_pct']:+.1f}% |")
    L.append("")
    with open(OUT_MD, "w") as f:
        f.write("\n".join(L))
    with open(OUT_JSON, "w") as f:
        json.dump(art, f, indent=1)


def main():
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    art = run()
    art["engine_commit"] = head
    _emit(art, head)
    print(f"DESCRIPTIVE Q-FUND Stage 2 -> {OUT_MD} "
          f"({len(art['rows'])} exceedance trades)")


if __name__ == "__main__":
    main()
