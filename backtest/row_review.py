"""December row review — DATA FOR THE OPERATOR'S SITTING (register 156,
operator ruling 2026-12-23, item 7). No rulings here: nothing grades,
no verdict changes, nothing proposes. The December window is spent and
read (register 155); this module re-reads nothing at sealed grade — it
lays the rows of the one evaluation out so they can be ruled on.

    venv/bin/python -m backtest.row_review

Three pages and their row files, all under reports/sitting/:

  7a  dec_review_item3.md          R-OP2 x top volatility bucket: register
      dec_review_item3_top_rows.csv  130's points gap beside the same gap
                                   in ATR units, per leg per tape, with
                                   the null in the same units and a
                                   day-matched variant; the top-bucket
                                   rows per tape.
  7b  dec_review_item6.md          every item-6 cell at or above the
      dec_review_item6_weekly.csv  45-row floor: tail-carry, weekly P&L,
                                   gross wins and losses, the losers.
  7c  dec_review_items_2_4.md      items 2 and 4: the slice rows per
      dec_review_items_2_4_rows.csv  cell, daily net, exit mix, member
                                   band.

IMPLEMENTER READINGS, fixed here before any table was read:

- TAPES (7a). December slice = open time in [2026-12-01, 2026-12-15)
  UTC; September slice = [2026-09-01, 2026-09-15); the honest-clock tape
  = the whole forward window as vol_regime reads it today (register 135:
  explicit nanosecond axes) — both spent slices are inside it.
- ATR UNITS (7a). A row's value = points / atr_entry, the journal's
  ATR(15M) at entry. The gap is register 130's, unchanged in form: the
  rest's median minus the top bucket's median, on distinct paths
  (register 113), measurable at >= MIN_TOP_N distinct rows each side.
- THE NULL IN THE SAME UNITS (7a). Register 130's within-stratum label
  permutation, the same pinned seeds, the statistic recomputed in the
  unit being read; p95 one-sided.
- DAY-MATCHED (7a). The rest is restricted to rows opened on a UTC day
  that also holds at least one top-bucket row, and the null permutes
  bucket labels WITHIN each such day — so a gap that is only "the top
  bucket's days were bad days" is not credited to the bucket.
- ITEM-6 CELLS (7b). The package's own field: the scalp arms' forward
  session x slot cells through the read's last forward day, on distinct
  paths, at or above TRACK_MIN_N. Tail-carry is register 105's as
  per_market_watch.cell_stats computes it: the largest single win's
  share of gross winning points, flagged above TAIL_CARRY_SHARE.
- MEMBER BANDS (7c). Quoted from the read package, not recomputed.
"""
from engine import dev_slice as _ds
import csv
import os
import re
import subprocess

import numpy as np
import pandas as pd

import backtest.per_market_watch as pmw
import backtest.vol_regime as vr
from backtest.journal_io import open_journal, sha256_of
from engine.store_loader import in_lockbox_span
from engine import rng as _rng

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reports", "sitting")
TRADES_CSV = os.path.join(ROOT, "reports", "trades.csv")
PACKAGE = os.path.join(ROOT, "reports", "sealed", "sealed_read_2026_12.md")
LEGS = _ds.legs(("uk100fut", "ger40fut", "nas100fut", "us30fut"))
OP2 = "R-OP2"
TOP = ">=95"
TAPES = (("December slice", "2026-12-01", "2026-12-15"),
         ("September slice", "2026-09-01", "2026-09-15"),
         ("honest-clock tape", None, None))
THROUGH = "2026-12-18"          # the read's last forward day (item 6)
TWINS = ("us30fut", "london", "none")
WORST_N = 5                     # the order: "worst five"
H1_PREFIX = "R-H1-"
# the random stream of the within-day null (docs/B_A_DESIGN.md).
# stratum_null has no name of its own: it IS vol_regime's permutation
# (vr.STRATUM_NULL_STREAM), read in another unit.
DAY_NULL_STREAM = "row_review.day_null"


# ---------------------------------------------------------------- journal

def journal():
    """Ex-lockbox journal rows for the four legs, keyed for joins."""
    rows = []
    for r in csv.DictReader(l for l in open_journal(TRADES_CSV, __file__)
                            if not l.startswith("#")):
        if r["instrument"] in LEGS and not in_lockbox_span(r["open_ts"]):
            rows.append(r)
    return rows


def path_key(r):
    return f"{r['open_ts']}|{r['direction']}|{r['points']}"


def in_span(open_ts, lo, hi):
    if lo is None:
        return True
    return lo <= open_ts[:10] < hi


# -------------------------------------------------------------- 7a: gaps

def gap_of(rows, key):
    """Register 130's degradation in the unit `key` names: the rest's
    median minus the top bucket's, on distinct paths. -> (gap, top
    cell, rest cell); gap None when either side is under MIN_TOP_N."""
    top = pmw.distinct_paths([r for r in rows if r["bucket"] == TOP])
    rest = pmw.distinct_paths([r for r in rows
                               if r["bucket"] not in (None, TOP)])

    def c(rr):
        v = np.array([r[key] for r in rr], float)
        return {"n": len(rr),
                "median": float(np.median(v)) if len(v) else None,
                "win": float((v > 0).mean()) if len(v) else None,
                "atr": (float(np.median([r["atr"] for r in rr]))
                        if rr else None)}
    ct, cr = c(top), c(rest)
    if ct["n"] < vr.MIN_TOP_N or cr["n"] < vr.MIN_TOP_N:
        return None, ct, cr
    return cr["median"] - ct["median"], ct, cr


def stratum_null(rows, key):
    """Bucket labels permuted across the stratum (vol_regime's seeds and
    permutation, verbatim — its stream, vr.STRATUM_NULL_STREAM, so the
    points reading is register 130's own null); the gap recomputed in
    `key`'s unit."""
    labs = [r["bucket"] for r in rows]
    groups = _rng.row_groups([r["instrument"] for r in rows],
                             [r["open_ts"] for r in rows])
    out = []
    for seed in vr.NULL_SEEDS:
        perm = _rng.permutation(_rng.row_keys(
            vr.STRATUM_NULL_STREAM, seed, groups=groups))
        g, _t, _r = gap_of([dict(r, bucket=labs[j])
                            for r, j in zip(rows, perm)], key)
        out.append(np.nan if g is None else g)
    return np.array(out, float)


def day_matched(rows):
    """Rows on UTC days holding at least one top-bucket row."""
    days = {r["open_ts"][:10] for r in rows if r["bucket"] == TOP}
    return [r for r in rows if r["open_ts"][:10] in days]


def day_null(rows, key):
    """Bucket labels permuted WITHIN each UTC day (pinned seeds). One
    random key per row from the stream of its own (instrument, UTC open
    day); a day's permutation is the rank order of its rows' keys, so
    the days share no generator and their order does not matter."""
    by = {}
    for i, r in enumerate(rows):
        by.setdefault(r["open_ts"][:10], []).append(i)
    groups = _rng.row_groups([r["instrument"] for r in rows],
                             [r["open_ts"] for r in rows])
    out = []
    for seed in vr.NULL_SEEDS:
        keys = _rng.row_keys(DAY_NULL_STREAM, seed, groups=groups)
        labs = [r["bucket"] for r in rows]
        for ix in by.values():
            perm = _rng.permutation(keys[ix])
            for a, b in zip(ix, perm):
                labs[a] = rows[ix[b]]["bucket"]
        g, _t, _r = gap_of([dict(r, bucket=l) for r, l in zip(rows, labs)],
                           key)
        out.append(np.nan if g is None else g)
    return np.array(out, float)


def p95(null):
    v = null[~np.isnan(null)]
    return float(np.percentile(v, 95)) if len(v) else None


def op2_rows(jrows):
    """R-OP2's forward rows with the volatility fields (vol_regime: one
    home) joined to the journal's own exit and ATR columns."""
    jix = {}
    for r in jrows:
        if r["variant"] == OP2:
            jix.setdefault((r["instrument"], path_key(r)), r)
    out = []
    for r in vr.journal_rows():
        if r["variant"] != OP2 or r["window"] != "forward" \
                or r["bucket"] is None:
            continue
        j = jix[(r["instrument"], r["path"])]
        atr = float(j["atr_entry"])
        out.append(dict(r, atr=atr, pts_atr=r["pts"] / atr,
                        exit_reason=j["exit_reason"],
                        close_ts=j["close_ts"]))
    return out


def item3(rows):
    """-> (table records, top-bucket rows)."""
    recs, tops = [], []
    for tape, lo, hi in TAPES:
        for leg in LEGS:
            rr = [r for r in rows if r["instrument"] == leg
                  and in_span(r["open_ts"], lo, hi)]
            rec = {"tape": tape, "leg": leg,
                   "n": len(rr), "n_distinct": len(pmw.distinct_paths(rr))}
            for unit, key in (("pts", "pts"), ("atr", "pts_atr")):
                g, ct, cr = gap_of(rr, key)
                rec[unit] = {"gap": g, "top": ct, "rest": cr,
                             "p95": p95(stratum_null(rr, key))
                             if g is not None else None}
                dm = day_matched(rr)
                gd, dt, dr = gap_of(dm, key)
                rec[unit + "_day"] = {
                    "gap": gd, "top": dt, "rest": dr,
                    "p95": p95(day_null(dm, key)) if gd is not None
                    else None,
                    "days": len({r["open_ts"][:10] for r in dm})}
            # the points reading must be register 130's own
            g0, _sg, _ct, _cr = vr.degradation(rr)
            assert (g0 is None) == (rec["pts"]["gap"] is None)
            assert g0 is None or abs(g0 - rec["pts"]["gap"]) < 0.011, \
                (tape, leg, g0, rec["pts"]["gap"])
            recs.append(rec)
            for r in pmw.distinct_paths([x for x in rr
                                         if x["bucket"] == TOP]):
                tops.append({"tape": tape, "leg": leg,
                             "date": r["open_ts"][:10],
                             "open_ts": r["open_ts"],
                             "session": r["session"],
                             "exit": r["exit_reason"],
                             "points": r["pts"],
                             "atr": r["atr"],
                             "points_atr": round(r["pts_atr"], 3),
                             "atr_pctl": r["atr_pctl"]})
    return recs, tops


# ------------------------------------------------------------- 7b: cells

def item6(jrows, through=THROUGH):
    exits = {}
    for r in jrows:
        exits.setdefault((r["instrument"], r["variant"], path_key(r)),
                         r["exit_reason"])
    cells = {}
    for r in pmw.journal_rows():
        if r["window"] == "forward" and r["path"][:10] <= through \
                and r["variant"] in vr.SCALP_ARMS:
            cells.setdefault((r["instrument"], r["variant"], r["session"],
                              r["slot"]), []).append(r)
    out = []
    for k in sorted(cells):
        s = pmw.cell_stats(cells[k])
        if s["n_distinct"] < pmw.TRACK_MIN_N:
            continue
        ded = pmw.distinct_paths(cells[k])
        pts = np.array([r["pts"] for r in ded], float)
        wins, losses = pts[pts > 0], pts[pts < 0]
        weeks = {}
        for r in ded:
            w = weeks.setdefault(r["week"], [0, 0.0])
            w[0] += 1
            w[1] += r["pts"]
        mix = {}
        for r in ded:
            e = exits[(k[0], k[1], r["path"])]
            mix[e] = mix.get(e, 0) + 1
        out.append({
            "leg": k[0], "arm": k[1], "session": k[2], "slot": k[3],
            "twin": (k[0], k[2], k[3]) == TWINS,
            "stats": s, "gross_win": float(wins.sum()),
            "gross_loss": float(losses.sum()),
            "max_win": float(wins.max()) if len(wins) else None,
            "n_win": int(len(wins)), "n_loss": int(len(losses)),
            "n_flat": int((pts == 0).sum()),
            "loss_median": (float(np.median(losses)) if len(losses)
                            else None),
            "worst": sorted(float(x) for x in losses)[:WORST_N],
            "weeks": {w: (n, round(v, 1))
                      for w, (n, v) in sorted(weeks.items())},
            "exit_mix": mix})
    return out


# ------------------------------------------------------ 7c: items 2 and 4

def package_bands(path=PACKAGE):
    """The member band and verdict the read package printed for every
    item-2 and item-4 cell: {(arm, leg): {col: text}}."""
    text = open(path).read()
    out = {}
    for item in (2, 4):
        m = re.search(rf"^## Docket item {item} .*?(?=^## )", text,
                      re.M | re.S)
        if not m:
            continue
        hdr = None
        for line in m.group(0).splitlines():
            if not line.startswith("|"):
                hdr = None
                continue
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if cols[0] == "arm":
                hdr = cols
            elif hdr and cols[0].startswith("R-"):
                out[(cols[0], cols[1])] = dict(zip(hdr, cols), item=item)
    return out


def items_2_4(jrows, lo="2026-12-01", hi="2026-12-15"):
    bands = package_bands()
    cells = {}
    for r in jrows:
        if not in_span(r["open_ts"], lo, hi):
            continue
        item = (2 if r["variant"] in vr.SCALP_ARMS
                else 4 if r["variant"].startswith(H1_PREFIX) else None)
        if item:
            cells.setdefault((item, r["variant"], r["instrument"]),
                             []).append(r)
    out = []
    for (item, arm, leg) in sorted(cells):
        rr = sorted(cells[(item, arm, leg)],
                    key=lambda r: (r["open_ts"], r["sentence_id"]))
        seen, ded = set(), []
        for r in rr:
            if path_key(r) not in seen:
                seen.add(path_key(r))
                ded.append(r)
        daily, mix = {}, {}
        for r in ded:
            d = daily.setdefault(r["open_ts"][:10], [0, 0.0])
            d[0] += 1
            d[1] += float(r["points"])
            mix[r["exit_reason"]] = mix.get(r["exit_reason"], 0) + 1
        out.append({"item": item, "arm": arm, "leg": leg, "rows": rr,
                    "n": len(rr), "n_distinct": len(ded),
                    "net": sum(float(r["points"]) for r in ded),
                    "daily": {d: (n, round(v, 1))
                              for d, (n, v) in sorted(daily.items())},
                    "exit_mix": mix,
                    "band": bands.get((arm, leg), {})})
    return out


# ------------------------------------------------------------------ pages

def _f(v, fmt="+.2f"):
    return "—" if v is None else format(v, fmt)


def _stamp():
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    return (f"Engine `{head[:9]}`; journal `reports/trades.csv` at content "
            f"hash `{sha256_of(TRADES_CSV)[:12]}`. Register 156 (operator "
            "ruling 2026-12-23, item 7). **DATA FOR THE SITTING — no "
            "verdict changes here; the operator rules.**")


def _write(name, lines):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w") as f:
        f.write("\n".join(lines) + "\n")


def _csv(name, cols, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def emit_item3(recs, tops):
    def yes(u):
        if u["gap"] is None:
            return "not measurable"
        return "YES" if u["gap"] > u["p95"] else "no"
    L = ["# December row review — item 3, R-OP2 x top volatility bucket "
         "(GENERATED by backtest.row_review)", "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         _stamp(), "",
         "Register 130's yardstick is the POINTS gap (the rest's median "
         "minus the top bucket's, distinct paths) against its "
         "within-stratum null p95. Beside it: the same gap with every "
         "row divided by its ATR(15M) at entry, the null recomputed in "
         "that unit on the same seeds, and a day-matched variant (the "
         "rest restricted to days that hold a top-bucket row; labels "
         "permuted within the day). The top bucket is by construction "
         "the high-ATR rows, so a points gap carries the ATR difference "
         "between the buckets; the ATR-unit column removes it.", "",
         "## Old and new, side by side", "",
         "| tape | leg | rest n | top n | rest median ATR | top median "
         "ATR | rest win | top win | OLD gap, pts | null p95, pts "
         "| exceeds | NEW gap, xATR | null p95, xATR | exceeds |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in recs:
        p, a = r["pts"], r["atr"]
        L.append(
            f"| {r['tape']} | {r['leg']} | {p['rest']['n']} "
            f"| {p['top']['n']} | {_f(p['rest']['atr'], '.2f')} "
            f"| {_f(p['top']['atr'], '.2f')} "
            f"| {_f(p['rest']['win'], '.3f')} "
            f"| {_f(p['top']['win'], '.3f')} | {_f(p['gap'])} "
            f"| {_f(p['p95'], '.2f')} | {yes(p)} | {_f(a['gap'], '+.3f')} "
            f"| {_f(a['p95'], '.3f')} | {yes(a)} |")
    L += ["", "Counts are distinct paths. Win rate is on points (the "
          "sign does not change with the unit).", "",
          "## Bucket medians behind the gaps", "",
          "| tape | leg | rest median, pts | top median, pts | rest "
          "median, xATR | top median, xATR |", "|---|---|---|---|---|---|"]
    for r in recs:
        p, a = r["pts"], r["atr"]
        L.append(f"| {r['tape']} | {r['leg']} "
                 f"| {_f(p['rest']['median'])} | {_f(p['top']['median'])} "
                 f"| {_f(a['rest']['median'], '+.3f')} "
                 f"| {_f(a['top']['median'], '+.3f')} |")
    L += ["", "## Day-matched variant", "",
          "The rest is only the rows opened on days that also hold a "
          "top-bucket row; the null permutes labels within each day.", "",
          "| tape | leg | days | rest n | top n | gap, pts | null p95, "
          "pts | exceeds | gap, xATR | null p95, xATR | exceeds |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in recs:
        p, a = r["pts_day"], r["atr_day"]
        L.append(
            f"| {r['tape']} | {r['leg']} | {p['days']} | {p['rest']['n']} "
            f"| {p['top']['n']} | {_f(p['gap'])} | {_f(p['p95'], '.2f')} "
            f"| {yes(p)} | {_f(a['gap'], '+.3f')} "
            f"| {_f(a['p95'], '.3f')} | {yes(a)} |")
    L += ["", "## Legs exceeding their null, per tape and unit", "",
          "| tape | OLD: points | NEW: xATR | day-matched, points "
          "| day-matched, xATR |", "|---|---|---|---|---|"]
    for tape, _lo, _hi in TAPES:
        rr = [r for r in recs if r["tape"] == tape]

        def cnt(k):
            m = [r for r in rr if r[k]["gap"] is not None]
            return (f"{sum(r[k]['gap'] > r[k]['p95'] for r in m)} of "
                    f"{len(m)} measurable")
        L.append(f"| {tape} | {cnt('pts')} | {cnt('atr')} "
                 f"| {cnt('pts_day')} | {cnt('atr_day')} |")
    L += ["", "A count for the sitting. Register 130's verdict is the "
          "points column and is unchanged by this page.", ""]
    for tape, _lo, _hi in TAPES[:2]:
        L += [f"## Top-bucket rows — {tape} (distinct paths)", "",
              "| leg | date | open (UTC) | session | exit | points | ATR "
              "| points / ATR | atr_pctl |",
              "|---|---|---|---|---|---|---|---|---|"]
        for t in tops:
            if t["tape"] == tape:
                L.append(f"| {t['leg']} | {t['date']} "
                         f"| {t['open_ts'][11:16]} | {t['session']} "
                         f"| {t['exit']} | {t['points']:+.1f} "
                         f"| {t['atr']:.2f} | {t['points_atr']:+.3f} "
                         f"| {t['atr_pctl']} |")
        L.append("")
    n_h = sum(1 for t in tops if t["tape"] == TAPES[2][0])
    L += [f"The honest-clock tape's {n_h} top-bucket rows, and the two "
          "slices' again, are in "
          "`reports/sitting/dec_review_item3_top_rows.csv`."]
    _write("dec_review_item3.md", L)
    _csv("dec_review_item3_top_rows.csv",
         ["tape", "leg", "date", "open_ts", "session", "exit", "points",
          "atr", "points_atr", "atr_pctl"], tops)


def emit_item6(cells, through=THROUGH):
    weeks = sorted({w for c in cells for w in c["weeks"]})
    L = ["# December row review — item 6, the track cells at the floor "
         "(GENERATED by backtest.row_review)", "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         _stamp(), "",
         f"Every scalp-arm forward session x slot cell with at least "
         f"{pmw.TRACK_MIN_N} distinct rows through {through} — the us30 "
         "London twins (marked) beside their peers. All statistics on "
         "distinct paths (register 113). TAIL-CARRY is register 105's, "
         "as the track computes it: the largest single win as a share "
         "of gross winning points; a cell is tail-carried above "
         f"{pmw.TAIL_CARRY_SHARE:.0%}.", "",
         "## Tail-carry, gross wins and losses", "",
         "| leg | arm | session | slot | twin | n (distinct) | median "
         "| win rate | net | gross wins (n) | gross losses (n) | largest "
         "win | tail-carry share | tail-carried | +weeks / measurable |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in cells:
        s = c["stats"]
        L.append(
            f"| {c['leg']} | {c['arm']} | {c['session']} | {c['slot']} "
            f"| {'TWIN' if c['twin'] else ''} | {s['n']} "
            f"({s['n_distinct']}) | {s['median']} | {s['win_rate']} "
            f"| {s['net_pts']:+.1f} | {c['gross_win']:+.1f} ({c['n_win']}) "
            f"| {c['gross_loss']:+.1f} ({c['n_loss']}) "
            f"| {_f(c['max_win'], '+.1f')} | {s['max_win_share']} "
            f"| {'YES' if s['tail_carried'] else 'no'} "
            f"| {s['weeks_pos']} / {s['weeks_meas']} |")
    L += ["", "## The losers", "",
          "| leg | arm | session | slot | twin | losers | median loss "
          f"| worst {WORST_N} | exit mix |", "|---|---|---|---|---|---|---|"
          "---|---|"]
    for c in cells:
        mix = ", ".join(f"{k} {v}" for k, v in sorted(c["exit_mix"].items()))
        L.append(
            f"| {c['leg']} | {c['arm']} | {c['session']} | {c['slot']} "
            f"| {'TWIN' if c['twin'] else ''} | {c['n_loss']} "
            f"| {_f(c['loss_median'], '+.1f')} "
            f"| {', '.join(f'{x:+.1f}' for x in c['worst'])} | {mix} |")
    L += ["", "## Weekly P&L — the twins", "",
          "Net points (rows) per ISO week; a week is measurable at "
          f">= {pmw.WEEK_MIN_N} rows.", ""]
    tw = [c for c in cells if c["twin"]]
    L += ["| week | " + " | ".join(f"{c['arm']}" for c in tw) + " |",
          "|---|" + "---|" * len(tw)]
    for w in weeks:
        if any(w in c["weeks"] for c in tw):
            L.append(f"| {w} | " + " | ".join(
                (f"{c['weeks'][w][1]:+.1f} ({c['weeks'][w][0]})"
                 if w in c["weeks"] else "—") for c in tw) + " |")
    L += ["", "## Weekly P&L — every cell at the floor", "",
          "Net points per ISO week (rows in the CSV: "
          "`reports/sitting/dec_review_item6_weekly.csv`).", "",
          "| leg | arm | session | slot | " + " | ".join(
              w[5:] for w in weeks) + " |",
          "|---|---|---|---|" + "---|" * len(weeks)]
    for c in cells:
        L.append(f"| {c['leg']} | {c['arm']} | {c['session']} "
                 f"| {c['slot']}{' (TWIN)' if c['twin'] else ''} | "
                 + " | ".join((f"{c['weeks'][w][1]:+.0f}"
                               if w in c["weeks"] else "—")
                              for w in weeks) + " |")
    L += ["", "No verdict changes here. The track graduates no cell "
          "without its operator mechanism sentence."]
    _write("dec_review_item6.md", L)
    _csv("dec_review_item6_weekly.csv",
         ["leg", "arm", "session", "slot", "twin", "week", "rows", "net"],
         [{"leg": c["leg"], "arm": c["arm"], "session": c["session"],
           "slot": c["slot"], "twin": c["twin"], "week": w, "rows": n,
           "net": v} for c in cells for w, (n, v) in c["weeks"].items()])


def emit_items_2_4(cells):
    days = sorted({d for c in cells for d in c["daily"]})
    L = ["# December row review — items 2 and 4, the slice rows per cell "
         "(GENERATED by backtest.row_review)", "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         _stamp(), "",
         "Slice = open time in [2026-12-01, 2026-12-15) UTC, ex-lockbox. "
         "Every row of every item-2 and item-4 cell is in "
         "`reports/sitting/dec_review_items_2_4_rows.csv` (one line per "
         "journal row; co-fired sentences repeat a path — the "
         "`distinct` column marks the first). Daily net and exit mix "
         "are on distinct paths. The member band and the verdict are "
         "QUOTED from the read package "
         "(`reports/sealed/sealed_read_2026_12.md`), not recomputed.", ""]
    for item, title, band_cols in (
            (2, "Item 2 — the scalp arms (band: slice net of the 20 "
                "member books)",
             ("member band med [min..max]", "verdict")),
            (4, "Item 4 — the H1 harvest arms (band: member median per "
                "trade in ATR units)",
             ("median (xATR)", "member median xATR [min/med/max]",
              "clearance (xATR)", "clears (median + clearance)",
              "all three"))):
        cc = [c for c in cells if c["item"] == item]
        L += [f"## {title}", "",
              "| arm | leg | n (distinct) | net | exit mix | "
              + " | ".join(band_cols) + " |",
              "|---|---|---|---|---|" + "---|" * len(band_cols)]
        for c in cc:
            mix = ", ".join(f"{k} {v}"
                            for k, v in sorted(c["exit_mix"].items()))
            L.append(f"| {c['arm']} | {c['leg']} | {c['n']} "
                     f"({c['n_distinct']}) | {c['net']:+.1f} | {mix} | "
                     + " | ".join(c["band"].get(b, "—")
                                  for b in band_cols) + " |")
        L += ["", "Daily net, points (distinct rows that day):", "",
              "| arm | leg | " + " | ".join(d[5:] for d in days) + " |",
              "|---|---|" + "---|" * len(days)]
        for c in cc:
            L.append(f"| {c['arm']} | {c['leg']} | " + " | ".join(
                (f"{c['daily'][d][1]:+.1f} ({c['daily'][d][0]})"
                 if d in c["daily"] else "—") for d in days) + " |")
        L.append("")
    L += ["No verdict changes here; the near-miss rule is a descriptive "
          "export only (register 156, item 3)."]
    _write("dec_review_items_2_4.md", L)
    rows = []
    for c in cells:
        seen = set()
        for r in c["rows"]:
            k = path_key(r)
            rows.append({
                "docket_item": c["item"], "arm": c["arm"], "leg": c["leg"],
                "package_verdict": (c["band"].get("verdict")
                                    or c["band"].get("all three") or ""),
                "distinct": k not in seen,
                "sentence_id": r["sentence_id"], "open_ts": r["open_ts"],
                "close_ts": r["close_ts"], "direction": r["direction"],
                "session": r["session"], "points": r["points"],
                "exit_reason": r["exit_reason"],
                "atr_entry": r["atr_entry"],
                "points_atr": (round(float(r["points"])
                                     / float(r["atr_entry"]), 3)
                               if r["atr_entry"] not in ("", "None")
                               else "")})
            seen.add(k)
    _csv("dec_review_items_2_4_rows.csv",
         ["docket_item", "arm", "leg", "package_verdict", "distinct",
          "sentence_id", "open_ts", "close_ts", "direction", "session",
          "points", "exit_reason", "atr_entry", "points_atr"], rows)
    return len(rows)


def main():
    jrows = journal()
    recs, tops = item3(op2_rows(jrows))
    emit_item3(recs, tops)
    cells = item6(jrows)
    emit_item6(cells)
    n = emit_items_2_4(items_2_4(jrows))
    print(f"row review -> reports/sitting/dec_review_item3.md "
          f"({len(tops)} top-bucket rows), dec_review_item6.md "
          f"({len(cells)} cells at the floor), dec_review_items_2_4.md "
          f"({n} rows)")


if __name__ == "__main__":
    main()
