"""Q-FUND Stage 1 — the fund-fraction disaster-stop census (register 153).

Operator, 2026-12-20; pre-registered as `prereg_q_fund` BEFORE this
module computed anything (the cell refuses to run without the counted
entry). A CENSUS: nothing here proposes, and no registered stop
changes. Stage 2 cells open only by operator ruling after reading it.

THE QUESTION: if a position were sized so that a 1 x ATR(15M) adverse
move costs SIZE_ATR_PCT of a fixed fund, how often does a trade's
maximum adverse excursion (MAE) reach 20 / 25 / 50 / 75 % of the fund —
and how many of those trades still ended as winners under the
variant's own management?

ARITHMETIC (implementer reading, fixed in the pre-registration):
stake per point = SIZE_ATR_PCT x FUND_NOTIONAL / ATR15-at-entry, so
    MAE in fund % = MAE in ATR units x SIZE_ATR_PCT
and the fund's size cancels. A rung R at sizing S is reached when
MAE >= R / S ATR.

WHAT STAGE 1 CANNOT SEE: the journal's MAE is the excursion while the
trade was OPEN under its registered management. A trade stopped at
1.5 ATR shows an MAE near 1.5 ATR whatever the market did next. A rung
no variant's stop lets a trade reach reads UNMEASURABLE — never "stop
never needed".

    venv/bin/python -m backtest.fund_stop_census
"""

from engine import dev_slice as _ds
import csv
import json
import os
from backtest.journal_io import open_journal
import subprocess

import numpy as np
import pandas as pd

from engine.store_loader import lockbox_boundary, zones

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENRICHED = os.path.join(ROOT, "reports", "trades_enriched.csv")
TRIAL_LOG = os.path.join(ROOT, "reports", "lab", "trial_log.jsonl")
OUT_MD = os.path.join(ROOT, "reports", "fund_stop_census.md")
OUT_JSON = os.path.join(ROOT, "reports", "fund_stop_census.json")
PREREG = "prereg_q_fund"            # register 153: the census's licence
LEGS = _ds.legs(("uk100fut", "ger40fut", "nas100fut", "us30fut"))
FUND_NOTIONAL = 100_000             # FLAGGED: cancels out of every fund %
SIZE_GRID = (1, 2, 5, 10)           # SIZE_ATR_PCT grid, % of fund per ATR
LADDER = (20, 25, 50, 75)           # fund-% rungs: a set, not a search
STAGE2_MIN_EXCEED = 10              # Stage 2 opens a cell at >= this


def registered(path=None):
    """True iff the counted pre-registration is in the trial log."""
    for line in open(path or TRIAL_LOG):
        if json.loads(line).get("name") == PREREG:
            return True
    return False


def fund_pct(mae_atr, size):
    """MAE as a percentage of the fund at sizing `size` (% per ATR)."""
    return mae_atr * size


def exceeds(mae_atr, size, rung):
    return fund_pct(mae_atr, size) >= rung


def rung_cell(trades, size, rung):
    """trades: [{"mae_atr", "pts"}] distinct. -> exceedance count and the
    share of those that ended as winners (None when there are none)."""
    hit = [t for t in trades if exceeds(t["mae_atr"], size, rung)]
    return {"n": len(hit),
            "winners": sum(t["pts"] > 0 for t in hit),
            "win_share": (round(sum(t["pts"] > 0 for t in hit)
                                / len(hit), 3) if hit else None),
            "measurable": bool(hit)}


def journal():
    """Ex-lockbox journal rows with an MAE and an ATR, by (leg, variant,
    window); distinct paths (register 113). Returns (cells, excluded)."""
    boundary, gl = lockbox_boundary(), zones()["go_live"]
    cells, raw, excluded, seen = {}, {}, {}, set()
    for r in csv.DictReader(l for l in open_journal(ENRICHED, __file__)
                            if not l.startswith("#")):
        if r["instrument"] not in LEGS or r["in_lockbox_span"] == "True":
            continue
        t = pd.Timestamp(r["open_ts"])
        w = "backtest" if t < boundary else "forward" if t >= gl else None
        if w is None:
            continue
        key = (r["instrument"], r["variant"], w)
        if r["mae_atr"] in ("", "None") or r["atr_entry"] in ("", "None"):
            excluded[key] = excluded.get(key, 0) + 1
            continue
        raw[key] = raw.get(key, 0) + 1
        path = (key, r["open_ts"], r["direction"], r["points"])
        if path in seen:
            continue
        seen.add(path)
        cells.setdefault(key, []).append(
            {"mae_atr": float(r["mae_atr"]), "pts": float(r["points"])})
    return cells, raw, excluded


def run():
    if not registered():
        raise SystemExit(f"Q-FUND census refused: {PREREG} is not in the "
                         "trial log (pre-register before computing).")
    cells, raw, excluded = journal()
    out = {}
    for key in sorted(cells):
        tr = cells[key]
        mae = np.array([t["mae_atr"] for t in tr], float)
        out["|".join(key)] = {
            "n": raw[key], "n_distinct": len(tr),
            "excluded_no_mae": excluded.get(key, 0),
            "mae_atr_median": round(float(np.median(mae)), 3),
            "mae_atr_max": round(float(mae.max()), 3),
            "win_rate": round(float(np.mean([t["pts"] > 0 for t in tr])), 3),
            "grid": {str(s): {str(r): rung_cell(tr, s, r) for r in LADDER}
                     for s in SIZE_GRID}}
    return {"STAMP": ("OBSERVATIONAL census — Q-FUND Stage 1 (register "
                      "153); pre-registered; nothing proposes; no "
                      "registered stop changes"),
            "fund_notional": FUND_NOTIONAL, "size_grid": list(SIZE_GRID),
            "ladder": list(LADDER), "cells": out}


def _cell_txt(c):
    if not c["measurable"]:
        return "UNMEASURABLE"
    return f"{c['n']} ({round(100 * c['win_share'])}% won)"


def summary(art):
    """Per leg x sizing x rung: variant-window cells measurable, cells at
    or above the Stage-2 count, and total exceedances."""
    rows = []
    for leg in LEGS:
        for s in art["size_grid"]:
            for r in art["ladder"]:
                cs = [c["grid"][str(s)][str(r)]
                      for k, c in art["cells"].items()
                      if k.startswith(leg + "|")]
                rows.append({"leg": leg, "size": s, "rung": r,
                             "cells": len(cs),
                             "measurable": sum(c["measurable"] for c in cs),
                             "at_stage2_count": sum(
                                 c["n"] >= STAGE2_MIN_EXCEED for c in cs),
                             "exceedances": sum(c["n"] for c in cs),
                             "winners": sum(c["winners"] for c in cs)})
    return rows


def _emit(art, head):
    L = ["# Q-FUND Stage 1 — fund-fraction disaster-stop census "
         "(GENERATED by backtest.fund_stop_census)", "",
         "Terms: [docs/GLOSSARY.md](../docs/GLOSSARY.md).", "",
         f"Engine `{head[:9]}` — OBSERVATIONAL CENSUS, pre-registered "
         f"(`{PREREG}`, register 153; operator, 2026-12-20). Existing "
         "journal, ex-lockbox, both windows, per variant x leg, distinct "
         "paths. Nothing here proposes; no registered stop changes; "
         "Stage 2 cells open only by operator ruling.", "",
         "**Sizing.** Stake per point is set so a 1 x ATR(15M) adverse "
         "move (ATR at entry) costs the sizing percentage of a fixed "
         f"fund ({FUND_NOTIONAL:,}, no compounding). So MAE in fund % = "
         "MAE in ATR x sizing, and a rung is reached at MAE >= rung / "
         "sizing ATR:", "",
         "| sizing (% of fund per ATR) | "
         + " | ".join(f">={r}% of fund" for r in art["ladder"]) + " |",
         "|---|" + "---|" * len(art["ladder"])]
    for s in art["size_grid"]:
        L.append(f"| {s}% | " + " | ".join(
            f"{r / s:g} ATR" for r in art["ladder"]) + " |")
    L += ["", "**What this census cannot see.** MAE is the excursion "
          "while the trade was open under its registered management. A "
          "trade its own stop closed at 1.5 ATR shows about 1.5 ATR, "
          "whatever the market did next. A rung with zero exceedances "
          "is UNMEASURABLE at that sizing — never \"stop never "
          "needed\".", "",
          "Each rung cell: trades whose MAE reached the rung, and the "
          "share of those that ended as winners under the variant's own "
          "management.", "",
          "## Where the rungs bite (all variants and windows summed, per "
          "leg)", "",
          "| leg | sizing | rung | variant-window cells measurable "
          f"| cells with >= {STAGE2_MIN_EXCEED} | exceedances | of which "
          "won |", "|---|---|---|---|---|---|---|"]
    for r in summary(art):
        won = (f"{round(100 * r['winners'] / r['exceedances'])}%"
               if r["exceedances"] else "—")
        L.append(f"| {r['leg']} | {r['size']}% | {r['rung']}% "
                 f"| {r['measurable']} of {r['cells']} "
                 f"| {r['at_stage2_count']} | {r['exceedances']} | {won} |")
    for leg in LEGS:
        L += ["", f"## {leg}", "",
              "| variant | window | n (distinct) | win rate | MAE median "
              "/ max (ATR) | sizing | "
              + " | ".join(f">={r}%" for r in art["ladder"]) + " |",
              "|---|---|---|---|---|---|" + "---|" * len(art["ladder"])]
        for k, c in art["cells"].items():
            lg, var, w = k.split("|")
            if lg != leg:
                continue
            for s in art["size_grid"]:
                L.append(
                    f"| {var} | {w} | {c['n']} ({c['n_distinct']}) "
                    f"| {c['win_rate']} "
                    f"| {c['mae_atr_median']} / {c['mae_atr_max']} "
                    f"| {s}% | " + " | ".join(
                        _cell_txt(c["grid"][str(s)][str(r)])
                        for r in art["ladder"]) + " |")
    ex = sum(c["excluded_no_mae"] for c in art["cells"].values())
    L += ["", f"Rows excluded for a missing MAE or ATR: {ex}.", ""]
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
    print(f"OBSERVATIONAL fund-stop census -> {OUT_MD}")


if __name__ == "__main__":
    main()
