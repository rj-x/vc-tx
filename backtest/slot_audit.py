"""The slot contamination audit, registers 120-138 (register 148;
operator ruling 2026-11-28 item 3).

Register 140 found the event clock's auction slots and the
time-of-day percentile slots were fixed UTC constants. This module
recomputes every cell a register-120..138 verdict read off a
slot-dependent field TWICE on today's journal — once on the RETIRED
UTC tags, once on the native-zone slots — cut at the tape each verdict
read, and prints the pair side by side.

It is an AUDIT, not an instrument: it emits no clears, routes nothing,
and is not part of the weekly campaign. The retired tagging is reached
only through the `legacy_slots()` context below.

    venv/bin/python -m backtest.slot_audit
"""

from engine import dev_slice as _ds
import contextlib
import csv
import json
import os
from backtest.journal_io import open_journal
import subprocess

import numpy as np
import pandas as pd

import backtest.event_clock as ec
import backtest.open_pause as op
import backtest.per_market_watch as pmw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reports", "archive")    # a one-shot audit (register 75 rule)
ENRICHED = os.path.join(ROOT, "reports", "trades_enriched.csv")
LEGS = _ds.legs(("uk100fut", "ger40fut", "nas100fut", "us30fut"))
# the tape each audited verdict read (inclusive UTC date of open_ts)
TAPE_130_133 = "2026-08-31"     # registers 130/133 first reads; 135 re-read
TAPE_138 = "2026-09-18"         # the WATCH cells are cumulative: the
                                # store's last day at the sealed read
TAPE_LAST = "2026-09-20"        # register 138's follow-through date
TRACK_MIN_N = pmw.TRACK_MIN_N


def _legacy_slot(t, instr, which):
    hh, mm = map(int, ec.LEGACY_AUCTION_UTC[instr][0 if which == "open"
                                                   else 1].split(":"))
    return pd.Timestamp(t).normalize() + pd.Timedelta(hours=hh, minutes=mm)


@contextlib.contextmanager
def legacy_slots():
    """Every consumer tags from the retired UTC constants inside this
    block; restored on exit."""
    saved = (ec.auction_tag, op.auction_tag, op.auction_slot)
    ec.auction_tag = ec.legacy_auction_tag
    op.auction_tag = ec.legacy_auction_tag
    op.auction_slot = _legacy_slot
    try:
        yield
    finally:
        ec.auction_tag, op.auction_tag, op.auction_slot = saved


def _both(fn):
    with legacy_slots():
        old = fn()
    return old, fn()


# ---- event clock: auction cells and the held:high span cut ----------

def event_cells(through):
    rel, span = ec.load_calendar()
    rows = [r for r in ec.journal_rows()
            if r["open_ts"][:10] <= through and r["instrument"] in LEGS]
    tags = []
    for r in rows:
        tg, _cov = ec.tag_row(r, rel, span)
        tg["held:high"] = ec.spans_high(r["open_ts"], r["close_ts"],
                                        rel, span)
        tags.append(tg)
    return ec.cells(rows, tags)


def event_section(through):
    old, new = _both(lambda: event_cells(through))
    held_same = all(old[k] == new[k] for k in old if k[3] == "held:high")
    rows = []
    for k in sorted(new):
        instr, var, win, tag = k
        if tag not in ec.AUCTION_TAGS or win != "forward" \
                or var not in ec.SCALP_ARMS:
            continue
        o, n = old.get(k, {}), new[k]
        rows.append({"leg": instr, "variant": var, "tag": tag,
                     "old_n_in": o.get("in", {}).get("n"),
                     "old_gap_pp": o.get("hit_gap_pp"),
                     "new_n_in": n["in"]["n"],
                     "new_gap_pp": n["hit_gap_pp"],
                     "moved": o != n})
    return {"through": through, "held_high_identical": bool(held_same),
            "n_held_cells": sum(1 for k in old if k[3] == "held:high"),
            "scalp_auction_cells": rows}


# ---- open pause: stratum gaps and the conditional counterfactual ----

def open_pause_cells(through):
    rows = [r for r in op.journal_rows() if r["day"] <= through]
    pctls = {i: op.day_open_pctl(i) for i in LEGS}
    by = {}
    for r in rows:
        by.setdefault((r["instrument"], r["variant"], r["window"]),
                      []).append(r)
    out = {}
    for key, rr in sorted(by.items()):
        g, cl, ch = op.stratum_gap(rr)
        e = {"gap": g, "n_lo": cl["n_distinct"], "n_hi": ch["n_distinct"],
             "clears": False, "null_p95": None,
             "in_open_by_stratum": {
                 s: len(op.distinct_paths(
                     [x for x in rr if x["stratum"] == s]))
                 for s in op.STRATA}}
        if g is not None:
            null = op.day_perm_null(rr, pctls[key[0]])
            valid = null[~np.isnan(null)]
            if len(valid):
                e["null_p95"] = round(float(np.percentile(valid, 95)), 2)
                e["clears"] = bool(g > e["null_p95"])
        if key[1] in ec.SCALP_ARMS:
            e["cf"] = {str(x): op.pause_cell(rr, x) for x in op.PAUSE_X}
        out["|".join(key)] = e
    return out


def open_pause_section(through):
    old, new = _both(lambda: open_pause_cells(through))

    def summary(d):
        return {"cells": len(d),
                "measurable": sum(1 for e in d.values()
                                  if e["gap"] is not None),
                "clears": sorted(k for k, e in d.items() if e["clears"])}
    listed = sorted(k for k in set(old) | set(new)
                    if old.get(k, {}).get("gap") is not None
                    or new.get(k, {}).get("gap") is not None)
    detail = [{"cell": k,
               "old": {x: old.get(k, {}).get(x)
                       for x in ("gap", "null_p95", "clears", "n_lo", "n_hi")},
               "new": {x: new.get(k, {}).get(x)
                       for x in ("gap", "null_p95", "clears", "n_lo", "n_hi")}}
              for k in listed]
    strata = []
    for leg in LEGS:
        for d, lab in ((old, "old"), (new, "new")):
            tot = {s: 0 for s in op.STRATA}
            for k, e in d.items():
                i, _v, w = k.split("|")
                if i == leg and w == "forward":
                    for s in op.STRATA:
                        tot[s] += e["in_open_by_stratum"][s]
            strata.append({"leg": leg, "tags": lab, **tot})
    cf = []
    for k in sorted(new):
        if "cf" not in new[k] or not k.endswith("|forward"):
            continue
        for x in new[k]["cf"]:
            o = old.get(k, {}).get("cf", {}).get(x, {})
            n = new[k]["cf"][x]
            cf.append({"cell": k, "x": x,
                       "old_skipped": o.get("skipped"),
                       "old_net_delta": o.get("net_delta"),
                       "new_skipped": n.get("skipped"),
                       "new_net_delta": n.get("net_delta")})
    return {"through": through, "old": summary(old), "new": summary(new),
            "clearing_cells": detail, "forward_in_open_strata": strata,
            "scalp_conditional_cf": cf}


# ---- per-market WATCH: the track walkers on the sealed-read tape ----

def watch_cells(through):
    rows = [r for r in pmw.journal_rows()
            if r["path"][:10] <= through and r["window"] == "forward"
            and r["variant"] in ec.SCALP_ARMS]
    by = {}
    for r in rows:
        by.setdefault((r["instrument"], r["variant"], r["session"],
                       r["slot"]), []).append(r)
    return {k: pmw.cell_stats(v) for k, v in by.items()}


def watch_section(through):
    old, new = _both(lambda: watch_cells(through))
    rows = []
    for k in sorted(set(old) | set(new)):
        o, n = old.get(k), new.get(k)
        if o == n:
            continue
        rows.append({"leg": k[0], "variant": k[1], "session": k[2],
                     "slot": k[3],
                     "old_n": o and o["n_distinct"],
                     "old_median": o and o["median"],
                     "new_n": n and n["n_distinct"],
                     "new_median": n and n["median"]})

    def crossed(d):
        return sorted("|".join(k) for k, s in d.items()
                      if s["n_distinct"] >= TRACK_MIN_N)
    named = [{"cell": "|".join(k),
              "old_n": old.get(k, {}).get("n_distinct"),
              "old_median": old.get(k, {}).get("median"),
              "new_n": new.get(k, {}).get("n_distinct"),
              "new_median": new.get(k, {}).get("median")}
             for k in sorted(set(old) | set(new))
             if k[0] == "us30fut" and k[2] == "london" and k[3] == "none"]
    return {"through": through, "cells_old": len(old), "cells_new": len(new),
            "cells_moved": rows, "named_cells": named, "track_crossings_old": crossed(old),
            "track_crossings_new": crossed(new)}


# ---- the time-of-day percentile: where values moved ------------------

def tod_section():
    first, n_early, n_all = {}, 0, 0
    for r in csv.DictReader(open_journal(ENRICHED, __file__)):
        if "tod" not in (r.get("slot_relabelled") or ""):
            continue
        d = r["open_ts"][:10]
        n_all += 1
        n_early += d <= TAPE_LAST
        first[r["instrument"]] = min(first.get(r["instrument"], d), d)
    return {"rows_moved": n_all, "rows_moved_through_" + TAPE_LAST: n_early,
            "first_moved_day": dict(sorted(first.items()))}


def run():
    return {"event_clock": event_section(TAPE_130_133),
            "open_pause": open_pause_section(TAPE_130_133),
            "watch": watch_section(TAPE_138),
            "tod": tod_section()}


def _emit(art, head):
    v = lambda x: "—" if x is None else x          # noqa: E731
    ev, opp, wa, tod = (art["event_clock"], art["open_pause"],
                        art["watch"], art["tod"])
    L = ["# Slot contamination audit — registers 120-138 (register 148)",
         "",
         f"Engine `{head}`. Today's journal, tagged twice: OLD = the "
         "retired fixed-UTC auction constants (register 104), NEW = the "
         "native-zone slots (register 140). Each block is cut at the tape "
         "its verdict read. An audit, not an instrument: nothing here "
         "clears, routes or grades. The journal itself has been re-emitted "
         "since those verdicts, so OLD reproduces the old TAGGING on "
         "today's rows, not the old artifact byte for byte.", "",
         "## Time-of-day percentile (registers 134, 135, 137, 138)", "",
         f"- Journal rows whose value moved: {tod['rows_moved']}; of those "
         f"opened on or before {TAPE_LAST}: "
         f"{tod['rows_moved_through_' + TAPE_LAST]}.",
         "- First day with a moved value per leg: "
         + ", ".join(f"{k} {d}" for k, d in tod["first_moved_day"].items())
         + ".", "",
         f"## Event clock, tape through {ev['through']} "
         "(registers 124, 130)", "",
         f"- The held:high span cut (register 124): {ev['n_held_cells']} "
         "cells, identical under both taggings: "
         f"{'YES' if ev['held_high_identical'] else 'NO'}.", "",
         "Scalp-arm forward auction cells (hit gap in-window minus "
         "out, percentage points; — = not measurable):", "",
         "| leg | variant | tag | old n in | old gap | new n in | new gap "
         "| moved |", "|---|---|---|---|---|---|---|---|"]
    for r in ev["scalp_auction_cells"]:
        L.append(f"| {r['leg']} | {r['variant']} | {r['tag']} "
                 f"| {v(r['old_n_in'])} | {v(r['old_gap_pp'])} "
                 f"| {r['new_n_in']} | {v(r['new_gap_pp'])} "
                 f"| {'yes' if r['moved'] else 'no'} |")
    L += ["", f"## Open pause, tape through {opp['through']} "
          "(register 133 and its register-135 re-read)", "",
          "| tagging | gap cells | measurable | clearing |", "|---|---|---|---|",
          f"| old | {opp['old']['cells']} | {opp['old']['measurable']} "
          f"| {len(opp['old']['clears'])} |",
          f"| new | {opp['new']['cells']} | {opp['new']['measurable']} "
          f"| {len(opp['new']['clears'])} |", "",
          "Cells measurable under either tagging:", "",
          "| cell | old gap | old p95 | old clears | new gap | new p95 "
          "| new clears |", "|---|---|---|---|---|---|---|"]
    for d in opp["clearing_cells"]:
        o, n = d["old"], d["new"]
        L.append(f"| {d['cell'].replace('|', ' x ')} | {v(o['gap'])} | {v(o['null_p95'])} "
                 f"| {v(o['clears'])} | {v(n['gap'])} | {v(n['null_p95'])} "
                 f"| {v(n['clears'])} |")
    if not opp["clearing_cells"]:
        L.append("| (none) | | | | | | |")
    L += ["", "Forward in-open distinct rows by the day's open-window "
          "stratum (all variants summed):", "",
          "| leg | tagging | <80 | 80-95 | >=95 |", "|---|---|---|---|---|"]
    for s in opp["forward_in_open_strata"]:
        L.append(f"| {s['leg']} | {s['tags']} | {s['<80']} | {s['80-95']} "
                 f"| {s['>=95']} |")
    L += ["", "Scalp-arm forward conditional counterfactual (no member "
          "bands recomputed here):", "",
          "| cell | X | old skipped | old net delta | new skipped "
          "| new net delta |", "|---|---|---|---|---|---|"]
    for c in opp["scalp_conditional_cf"]:
        L.append(f"| {c['cell'].replace('|', ' x ')} | {c['x']} | {v(c['old_skipped'])} "
                 f"| {v(c['old_net_delta'])} | {v(c['new_skipped'])} "
                 f"| {v(c['new_net_delta'])} |")
    L += ["", f"## Per-market WATCH track walkers, forward tape through "
          f"{wa['through']} (register 138, block b3)", "",
          f"- Scalp-arm session x slot cells: {wa['cells_old']} old, "
          f"{wa['cells_new']} new; {len(wa['cells_moved'])} differ.",
          f"- Cells at or above the {TRACK_MIN_N}-row track floor, old: "
          + (", ".join(k.replace("|", " x ")
                       for k in wa["track_crossings_old"]) or "none") + ".",
          f"- Cells at or above the {TRACK_MIN_N}-row track floor, new: "
          + (", ".join(k.replace("|", " x ")
                       for k in wa["track_crossings_new"]) or "none") + ".",
          "- The cells register 138 named as first track crossings: "
          + "; ".join(f"{c['cell'].replace('|', ' x ')} old n {c['old_n']} median "
                      f"{c['old_median']}, new n {c['new_n']} median "
                      f"{c['new_median']}" for c in wa["named_cells"])
          + ".", "",
          "| leg | variant | session | slot | old n | old median | new n "
          "| new median |", "|---|---|---|---|---|---|---|---|"]
    for r in wa["cells_moved"]:
        L.append(f"| {r['leg']} | {r['variant']} | {r['session']} "
                 f"| {r['slot']} | {v(r['old_n'])} | {v(r['old_median'])} "
                 f"| {v(r['new_n'])} | {v(r['new_median'])} |")
    L.append("")
    with open(os.path.join(OUT, "slot_contamination_audit.md"), "w") as f:
        f.write("\n".join(L))
    with open(os.path.join(OUT, "slot_contamination_audit.json"), "w") as f:
        json.dump(dict(art, engine=head), f, indent=1, default=str)


def main():
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                          capture_output=True, text=True,
                          cwd=ROOT).stdout.strip()
    art = run()
    _emit(art, head)
    print(f"slot_audit: wrote slot_contamination_audit.md|.json ({head})")


if __name__ == "__main__":
    main()
