#!/usr/bin/env python3
"""D2 — detector validation (Programme Plan Stream D, item D2; docket 4c).

READ-ONLY AUDIT. Runs the basis roll detector of `scripts/roll_detect.py`
UNCHANGED, at its PROVISIONAL constants (BASIS_WINDOW, ROLL_STEP, PERSIST
are imported, never set here), over every quarterly roll the store holds.
Tunes nothing, fixes nothing, writes only under review/A_fixtures/D2/.

What it runs
  (a) 15M bars, whole history (2025-08 -> --to), two readings of a detector
      written for 1M bars:
        15M-count : the same BAR COUNTS  (window BASIS_WINDOW bars, PERSIST bars)
        15M-clock : the same CLOCK SPAN  (window BASIS_WINDOW/15 bars,
                    PERSIST/15 bars — i.e. 3,000 and 60 minutes of bars)
      ROLL_STEP is the imported value in both.
  (b) 1M bars, whole 1M history (2026-07 -> --to), and D0.2's own command
      (`roll_detect.run("2026-12-10", "2026-12-23")`) verbatim.
  (c) outrights: `roll_detect.outright_hop` for the hop INTO a dated
      contract (uk100sep26 in June 2026; the *mar27 series in Dec 2026) and
      its mirror, written here, for the hop OUT of one (uk100sep26, Sep 2026).

Scheduled rolls: third Friday of March/June/September/December (the
exchange expiry convention, ASSUMED from general knowledge — no file in
the repo states an exchange calendar).

A declaration counts as a ROLL only when its bar lies in a scheduled
roll's expiry week (Monday 00:00Z to Saturday 00:00Z); every other
declaration is a FALSE POSITIVE (those within 10 days before / 3 days
after a scheduled date are marked, and still counted false).

Reference hop ("where the splice is"): independent of the detector's
threshold — the single largest bar-to-bar change of the futures-minus-cash
basis inside the expiry week (Monday 00:00Z to Saturday 00:00Z).

Usage:  venv/bin/python tools/audit/d2_rolls.py [--to 2026-12-30]
"""

import argparse
import calendar
import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import roll_detect as rd          # noqa: E402  (the detector under validation)

CLEAN = os.path.join(ROOT, "clean_finsa")
OUT = os.path.join(ROOT, "review", "A_fixtures", "D2")

LEGS = {"uk100fut": "uk100", "ger40fut": "ger40",
        "nas100fut": "nas100", "us30fut": "us30"}
# expiring contract month of each quarterly roll inside the 15M history
ROLLS = [(2025, 9), (2025, 12), (2026, 3), (2026, 6), (2026, 9), (2026, 12)]
# outright on file that the rolling future hops INTO / OUT OF at a roll
OUTRIGHT_INTO = {("uk100fut", "2026-06"): "uk100sep26",
                 ("uk100fut", "2026-12"): "uk100mar27",
                 ("ger40fut", "2026-12"): "ger40mar27",
                 ("nas100fut", "2026-12"): "nas100mar27",
                 ("us30fut", "2026-12"): "us30mar27"}
OUTRIGHT_OUTOF = {("uk100fut", "2026-09"): "uk100sep26"}

W, S, P = rd.BASIS_WINDOW, rd.ROLL_STEP, rd.PERSIST
MODES = {                       # name: (timeframe, window bars, persist bars, bar minutes)
    "1M": ("1min", W, P, 1),
    "15M-count": ("15min", W, P, 15),
    "15M-clock": ("15min", W // 15, P // 15, 15),
}
ASSOC_BEFORE, ASSOC_AFTER = 10, 3      # days around the scheduled date
RUN_CAP = 2000                         # cap when counting how long a step holds


def third_friday(y, m):
    c = calendar.Calendar()
    fr = [d for d in c.itermonthdates(y, m)
          if d.month == m and d.weekday() == 4]
    return fr[2]


def load(slug, tf, to):
    p = os.path.join(CLEAN, f"{slug}_{tf}.csv")
    df = pd.read_csv(p, index_col=0, parse_dates=[0])
    return df[df.index < pd.Timestamp(to, tz="UTC") + pd.Timedelta(days=1)]


def ts(x):
    return pd.Timestamp(x).strftime("%Y-%m-%d %H:%MZ")


def reference_hop(b, sched):
    """Largest single bar-to-bar basis change in the expiry week."""
    fri = pd.Timestamp(sched, tz="UTC")
    w = b[fri - pd.Timedelta(days=4): fri + pd.Timedelta(days=1)]
    if len(w) < 2:
        return None
    d = b.diff().loc[w.index].abs()
    return d.idxmax()


def diagnose(b, t, window, persist):
    """The detector's own statistics at bar t, whether or not it fires."""
    v = b.to_numpy(dtype=float)
    i = int(b.index.get_loc(t))
    if i < window:
        return {"evaluable": False,
                "why": f"only {i} common bars before the hop; the trailing "
                       f"window needs {window}"}
    if i + persist >= len(v):
        return {"evaluable": False, "why": "history ends inside PERSIST"}
    trail = v[i - window:i]
    med, sd = float(np.median(trail)), float(trail.std(ddof=1))
    thr = S * sd
    dev = np.abs(v[i:i + RUN_CAP] - med)
    beyond = dev > thr
    run = int(np.argmin(beyond)) if not beyond.all() else len(beyond)
    after = v[i:i + persist + 1]
    step = float(np.median(after)) - med
    return {"evaluable": True,
            "trail_from": ts(b.index[i - window]),
            "basis_before_median": round(med, 2),
            "basis_sd": round(sd, 3),
            "threshold": round(thr, 2),
            "hop_bar_dev": round(float(v[i] - med), 2),
            "hop_bar_dev_sd": round(float(v[i] - med) / sd, 1),
            "basis_after_median": round(float(np.median(after)), 2),
            "step_points": round(step, 2),
            "step_sd": round(step / sd, 1),
            # bars AFTER the hop bar that stay beyond the threshold, unbroken
            "persisted_bars": max(run - 1, 0) if beyond[0] else 0,
            "persist_capped": bool(run >= len(beyond)),
            "hop_bar_beyond": bool(beyond[0]),
            "of_persist_window_beyond": int(beyond[:persist + 1].sum()),
            "min_dev_in_persist_window": round(float(dev[:persist + 1].min()), 2),
            "min_dev_sd_in_persist_window":
                round(float(dev[:persist + 1].min()) / sd, 1)}


def outright_departure(fut, outright, tol=rd.OUTRIGHT_TOL, persist=rd.PERSIST):
    """Mirror of roll_detect.outright_hop: the first common bar from which
    |future - outright| > tol on that bar and the next `persist`, the two
    having coincided before it."""
    d = (fut - outright).dropna()
    off = (d.abs() > tol).to_numpy()
    for i in range(1, len(off) - persist):
        if off[i:i + persist + 1].all():
            before = d.iloc[:i]
            return {"first_diverging_bar_open": str(d.index[i]),
                    "common_bars_before": int(i),
                    "share_coinciding_before":
                        round(float((before.abs() <= tol).mean()), 4),
                    "spread_after_median": round(float(d.iloc[i:].median()), 2),
                    "common_bars_after": int(len(d) - i),
                    "last_common_bar": str(d.index[-1])}
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--to", default="2026-12-30",
                    help="last UTC date read from the store (pins the run)")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    sched = {f"{y}-{m:02d}": third_friday(y, m) for y, m in ROLLS}

    close, basis, incash = {}, {}, {}
    for tf in ("1min", "15min"):
        for leg, cash in LEGS.items():
            f = load(leg, tf, a.to)
            c = load(cash, tf, a.to)
            close[leg, tf], close[cash, tf] = f["close"], c["close"]
            basis[leg, tf] = (f["close"] - c["close"]).dropna()
            incash[leg, tf] = f["in_cash"].astype(str).eq("True")
    for slug in sorted(set(OUTRIGHT_INTO.values()) | set(OUTRIGHT_OUTOF.values())):
        for tf in ("1min", "15min"):
            close[slug, tf] = load(slug, tf, a.to)["close"]

    # ---- whole-history scans, detector unchanged -------------------------
    scans, scan_rows = {}, []
    for mode, (tf, win, per, mins) in MODES.items():
        for leg in LEGS:
            b = basis[leg, tf]
            hits = rd.detect(b, b.index[0].date().isoformat(),
                             b.index[-1].date().isoformat(),
                             window=win, step=S, persist=per)
            scans[leg, mode] = hits
            for h in hits:
                t = pd.Timestamp(h["first_post_roll_bar_open"])
                # a declaration belongs to a roll only inside that roll's expiry
                # week (Mon 00:00Z .. Sat 00:00Z); NEAR = within the wider
                # window around the scheduled date but outside the expiry week
                near = [k for k, d in sched.items()
                        if pd.Timestamp(d, tz="UTC") - pd.Timedelta(days=4)
                        <= t < pd.Timestamp(d, tz="UTC") + pd.Timedelta(days=1)]
                wide = [k for k, d in sched.items()
                        if pd.Timestamp(d, tz="UTC") - pd.Timedelta(days=ASSOC_BEFORE)
                        <= t < pd.Timestamp(d, tz="UTC") + pd.Timedelta(days=ASSOC_AFTER + 1)]
                j = int(b.index.get_loc(t))
                tp = b.index[j - 1]
                fc, cc = close[leg, tf], close[LEGS[leg], tf]
                scan_rows.append({
                    "mode": mode, "leg": leg,
                    "first_post_roll_bar_open": ts(t),
                    "weekday": t.day_name()[:3],
                    "scheduled_roll": near[0] if near else "",
                    "class": "roll" if near else "FALSE POSITIVE",
                    "within_10d_of_scheduled": (wide[0] if wide and not near else ""),
                    "prev_common_bar_open": ts(tp),
                    "fut_change_across": round(float(fc[t] - fc[tp]), 1),
                    "cash_change_across": round(float(cc[t] - cc[tp]), 1),
                    "basis_before_median": h["basis_before_median"],
                    "basis_after_median": h["basis_after_median"],
                    "step": h["step"], "step_in_sd": h["step_in_sd"],
                    "basis_trailing_sd": h["basis_trailing_sd"],
                    "threshold": h["threshold"],
                    "fut_close": round(float(close[leg, tf].get(t, np.nan)), 1),
                    "in_cash_session": bool(incash[leg, tf].get(t, False)),
                    "blind_until": ts(b.index[min(b.index.get_loc(t) + win,
                                                  len(b) - 1)])})
    scan_df = pd.DataFrame(scan_rows)
    scan_df.to_csv(os.path.join(OUT, "detections_all.csv"), index=False)

    # ---- false positives on uk100fut inside uk100sep26's life: did the
    #      rolling future change contract? (future minus outright either side)
    rows = []
    o15 = close["uk100sep26", "15min"]
    d15 = (close["uk100fut", "15min"] - o15).dropna()
    for h in scan_rows:
        if h["leg"] != "uk100fut" or h["class"] != "FALSE POSITIVE":
            continue
        t = pd.Timestamp(h["first_post_roll_bar_open"].replace("Z", "+00:00")).floor("15min")
        if not (d15.index[0] < t < d15.index[-1]):
            continue
        k = int(d15.index.searchsorted(t))
        rows.append({"mode": h["mode"], "declared_bar_open": h["first_post_roll_bar_open"],
                     "basis_step": h["step"],
                     "fut_minus_sep26_median_20_bars_before": round(float(d15.iloc[k - 20:k].median()), 2),
                     "fut_minus_sep26_median_20_bars_from": round(float(d15.iloc[k:k + 20].median()), 2),
                     "max_abs_fut_minus_sep26_40_bars": round(float(d15.iloc[k - 20:k + 20].abs().max()), 2)})
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "uk100fut_false_positive_outright_check.csv"), index=False)

    # ---- per leg x roll x mode ------------------------------------------
    detail, table = [], []
    for leg in LEGS:
        for key, fri in sched.items():
            ref15 = reference_hop(basis[leg, "15min"], fri)
            b1 = basis[leg, "1min"]
            ref1 = reference_hop(b1, fri) if b1.index[0] < pd.Timestamp(
                fri, tz="UTC") - pd.Timedelta(days=4) else None
            per_mode = {}
            for mode, (tf, win, per, mins) in MODES.items():
                b = basis[leg, tf]
                ref = ref1 if tf == "1min" else ref15
                row = {"leg": leg, "contract_month": key,
                       "roll_scheduled": fri.isoformat(), "mode": mode,
                       "window_bars": win, "persist_bars": per,
                       "reference_hop_bar_open": ts(ref) if ref is not None else ""}
                if ref is None:
                    row.update({"evaluable": False,
                                "why": "1M history starts after this roll "
                                       "(retention)"})
                else:
                    row.update(diagnose(b, ref, win, per))
                    row["index_level"] = round(float(close[leg, tf][ref]), 1)
                hits = [h for h in scan_df.to_dict("records")
                        if h["mode"] == mode and h["leg"] == leg
                        and h["scheduled_roll"] == key] if len(scan_df) else []
                row["detected_bar_open"] = hits[0]["first_post_roll_bar_open"] \
                    if hits else ""
                row["detections_in_window"] = len(hits)
                if hits and ref is not None:
                    row["detected_minus_reference_min"] = int(
                        (pd.Timestamp(hits[0]["first_post_roll_bar_open"]
                                      .replace("Z", "+00:00")) - ref)
                        .total_seconds() // 60)
                # a roll hidden by the skip after an earlier declaration
                blind = [h for h in scan_df.to_dict("records")
                         if h["mode"] == mode and h["leg"] == leg and ref is not None
                         and pd.Timestamp(h["first_post_roll_bar_open"]
                                          .replace("Z", "+00:00")) < ref
                         <= pd.Timestamp(h["blind_until"].replace("Z", "+00:00"))] \
                    if len(scan_df) else []
                row["inside_skip_after"] = blind[0]["first_post_roll_bar_open"] \
                    if blind else ""
                per_mode[mode] = row
                detail.append(row)

            # outright evidence
            o_time, o_note = "", ""
            if (leg, key) in OUTRIGHT_INTO:
                slug = OUTRIGHT_INTO[leg, key]
                # 1M when both 1M series straddle the hop, else 15M with the
                # clock-span persistence
                tf = "1min" if (ref1 is not None and
                                close[slug, "1min"].index[0] < ref1) else "15min"
                per = P if tf == "1min" else P // 15
                h = rd.outright_hop(close[leg, tf], close[slug, tf], persist=per)
                if h and not h["coincides_from_first_common_bar"]:
                    o_time = ts(h["first_coinciding_bar_open"])
                    o_note = (f"{leg} - {slug} ({tf}): median "
                              f"{h['spread_before_median']} on "
                              f"{h['common_bars_before']} common bars before, "
                              f"within {rd.OUTRIGHT_TOL} from {o_time}")
            if (leg, key) in OUTRIGHT_OUTOF:
                slug = OUTRIGHT_OUTOF[leg, key]
                h = outright_departure(close[leg, "1min"], close[slug, "1min"])
                if h:
                    o_time = ts(h["first_diverging_bar_open"])
                    o_note = (f"{leg} - {slug} (1min): within "
                              f"{rd.OUTRIGHT_TOL} on "
                              f"{h['share_coinciding_before']:.2%} of "
                              f"{h['common_bars_before']} common bars before, "
                              f"median {h['spread_after_median']} on "
                              f"{h['common_bars_after']} bars from {o_time} "
                              f"(outright's last bar {ts(h['last_common_bar'])})")

            m1, mc, mk = per_mode["1M"], per_mode["15M-count"], per_mode["15M-clock"]
            by = []
            if m1["detected_bar_open"]:
                by.append("basis-1M")
            if mc["detected_bar_open"] or mk["detected_bar_open"]:
                by.append("basis-15M")
            if o_time:
                by.append("outright")
            stats = m1 if m1.get("evaluable") else mk
            det = (m1["detected_bar_open"] or mk["detected_bar_open"]
                   or mc["detected_bar_open"] or o_time)
            notes = []
            for m in (m1, mc, mk):
                if not m.get("evaluable"):
                    notes.append(f"{m['mode']}: not evaluable ({m['why']})")
                elif m["detected_bar_open"]:
                    lag = m.get("detected_minus_reference_min", 0)
                    notes.append(f"{m['mode']}: detected"
                                 + (f" {lag:+d} min from the reference hop"
                                    if lag else ""))
                else:
                    why = ("hop bar inside the detector's skip after its "
                           f"declaration at {m['inside_skip_after']}"
                           if m["inside_skip_after"] else
                           f"step {m['step_sd']} SD, hop bar "
                           f"{m['hop_bar_dev_sd']} SD, held "
                           f"{m['persisted_bars']} of {m['persist_bars']} bars")
                    notes.append(f"{m['mode']}: NOT detected ({why})")
            if o_note:
                notes.append("outright: " + o_note)
            table.append({
                "leg": leg, "contract_month": key,
                "roll_scheduled": fri.isoformat(),
                "roll_detected": det or "not detected",
                "detected_by": "+".join(by) if by else "none",
                "step_points": stats.get("step_points", ""),
                "step_sd": stats.get("step_sd", ""),
                "basis_sd": stats.get("basis_sd", ""),
                "persisted_bars": (f">={stats['persisted_bars']}"
                                   if stats.get("persist_capped")
                                   else stats.get("persisted_bars", "")),
                "note": "; ".join(notes),
                "stats_from": stats["mode"] if stats.get("evaluable") else "",
                "reference_hop_bar_open": mk["reference_hop_bar_open"],
                "reference_hop_weekday": pd.Timestamp(
                    mk["reference_hop_bar_open"].replace("Z", "+00:00")
                ).day_name()[:3] if mk["reference_hop_bar_open"] else "",
                "days_before_scheduled": (fri - pd.Timestamp(
                    mk["reference_hop_bar_open"].replace("Z", "+00:00")
                ).date()).days if mk["reference_hop_bar_open"] else "",
                "basis_1M": m1["detected_bar_open"] or (
                    "not detected" if m1.get("evaluable") else "n/a"),
                "basis_15M_count": mc["detected_bar_open"] or (
                    "not detected" if mc.get("evaluable") else "n/a"),
                "basis_15M_clock": mk["detected_bar_open"] or (
                    "not detected" if mk.get("evaluable") else "n/a"),
                "outright_hop": o_time,
                "index_level": stats.get("index_level", ""),
                "step_bp_of_index": round(1e4 * stats["step_points"]
                                          / stats["index_level"], 1)
                if stats.get("evaluable") else ""})
    detail_df = pd.DataFrame(detail)
    table_df = pd.DataFrame(table)
    detail_df.to_csv(os.path.join(OUT, "roll_detail_by_mode.csv"), index=False)
    table_df.to_csv(os.path.join(OUT, "roll_table.csv"), index=False)

    # ---- D0.2 verbatim ---------------------------------------------------
    d02 = rd.run("2026-12-10", "2026-12-23") if a.to >= "2026-12-23" else {}
    with open(os.path.join(OUT, "d02_reproduction.json"), "w") as fh:
        json.dump(d02, fh, indent=1, sort_keys=True)

    # ---- the hop minute by minute, December 2026 -------------------------
    rows = []
    for leg in LEGS:
        b = basis[leg, "1min"]
        ref = reference_hop(b, sched["2026-12"])
        i = int(b.index.get_loc(ref))
        v = b.to_numpy(dtype=float)
        med = float(np.median(v[i - W:i]))
        sd = float(v[i - W:i].std(ddof=1))
        o = close[OUTRIGHT_INTO[leg, "2026-12"], "1min"]
        for j in range(i - 30, min(i + 241, len(v))):
            t = b.index[j]
            rows.append({"leg": leg, "bar_open": ts(t), "bars_from_hop": j - i,
                         "fut_close": close[leg, "1min"][t],
                         "cash_close": close[LEGS[leg], "1min"][t],
                         "basis": round(v[j], 2),
                         "trailing_median_at_hop": round(med, 2),
                         "trailing_sd_at_hop": round(sd, 3),
                         "threshold": round(S * sd, 2),
                         "dev": round(v[j] - med, 2),
                         "dev_sd": round((v[j] - med) / sd, 2),
                         "beyond_threshold": bool(abs(v[j] - med) > S * sd),
                         "fut_minus_outright": round(
                             float(close[leg, "1min"][t] - o[t]), 2)
                         if t in o.index else ""})
    hop_df = pd.DataFrame(rows)
    hop_df.to_csv(os.path.join(OUT, "dec2026_hop_1min.csv"), index=False)

    # ---- basis noise: session vs out of session, trailing window at each hop
    rows = []
    for leg in LEGS:
        for key, fri in sched.items():
            for mode in MODES:
                tf, win, per, mins = MODES[mode]
                b = basis[leg, tf]
                d = detail_df[(detail_df.leg == leg)
                              & (detail_df.contract_month == key)
                              & (detail_df["mode"] == mode)].iloc[0]
                if not d["evaluable"]:
                    continue
                ref = pd.Timestamp(d["reference_hop_bar_open"].replace("Z", "+00:00"))
                i = int(b.index.get_loc(ref))
                tr = b.iloc[i - win:i]
                ic = incash[leg, tf].reindex(tr.index).fillna(False).to_numpy()
                rows.append({
                    "leg": leg, "contract_month": key, "mode": mode,
                    "window_bars": win, "sd_all": round(float(tr.std(ddof=1)), 3),
                    "bars_in_cash_session": int(ic.sum()),
                    "sd_in_cash_session": round(float(tr[ic].std(ddof=1)), 3)
                    if ic.sum() > 1 else "",
                    "bars_out_of_session": int((~ic).sum()),
                    "sd_out_of_session": round(float(tr[~ic].std(ddof=1)), 3)
                    if (~ic).sum() > 1 else "",
                    "median_in_cash_session": round(float(tr[ic].median()), 2)
                    if ic.sum() else "",
                    "median_out_of_session": round(float(tr[~ic].median()), 2)
                    if (~ic).sum() else "",
                    "drift_last_sixth_minus_first_sixth": round(
                        float(tr.iloc[-max(win // 6, 1):].median()
                              - tr.iloc[:max(win // 6, 1)].median()), 2)})
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "basis_noise_at_hop.csv"),
                              index=False)

    # ---- ger40fut, March 2026: the bars behind three false positives -----
    f15, c15 = load("ger40fut", "15min", a.to), load("ger40", "15min", a.to)
    j = pd.DataFrame({"fut_open": f15["open"], "fut_close": f15["close"],
                      "fut_volume": f15["volume"], "cash_open": c15["open"],
                      "cash_close": c15["close"], "cash_volume": c15["volume"]})
    j["basis"] = (j["fut_close"] - j["cash_close"]).round(2)
    parts = [j.loc[lo:hi] for lo, hi in (
        ("2026-03-06 19:00", "2026-03-09 02:00"),
        ("2026-03-23 09:00", "2026-03-23 16:00"),
        ("2026-03-27 19:00", "2026-03-30 02:00"))]
    pd.concat(parts).to_csv(os.path.join(OUT, "ger40fut_mar2026_anomalies_15min.csv"))

    # ---- console summary -------------------------------------------------
    pd.set_option("display.width", 250, "display.max_columns", 40,
                  "display.max_colwidth", 60)
    print(f"D2 detector validation — constants imported unchanged: "
          f"BASIS_WINDOW {W}, ROLL_STEP {S}, PERSIST {P}; store through {a.to}")
    print("\nSCHEDULED (third Friday, assumed):",
          {k: v.isoformat() for k, v in sched.items()})
    print("\nROLL TABLE")
    print(table_df[["leg", "contract_month", "roll_scheduled",
                    "reference_hop_bar_open", "basis_1M", "basis_15M_count",
                    "basis_15M_clock", "outright_hop", "detected_by",
                    "step_points", "step_sd", "basis_sd", "persisted_bars",
                    "stats_from"]].to_string(index=False))
    print("\nDETAIL BY MODE")
    cols = ["leg", "contract_month", "mode", "evaluable", "basis_before_median",
            "basis_after_median", "basis_sd", "threshold", "hop_bar_dev",
            "hop_bar_dev_sd", "step_points", "step_sd", "persisted_bars",
            "of_persist_window_beyond", "min_dev_in_persist_window",
            "detected_bar_open", "inside_skip_after"]
    print(detail_df[[c for c in cols if c in detail_df]].to_string(index=False))
    print("\nCOUNTS (evaluable rolls only)")
    for mode in MODES:
        for leg in LEGS:
            d = detail_df[(detail_df["mode"] == mode) & (detail_df.leg == leg)]
            ev = d[d.evaluable == True]          # noqa: E712
            got = int((ev.detected_bar_open != "").sum())
            fp = 0 if not len(scan_df) else int(
                ((scan_df["mode"] == mode) & (scan_df.leg == leg)
                 & (scan_df["class"] == "FALSE POSITIVE")).sum())
            print(f"  {mode:10s} {leg:10s} detected {got} / missed "
                  f"{len(ev) - got} of {len(ev)} evaluable "
                  f"({len(d) - len(ev)} not evaluable); false positives {fp}")
    print("\nALL DECLARATIONS")
    print(scan_df.to_string(index=False) if len(scan_df) else "  none")
    print("\nD0.2 REPRODUCTION (roll_detect.run 2026-12-10 -> 2026-12-23)")
    for leg, r in d02.items():
        x = r["rolls"]
        print(f"  {leg}: "
              + ("not detectable" if not x else
                 f"declared {x[0]['declared_at']} step {x[0]['step']:+} = "
                 f"{x[0]['step_in_sd']} SD (SD {x[0]['basis_trailing_sd']})")
              + f"; outright {r['outright_hop']}")
    print(f"\nwritten under {OUT}")


if __name__ == "__main__":
    main()
