"""The stop-fill side columns (register 155, operator ruling 2026-12-22,
flag c; renamed and bracketed by the ruling of 2026-12-23, register 156).

THE OBSERVATION IT ANSWERS (register 154, Q-FUND Stage 2): the journal
fills a stop AT ITS LEVEL inside a one-minute bar that travelled 5-7 ATR
on a release. Whether that fill is obtainable is not ruled.

THE COLUMNS: `stop_fill_barclose` = the CLOSE of the stop bar, for any
stop exit (`stop` or `stop_gap`) whose stop bar is a High-release minute
— a bar whose open minute is the UTC minute of a High-impact row in the
calendar (data/macro_releases.csv; any currency: calendar-defined, as
ordered). Blank on every other row, on lockbox-span rows, and on days
outside the calendar's coverage. `stop_fill_worst` = the ADVERSE EXTREME
of the same bar on the same rows — its low for a long, its high for a
short. The register therefore carries a BRACKET [level, extreme]: the
registered fill at the stop level is one end, the adverse extreme the
worst the bar allowed, and the bar close lies inside it except where the
bar came back through the level (the close is then the kinder fill — it
is NOT uniformly pessimistic, which is why the column's first name was
retired on 2026-12-23).

THE STOP BAR: the journal's `close_ts` is the stop bar's CLOSE stamp
(entry stamp + duration), so the stop bar opens one minute earlier.
The page counts, for every `stop` exit it prices, whether the registered
fill lies inside that bar's range — the check on this reading.

SIDE COLUMNS ONLY. The registered fill (`close_price`, `points`) is
unchanged until the next sitting; nothing reads the columns but this
page. Descriptive: trades affected per arm x leg and the P&L delta
beside the registered fill. Nothing proposes.

    venv/bin/python -m backtest.stop_fill
"""
import csv
import json
import os
import subprocess

import pandas as pd

from backtest.journal_io import open_journal
from engine.store_loader import (CLEAN_DIR, in_lockbox_span,
                                 lockbox_boundary, zones)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reports", "scoreboard")
TRADES_CSV = os.path.join(ROOT, "reports", "trades.csv")
COLUMN = "stop_fill_barclose"
COLUMN_WORST = "stop_fill_worst"
STOP_REASONS = ("stop", "stop_gap")
RELEASE_IMPACT = "High"
MINUTE_NS = 60_000_000_000


def release_minutes(rel):
    """The calendar's High-release minutes, as bar-open ns stamps."""
    return {(rt // MINUTE_NS) * MINUTE_NS
            for rt, _ccy, imp, _name in rel if imp == RELEASE_IMPACT}


def stop_bar_open(close_ts):
    """The stop bar's open stamp (ns): one minute before the journal's
    close stamp."""
    return pd.Timestamp(close_ts).value - MINUTE_NS


class Bars:
    """Per-instrument 1M bar lookup by open stamp, loaded on demand."""

    def __init__(self, loader=None):
        self._loader = loader or self._load
        self._by = {}

    @staticmethod
    def _load(instr):
        df = pd.read_csv(os.path.join(CLEAN_DIR, f"{instr}_1min.csv"),
                         index_col=0, parse_dates=[0],
                         usecols=["time", "high", "low", "close"])
        ix = df.index
        ix = ix.tz_localize("UTC") if ix.tz is None else ix.tz_convert("UTC")
        ns = ix.as_unit("ns").asi8
        return {int(t): (float(h), float(l), float(c)) for t, h, l, c in
                zip(ns, df["high"].values, df["low"].values,
                    df["close"].values)}

    def at(self, instr, t_ns):
        if instr not in self._by:
            self._by[instr] = self._loader(instr)
        return self._by[instr].get(int(t_ns))


def adverse_extreme(direction, bar):
    """The worst price the stop bar allowed: its low for a long, its
    high for a short. bar = (high, low, close)."""
    return bar[1] if int(direction) > 0 else bar[0]


def barclose(row, minutes, bars, covered):
    """-> (fill, bar) or (None, None). The bar is (high, low, close)."""
    if row["exit_reason"] not in STOP_REASONS \
            or in_lockbox_span(row["open_ts"]):
        return None, None
    t = stop_bar_open(row["close_ts"])
    if t not in minutes:
        return None, None
    if not covered(str(pd.Timestamp(t, tz="UTC").date())):
        return None, None
    bar = bars.at(row["instrument"], t)
    if bar is None:
        return None, None
    return bar[2], bar


def _calendar():
    from backtest.event_clock import in_coverage, load_calendar
    rel, span = load_calendar()
    return release_minutes(rel), (lambda day: in_coverage(day, span)), span


def annotate(rows, minutes=None, bars=None, covered=None):
    """Set COLUMN and COLUMN_WORST on every journal row (blank when
    they do not apply). Called by the trade layer as it writes the
    journal."""
    if minutes is None:
        minutes, covered, _span = _calendar()
    bars = bars or Bars()
    n = 0
    for r in rows:
        fill, bar = barclose(r, minutes, bars, covered)
        r[COLUMN] = "" if fill is None else fill
        r[COLUMN_WORST] = ("" if fill is None
                           else adverse_extreme(r["direction"], bar))
        n += fill is not None
    return n


def delta_pts(row, fill):
    """P&L under an alternative fill minus P&L under the registered
    fill, in points (negative = the alternative fill is worse)."""
    return (float(fill) - float(row["close_price"])) * int(row["direction"])


def run(path=TRADES_CSV):
    boundary, gl = lockbox_boundary(), zones()["go_live"]
    minutes, covered, span = _calendar()
    bars = Bars()
    cells, in_bar, n_stop_checked = {}, 0, 0
    column_in_journal = False
    for r in csv.DictReader(l for l in open_journal(path, __file__)
                            if not l.startswith("#")):
        column_in_journal = column_in_journal or COLUMN in r
        if in_lockbox_span(r["open_ts"]):
            continue
        t = pd.Timestamp(r["open_ts"])
        w = "backtest" if t < boundary else "forward" if t >= gl else None
        if w is None:
            continue
        c = cells.setdefault((w, r["variant"], r["instrument"]), {
            "rows": 0, "net": 0.0, "stops": 0, "affected": 0,
            "paths": set(), "reg": 0.0, "delta": 0.0, "better": 0,
            "delta_worst": 0.0, "inside": 0,
            "by_reason": {k: 0 for k in STOP_REASONS}})
        c["rows"] += 1
        c["net"] += float(r["points"])
        if r["exit_reason"] not in STOP_REASONS:
            continue
        c["stops"] += 1
        fill, bar = barclose(r, minutes, bars, covered)
        if fill is None:
            continue
        worst = adverse_extreme(r["direction"], bar)
        for col, val in ((COLUMN, fill), (COLUMN_WORST, worst)):
            if col in r and r[col] not in ("", "None") \
                    and abs(float(r[col]) - val) > 1e-9:
                raise SystemExit(
                    f"STOP-FILL COLUMN MISMATCH ({col}) at {r['open_ts']} "
                    f"{r['variant']} {r['instrument']}: journal "
                    f"{r[col]} vs recomputed {val}")
        d = delta_pts(r, fill)
        dw = delta_pts(r, worst)
        c["delta_worst"] += dw
        # the bracket check: the bar-close P&L lies between the
        # worst-extreme P&L and the registered-level P&L
        c["inside"] += dw - 1e-9 <= d <= 1e-9
        c["affected"] += 1
        c["paths"].add((r["open_ts"], r["direction"], r["points"]))
        c["reg"] += float(r["points"])
        c["delta"] += d
        c["better"] += d > 0
        c["by_reason"][r["exit_reason"]] += 1
        if r["exit_reason"] == "stop":
            n_stop_checked += 1
            in_bar += bar[1] - 1e-9 <= float(r["close_price"]) <= bar[0] + 1e-9
    out = []
    for (w, var, leg), c in sorted(cells.items()):
        out.append({"window": w, "variant": var, "instrument": leg,
                    "rows": c["rows"], "net": round(c["net"], 1),
                    "stops": c["stops"], "affected": c["affected"],
                    "affected_distinct": len(c["paths"]),
                    "by_reason": c["by_reason"],
                    "registered_net_affected": round(c["reg"], 1),
                    "barclose_net_affected": round(c["reg"] + c["delta"], 1),
                    "delta": round(c["delta"], 1),
                    "net_barclose": round(c["net"] + c["delta"], 1),
                    "worst_net_affected": round(c["reg"]
                                                + c["delta_worst"], 1),
                    "delta_worst": round(c["delta_worst"], 1),
                    "net_worst": round(c["net"] + c["delta_worst"], 1),
                    "barclose_inside_bracket": c["inside"],
                    "affected_better_at_close": c["better"]})
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    return {"engine_commit": head, "calendar_span": list(span),
            "release_minutes": len(minutes),
            "column_in_journal": column_in_journal,
            "columns": [COLUMN, COLUMN_WORST],
            "stop_fill_in_bar": [int(in_bar), int(n_stop_checked)],
            "cells": out}


def _emit(art):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "stop_fill.json"), "w") as f:
        json.dump(art, f, indent=1)
    a, b = art["stop_fill_in_bar"]
    L = ["# Stop fills on High-release minutes — the bar-close and "
         "worst-extreme side columns (GENERATED by backtest.stop_fill)", "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         f"Engine `{art['engine_commit'][:9]}` — register 155 (operator "
         "ruling 2026-12-22), renamed and bracketed at register 156 "
         "(ruling of 2026-12-23). DESCRIPTIVE SIDE COLUMNS, for a stop "
         "exit whose stop bar opens on the minute of a High-impact "
         f"calendar row (any currency): `{COLUMN}` = the close of the "
         f"stop bar; `{COLUMN_WORST}` = the bar's adverse extreme (low "
         "for a long, high for a short). THE BRACKET is [registered "
         "level, adverse extreme]; the bar close lies inside it except "
         "where the bar came back through the stop level, where the "
         "close is the kinder fill — so the close is NOT uniformly "
         "pessimistic. THE REGISTERED FILL IS UNCHANGED until the next "
         "sitting; nothing else reads the columns. Ex-lockbox. Calendar "
         f"coverage {art['calendar_span'][0]} to {art['calendar_span'][1]} "
         f"({art['release_minutes']} distinct High-release minutes); "
         "stops outside coverage are not priced. "
         + ("The columns are in the journal on disk and equal the "
            "recomputation here, row for row."
            if art["column_in_journal"] else
            "The journal on disk predates the columns' current names; "
            "the values here are computed by the same function the trade "
            "layer calls from the next campaign on."), "",
         f"Reading check: of {b} priced `stop` exits, {a} have their "
         "registered fill inside the stop bar's own range (the bar that "
         "opens one minute before the journal's close stamp).", "",
         "Deltas = P&L at the alternative fill minus P&L at the "
         "registered fill, in points; negative means the alternative is "
         "the worse fill. \"Better at close\" counts affected trades the "
         "close would have treated more kindly than the stop level (the "
         "bar came back). \"Close inside bracket\" counts affected "
         "trades whose bar-close P&L lies between the worst-extreme P&L "
         "and the registered P&L; the remainder are the better-at-close "
         "trades and stop_gap exits filled beyond the level.", ""]
    for w in ("forward", "backtest"):
        rows = [c for c in art["cells"] if c["window"] == w]
        aff = [c for c in rows if c["affected"]]
        L += [f"## {w} window", "",
              "| arm | leg | trades | stop exits | affected (distinct) "
              "| stop / stop_gap | registered net, affected | at bar "
              "close | delta, bar close | at worst extreme | delta, "
              "worst | arm net registered | arm net at bar close | arm "
              "net at worst | better at close | close inside bracket |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"
              "---|---|"]
        for c in aff:
            L.append(
                f"| {c['variant']} | {c['instrument']} | {c['rows']} "
                f"| {c['stops']} | {c['affected']} "
                f"({c['affected_distinct']}) | {c['by_reason']['stop']} / "
                f"{c['by_reason']['stop_gap']} "
                f"| {c['registered_net_affected']:+.1f} "
                f"| {c['barclose_net_affected']:+.1f} "
                f"| {c['delta']:+.1f} "
                f"| {c['worst_net_affected']:+.1f} "
                f"| {c['delta_worst']:+.1f} | {c['net']:+.1f} "
                f"| {c['net_barclose']:+.1f} | {c['net_worst']:+.1f} "
                f"| {c['affected_better_at_close']} "
                f"| {c['barclose_inside_bracket']} |")
        tot = lambda k: sum(c[k] for c in rows)          # noqa: E731
        L += ["", f"Window total: {tot('affected')} affected of "
              f"{tot('stops')} stop exits in {tot('rows')} trades "
              f"({len(aff)} of {len(rows)} arm x leg cells touched). On a "
              f"registered net of {tot('net'):+.1f}: bar-close delta "
              f"{tot('delta'):+.1f} points, worst-extreme delta "
              f"{tot('delta_worst'):+.1f} points — the bracket is "
              f"[{tot('net'):+.1f}, {tot('net') + tot('delta_worst'):+.1f}] "
              f"with the bar close at {tot('net') + tot('delta'):+.1f}; "
              f"{tot('affected_better_at_close')} affected trades are "
              "better at the close than at the level. Co-fired paths "
              "repeat across sentences (register 113); the distinct "
              "count is per cell.", ""]
    with open(os.path.join(OUT, "stop_fill.md"), "w") as f:
        f.write("\n".join(L) + "\n")


def main():
    art = run()
    _emit(art)
    fw = [c for c in art["cells"] if c["window"] == "forward"]
    print(f"stop fill -> reports/scoreboard/stop_fill.md (forward: "
          f"{sum(c['affected'] for c in fw)} affected of "
          f"{sum(c['stops'] for c in fw)} stop exits, delta "
          f"{sum(c['delta'] for c in fw):+.1f} pts at bar close, "
          f"{sum(c['delta_worst'] for c in fw):+.1f} at worst extreme)")


if __name__ == "__main__":
    main()
