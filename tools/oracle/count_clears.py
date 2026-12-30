#!/usr/bin/env python3
"""A6: count clears per null type in a run directory (review/A_ORACLE.md).

    venv/bin/python tools/oracle/count_clears.py <run dir> [<run dir> ...] \
        [--json review/A_fixtures/A6/counts.json]

count(run_dir) -> {null type: {"measurable": int, "clearing": int, ...}}.
Reads the pristine copies under <run>/_run/ckpt/reports when they exist,
else <run>/reports. Reads artifacts only; imports nothing from the engine.

Each null type carries the kind of threshold it is read against, which
fixes the base-rate expectation on a tape with no effect:

  p95        the cell's own permutation null, 95th percentile: 5% of
             measurable cells (fewer where the rule also asks for a
             minimum gap)
  selection  best-of-field null, 95th percentile: 5% of FIELDS hold at
             least one clearing cell
  field      one field-count statistic against its null: 5% of fields
  band       above the maximum of m random-book members: 1/(m+1) per
             cell if the cell were one more member of the same size
  rule       a composite rule with no single rate
"""

import argparse
import json
import math
import os
import sys

NULLS = {
    # id: (kind, source artifact, what a clear is)
    "watch_win": ("selection", "per_market_watch.json markets.*.cells",
                  "cell win rate above the field's best-of selection null p95, not tail-carried"),
    "watch_median": ("selection", "per_market_watch.json markets.*.cells",
                     "cell median above the field's best-of selection null p95, not tail-carried"),
    "watch_handoff": ("selection", "per_market_watch.json ladder_handoffs",
                      "scalp ladder rung above the members' best-over-rungs null"),
    "census_floor": ("band", "bar_persistence.json results.matched.*",
                     "signal net reach (0.5xATR within 5 bars, net of spread) above the maximum of the floor book's members, n >= 25"),
    "census_selection": ("selection", "per_market_watch.json census_watch",
                         "a floor-clearing signal's net reach above the signal-label selection null p95"),
    "event_cell": ("p95", "event_clock.json cells",
                   "|in-out hit-rate gap| >= 10pp and above the cell's permutation p95"),
    "event_field": ("field", "event_clock.json luck_budget",
                    "count of cells with |gap| >= 10pp above the 95th percentile of its null"),
    "vol_gate": ("p95", "vol_regime.json gates",
                 "top-volatility-bucket median gap above its label-permutation p95"),
    "h6_split": ("p95", "h6_refinement.json discriminator.*.legs",
                 "|split| >= 10pp and above the split's permutation p95"),
    "h6_field": ("field", "h6_refinement.json luck_budget",
                 "count of qualifying splits above the 95th percentile of its null"),
    "narrative_cell": ("rule", "narrative_survey.json results.cells",
                       "cell flagged survey_notable (extremity) or consistency_notable"),
    "narrative_field": ("field", "narrative_survey.json results.null.consistency",
                        "count of consistent pairs above its permutation p95"),
    "anatomy_cell": ("p95", "zone_anatomy.json results.cells.*.*",
                     "in-zone shift beyond the two-sided in/out permutation p95"),
    "anatomy_selection": ("selection", "per_market_watch.json anatomy_watch",
                          "an anatomy finding above the leg's whole-field selection null"),
    "journal_field": ("field", "journal_survey.json concentration",
                      "max positive cells in one variant above the variant-label permutation p95"),
    "journal_candidate": ("band", "journal_survey.json question_candidates",
                          "positive cell that clears its floor book's member range and the session floors"),
    "capture_field": ("field", "capture_study.json per_instrument.*.luck_budget",
                      "count of quiet/loud differentiating pairs above its null p95"),
    "capture_gate": ("rule", "capture_study.json per_instrument.*.regime_gate.gate",
                     "regime gate PASS (member band and regime-label permutation)"),
    "capture_gate_cell": ("band", "capture_study.json regime_gate.cells.*.policies.*",
                          "per-trade delta above the maximum of the floor members"),
    "stress_split": ("p95", "stress_state.json scalp_split",
                     "best-minus-worst state median gap above the day-state permutation p95"),
    "scalp_grid": ("band", "scalp_risk_grid.json candidates.*.legs",
                   "net delta outside the member band"),
    "tp_ladder": ("band", "scalp_tp_ladder.json candidates.*.legs",
                  "rung outside the member band"),
    "zone_v3_win": ("selection", "zone_census_v3.json results.ladder.*.journal_cells",
                    "in-zone cell win rate above the field null p95"),
    "zone_v3_median": ("selection", "zone_census_v3.json results.ladder.*.journal_cells",
                       "in-zone cell median above the field null p95"),
    "underwater_field": ("field", "underwater_census.json per_instrument.*.luck_budget",
                         "separation / volume-gap count above its label null p95"),
    "open_pause_gap": ("p95", "open_pause.json gaps",
                       "conditional open-cut gap above the day-permutation p95"),
    "forensics_split": ("p95", "forensics/forensics.json separators",
                        "separator |split| >= 10pp beyond its null (survivor)"),
    "forensics_field": ("field", "forensics/forensics.json luck",
                        "count of qualifying separators above its null p95"),
}


def reports_dir(run):
    for sub in ("_run/ckpt/reports", "reports"):
        p = os.path.join(run, sub)
        if os.path.isdir(os.path.join(p, "scoreboard")):
            return p
    raise SystemExit(f"no reports under {run}")


def _load(rep, rel):
    p = os.path.join(rep, rel)
    return json.load(open(p)) if os.path.exists(p) else {}


def _walk(o, key, out):
    """Every dict under o that carries `key`."""
    if isinstance(o, dict):
        if key in o:
            out.append(o)
        for v in o.values():
            _walk(v, key, out)
    elif isinstance(o, list):
        for v in o:
            _walk(v, key, out)
    return out


def _over95(v):
    return v is not None and v > 95


def count(run):
    rep = reports_dir(run)
    sb = lambda name: _load(rep, os.path.join("scoreboard", name))
    out = {}

    def put(key, measurable, clearing, fields=None, fields_clearing=None,
            defined=None, cells=None, note=None):
        kind, src, rule = NULLS[key]
        out[key] = {"kind": kind, "source": src, "clear_rule": rule,
                    "defined": defined if defined is not None else measurable,
                    "measurable": measurable, "clearing": clearing}
        if fields is not None:
            out[key]["fields"] = fields
            out[key]["fields_clearing"] = fields_clearing
        if cells:
            out[key]["clearing_cells"] = cells
        if note:
            out[key]["note"] = note

    # ---- the WATCH page -------------------------------------------------
    pmw = sb("per_market_watch.json")
    for stat, flag in (("watch_win", "beats_field_null_win"),
                       ("watch_median", "beats_field_null_median")):
        meas = clr = fields = fclr = defined = 0
        cells = []
        for mk, m in (pmw.get("markets") or {}).items():
            live = [c for c in m.get("cells", []) if not c.get("tail_carried")]
            hit = [c for c in live if c.get(flag)]
            defined += m.get("field_cells", len(m.get("cells", [])))
            meas += len(live)
            clr += len(hit)
            fields += 1
            fclr += bool(hit)
            cells += [f"{mk}|{c['variant']}|{c['session']}|{c['slot']}"
                      f" n={c['n']} {stat.split('_')[1]}="
                      f"{c['win_rate' if 'win' in stat else 'median']}"
                      for c in hit]
        put(stat, meas, clr, fields, fclr, defined, cells)
    ho = pmw.get("ladder_handoffs") or []
    hit = [h for h in ho if h.get("beats_field_null")]
    put("watch_handoff", len(ho), len(hit),
        len({(h["instrument"], h["arm"]) for h in ho}),
        len({(h["instrument"], h["arm"]) for h in hit}),
        cells=[f"{h['instrument']}|{h['arm']}|{h['statistic']}@{h['rung']}"
               for h in hit])
    cw = pmw.get("census_watch") or []
    meas = [c for c in cw if c.get("measurable")]
    hit = [c for c in meas if c.get("beats_field_null")]
    put("census_selection", len(meas), len(hit),
        len({(c["instrument"], c["window"]) for c in meas}),
        len({(c["instrument"], c["window"]) for c in hit}), len(cw),
        [f"{c['instrument']}|{c['window']}|{c['signal']} n={c['n']} "
         f"net={c['net_reach_pct']} p95={c['null_p95']}" for c in hit])
    aw = pmw.get("anatomy_watch") or []
    hit = [r for r in aw if r.get("beats_selection")]
    put("anatomy_selection", len(aw), len(hit),
        len({r["instrument"] for r in aw}), len({r["instrument"] for r in hit}),
        cells=[f"{r['instrument']}|{r['tf']}|{r['side']}|{r['window']}|"
               f"{r['metric']}" for r in hit])

    # ---- the signal census against its floor book -----------------------
    bp = sb("bar_persistence.json")
    defined = meas = clr = 0
    cells, members, exp = [], set(), 0.0
    for res in bp.get("results", []):
        for sig, wins in (res.get("matched") or {}).items():
            for w, m in wins.items():
                if not isinstance(m, dict) or "clears_range" not in m:
                    continue
                defined += 1
                if not m.get("measurable"):
                    continue
                meas += 1
                members.add(m.get("floor_members"))
                # chance that a random book of the signal's own size
                # prints above the band's maximum, at the band's median
                p0 = (m.get("floor_net_median") or 0) / 100.0
                hi = m["floor_net_range"][1] / 100.0
                exp += _binom_sf(m["n"], p0, hi)
                if m["clears_range"]:
                    clr += 1
                    cells.append(f"{res['instrument']}|{w}|{sig} n={m['n']} "
                                 f"net={m['net']} floor={m['floor_net_range']}")
    put("census_floor", meas, clr, defined=defined, cells=cells,
        note=f"floor members per cell: {sorted(x for x in members if x)}")
    out["census_floor"]["expected_same_size_random_book"] = round(exp, 2)

    # ---- event clock ----------------------------------------------------
    ev = sb("event_clock.json")
    cs = ev.get("cells") or {}
    meas = {k: v for k, v in cs.items() if v.get("measurable")}
    hit = [k for k, v in meas.items() if v.get("clears")]
    put("event_cell", len(meas), len(hit), defined=len(cs), cells=[
        f"{k} gap={meas[k]['hit_gap_pp']} p95={meas[k]['null_p95_pp']} "
        f"in_n={meas[k]['in']['n']}" for k in hit])
    lb = ev.get("luck_budget") or {}
    put("event_field", 1 if lb else 0,
        int(_over95(lb.get("percentile_vs_null"))),
        note=f"{lb.get('observed_qualifying')} qualifying of "
             f"{lb.get('measurable_cells')}; null median "
             f"{lb.get('null_median')}, p95 {lb.get('null_p95')}")

    # ---- volatility regime ----------------------------------------------
    vg = (sb("vol_regime.json").get("gates") or {})
    meas = {k: v for k, v in vg.items() if v.get("measurable")}
    hit = [k for k, v in meas.items() if v.get("clears")]
    put("vol_gate", len(meas), len(hit), defined=len(vg), cells=[
        f"{k} gap={meas[k]['median_gap']} p95={meas[k]['null_p95']}"
        for k in hit])

    # ---- H6 refinement --------------------------------------------------
    h6 = sb("h6_refinement.json")
    legs = [(f, i, v) for f, d in (h6.get("discriminator") or {}).items()
            for i, v in (d.get("legs") or {}).items()]
    hit = [(f, i) for f, i, v in legs if v.get("clears")]
    put("h6_split", len(legs), len(hit),
        defined=(h6.get("cell_budget") or {}).get("split_cells"),
        cells=[f"{i}|{f}" for f, i in hit])
    lb = h6.get("luck_budget") or {}
    put("h6_field", 1 if lb else 0,
        int(_over95(lb.get("percentile_vs_null"))),
        note=f"{lb.get('observed_qualifying')} qualifying of "
             f"{lb.get('measurable_cells')}; null p95 {lb.get('null_p95')}")

    # ---- narrative survey -----------------------------------------------
    ns = sb("narrative_survey.json")
    defined = meas = clr = fields = fclr = 0
    cells = []
    for res in ns.get("results", []):
        for ck, c in (res.get("cells") or {}).items():
            defined += 1
            meas += int((c.get("n") or 0) >= 15)
            if c.get("survey_notable") or c.get("consistency_notable"):
                clr += 1
                cells.append(f"{res['instrument']}|{ck} n={c.get('n')} "
                             f"lift={c.get('lift_pp')}")
        cons = (res.get("null") or {}).get("consistency") or {}
        fields += 1
        fclr += int(bool(cons.get("field_significant")))
    put("narrative_cell", meas, clr, defined=defined, cells=cells,
        note="measurable here = n >= 15 (the survey's consistency floor)")
    put("narrative_field", fields, fclr)

    # ---- zone anatomy ---------------------------------------------------
    za = sb("zone_anatomy.json")
    defined = meas = clr = 0
    cells = []
    for res in za.get("results", []):
        for ck, mets in (res.get("cells") or {}).items():
            for mk, m in mets.items():
                if not isinstance(m, dict) or "measurable" not in m:
                    continue
                defined += 1
                if m.get("measurable"):
                    meas += 1
                    if m.get("significant"):
                        clr += 1
                        cells.append(f"{res['instrument']}|{ck}|{mk} "
                                     f"shift={m.get('shift')}")
    put("anatomy_cell", meas, clr, defined=defined, cells=cells)

    # ---- journal survey -------------------------------------------------
    js = sb("journal_survey.json")
    conc = js.get("concentration") or {}
    put("journal_field", 1 if conc else 0,
        int(_over95(conc.get("percentile_vs_null"))),
        note=f"observed max {conc.get('observed_max')}; null p95 "
             f"{conc.get('null_p95')}")
    qc = js.get("question_candidates") or []
    put("journal_candidate",
        sum((conc.get("measurable_by_variant") or {}).values()), len(qc),
        cells=[f"{q.get('sentence')}|{q.get('variant')}|{q.get('session')} "
               f"n={q.get('n')} median={q.get('median_pts')} "
               f"floor_max={q.get('floor_max')}" for q in qc],
        note=f"positive cells: {len(js.get('positive_cells') or [])}")

    # ---- capture study --------------------------------------------------
    cap = sb("capture_study.json").get("per_instrument") or {}
    put("capture_field", len(cap), sum(
        int(_over95((v.get("luck_budget") or {}).get("percentile_vs_null")))
        for v in cap.values()))
    put("capture_gate", len(cap), sum(
        int(bool(((v.get("regime_gate") or {}).get("gate") or {}).get("PASS")))
        for v in cap.values()))
    pol = [p for v in cap.values()
           for c in ((v.get("regime_gate") or {}).get("cells") or {}).values()
           for p in (c.get("policies") or {}).values()]
    meas = [p for p in pol if p.get("measurable")]
    put("capture_gate_cell", len(meas),
        sum(1 for p in meas if p.get("clears_floor")), defined=len(pol))

    # ---- stress, scalp grids --------------------------------------------
    ss = sb("stress_state.json").get("scalp_split") or {}
    meas = {k: v for k, v in ss.items() if v.get("null_p95") is not None}
    put("stress_split", len(meas),
        sum(1 for v in meas.values() if v.get("clears")), defined=len(ss),
        cells=[k for k, v in meas.items() if v.get("clears")])
    for key, name in (("scalp_grid", "scalp_risk_grid.json"),
                      ("tp_ladder", "scalp_tp_ladder.json")):
        legs = [(c, i, v) for c, d in (sb(name).get("candidates") or {}).items()
                for i, v in (d.get("legs") or {}).items()]
        put(key, len(legs), sum(1 for _, _, v in legs if v.get("clears")),
            cells=[f"{i}|{c}" for c, i, v in legs if v.get("clears")])

    # ---- zone census v3, underwater, open pause -------------------------
    z3 = sb("zone_census_v3.json")
    jc = _walk(z3, "beats_field_null_win", [])
    for key, flag in (("zone_v3_win", "beats_field_null_win"),
                      ("zone_v3_median", "beats_field_null_median")):
        put(key, len(jc), sum(1 for c in jc if c.get(flag)))
    uw = sb("underwater_census.json").get("per_instrument") or {}
    lbs = [b for v in uw.values()
           for b in (v.get("luck_budget") or {}).values()
           if isinstance(b, dict) and "percentile_vs_null" in b]
    put("underwater_field", len(lbs),
        sum(int(_over95(b.get("percentile_vs_null"))) for b in lbs))
    og = sb("open_pause.json").get("gaps") or {}
    meas = {k: v for k, v in og.items() if v.get("measurable")}
    put("open_pause_gap", len(meas),
        sum(1 for v in meas.values() if v.get("clears")), defined=len(og))

    # ---- trade forensics ------------------------------------------------
    fo = _load(rep, os.path.join("forensics", "forensics.json"))
    sv = _walk(fo.get("per_instrument") or {}, "survivor", [])
    put("forensics_split", len(sv), sum(1 for c in sv if c.get("survivor")))
    lk = [d for d in _walk(fo.get("per_instrument") or {},
                           "percentile_vs_null", [])]
    put("forensics_field", len(lk),
        sum(int(_over95(d.get("percentile_vs_null"))) for d in lk),
        note="; ".join(json.dumps({k: d.get(k) for k in d
                                   if not isinstance(d[k], (dict, list))})
                       for d in lk)[:300])

    # ---- the INSIGHTS page's own list -----------------------------------
    ins = sb("insights.json")
    by = {}
    for c in ins.get("clearing") or []:
        by[c.get("null")] = by.get(c.get("null"), 0) + 1
    out["_insights_clearing"] = {"total": len(ins.get("clearing") or []),
                                 "by_null": by}
    return out


def _binom_sf(n, p, thr):
    """P(X/n > thr), X ~ Binomial(n, p)."""
    if not n or p <= 0:
        return 0.0
    k0 = math.floor(thr * n + 1e-9) + 1
    return float(sum(math.exp(
        math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
        + k * math.log(p) + (n - k) * math.log(1 - p))
        for k in range(k0, n + 1))) if p < 1 else 1.0


def binom_interval(n, p=0.05, level=0.95):
    """Central interval of Binomial(n, p): (lo, hi) counts."""
    if n <= 0:
        return (0, 0)
    cdf, lo, hi = 0.0, None, n
    for k in range(n + 1):
        cdf += math.exp(math.lgamma(n + 1) - math.lgamma(k + 1)
                        - math.lgamma(n - k + 1) + k * math.log(p)
                        + (n - k) * math.log(1 - p))
        if lo is None and cdf > (1 - level) / 2:
            lo = k
        if cdf >= 1 - (1 - level) / 2:
            hi = k
            break
    return (lo or 0, hi)


def expectation(rec):
    """(expected clears, interval, sentence) on a tape with no effect."""
    kind, n = rec["kind"], rec["measurable"]
    if kind == "p95":
        return 0.05 * n, binom_interval(n, 0.05)
    if kind in ("selection", "field"):
        f = rec.get("fields", n)
        return 0.05 * f, binom_interval(f, 0.05)
    return None, None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", help="label=run_dir or run_dir")
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    res = {}
    for r in a.runs:
        label, _, path = r.rpartition("=")
        label = label or os.path.basename(path.rstrip("/"))
        c = count(path)
        for k, rec in c.items():
            if k.startswith("_"):
                continue
            e, iv = expectation(rec)
            rec["expected_no_effect"] = None if e is None else round(e, 2)
            rec["expected_interval_95"] = iv
        res[label] = {"run_dir": path, "counts": c}
    keys = [k for k in NULLS]
    w = max(len(x) for x in res)
    print(f"{'null type':<20}{'kind':<10}" + "".join(
        f"{lab:>{max(w, 16) + 2}}" for lab in res))
    for k in keys:
        line = f"{k:<20}{NULLS[k][0]:<10}"
        for lab in res:
            rec = res[lab]["counts"][k]
            unit = (f"{rec['clearing']}/{rec['measurable']}"
                    + (f" f{rec['fields_clearing']}/{rec['fields']}"
                       if "fields" in rec else ""))
            line += f"{unit:>{max(w, 16) + 2}}"
        print(line)
    print("INSIGHTS clearing    total     " + "  ".join(
        f"{lab}={res[lab]['counts']['_insights_clearing']['total']}"
        for lab in res))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1, sort_keys=True)
        print("written", a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
