"""The weekly INSIGHTS ledger (register 109; pre-registered
prereg_insights_ledger, counted 2026-08-30). AN INDEX, NEVER EVIDENCE:
nothing gains evidential status by appearing here — every line points
at a stamped artifact and carries that artifact's own statistic, n and
null. Emitted by every Part C run after the WATCH page, before the
dashboard; dashboard-linked; reading-order item 2.

FIVE SECTIONS, each generated from the artifacts' JSON: (A) every cell
currently clearing any null (statistic, n, percentile, source); (B)
WATCH / glint entries with AGE-IN-WEEKS since first appearance; (C)
benched candidates with their gate status; (D) parked threads' standing
-null state; (E) DELTA — cells that CROSSED (new this emission), AGED
(present last emission and this), DIED (present last emission, absent
now) since the last emission. Field-level readings (a leg's whole-field
consistency percentile) are ledger entries too — register 110's
doctrine-stress note is the founding example of a field-level DIED.

STATE: reports/lab/insights_ledger.jsonl — one line per emission date
(re-emitting on the same date replaces that date's line, so twin runs
are idempotent); first-seen dates ride forward in the line. Absolute
dates only. Twin-run pinned (tests/test_insights.py).
"""

import argparse
import csv
import datetime as dt
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SB = os.path.join(ROOT, "reports", "scoreboard")
LEDGER = os.path.join(ROOT, "reports", "lab", "insights_ledger.jsonl")
OUT_MD = os.path.join(ROOT, "reports", "INSIGHTS.md")
OUT_JSON = os.path.join(SB, "insights.json")

# (C) the bench — candidates pre-registered or docketed but gated; the
# register cites are the authority, the gate status is read live where
# an artifact carries it
BENCH = (
    {"candidate": "R-SCOPED-BE (contingent variant)", "register": "92 / 107",
     "gate": "capture_study regime gate (ranging BE@0.25 clears its member "
             "band AND the ranging-minus-trending gap beyond luck)",
     "live": "capture_gate"},
    {"candidate": "v1 scalp geometry package (stop derivation + target rung)",
     "register": "101 / 106",
     "gate": "a target rung clearing on >= 3 of 4 forward legs beside the "
             "register-101 stop derivation; one ratification",
     "live": "tp_candidates"},
    {"candidate": "H" + str(6) + "-not-in-London suppression composite",
     "register": "93",
     "gate": "HOLD — re-proposes only if below-chance suppression reappears "
             "on fresh accrual", "live": None},
    {"candidate": "per-market candidate pool (3 seeded cells)",
     "register": "105 item 4",
     "gate": "operator's mechanism sentence, then the track's selection-null "
             "and a >= 45-row forward clock", "live": "pool_slots"},
    {"candidate": "HELD sentences: nas100fut R-NEXIT-FULL x overlap; "
                  "us30fut R-ARM15 x dead", "register": "105 follow-through",
     "gate": "condition (b): selection-percentile > 95 on a future emission",
     "live": "held"},
    {"candidate": "pyramiding counterfactual", "register": "79 / 127",
     "gate": "parked-until-next-sitting-prioritization (register 127 "
             "sweep: its stated gate is met; the park is a priority "
             "choice)", "live": None},
    {"candidate": "H15 sweep-zone entry variant", "register": "79",
     "gate": "PARKED until H15's record justifies", "live": None},
    {"candidate": "zone census v3 (departure bases, D1/H4)", "register": "111",
     "gate": "mint-on-lift only; scarcity check first (D1 5-15 active zones "
             "per leg expected)", "live": "zone_v3"},
)

HELD = (("nas100fut", "forward", "R-NEXIT-FULL", "overlap", "none"),
        ("us30fut", "forward", "R-ARM15", "dead", "none"))

# register 127 (the idea-to-data alarm): every pre-registered-but-
# unbuilt item, with its registration date and its 2b tag (build-now or
# parked-until-<condition>); "pre-registered" WITHOUT a tag is no
# longer a legal state. The DELTA prints this block every week, oldest
# first; any UNPARKED entry older than 10 registers is a LOUD line
# until built or re-parked with a dated reason. Maintained with the
# backlog (hand-curated, register-cited).
UNBUILT_PREREGS = (
    {"item": "item-22 session-JSONL persistence", "register": 22,
     "prereg_date": "2026-08-17",
     "tag": "parked-until-operator-restart-window (a live-loop restart "
            "is operator-supervised; tagged 2026-08-31, register 127)"},
    {"item": "s9 scenario", "register": 27,
     "prereg_date": "2026-08-17",
     "tag": "parked-until-operator-ruling (one-line ruling owed; "
            "tagged 2026-08-31)"},
    {"item": "scalp location census", "register": 64,
     "prereg_date": "2026-08-23",
     "tag": "parked-until-next-sitting-prioritization (tagged "
            "2026-08-31)"},
    {"item": "exit-and-reverse grammar (capability)", "register": 78,
     "prereg_date": "2026-08-24",
     "tag": "parked-until-in-trade-census-flip-legs-read-at-a-sitting "
            "(register 78's own gate; tagged 2026-08-31)"},
    {"item": "pyramiding counterfactual", "register": 79,
     "prereg_date": "2026-08-24",
     "tag": "parked-until-next-sitting-prioritization (its stated gate "
            "— in-trade census reads — is MET; the park is a priority "
            "choice, dated 2026-08-31)"},
    {"item": "R-SCOPED-BE (contingent variant)", "register": 92,
     "prereg_date": "2026-08-27",
     "tag": "parked-until-gate (the register-107 readout, re-read "
            "weekly — NOT PASSED on any leg)"},
    {"item": "time-of-day-bucket variants of the register-130 cut and "
             "the 132/133 counterfactuals (second field, same "
             "machinery, same fences)", "register": 134,
     "prereg_date": "2026-09-01",
     "tag": "parked-until-the-first-native-slot-emission-is-read-at-"
            "a-sitting (re-parked 2026-11-15, register 143: four "
            "emissions overdue on its 'next emission' tag; the field "
            "was defective across clock changes until register 140)"},
)

# register 126 (the expiry sweep): machine checks for the backlog's
# negative-verdict expiries; None = not machine-checkable as written
# (the hand row stands; listed so the class is visible)


def _h8_forward_n():
    d = _load("hypothesis_performance.json")
    try:
        r = d["instruments"]["uk100fut"]["signals"]["forward"]
        row = (r.get("S0-H" + str(8) + " (either-dir)")
               or r.get("S0-H" + str(8)) or {})
        return int((row.get("initiation") or {}).get("of") or 0)
    except Exception:
        return 0


EXPIRY_CHECKS = (
    {"verdict": "H" + str(8) + " at/below base rate",
     "register": "36/74",
     "condition": ">= 30 forward initiation episodes",
     "check": lambda: (lambda n: (n >= 30, f"n={n}"))(_h8_forward_n())},
    {"verdict": "VWAP: nothing survives the re-cut", "register": "51",
     "condition": "forward fires double from the verdict date, or the "
                  "first monthly review (~2026-09-22)",
     "check": None},
    {"verdict": "quadrant persistence: class doesn't predict next close",
     "register": "68/74",
     "condition": "forward quadrant n doubles (~1400 bars/quadrant)",
     "check": None},
)


def unbuilt_block(latest_register, today=None):
    # ages count from the emission date (Order 02 item 0.g), never from
    # the wall clock
    today = dt.date.fromisoformat(today) if today else emission_day()
    rows = []
    for u in sorted(UNBUILT_PREREGS, key=lambda x: x["register"]):
        age_r = latest_register - u["register"]
        age_d = (today - dt.date.fromisoformat(
            u["prereg_date"])).days
        rows.append({**u, "age_registers": age_r, "age_days": age_d,
                     "loud": bool(age_r > 10 and not
                                  u["tag"].startswith("parked"))})
    return rows


def expiry_crossed():
    out = []
    for e in EXPIRY_CHECKS:
        if e["check"] is None:
            out.append({**{k: e[k] for k in ("verdict", "register",
                                             "condition")},
                        "crossed": None, "current": "not machine-"
                        "checkable as written (hand row stands)"})
        else:
            crossed, cur = e["check"]()
            out.append({**{k: e[k] for k in ("verdict", "register",
                                             "condition")},
                        "crossed": bool(crossed), "current": cur})
    return out


def latest_register():
    txt = open(os.path.join(ROOT, "audit",
                            "strategy_findings_and_risks.md")).read()
    import re
    return max(int(x) for x in re.findall(r"^(\d+)\.\s\*\*", txt,
                                          re.M))


# (D) parked threads whose standing null lives in prose (no live JSON)
PARKED_STATIC = (
    {"thread": "VWAP conditioner", "register": "51",
     "standing_null": "nothing survives the re-cut (-0.9pp)",
     "expiry": "re-read when forward fires double from the verdict date, "
               "or at the first monthly review"},
    {"thread": "ORB, EMA levels", "register": "51",
     "standing_null": "examined-and-parked, no artifact",
     "expiry": "revisitable by re-registration"},
    {"thread": "drift census", "register": "51",
     "standing_null": "no base-rate change", "expiry": "self-expiring on change"},
    {"thread": "flip gate", "register": "44",
     "standing_null": "NOT PASSED (procedural)",
     "expiry": "re-openable only by re-registration"},
)


def _load(name, base=SB):
    p = os.path.join(base, name)
    return json.load(open(p)) if os.path.exists(p) else {}


def clearing_cells(pmw, survey, jsurvey, events, srg, tp, h6, capture,
                   anatomy=None, stress=None, vol=None):
    """(A) every cell clearing a null on the current emission."""
    out = []
    for key, c in (stress or {}).get("scalp_split", {}).items():
        if c.get("clears"):
            instr, arm, w = key.split("|")
            out.append({"key": f"stress:{key}",
                        "source": "stress_state.md",
                        "instrument": instr, "window": w,
                        "cell": f"{arm} by stress state",
                        "statistic": "best-worst state median gap",
                        "value": f"{c['gap']} ({c['best_state']})",
                        "n": sum(v["n"] for v in c["states"].values()),
                        "percentile": None,
                        "null": "day-state permutation p95"})
    for c in (anatomy or {}).get("claims", []):
        out.append({"key": f"anatomy:{c['tf']}|{c['side']}|{c['window']}"
                           f"|{c['metric']}",
                    "source": "zone_anatomy.md",
                    "instrument": ", ".join(c["legs"]),
                    "window": c["window"],
                    "cell": f"{c['metric']} in-zone ({c['tf']}/{c['side']})",
                    "statistic": "anatomy shift (>=3-of-4 legs)",
                    "value": "; ".join(f"{s:+g}" for s in c["shifts"]),
                    "n": len(c["legs"]), "percentile": None,
                    "null": "two-sided in/out permutation p95, per leg"})
    for mkey, m in (pmw.get("markets") or {}).items():
        instr, win = mkey.split("|")
        for c in m.get("cells", []):
            if c.get("tail_carried"):
                continue
            for stat, flag, pct in (("win_rate", "beats_field_null_win",
                                     "sel_pct_win"),
                                    ("median", "beats_field_null_median",
                                     "sel_pct_median")):
                if c.get(flag):
                    cell = f"{c['variant']} x {c['session']} x {c['slot']}"
                    out.append({
                        "key": f"pmw:{instr}|{win}|{c['variant']}|"
                               f"{c['session']}|{c['slot']}:{stat}",
                        "source": "per_market_watch.md",
                        "instrument": instr, "window": win, "cell": cell,
                        "statistic": stat, "value": c[stat], "n": c["n"],
                        "n_distinct": c.get("n_distinct"),
                        "percentile": c[pct],
                        "null": "field best-of selection null p95"})
    for h in pmw.get("ladder_handoffs", []):
        if h.get("beats_field_null"):
            out.append({"key": f"handoff:{h['instrument']}|{h['arm']}|"
                               f"{h['statistic']}",
                        "source": "scalp_tp_ladder.md (via WATCH hand-offs)",
                        "instrument": h["instrument"], "window": "forward",
                        "cell": f"{h['arm']} @ {h['rung']:g}xATR",
                        "statistic": h["statistic"], "value": h["value"],
                        "n": h["n"], "percentile": h["sel_pct"],
                        "null": h["null_kind"]})
    for c in pmw.get("census_watch", []):
        if c.get("beats_field_null"):
            out.append({"key": f"census:{c['instrument']}|{c['window']}|"
                               f"{c['signal']}",
                        "source": "bar_persistence.md (via WATCH census clears)",
                        "instrument": c["instrument"], "window": c["window"],
                        "cell": f"{c['signal']} net reach 0.5xATR@5",
                        "statistic": "net_reach_pct",
                        "value": c["net_reach_pct"], "n": c["n"],
                        "percentile": c["sel_pct"],
                        "null": "census signal-label selection null p95"})
    for res in survey.get("results", []):
        instr = res["instrument"]
        cons = (res.get("null") or {}).get("consistency") or {}
        if cons.get("field_significant"):
            out.append({"key": f"survey-field:{instr}:consistency",
                        "source": "narrative_survey.md",
                        "instrument": instr, "window": "both",
                        "cell": "consistency field count",
                        "statistic": "qualifying pairs",
                        "value": cons.get("actual_qualifying_pairs"),
                        "n": cons.get("candidate_pairs"),
                        "percentile": cons.get("percentile_vs_null"),
                        "null": "pair-count permutation null p95"})
        for ck, c in (res.get("cells") or {}).items():
            if c.get("survey_notable") or c.get("consistency_notable"):
                route = "+".join(r for r, f in (("EXT", "survey_notable"),
                                                ("CONS", "consistency_notable"))
                                 if c.get(f))
                out.append({"key": f"survey:{instr}|{ck}",
                            "source": "narrative_survey.md",
                            "instrument": instr,
                            "window": ck.split("|")[2], "cell": ck,
                            "statistic": f"lift_pp ({route})",
                            "value": c.get("lift_pp"), "n": c.get("n"),
                            "percentile": None,
                            "null": "survey extremity / consistency null"})
    conc = jsurvey.get("concentration") or {}
    if conc.get("percentile_vs_null") is not None \
            and conc["percentile_vs_null"] > 95:
        out.append({"key": "jsurvey:concentration",
                    "source": "journal_survey.md", "instrument": "pooled",
                    "window": "both", "cell": "max positive cells in one variant",
                    "statistic": "concentration",
                    "value": conc.get("observed_max"),
                    "n": conc.get("measurable_cells"),
                    "percentile": conc["percentile_vs_null"],
                    "null": "variant-label permutation p95"})
    for i, q in enumerate(jsurvey.get("question_candidates") or []):
        out.append({"key": "jsurvey:candidate:" + "|".join(
                        str(q.get(k)) for k in sorted(q) if k != "n"),
                    "source": "journal_survey.md", "instrument": "pooled",
                    "window": "both", "cell": json.dumps(q, default=str)[:80],
                    "statistic": "question candidate", "value": None,
                    "n": q.get("n"), "percentile": None,
                    "null": "session floors + concentration"})
    for src, art, label in (("event", events, "event_clock.md"),
                            ("srg", srg, "scalp_risk_grid.md"),
                            ("tp", tp, "scalp_tp_ladder.md"),
                            ("vol", vol or {}, "vol_regime.md")):
        for cell, c in (art.get("candidates") or {}).items():
            for leg in c.get("clearing", []):
                lg = (c.get("legs") or {}).get(leg, {})
                out.append({"key": f"{src}:{cell}|{leg}", "source": label,
                            "instrument": leg, "window": "forward",
                            "cell": cell, "statistic": c.get("grade", "cell"),
                            "value": lg.get("gap_pp", lg.get("net_delta",
                                                             lg.get("median"))),
                            "n": lg.get("n"), "percentile": None,
                            "null": "per-leg null p95 / member band"})
    for c in h6.get("candidates") or []:
        out.append({"key": f"h6:candidate:{c}", "source": "h6_refinement.md",
                    "instrument": "scalp", "window": "forward",
                    "cell": str(c), "statistic": "candidate", "value": None,
                    "n": None, "percentile": None, "null": "cell budget"})
    lb = h6.get("luck_budget") or {}
    if (lb.get("percentile_vs_null") or 0) > 95:
        out.append({"key": "h6:luck_budget", "source": "h6_refinement.md",
                    "instrument": "scalp", "window": "forward",
                    "cell": "field count of qualifying splits",
                    "statistic": "field count",
                    "value": lb.get("observed_qualifying"),
                    "n": lb.get("measurable_cells"),
                    "percentile": lb["percentile_vs_null"],
                    "null": "label permutation p95"})
    elb = events.get("luck_budget") or {}
    if (elb.get("percentile_vs_null") or 0) > 95:
        out.append({"key": "event:luck_budget", "source": "event_clock.md",
                    "instrument": "all", "window": "both",
                    "cell": "field count of qualifying window splits",
                    "statistic": "field count",
                    "value": elb.get("observed_qualifying"),
                    "n": elb.get("measurable_cells"),
                    "percentile": elb["percentile_vs_null"],
                    "null": "label permutation p95"})
    for instr, v in (capture.get("per_instrument") or {}).items():
        lb = v.get("luck_budget") or {}
        if (lb.get("percentile_vs_null") or 0) > 95:
            out.append({"key": f"capture:{instr}:luck", "source": "capture_study.md",
                        "instrument": instr, "window": "both",
                        "cell": "quiet/loud differentiating pairs",
                        "statistic": "field count", "value": lb.get("observed"),
                        "n": v.get("n_base"),
                        "percentile": lb["percentile_vs_null"],
                        "null": "tape-label permutation p95"})
        g = (v.get("regime_gate") or {}).get("gate") or {}
        if g.get("PASS"):
            out.append({"key": f"capture:{instr}:regime_gate",
                        "source": "capture_study.md", "instrument": instr,
                        "window": "both", "cell": "R-SCOPED-BE gate",
                        "statistic": "ranging BE@0.25 per-trade delta",
                        "value": g.get("ranging_per_trade_delta"),
                        "n": g.get("ranging_n"),
                        "percentile": g.get("percentile_vs_null"),
                        "null": "member band + regime-label permutation"})
    return out


def watch_entries(pmw, events, srg, h6, forensics, anatomy=None):
    """(B) WATCH / glint entries — listed, never rules."""
    out = []
    for r in (anatomy or {}).get("watch_rows", []):
        out.append({"key": f"anatomy-watch:{r['instrument']}|{r['tf']}"
                           f"|{r['side']}|{r['window']}|{r['metric']}",
                    "kind": "anatomy finding",
                    "source": "zone_anatomy.md",
                    "entry": f"{r['instrument']} {r['metric']} in-zone "
                             f"({r['tf']}/{r['side']}, {r['window']})",
                    "legs": r["instrument"],
                    "status": f"shift {r['shift']:+g} (pct {r['pct_vs_null']}); "
                              f"sel-pct {r['sel_pct']} — "
                              f"{'beats' if r['beats_selection'] else 'inside'} "
                              "the field's best fake"})
    for c in pmw.get("candidate_pool", []):
        out.append({"key": f"pool:{c['cell']}", "kind": "candidate pool",
                    "source": "per_market_watch.md", "entry": c["cell"],
                    "legs": c["legs"],
                    "status": ("mechanism EMPTY" if not c.get("mechanism")
                               else "mechanism written")})
    cells = {}
    for mkey, m in (pmw.get("markets") or {}).items():
        instr, win = mkey.split("|")
        for c in m.get("cells", []):
            cells[(instr, win, c["variant"], c["session"], c["slot"])] = c
    for hk in HELD:
        c = cells.get(hk)
        st = ("not on the page this emission" if not c else
              f"n={c['n']} ({c.get('n_distinct', c['n'])} distinct) "
              f"sel-pct win {c['sel_pct_win']} / median "
              f"{c['sel_pct_median']}; condition (b) "
              f"{'MET' if (c['beats_field_null_win'] or c['beats_field_null_median']) and not c['tail_carried'] else 'unmet'}")
        out.append({"key": "held:" + "|".join(hk), "kind": "HELD sentence",
                    "source": "per_market_watch.md",
                    "entry": f"{hk[0]} {hk[2]} x {hk[3]}", "legs": hk[0],
                    "status": st})
    for h in pmw.get("ladder_handoffs", []):
        out.append({"key": f"handoff:{h['instrument']}|{h['arm']}|{h['statistic']}",
                    "kind": "ladder hand-off", "source": "scalp_tp_ladder.md",
                    "entry": f"{h['instrument']} {h['arm']} best {h['statistic']} "
                             f"@ {h['rung']:g}x", "legs": h["instrument"],
                    "status": f"n={h['n']} sel-pct {h['sel_pct']} "
                              f"{'beats null' if h['beats_field_null'] else 'inside null'}"})
    for c in pmw.get("census_watch", []):
        out.append({"key": f"census:{c['instrument']}|{c['window']}|{c['signal']}",
                    "kind": "census clear", "source": "bar_persistence.md",
                    "entry": f"{c['instrument']} {c['signal']} {c['window']} "
                             "net reach 0.5xATR@5", "legs": c["instrument"],
                    "status": (f"n={c['n']} sel-pct {c['sel_pct']} "
                               f"{'beats null' if c['beats_field_null'] else 'inside null'}"
                               if c["measurable"] else
                               f"unmeasurable n={c['n']} "
                               f"({c['n_to_measurable']} to go)")})
    for src, art, label in (("event", events, "event_clock.md"),
                            ("srg", srg, "scalp_risk_grid.md")):
        for cell, c in (art.get("candidates") or {}).items():
            if c.get("grade") == "glint":
                out.append({"key": f"{src}-glint:{cell}", "kind": "glint",
                            "source": label, "entry": cell,
                            "legs": ", ".join(c.get("clearing", [])),
                            "status": f"glint ({len(c.get('clearing', []))} of "
                                      f"{len(c.get('legs') or {})} legs)"})
    for g in h6.get("glints") or []:
        out.append({"key": f"h6-glint:{g}", "kind": "glint",
                    "source": "h6_refinement.md", "entry": str(g),
                    "legs": "scalp", "status": "glint"})
    fw = {}
    for instr, v in (forensics.get("per_instrument") or {}).items():
        w = v.get("watch") or []
        if w:
            near = sorted(w, key=lambda r: r.get("n_to_measurable", 999))[:3]
            fw[instr] = {"count": len(w),
                         "nearest": [f"{r['sentence']} {r['variant']} "
                                     f"{r['session']} {r['feature']}={r['value']} "
                                     f"({r['n_to_measurable']} to go)"
                                     for r in near]}
    return out, fw


def bench_status(capture, tp, pmw, zone3):
    """(C) benched candidates, gate status read live where it exists."""
    out = []
    gates = {}
    for instr, v in (capture.get("per_instrument") or {}).items():
        g = (v.get("regime_gate") or {}).get("gate") or {}
        gates[instr] = ("PASS" if g.get("PASS") else
                        f"not passed (pct {g.get('percentile_vs_null')})")
    tpc = sum(1 for c in (tp.get("candidates") or {}).values()
              if c.get("grade") == "candidate")
    slots = sum(1 for c in pmw.get("candidate_pool", [])
                if not c.get("mechanism"))
    held = [w for w in pmw.get("_held", [])]
    z3 = zone3.get("results") or []
    for b in BENCH:
        live = b["live"]
        if live == "capture_gate":
            st = "; ".join(f"{k} {v}" for k, v in sorted(gates.items())) \
                or "no emission"
        elif live == "tp_candidates":
            st = f"{tpc} target rung(s) clearing >= 3 of 4 legs"
        elif live == "pool_slots":
            st = f"{slots} of {len(pmw.get('candidate_pool', []))} slots EMPTY"
        elif live == "held":
            st = "; ".join(held) or "see WATCH section"
        elif live == "zone_v3":
            st = ("; ".join(f"{r['instrument']} {r.get('scarcity', {}).get('verdict', '?')}"
                            for r in z3) if z3 else "not yet emitted")
        else:
            st = "gated (no live artifact)"
        out.append({**{k: v for k, v in b.items() if k != "live"},
                    "status": st})
    return out


def parked_state(zone, cofire_reread):
    """(D) parked threads — the standing null as the artifact states it."""
    out = []
    for res in zone.get("results") or []:
        a = res["ladder"].get(res["null_anchor_rung"], {})
        p = a.get("pooled") or {}
        cells = []
        for w in ("backtest", "forward"):
            c = p.get(f"{w}|in") or {}
            if c.get("lift_pp") is not None:
                cells.append(f"{w} in-zone {c['lift_pp']:+.1f}pp (n{c['n']})")
        out.append({"thread": f"H4 key-zone census v2 — {res['instrument']}",
                    "register": "97",
                    "standing_null": "; ".join(cells) or "no measurable cell",
                    "expiry": "revisitable only by re-registration on new "
                              "evidence (v3 is a new definition, register 111)"})
    if cofire_reread:
        out.append({"thread": "co-fire census", "register": "88 item 7",
                    "standing_null": f"{len(cofire_reread.get('qualifying_pairs') or [])} "
                                     f"qualifying pairs of "
                                     f"{len(cofire_reread.get('measurable_pairs') or [])} "
                                     "measurable (dated re-read)",
                    "expiry": "accrual decides; archive-bound after the sitting"})
    out.extend(dict(p) for p in PARKED_STATIC)
    return out


DATED_BY = "tape_cutoff"


def emission_day(root=None):
    """The emission date (operator ruling 2026-12-29, Order 02 item 0.g):
    THE RUN'S TAPE CUTOFF DATE — the UTC date of the latest 1M bar in the
    clean store, across instruments — never the wall clock, so a run that
    crosses midnight, a re-run and a checkpoint restore all date
    themselves alike. A detached run passes the cutoff it pinned at its
    start (VC_TAPE_CUTOFF_DATE); otherwise the store is read."""
    env = os.environ.get("VC_TAPE_CUTOFF_DATE")
    if env:
        return dt.date.fromisoformat(env)
    return dt.date.fromisoformat(tape_cutoff_date(root or ROOT))


def tape_cutoff_date(root):
    """UTC date of the last 1M bar (its open time) over every instrument
    in root's clean store."""
    last = None
    clean = os.path.join(root, "clean_finsa")
    for f in sorted(os.listdir(clean)):
        if not f.endswith("_1min.csv"):
            continue
        with open(os.path.join(clean, f), "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 4096))
            ts = fh.read().decode().strip().splitlines()[-1].split(",")[0]
        last = ts if last is None or ts[:19] > last[:19] else last
    return last[:10]


def same_emission(line, date, tape=None):
    """Is this ledger line the emission being written? Lines dated by
    tape cutoff: the same date. Lines written before Order 02 were dated
    by the wall clock and are HISTORY, kept as recorded — except the one
    whose session-date stamp equals this emission's, which is this very
    emission under the old dating."""
    if line.get("dated_by") == DATED_BY:
        return line.get("date") == date
    stamp = (line.get("tape") or {}).get("current")
    want = (tape or {}).get("current")
    return bool(stamp and want and ":" in str(stamp) and stamp == want)


def load_ledger(path=LEDGER):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path) if l.strip()]


# register 148 (operator ruling 2026-11-28 item 2): every cell keyed on
# an event-clock or time-of-day slot restarts its >= 6-emission clock at
# register 140 — the first native-slot emission. (date, register)
REBASE = ("2026-11-17", 140)
EMISSION_CLOCK = 6            # the house >= 6-emissions rule
_SLOT_TAGS = ("open15", "open30", "close15", "close30")


# register 154 (operator ruling 2026-12-22, rule 1): an emission counts
# toward a >= 6 clock only when the artifact's inputs contain tape
# absent from its last COUNTED emission; same-tape re-runs do not count.
# register 156 (operator ruling 2026-12-23, item 1): THE TAPE STAMP IS A
# HASH OF THE SESSION DATES PRESENT IN THE INPUTS — the distinct UTC
# open dates of the journal rows a forward reader may read (ex-lockbox,
# outside any unspent sealed window) — not the journal's last open day.
# The last-open-day key missed tape that arrives INSIDE the span: the
# spend of 2026-12 put Dec 1-14 into every reader's inputs while the
# last open day stayed 2026-12-18. A stamp reads "<sha12>:<n dates>".
# Two families, because five artifacts read the PREVIOUS campaign's
# journal until the campaign was reordered (register 154, rule 2):
#   current — everything that read the campaign's own journal;
#   lagged  — vol regime, vol pause, open pause, vol floor, stress organ.
# From the reorder on the two stamps are the same by construction
# (journal_io asserts every reader saw the final journal).
# Emissions before the stamp existed are re-derived from the journal on
# disk: (last open day the family's journal held, sealed windows already
# spent on that day). None = STALE-JOURNAL, uncounted.
TAPE_BACKFILL = {
    # lagged copies read the 2026-11-09 journal: STALE-JOURNAL, uncounted
    "2026-11-17": {"current": ("2026-11-13", ("2026-09",)), "lagged": None},
    # lagged copies read the 2026-11-17 journal (tape through 11-13)
    "2026-12-20": {"current": ("2026-12-18", ("2026-09",)),
                   "lagged": ("2026-11-13", ("2026-09",))},
    # a same-tape re-run for the current family; the lagged copies' first
    # read of the December tape (Dec 1-14 still sealed)
    "2026-12-22": {"current": ("2026-12-18", ("2026-09",)),
                   "lagged": ("2026-12-18", ("2026-09",))},
    # the post-spend emission: the same last open day, ten more session
    # dates in the inputs — it COUNTS (operator ruling 2026-12-23)
    "2026-12-23": {"current": ("2026-12-18", ("2026-09", "2026-12")),
                   "lagged": ("2026-12-18", ("2026-09", "2026-12"))},
}
LAGGED_SOURCES = ("vol", "stress")     # INSIGHTS key sources in the
#                                        lagged family


def clock_family(key):
    return ("lagged" if key.split(":", 1)[0] in LAGGED_SOURCES
            else "current")


def sessions_stamp(dates):
    """The tape stamp of a set of session dates: '<sha12>:<n>'."""
    import hashlib
    ds = sorted(set(dates))
    return (hashlib.sha256("\n".join(ds).encode()).hexdigest()[:12]
            + f":{len(ds)}")


def input_dates(journal_dates, through=None, spent=None):
    """The session dates a forward reader's inputs hold: the journal's
    ex-lockbox open dates, up to `through`, outside every sealed window
    not in `spent` (default: the ledger in force today)."""
    import pandas as pd
    from engine import store_loader as sl
    spent = sl.SPENT_SEALED if spent is None else tuple(spent)
    out = set()
    for d in journal_dates:
        if through is not None and d > through:
            continue
        t = pd.Timestamp(d, tz="UTC")
        if (t >= sl.SEALED_SCHEDULE_START and t.month in sl.SEALED_MONTHS
                and t.day <= sl.SEALED_DAYS and d[:7] not in spent):
            continue
        out.add(d)
    return out


_JOURNAL_DATES = None


def journal_dates():
    """Distinct ex-lockbox UTC open dates in the journal on disk."""
    global _JOURNAL_DATES
    if _JOURNAL_DATES is None:
        from backtest.journal_io import open_journal
        from engine.store_loader import in_lockbox_span
        p = os.path.join(ROOT, "reports", "trades.csv")
        keep = set()
        for r in csv.DictReader(l for l in open_journal(p, __file__)
                                if not l.startswith("#")):
            d = r["open_ts"][:10]
            if d not in keep and not in_lockbox_span(r["open_ts"]):
                keep.add(d)
        _JOURNAL_DATES = keep
    return _JOURNAL_DATES


def journal_tape():
    """The emission's tape stamp: the session dates in today's inputs."""
    ds = input_dates(journal_dates())
    return sessions_stamp(ds) if ds else None


def tape_of(line, family, dates_fn=None):
    """An emission's tape stamp for a family (None = not countable).
    A back-filled emission is re-derived from the journal on disk."""
    bf = TAPE_BACKFILL.get(line.get("date"))
    if bf is not None:
        spec = bf.get(family)
        if spec is None:
            return None
        through, spent = spec
        ds = input_dates((dates_fn or journal_dates)(), through, spent)
        return sessions_stamp(ds)
    return (line.get("tape") or {}).get(family)


def emission_clock(ledger, family, since=None, dates_fn=None):
    """Rule 1, re-keyed at register 156. Walk the emissions from `since`
    (default: the register-140 re-basing) in date order; one counts when
    its tape stamp — the hash of the session dates in its inputs —
    differs from the last counted emission's.
    -> [{date, tape, counted, why}]"""
    since = since or REBASE[0]
    out, last = [], None
    for l in sorted(ledger, key=lambda x: x["date"]):
        if l["date"] < since:
            continue
        t = tape_of(l, family, dates_fn)
        if t is None:
            out.append({"date": l["date"], "tape": None, "counted": False,
                        "why": "stale journal or no tape stamp"})
        elif last is not None and t == last:
            out.append({"date": l["date"], "tape": t, "counted": False,
                        "why": "same session dates as the last counted "
                               "emission"})
        else:
            out.append({"date": l["date"], "tape": t, "counted": True,
                        "why": "session dates absent from the last "
                               "counted emission" if last else "first "
                               "emission on the clock"})
            last = t
    return out


def counted(ledger, family, since=None, dates_fn=None):
    return sum(e["counted"]
               for e in emission_clock(ledger, family, since, dates_fn))


def slot_keyed(key):
    """A page key whose cell is defined by an auction or time-of-day
    slot: event-clock auction cells, and every per-market WATCH / pool
    cell (its slot dimension — 'none' included, since rows move in and
    out of it when tags move). News and held-through cells are
    calendar-keyed, not slot-keyed (IMPLEMENTER READING, FLAGGED)."""
    src = key.split(":", 1)[0]
    if src in ("pmw", "pool"):
        return True
    if src in ("event", "event-glint"):
        return any(f"|{t}" in key or key.endswith(t) for t in _SLOT_TAGS)
    return "tod" in key.split(":", 1)[-1].split("|")


def rebase_record(ledger):
    """The register-140 emission against the one before it, from the
    ledger: a RE-BASING, never crossed/died."""
    ledger = sorted(ledger, key=lambda l: l["date"])
    at = [l for l in ledger if l["date"] >= REBASE[0]]
    before = [l for l in ledger if l["date"] < REBASE[0]]
    if not at or not before:
        return None
    a, b = set(at[0]["clearing"]), set(before[-1]["clearing"])
    return {"date": at[0]["date"], "previous_date": before[-1]["date"],
            "register": REBASE[1], "entered": len(a - b),
            "left": len(b - a), "carried": len(a & b),
            "emissions_since": len(at)}


def delta(prev, clearing_keys, watch_keys, today):
    """(E) crossed / aged / died vs the previous emission; first-seen
    dates ride forward — except slot-keyed cells, whose clock restarts
    at the register-140 re-basing (register 148)."""
    p_clear = set(prev.get("clearing", [])) if prev else set()
    p_watch = set(prev.get("watch", [])) if prev else set()
    first = dict((prev or {}).get("first_seen", {}))
    for k in set(clearing_keys) | set(watch_keys):
        first.setdefault(k, today)
    for k, v in first.items():
        if v < REBASE[0] and slot_keyed(k):
            first[k] = min(REBASE[0], today) if today >= REBASE[0] else v
    return {"crossed": sorted(set(clearing_keys) - p_clear),
            "aged": sorted(set(clearing_keys) & p_clear),
            "died": sorted(p_clear - set(clearing_keys)),
            "watch_new": sorted(set(watch_keys) - p_watch),
            "watch_died": sorted(p_watch - set(watch_keys)),
            # sorted: the union above iterates a set, whose order varied
            # from run to run (Order 02 item 0.f — deterministic writers)
            "first_seen": dict(sorted(first.items())),
            "rebased": bool(prev and prev.get("date", "") < REBASE[0]
                            <= today),
            "previous_date": (prev or {}).get("date")}


def age_weeks(first_seen, key, today):
    d0 = dt.date.fromisoformat(first_seen.get(key, today))
    return (dt.date.fromisoformat(today) - d0).days // 7


def build(today, prev=None):
    pmw = _load("per_market_watch.json")
    survey = _load("narrative_survey.json")
    jsurvey = _load("journal_survey.json")
    events = _load("event_clock.json")
    srg = _load("scalp_risk_grid.json")
    tp = _load("scalp_tp_ladder.json")
    h6 = _load("h6_refinement.json")
    capture = _load("capture_study.json")
    zone = _load("zone_census.json")
    zone3 = _load("zone_census_v3.json")
    anatomy = _load("zone_anatomy.json")
    stress = _load("stress_state.json")
    vol = _load("vol_regime.json")
    cofr = _load("cofire_reread_2026-08-28.json",
                 os.path.join(ROOT, "reports", "archive"))   # reg 126
    forensics = _load("forensics.json",
                      os.path.join(ROOT, "reports", "forensics"))
    clearing = clearing_cells(pmw, survey, jsurvey, events, srg, tp, h6,
                              capture, anatomy, stress, vol)
    watch, fwatch = watch_entries(pmw, events, srg, h6, forensics,
                                  anatomy)
    pmw["_held"] = [w["status"] for w in watch if w["kind"] == "HELD sentence"]
    bench = bench_status(capture, tp, pmw, zone3)
    parked = parked_state(zone, cofr)
    d = delta(prev, [c["key"] for c in clearing], [w["key"] for w in watch],
              today)
    for c in clearing:
        c["age_weeks"] = age_weeks(d["first_seen"], c["key"], today)
    for w in watch:
        w["age_weeks"] = age_weeks(d["first_seen"], w["key"], today)
    jt = journal_tape()
    tape = {"current": jt, "lagged": jt}
    led = [l for l in load_ledger() if not same_emission(l, today, tape)]
    now = {"date": today, "tape": tape, "dated_by": DATED_BY,
           "clearing": [c["key"] for c in clearing]}
    d["rebase"] = rebase_record(led + [now])
    d["tape"] = tape
    d["clock"] = {fam: emission_clock(led + [now], fam)
                  for fam in ("current", "lagged")}
    d["slot_keyed_clearing"] = sum(1 for c in clearing
                                   if slot_keyed(c["key"]))
    return {"date": today, "clearing": clearing, "watch": watch,
            "forensics_watch": fwatch, "bench": bench, "parked": parked,
            "unbuilt_prereg": unbuilt_block(latest_register(), today),
            "expiry_crossed": expiry_crossed(),
            "delta": d}


def _emit(art, head):
    d = art["delta"]
    L = ["# INSIGHTS — the weekly index (GENERATED by backtest.insights)", "",
         "Terms: [docs/GLOSSARY.md](docs/GLOSSARY.md).", "",
         f"Engine `{head[:9]}` — emission {art['date']}; previous "
         f"{d['previous_date'] or 'none (founding emission)'}. AN INDEX, "
         "NEVER EVIDENCE (register 109): nothing gains evidential status by "
         "appearing here — every line points at a stamped artifact and "
         "carries that artifact's own statistic, n and null. Statistic "
         "shapes are the sources' (74-B). Ages are weeks since first "
         "appearance in this ledger (founding emission = 0). Ex-lockbox "
         "throughout (the sources are). Nothing advances from this page.",
         ""]
    L += ["## A. Cells clearing a null on this emission "
          f"({len(art['clearing'])})", "",
          "| source | instrument | window | cell | statistic | value | n "
          "| percentile | null | age (w) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for c in art["clearing"]:
        nd = c.get("n_distinct")
        ncell = (f"{c['n']} ({nd})" if nd is not None and nd != c["n"]
                 else c["n"])
        L.append(f"| {c['source']} | {c['instrument']} | {c['window']} "
                 f"| {c['cell']} | {c['statistic']} | {c['value']} | {ncell} "
                 f"| {c['percentile'] if c['percentile'] is not None else '—'} "
                 f"| {c['null']} | {c['age_weeks']} |")
    if not art["clearing"]:
        L.append("| (no cell clears any null this emission) | | | | | | | | | |")
    L += ["", f"## B. WATCH / glint entries ({len(art['watch'])}) — listed, "
          "never rules; age = weeks since first appearance here", "",
          "| kind | source | entry | legs | status | age (w) |",
          "|---|---|---|---|---|---|"]
    for w in art["watch"]:
        L.append(f"| {w['kind']} | {w['source']} | {w['entry']} | {w['legs']} "
                 f"| {w['status']} | {w['age_weeks']} |")
    if art["forensics_watch"]:
        L += ["", "Forensics WATCH list (reports/forensics/; thin cells "
              "tracked to measurability):", ""]
        for instr, v in sorted(art["forensics_watch"].items()):
            L.append(f"- {instr}: {v['count']} rows; nearest to measurable — "
                     + "; ".join(v["nearest"]))
    L += ["", "## C. Benched candidates — gate status", "",
          "| candidate | register | gate | status this emission |",
          "|---|---|---|---|"]
    for b in art["bench"]:
        L.append(f"| {b['candidate']} | {b['register']} | {b['gate']} "
                 f"| {b['status']} |")
    L += ["", "## D. Parked threads — standing-null state", "",
          "| thread | register | standing null (current emission) | expiry / "
          "re-open condition |", "|---|---|---|---|"]
    for p in art["parked"]:
        L.append(f"| {p['thread']} | {p['register']} | {p['standing_null']} "
                 f"| {p['expiry']} |")
    def _keys(ks, cap=25):
        if not ks:
            return ""
        s = " — " + "; ".join(ks[:cap])
        return s + (f"; … (+{len(ks) - cap} more, in insights.json)"
                    if len(ks) > cap else "")
    founding = d["previous_date"] is None
    rb = d.get("rebase")
    L += ["", f"## E. DELTA since {d['previous_date'] or 'the founding emission'}",
          ""]
    if rb:
        L += [f"- RE-BASED at register {rb['register']} (operator ruling "
              f"2026-11-28, register 148): the {rb['date']} emission was "
              "the first on native-zone slots, and it also carried a "
              "longer tape and calendar. Against "
              f"{rb['previous_date']} it reads **re-based** — "
              f"{rb['entered']} keys entered, {rb['left']} left, "
              f"{rb['carried']} carried — never crossed/died. Every "
              "slot-keyed cell (event-clock auction cells; per-market "
              "WATCH and pool cells) restarted its emission clock there; "
              f"{d.get('slot_keyed_clearing', 0)} slot-keyed keys clear "
              "today."]
        L += ["- THE NATIVE EMISSION CLOCK (register 154, rule 1): an "
              "emission counts only when its inputs hold tape absent "
              "from the last counted emission; a same-tape re-run does "
              "not count. RE-KEYED at register 156 (operator ruling "
              "2026-12-23): the tape stamp is a hash of the SESSION "
              "DATES present in the inputs (sha12:count), not the "
              "journal's last open day — so the first emission after a "
              "sealed window is spent counts, its inputs holding the "
              f"unsealed fortnight. The house rule is {EMISSION_CLOCK}.",
              "",
              "| family | counted | emission | session dates in inputs "
              "(hash:count) | counts? | why |", "|---|---|---|---|---|---|"]
        names = {"current": "read the campaign's own journal",
                 "lagged": "vol regime, vol pause, open pause, vol floor, "
                           "stress organ"}
        for fam in ("current", "lagged"):
            ck = d.get("clock", {}).get(fam, [])
            n = sum(e["counted"] for e in ck)
            for e in ck:
                L.append(f"| {names[fam]} | {n} of {EMISSION_CLOCK} "
                         f"| {e['date']} | {e['tape'] or '—'} "
                         f"| {'yes' if e['counted'] else 'NO'} "
                         f"| {e['why']} |")
        L.append("")
    if d.get("rebased"):
        L += ["- THIS emission is the re-basing: the three counts below "
              "read ENTERED / CARRIED / LEFT, not crossed / aged / died."]
    L += [f"- CROSSED (clearing now, not last emission): {len(d['crossed'])}"
          + (" — founding emission: every key is CROSSED by construction "
             "(keys in insights.json)" if founding else _keys(d["crossed"])),
          f"- AGED (clearing both emissions): {len(d['aged'])}"
          + _keys(d["aged"]),
          f"- DIED (cleared last emission, not now): {len(d['died'])}"
          + _keys(d["died"]),
          f"- WATCH entries new / gone: {len(d['watch_new'])} / "
          f"{len(d['watch_died'])}"
          + ((" — gone:" + _keys(d["watch_died"])[3:]) if d["watch_died"]
             and not founding else ""),
          "",
          "", "### Unbuilt pre-registrations (register 127 — the "
          "idea-to-data alarm; oldest first; 'pre-registered' without a "
          "build slot or a parked-until tag is not a legal state; an "
          "UNPARKED entry older than 10 registers is LOUD every week "
          "until built or re-parked with a dated reason)", "",
          "| item | register | age (registers / days) | tag |",
          "|---|---|---|---|"]
    for u in art.get("unbuilt_prereg", []):
        loud = "**LOUD: build or re-park** — " if u["loud"] else ""
        L.append(f"| {u['item']} | {u['register']} "
                 f"| {u['age_registers']} / {u['age_days']} "
                 f"| {loud}{u['tag']} |")
    L += ["", "### Expiry sweep (register 126 — negative-verdict "
          "expiries vs current n; a crossed expiry emits its re-read "
          "at the next sitting and can never age silently)", ""]
    for e in art.get("expiry_crossed", []):
        st = ("**EXPIRY-CROSSED**" if e["crossed"] else
              "not crossed" if e["crossed"] is False else "hand-checked")
        L.append(f"- {st}: {e['verdict']} (register {e['register']}; "
                 f"condition: {e['condition']}; current: {e['current']})")
    L += ["",
          "Founding example (register 110): the narrative survey's home "
          "consistency count read 13 of 20 pairs at percentile 100 on the "
          "2026-08-23 emission and 9 of 31 at percentile 89 on the "
          "2026-08-30 emission — a field-level DIED that predates this "
          "ledger; field-level readings are therefore ledger entries "
          "(survey-field keys), so the next such death is dated here.", ""]
    with open(OUT_MD, "w") as f:
        f.write("\n".join(L))


def write_ledger(art, head, path=LEDGER):
    tape = art["delta"].get("tape")
    lines = [l for l in load_ledger(path)
             if not same_emission(l, art["date"], tape)]
    lines.append({"date": art["date"], "dated_by": DATED_BY,
                  "engine_commit": head,
                  "clearing": [c["key"] for c in art["clearing"]],
                  "watch": [w["key"] for w in art["watch"]],
                  "first_seen": art["delta"]["first_seen"],
                  "tape": art["delta"].get("tape")})
    with open(path, "w") as f:
        for l in lines:
            f.write(json.dumps(l, default=str) + "\n")


def main():
    # Programme Plan B-0.ii: dev-slice output never enters this page
    from engine import dev_slice as _dev
    _dev.refuse_dev_files(os.path.join(ROOT, "reports"), "INSIGHTS")
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None,
                    help="emission date (absolute; default: the tape "
                         "cutoff date — Order 02 item 0.g)")
    a = ap.parse_args()
    a.date = a.date or emission_day().isoformat()
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    _jt = journal_tape()
    prior = [l for l in load_ledger()
             if not same_emission(l, a.date, {"current": _jt})]
    prev = prior[-1] if prior else None
    art = build(a.date, prev)
    art = {"STAMP": ("INSIGHTS ledger — an index of what clears, what is "
                     "watched, what is benched, what is parked, and what "
                     "changed; never evidence"),
           "engine_commit": head, **art}
    with open(OUT_JSON, "w") as f:
        json.dump(art, f, indent=2, default=str)
    _emit(art, head)
    write_ledger(art, head)
    d = art["delta"]
    print(f"INSIGHTS ledger -> reports/INSIGHTS.md ({len(art['clearing'])} "
          f"clearing, {len(art['watch'])} watched; delta +{len(d['crossed'])} "
          f"/ ={len(d['aged'])} / -{len(d['died'])})")


if __name__ == "__main__":
    main()
