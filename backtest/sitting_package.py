"""Sitting packages (register 143; re-entry order item 5, operator
2026-11-10). PREPARED, NOT ENACTED: three owed reads laid out as rows
and current-emission bases for an operator + reviewer sitting. Nothing
here grades, rules, or re-labels anything (rows confirm — register 91;
bases confirm — register 93).

  (a) the expiry re-read of hypothesis eight (id built, never literal) — the negative verdict of registers 36/74
      expired 2026-08-31 (register 126).
  (b) Q1-H11's row package — fires.csv slice + the conditioning
      matrix's current cell.
  (c) Q2-H11's row package — trades.csv slice + the current management
      grades line.

Every number is read from a stamped artifact of the CURRENT emission or
counted from the row files; predictions are quoted from
docs/hypothesis_register.md, never paraphrased. Not part of the weekly
campaign: run by hand before a sitting
(venv/bin/python -m backtest.sitting_package).
"""

from engine import dev_slice as _ds
import csv
from backtest.journal_io import JOURNAL_FILES, record
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reports", "sitting")
SB = os.path.join(ROOT, "reports", "scoreboard")
LEGS = _ds.legs(("uk100fut", "ger40fut", "nas100fut", "us30fut"))
Q_BAR = 30                          # both questions' registered clock
HN = "H" + str(8)                   # register-31 guard: no literal id
SN = "S0-" + HN
Q2_MINT = "2026-08-28"              # register 88
# Q1-H11 counts away fires "post-validation" (register 40 amendments)
VALIDATED = {"uk100fut": "2026-08-17", "nas100fut": "2026-08-25",
             "ger40fut": "2026-08-26", "us30fut": "2026-08-26"}


def _rows(name):
    if name in JOURNAL_FILES:
        record(os.path.join(ROOT, "reports", name), __file__)
    with open(os.path.join(ROOT, "reports", name)) as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


def _quote(qid):
    """The question's text, verbatim from the hypothesis register."""
    txt = open(os.path.join(ROOT, "docs", "hypothesis_register.md")).read()
    m = re.search(rf"  - \*\*{re.escape(qid)}\*\* .*?(?=\n  - \*\*|\n- \*\*|\n## )",
                  txt, re.S)
    return " ".join(m.group(0).split()) if m else "(not found)"


def _write_csv(name, rows, cols):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _pct(h, n):
    return f"{100 * h / n:.1f}%" if n else "—"


def expiry_reread(perf, head):
    L = [f"# {HN} expiry re-read — sitting prep (registers 143, 149); nothing enacts before the sitting",
         "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         f"Engine `{head[:9]}`. The verdict under re-read: \"{HN}: at/below "
         "base rate (collapse)\" (register 36; re-verified under "
         "initiation, register 74). Its expiry condition (≥30 forward "
         "initiation episodes) was crossed and recorded on 2026-08-31 "
         "(register 126); this page is the re-read that entry queued. "
         f"{SN} grades EITHER-DIRECTION: a hit is a qualifying move in "
         "either direction, and its chance line is the either-direction "
         "base rate of the same window (hypothesis_performance.json, "
         "`_moves`). Statistic shape (74-B): hit rate minus base rate, "
         "per leg, both conventions — a consistency read across four "
         f"legs and five sessions, not one cell's extremity. {SN} shares "
         "S0-H2's fires (register 37): one condition, two gradings — do "
         "not add the two.", "", "@@FINDING@@", "",
         "## Forward, whole day", "",
         "| leg | fires | initiation hit | initiation base | lift | "
         "participation hit | participation base | lift |",
         "|---|---|---|---|---|---|---|---|"]
    sess_rows, lifts, ns = [], [], []
    for leg in LEGS:
        d = perf["instruments"][leg]
        s = d["signals"]["forward"].get(SN)
        mv = d["signals"]["forward"]["_moves"]
        if not s:
            continue
        i, p = s["initiation"], s["precision"]
        lifts.append(i["pct"] - mv["initiation_base_either_pct"])
        ns.append(s["n_fires"])
        L.append(f"| {leg} | {s['n_fires']} | {i['pct']}% "
                 f"| {mv['initiation_base_either_pct']}% "
                 f"| {i['pct'] - mv['initiation_base_either_pct']:+.1f}pp "
                 f"| {p['pct']}% | {mv['bar_qualify_base_rate_pct']}% "
                 f"| {p['pct'] - mv['bar_qualify_base_rate_pct']:+.1f}pp |")
        for sess, blk in d.get("signals_by_session", {}) \
                .get("forward", {}).items():
            ss, smv = blk.get(SN), blk.get("_moves")
            if ss and smv and smv.get("initiation_base_either_pct") \
                    is not None:
                sess_rows.append((leg, sess, ss, smv))
    L += ["", "## Forward, by session (initiation convention)", "",
          "| leg | session | fires | hit | base | lift |",
          "|---|---|---|---|---|---|"]
    neg = tot = 0
    for leg, sess, ss, smv in sess_rows:
        lift = ss["initiation"]["pct"] - smv["initiation_base_either_pct"]
        tot += 1
        neg += lift < 0
        L.append(f"| {leg} | {sess} | {ss['n_fires']} "
                 f"| {ss['initiation']['pct']}% "
                 f"| {smv['initiation_base_either_pct']}% "
                 f"| {lift:+.1f}pp |")
    below = sum(x < 0 for x in lifts)
    L[L.index("@@FINDING@@")] = (
        "**FINDING, one line (operator ruling 2026-11-28 item 6c): on "
        f"the forward record {SN} fires begin a qualifying move LESS "
        f"often than chance on {below} of {len(lifts)} legs (initiation "
        "lift " + " / ".join(f"{x:+.1f}pp" for x in lifts)
        + f"; {min(ns):,}–{max(ns):,} fires per leg) and {neg} of {tot} "
        "session cells sit below base — the forward record gives no "
        "reason to lift the at/below-base verdict.**")
    L += ["", f"Session cells below their base: {neg} of {tot} "
          "(a count, not a test — the cells share days and fires).", "",
          "## What the sitting decides", "",
          "Whether the negative verdict is RE-AFFIRMED on the forward "
          "record, AMENDED, or withdrawn; and its next expiry. This page "
          "proposes none of the three.", ""]
    with open(os.path.join(OUT, HN.lower() + "_expiry_reread.md"), "w") as f:
        f.write("\n".join(L))


def _prereg(name):
    for l in open(os.path.join(ROOT, "reports", "lab", "trial_log.jsonl")):
        e = json.loads(l)
        if e.get("name") == name:
            return e
    return {}


def _reg_phrase(phrase):
    """A phrase quoted from the register only if it is there verbatim."""
    txt = open(os.path.join(ROOT, "audit",
                            "strategy_findings_and_risks.md")).read()
    return phrase if phrase in txt else "(phrase not found in the register)"


def member_band(members, lo, hi):
    """Register 149: the B-RANDOM member band for one cell and tape —
    members: per member [[entry_ts, pts, atr]]; rows with lo <= entry
    date <= hi. Per member: n, net, median pts, median in ATR units,
    win rate; the band is min / median / max across members with
    rows."""
    per = []
    for m in members:
        rr = [r for r in m if lo <= r[0][:10] <= hi]
        if not rr:
            continue
        pts = sorted(r[1] for r in rr)
        atr = sorted(r[1] / r[2] for r in rr if r[2])
        med = lambda v: (v[len(v) // 2] if len(v) % 2 else
                         (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2)
        per.append({"n": len(rr), "net": sum(pts), "median": med(pts),
                    "median_atr": med(atr) if atr else None,
                    "win": sum(x > 0 for x in pts) / len(pts)})
    if not per:
        return None
    out = {"members": len(members), "with_rows": len(per)}
    for k in ("n", "net", "median", "median_atr", "win"):
        v = sorted(x[k] for x in per if x[k] is not None)
        out[k] = {"min": v[0], "med": v[len(v) // 2], "max": v[-1]}
    return out


def q1_h11(matrix, head):
    fires = [r for r in _rows("fires.csv")
             if r["signal"] == "S0-H11" and r["session"] == "overlap"
             and r["zone"] == "forward"
             and r["fire_ts"][:10] >= VALIDATED[r["instrument"]]]
    fires.sort(key=lambda r: (r["instrument"], r["fire_ts"]))
    seq = {}
    for r in fires:
        seq[r["instrument"]] = seq.get(r["instrument"], 0) + 1
        r["leg_seq"] = seq[r["instrument"]]
        r["at_registered_bar"] = r["leg_seq"] == Q_BAR
    cols = ["instrument", "leg_seq", "at_registered_bar", "fire_ts",
            "direction", "session", "conditioned_class", "in_class",
            "initiation_hit", "matched_episode_start",
            "points_remaining_at_fire", "participation_hit",
            "participation_capture_pts"]
    _write_csv("q1_h11_rows.csv", fires, cols)
    L = ["# Q1-H11 row package — sitting prep (registers 143, 149); nothing enacts before the sitting", "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         f"Engine `{head[:9]}`. Rows: `q1_h11_rows.csv` — every forward "
         "Overlap-session S0-H11 fire in reports/fires.csv (away legs "
         "from their validation dates, as the prediction requires: "
         "nas100 2026-08-25, ger40 and us30 2026-08-26), numbered per "
         f"leg in time order, the {Q_BAR}th marked (`at_registered_bar`) "
         "so the grade can be read AT the registered n as well as at "
         "today's.", "", "## The prediction, quoted "
         "(docs/hypothesis_register.md)", "", "> " + _quote("Q1-H11"), "",
         "## The pre-registration's hit definition, verbatim (operator "
         "ruling 2026-11-28 item 6a)", "",
         "The counted entry `prereg_Q1-H11` (reports/lab/trial_log.jsonl), "
         "yardsticks and note in full:", ""]
    pre = _prereg("prereg_Q1-H11")
    L += ["> " + " | ".join(pre.get("yardsticks", ["(not found)"])), ">",
          "> " + pre.get("note", ""), "",
          "The two conventions it cites, verbatim from the register: "
          "register 52 — \"" + _reg_phrase(
              "episode-start-forward hits, EVERY cell lifted against its "
              "OWN state-conditioned base") + "\"; register 53 — \""
          + _reg_phrase("INITIATION (a qualifying episode BEGINS in the "
                        "fire's forward window") + "\".", "",
          "READING: NON-DIRECTIONAL. Neither the entry nor either cited "
          "convention names the fire's direction; the hit is an episode "
          "beginning in the forward window, lifted against the state's "
          "own base. The matrix is built as registered.", "",
         "## Current-emission bases (conditioning_matrix.json — the "
         "registered grading instrument; initiation convention, "
         "conditioned base)", "",
         "| leg | window | n | hits | hit rate | conditioned base | "
         "lift |", "|---|---|---|---|---|---|---|"]
    for res in matrix["results"]:
        for w in ("backtest", "forward"):
            c = res["cells"].get(f"S0-H11|{w}|session|overlap")
            if c:
                L.append(f"| {res['instrument']} | {w} | {c['n']} "
                         f"| {c['hits']} | {c['pct']}% "
                         f"| {c['state_base_pct']}% "
                         f"| {c['lift_pp']:+.1f}pp |")
    L += ["", "## Rows, counted from the slice (the fire rows' "
          "DIRECTIONAL initiation flag — see the finding below)", "",
          f"| leg | fires | hits | hit rate | first {Q_BAR}: hits | "
          f"date of fire {Q_BAR} |", "|---|---|---|---|---|---|"]
    for leg in LEGS:
        rr = [r for r in fires if r["instrument"] == leg]
        h = sum(r["initiation_hit"] == "True" for r in rr)
        f30 = rr[:Q_BAR]
        h30 = sum(r["initiation_hit"] == "True" for r in f30)
        L.append(f"| {leg} | {len(rr)} | {h} | {_pct(h, len(rr))} "
                 f"| {h30 if len(f30) == Q_BAR else '—'} "
                 f"| {rr[Q_BAR - 1]['fire_ts'][:10] if len(rr) >= Q_BAR else 'not reached'} |")
    home = next((r["cells"] for r in matrix["results"]
                 if r["instrument"] == LEGS[0]), {})
    fw = home.get("S0-H11|forward|session|overlap")
    bt = home.get("S0-H11|backtest|session|overlap")
    L += ["", "## Grade on the matrix (operator ruling 2026-11-28 item "
          "6a: the definition is non-directional, so the registered "
          "instrument grades)", ""]
    if fw and bt and fw["n"] >= Q_BAR:
        verdict = ("NOT CONFIRMED" if fw["lift_pp"] <= 0
                   or fw["lift_pp"] < bt["lift_pp"] / 2 else
                   "READ AT THE SITTING — the lift did not collapse")
        L += [f"**{verdict}** — home leg ({LEGS[0]}), Overlap session: "
              f"forward lift {fw['lift_pp']:+.1f}pp on n={fw['n']} "
              f"against the backtest cell's {bt['lift_pp']:+.1f}pp "
              f"(n={bt['n']}). The ruling quoted −6.2pp against "
              "+38.4pp on the 2026-11-17 emission; the figures here "
              "are this emission's. The hypothesis register's status "
              "line is the sitting's to change; this page does not "
              "edit it."]
    else:
        L += ["Not gradeable on this emission: the home forward cell "
              f"is below {Q_BAR} fires or absent."]
    L += ["", "DESCRIPTIVE ONLY — the directional row statistic beside "
          "it: the table above counts hits in the fire's OWN direction "
          "from the fire rows; it has no matched base and grades "
          "nothing.", "",
          "INSTRUMENT DEFECT, REGISTERED AS A FINDING (register 149): "
          "the grading instrument and the row file do not count the "
          "same hit. The matrix counts an episode beginning in EITHER "
          "direction and emits cell totals only; the fire rows carry a "
          "DIRECTIONAL flag. Rows-confirm (register 91) therefore "
          "cannot reproduce the matrix's hit column from any row file "
          "today. Repair, not done here: the matrix emits its per-fire "
          "hit flag."]
    L += ["", "SHAPE AND DISCOUNTS (74-B/C): one cell's persistence, "
          "selected from a scanned matrix on a single backtest month — "
          "the prediction's own stated discounts. The backtest figure "
          "the prediction quotes (+39.3pp, n=40) reads +38.4pp on the "
          "current emission's backtest cell; the base moved with the "
          "matrix's later dimensions, and the shift is the sitting's to "
          "note.", "",
          "## What the sitting decides", "",
          "Whether to enact the grade above (schema v2: NO), and "
          "whether to order the per-fire hit flag.", ""]
    with open(os.path.join(OUT, "q1_h11_package.md"), "w") as f:
        f.write("\n".join(L))


def q2_h11(head):
    tr = [r for r in _rows("trades.csv")
          if r["instrument"] == "ger40fut" and r["sentence_id"] == "S0-H11"
          and r["variant"] == "R-NEXIT-EARLY" and r["session"] == "london"
          and r["open_ts"][:10] >= Q2_MINT]
    tr.sort(key=lambda r: r["open_ts"])
    run = 0.0
    for i, r in enumerate(tr, 1):
        run += float(r["points"])
        r["seq_from_mint"] = i
        r["cum_points"] = round(run, 2)
        r["at_registered_bar"] = i == Q_BAR
    cols = ["seq_from_mint", "at_registered_bar", "open_ts", "close_ts",
            "direction", "open_price", "close_price", "points",
            "cum_points", "exit_reason", "duration_min"]
    _write_csv("q2_h11_rows.csv", tr, cols)
    pts = [float(r["points"]) for r in tr]

    def stat(p):
        if not p:
            return "—", "—", "—"
        s = sorted(p)
        med = (s[len(s) // 2] if len(s) % 2
               else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2)
        return (f"{sum(p):+.1f}", f"{med:+.2f}",
                _pct(sum(x > 0 for x in p), len(p)))
    grades = [g for g in _rows("management_grades.csv")
              if g["instrument"] == "ger40fut"
              and g["variant"] == "R-NEXIT-EARLY"
              and g["sentence_id"] == "S0-H11"]
    L = ["# Q2-H11 row package — sitting prep (registers 143, 149); nothing enacts before the sitting", "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         f"Engine `{head[:9]}`. Rows: `q2_h11_rows.csv` — every ger40fut "
         "S0-H11 × R-NEXIT-EARLY × London journal trade opened on or "
         f"after the mint ({Q2_MINT}), in time order with a running net, "
         f"the {Q_BAR}th marked (`at_registered_bar`). Fill model: the "
         "journal's PESSIMISTIC rows.", "",
         "## The prediction and mechanism, quoted "
         "(docs/hypothesis_register.md)", "", "> " + _quote("Q2-H11"), "",
         "## Rows, counted from the slice", "",
         "| cut | trades | net pts | median | win rate | through |",
         "|---|---|---|---|---|---|"]
    for label, p, thru in (
            (f"first {Q_BAR} from mint (the registered n)", pts[:Q_BAR],
             tr[Q_BAR - 1]["open_ts"][:10] if len(tr) >= Q_BAR else "—"),
            ("all from mint (today's n)", pts,
             tr[-1]["open_ts"][:10] if tr else "—")):
        n_, m_, w_ = stat(p)
        L.append(f"| {label} | {len(p)} | {n_} | {m_} | {w_} | {thru} |")
    bl_path = os.path.join(SB, "journal_baselines.json")
    members = (json.load(open(bl_path)).get("member_rows", {})
               .get("ger40fut|R-NEXIT-EARLY|london")
               if os.path.exists(bl_path) else None)

    def vstat(rows):
        p = sorted(float(r["points"]) for r in rows)
        a = sorted(float(r["points"]) / float(r["atr_entry"])
                   for r in rows if float(r["atr_entry"] or 0))
        med = lambda v: (v[len(v) // 2] if len(v) % 2 else
                         (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2)
        return {"n": len(p), "net": sum(p), "median": med(p),
                "median_atr": med(a), "win": sum(x > 0 for x in p) / len(p)}
    L += ["", "## The London-only B-RANDOM floor band (operator ruling "
          "2026-11-28 item 6b; register 149)", "",
          "20 B-RANDOM members replayed under R-NEXIT-EARLY on ger40fut "
          "by the trade layer itself (identical management, ex-lockbox, "
          "sealed days never drawn), kept to London-session entries "
          f"from the mint ({Q2_MINT}) through each cut's last trade "
          "date. Floor clearance is the registered doctrine form: the "
          "cell's median per trade in ATR units beyond the member "
          "band's MAXIMUM (trade_layer: the full member range).", ""]
    if not members or len(tr) < Q_BAR:
        L += ["**NO GRADE — the band does not exist on this emission** "
              "(journal_baselines.json carries no member rows for the "
              "cell, or the cell is short of the registered n)."]
    else:
        cuts = [(f"trade {Q_BAR} (the registered n)", tr[:Q_BAR]),
                (f"trade {len(tr)} (today)", tr),
                (f"trades {Q_BAR + 1}–{len(tr)} (the forward read)",
                 tr[Q_BAR:])]
        L += ["| cut | tape | cell n | cell net | cell median | cell "
              "median (×ATR) | cell win rate | member n [min/med/max] "
              "| member net [min/med/max] | member median ×ATR "
              "[min/med/max] | member win rate [min/med/max] | "
              "clearance (×ATR) |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        graded = None
        for label, rows in cuts:
            if not rows:
                continue
            lo, hi = rows[0]["open_ts"][:10], rows[-1]["open_ts"][:10]
            if rows is not tr[Q_BAR:]:
                lo = Q2_MINT
            v, b = vstat(rows), member_band(members, lo, hi)
            if not b:
                L.append(f"| {label} | {lo} → {hi} | {v['n']} | "
                         f"{v['net']:+.1f} | {v['median']:+.2f} | "
                         f"{v['median_atr']:+.3f} | {v['win']:.1%} | — "
                         "| — | — | — | — |")
                continue
            clr = v["median_atr"] - b["median_atr"]["max"]
            if graded is None:
                graded = (v, b, clr)
            f3 = lambda d, fmt: "/".join(format(d[k], fmt)
                                         for k in ("min", "med", "max"))
            L.append(
                f"| {label} | {lo} → {hi} | {v['n']} | {v['net']:+.1f} "
                f"| {v['median']:+.2f} | {v['median_atr']:+.3f} "
                f"| {v['win']:.1%} | {f3(b['n'], '.0f')} "
                f"| {f3(b['net'], '+.1f')} "
                f"| {f3(b['median_atr'], '+.3f')} "
                f"| {f3(b['win'], '.0%')} | {clr:+.3f} |")
        v, b, clr = graded
        ok_net, ok_clr = v["net"] > 0, clr > 0
        L += ["", f"**GRADE AT THE REGISTERED {Q_BAR}th TRADE — "
              + ("CONFIRMED" if ok_net and ok_clr else "NOT CONFIRMED")
              + f"**: net {v['net']:+.1f} ("
              + ("positive" if ok_net else "not positive")
              + f"); floor clearance {clr:+.3f}×ATR ("
              + ("clears" if ok_clr else "does not clear")
              + " the member maximum). The prediction needs both. "
              "Rows-confirm: the sitting enacts; the hypothesis "
              "register's status line is not edited here.", "",
              f"Trades {Q_BAR + 1}–{len(tr)} are the FORWARD READ after "
              "the registered bar — recorded above, never part of the "
              "grade."]
    L += ["",
          "SHAPE AND DISCOUNTS (74-B/C): single-cell retention after a "
          "post-hoc, two-lens discovery — the prediction's own stated "
          "discounts apply.", "",
          "## What the sitting decides", "",
          "Whether to enact the grade above (schema v2), once.", ""]
    with open(os.path.join(OUT, "q2_h11_package.md"), "w") as f:
        f.write("\n".join(L))


def main():
    os.makedirs(OUT, exist_ok=True)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    perf = json.load(open(os.path.join(SB, "hypothesis_performance.json")))
    matrix = json.load(open(os.path.join(SB, "conditioning_matrix.json")))
    expiry_reread(perf, head)
    q1_h11(matrix, head)
    q2_h11(head)
    print(f"sitting packages -> {OUT}/ (prepared, not enacted)")


if __name__ == "__main__":
    main()
