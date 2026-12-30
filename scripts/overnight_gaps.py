"""Overnight gap distribution and the close/open spread, per leg
(Programme Plan D3, tail stress; register 160). Read-only; prints
reports/sitting/overnight_gaps.md.

    cd scripts && ../venv/bin/python overnight_gaps.py

THE GAP (stated, FLAGGED): for consecutive native cash sessions of a
leg, on the 15M history, gap = the next session's first cash bar OPEN
minus this session's last cash bar CLOSE — the move a position held
over the close sits through. Weekend and holiday gaps are included and
counted separately. Percent gaps are on the prior close.
CONCURRENT FOUR-LEG GAP: per calendar night on which all four futures
legs have a gap, the sum of their absolute percent gaps; and the count
of legs beyond their own p99 that night.
ROLL NIGHTS ARE NOT REMOVED from the futures legs: the roll mask is on
the A8 list (register 159). The largest nights are listed by date so a
roll night can be seen for what it is.
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import overnight as O          # noqa: E402

FUT, CASH = O.FUTURES, O.CASH
OUT = os.path.join(ROOT, "reports", "sitting", "overnight_gaps.md")


def frame(slug, tf):
    df = pd.read_csv(os.path.join(ROOT, "clean_finsa", f"{slug}_{tf}.csv"))
    df["time"] = pd.to_datetime(df["time"], utc=True)
    return df


def gaps(df):
    """One row per consecutive pair of cash sessions."""
    cash = df[df["in_cash"]].sort_values("time")
    g = cash.groupby("ldate", sort=True)
    first, last = g.first(), g.last()
    days = list(first.index)
    rows = []
    for a, b in zip(days[:-1], days[1:]):
        prev_close, nxt_open = last.loc[a, "close"], first.loc[b, "open"]
        nights = (pd.Timestamp(b) - pd.Timestamp(a)).days
        rows.append({"from": a, "to": b, "nights": nights,
                     "gap": nxt_open - prev_close,
                     "gap_pct": 100.0 * (nxt_open - prev_close) / prev_close})
    return pd.DataFrame(rows)


def q(x, p):
    return float(np.percentile(np.abs(x), p)) if len(x) else float("nan")


def main():
    L = ["# Overnight gaps and the close/open spread, per leg", "",
         "Programme Plan D3 (tail stress), register 160. Read-only; not "
         "registered; no arm is graded here. Printed beside any hold "
         "arm's 1M statistics once one exists.", "",
         "**Gap** = next cash session's first 15M bar open minus this "
         "session's last 15M bar close (native cash hours). Absolute "
         "values; points and percent of the prior close. Weekends and "
         "holidays are included (the `>1 night` columns count them).", "",
         "**Roll nights are not removed from the futures legs** (the roll "
         "mask is on the A8 list). The three largest nights per leg are "
         "dated so a roll night can be recognised.", "",
         "## Gap distribution, 15M history", "",
         "| leg | series | sessions | from | to | median | p95 | p99 | max "
         "| p99 % | max % | gaps over >1 night | three largest (date to, "
         "points) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    per = {}
    for slug in FUT + CASH:
        g = gaps(frame(slug, "15min"))
        per[slug] = g
        top = g.reindex(g["gap"].abs().sort_values(ascending=False)
                        .index[:3])
        L.append(
            f"| {slug} | {'future' if slug in FUT else 'cash'} | {len(g)} "
            f"| {g['from'].iloc[0]} | {g['to'].iloc[-1]} "
            f"| {q(g['gap'], 50):.1f} | {q(g['gap'], 95):.1f} "
            f"| {q(g['gap'], 99):.1f} | {g['gap'].abs().max():.1f} "
            f"| {q(g['gap_pct'], 99):.2f} | {g['gap_pct'].abs().max():.2f} "
            f"| {int((g['nights'] > 1).sum())} | "
            + "; ".join(f"{r['to']} {r['gap']:+.1f}"
                        for _, r in top.iterrows()) + " |")
    # concurrent four-leg gap (futures)
    m = None
    for slug in FUT:
        s = per[slug].set_index("to")["gap_pct"].rename(slug)
        m = s.to_frame() if m is None else m.join(s, how="inner")
    tot = m.abs().sum(axis=1)
    p99 = {s: q(per[s]["gap_pct"], 99) for s in FUT}
    beyond = sum((m[s].abs() > p99[s]).astype(int) for s in FUT)
    worst = tot.sort_values(ascending=False).head(5)
    L += ["", "## Concurrent four-leg gap (futures legs)", "",
          f"Nights on which all four futures legs have a gap: {len(m)}. "
          "Per night: the sum of the four absolute percent gaps.", "",
          f"- p99 of the four-leg sum: **{np.percentile(tot, 99):.2f}%**; "
          f"max: **{tot.max():.2f}%** (night to {tot.idxmax()})",
          f"- Nights with two or more legs beyond their own p99: "
          f"{int((beyond >= 2).sum())}; with all four: "
          f"{int((beyond == 4).sum())}", "",
          "| night to | four-leg sum % | " + " | ".join(FUT)
          + " | legs beyond own p99 |", "|---|---|---|---|---|---|---|"]
    for day, v in worst.items():
        L.append(f"| {day} | {v:.2f} | "
                 + " | ".join(f"{m.loc[day, s]:+.2f}" for s in FUT)
                 + f" | {int(beyond.loc[day])} |")
    # close/open spread from the 1M store
    L += ["", "## Close/open spread from the store (recipe FLAGGED, "
          "provisional)", "",
          f"Median per-bar spread (ask close - bid close) over the last "
          f"{O.CLOSE_OPEN_SPREAD_MIN} and the first "
          f"{O.CLOSE_OPEN_SPREAD_MIN} one-minute bars of each native cash "
          "session; then the median and p95 of those per-session values. "
          "Points. `engine/overnight.py: close_open_spread`.", "",
          "| leg | sessions | close: median | close: p95 | open: median "
          "| open: p95 | whole-session median |",
          "|---|---|---|---|---|---|---|"]
    for slug in FUT + CASH:
        df = frame(slug, "1min")
        co = O.close_open_spread(df).dropna()
        whole = float(df[df["in_cash"]]["spread"].median())
        L.append(f"| {slug} | {len(co)} "
                 f"| {co['close_spread'].median():.2f} "
                 f"| {np.percentile(co['close_spread'], 95):.2f} "
                 f"| {co['open_spread'].median():.2f} "
                 f"| {np.percentile(co['open_spread'], 95):.2f} "
                 f"| {whole:.2f} |")
    L += ["", "## What is still missing", "",
          "Every value in `constants/overnight.yaml` is empty until the "
          "operator supplies it (roll gap, overnight spread and financing "
          "per future; funding benchmark, mark-up and ex-dividend calendar "
          "per cash series, ger40 exempt). Until then a hold arm's "
          "overnight cells read unmeasurable.", ""]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(L))
    print(f"overnight gaps -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
