#!/usr/bin/env python3
"""Roll detector for the rolling futures (Programme Plan D0.2; docket 4c).

DETECTION ONLY. The rolling future is a raw splice (DATA.md): at a
quarterly roll the series hops to the next contract and the
futures-minus-cash basis steps. The docket's definition: `ROLL_STEP` = a
multiple of the trailing SD of the basis over `BASIS_WINDOW`; a roll is
declared at the close of the first detectable post-roll 1M bar.

Both constants are FLAGGED in the docket and carry no registered value.
The values below are PROVISIONAL, chosen here to run D0.2; D2 validates
the detector on the four 15M-history rolls and the operator rules the
constants. Nothing in the engine reads this module.

  basis_t   = futures close - cash close, on 1M bars both series hold
  trailing  = the BASIS_WINDOW common bars strictly before t
  candidate = |basis_t - median(trailing)| > ROLL_STEP * SD(trailing)
  declared  = a candidate whose next PERSIST common bars all stay beyond
              the same threshold (a spike that comes back is not a roll)

The trailing window never holds a bar at or after t. PERSIST looks
forward of t: this is a descriptive detector, not a reader.

Second, independent evidence where a dated outright is on file: the
rolling future minus the outright. Before the hop it is the calendar
spread; from the hop it is zero.

Usage:  python3 scripts/roll_detect.py --from 2026-12-10 --to 2026-12-23
"""

import argparse
import json
import os

import numpy as np
import pandas as pd

from paths import CLEAN_DIR

BASIS_WINDOW = 3000     # trailing common 1M bars (~3 sessions) — PROVISIONAL
ROLL_STEP = 8.0         # trailing SDs — PROVISIONAL
PERSIST = 60            # following common bars that must stay stepped
OUTRIGHT_TOL = 1.0      # points: rolling future == outright within this
LEGS = {"uk100fut": ("uk100", "uk100mar27"),
        "ger40fut": ("ger40", "ger40mar27"),
        "nas100fut": ("nas100", "nas100mar27"),
        "us30fut": ("us30", "us30mar27")}


def _close(slug, clean=None):
    p = os.path.join(clean or CLEAN_DIR, f"{slug}_1min.csv")
    if not os.path.exists(p):
        return None
    return pd.read_csv(p, index_col=0, parse_dates=[0])["close"]


def detect(basis, start, end, window=BASIS_WINDOW, step=ROLL_STEP,
           persist=PERSIST):
    """Rolls in [start, end]. `basis` is a time-indexed series on common
    bars. Returns a list of dicts, one per declared roll."""
    b = basis.dropna()
    v = b.to_numpy(dtype=float)
    out, i = [], int(b.index.searchsorted(pd.Timestamp(start, tz="UTC")))
    last = int(b.index.searchsorted(pd.Timestamp(end, tz="UTC")
                                    + pd.Timedelta(days=1)))
    while i < min(last, len(v) - persist):
        if i < window:
            i += 1
            continue
        trail = v[i - window:i]
        med, sd = float(np.median(trail)), float(trail.std(ddof=1))
        thr = step * sd
        if abs(v[i] - med) > thr and \
                (np.abs(v[i:i + persist + 1] - med) > thr).all():
            after = v[i:i + persist + 1]
            out.append({
                "first_post_roll_bar_open": str(b.index[i]),
                "declared_at": str(b.index[i] + pd.Timedelta(minutes=1)),
                "last_pre_roll_bar_open": str(b.index[i - 1]),
                "basis_before_median": round(med, 2),
                "basis_trailing_sd": round(sd, 3),
                "threshold": round(thr, 2),
                "basis_after_median": round(float(np.median(after)), 2),
                "step": round(float(np.median(after)) - med, 2),
                "step_in_sd": round((float(np.median(after)) - med) / sd, 1),
            })
            i += window          # the trailing window must clear the roll
        else:
            i += 1
    return out


def outright_hop(fut, outright, tol=OUTRIGHT_TOL, persist=PERSIST):
    """First common bar from which |future - outright| <= tol on that bar
    and the next `persist`. None when they never coincide; the first
    common bar itself when they coincide from the start."""
    d = (fut - outright).dropna()
    if d.empty:
        return None
    ok = (d.abs() <= tol).to_numpy()
    for i in range(len(ok) - persist):
        if ok[i:i + persist + 1].all():
            before = d.iloc[:i]
            return {"first_coinciding_bar_open": str(d.index[i]),
                    "coincides_from_first_common_bar": i == 0,
                    "common_bars_before": int(i),
                    "spread_before_median": (round(float(before.median()), 2)
                                             if i else None),
                    "first_common_bar": str(d.index[0])}
    return None


def run(start, end, clean=None):
    res = {}
    for fut_slug, (cash_slug, out_slug) in LEGS.items():
        fut, cash = _close(fut_slug, clean), _close(cash_slug, clean)
        basis = (fut - cash).dropna()
        rolls = detect(basis, start, end)
        o = _close(out_slug, clean)
        res[fut_slug] = {"rolls": rolls,
                         "outright": out_slug,
                         "outright_hop": (outright_hop(fut, o)
                                          if o is not None else None)}
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--from", dest="start", required=True)
    ap.add_argument("--to", dest="end", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = run(a.start, a.end)
    if a.json:
        print(json.dumps(res, indent=1))
        return
    print(f"ROLL DETECTOR (D0.2) {a.start} -> {a.end} — BASIS_WINDOW "
          f"{BASIS_WINDOW} common 1M bars, ROLL_STEP {ROLL_STEP} SD, "
          f"PERSIST {PERSIST} (PROVISIONAL constants)")
    for leg, r in res.items():
        if not r["rolls"]:
            print(f"  {leg}: not detectable")
        for x in r["rolls"]:
            print(f"  {leg}: ROLL declared {x['declared_at']} (first "
                  f"post-roll bar opens {x['first_post_roll_bar_open']}; "
                  f"last pre-roll bar {x['last_pre_roll_bar_open']}); "
                  f"basis {x['basis_before_median']} -> "
                  f"{x['basis_after_median']}, step {x['step']:+} = "
                  f"{x['step_in_sd']:+} trailing SD "
                  f"(SD {x['basis_trailing_sd']})")
        h = r["outright_hop"]
        if h:
            print(f"      {r['outright']}: future == outright from "
                  f"{h['first_coinciding_bar_open']} "
                  f"({h['common_bars_before']} common bars before it, "
                  f"median spread {h['spread_before_median']})")
        else:
            print(f"      {r['outright']}: never coincides / not on file")


if __name__ == "__main__":
    main()
