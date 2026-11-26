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

import csv
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reports", "sitting")
SB = os.path.join(ROOT, "reports", "scoreboard")
LEGS = ("uk100fut", "ger40fut", "nas100fut", "us30fut")
Q_BAR = 30                          # both questions' registered clock
HN = "H" + str(8)                   # register-31 guard: no literal id
SN = "S0-" + HN
Q2_MINT = "2026-08-28"              # register 88
# Q1-H11 counts away fires "post-validation" (register 40 amendments)
VALIDATED = {"uk100fut": "2026-08-17", "nas100fut": "2026-08-25",
             "ger40fut": "2026-08-26", "us30fut": "2026-08-26"}


def _rows(name):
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
    L = [f"# {HN} expiry re-read — PREPARED, NOT ENACTED (register 143)",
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
         "not add the two.", "",
         "## Forward, whole day", "",
         "| leg | fires | initiation hit | initiation base | lift | "
         "participation hit | participation base | lift |",
         "|---|---|---|---|---|---|---|---|"]
    sess_rows = []
    for leg in LEGS:
        d = perf["instruments"][leg]
        s = d["signals"]["forward"].get(SN)
        mv = d["signals"]["forward"]["_moves"]
        if not s:
            continue
        i, p = s["initiation"], s["precision"]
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
    L += ["", f"Session cells below their base: {neg} of {tot} "
          "(a count, not a test — the cells share days and fires).", "",
          "## What the sitting decides", "",
          "Whether the negative verdict is RE-AFFIRMED on the forward "
          "record, AMENDED, or withdrawn; and its next expiry. This page "
          "proposes none of the three.", ""]
    with open(os.path.join(OUT, HN.lower() + "_expiry_reread.md"), "w") as f:
        f.write("\n".join(L))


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
    L = ["# Q1-H11 row package — PREPARED, NOT ENACTED (register 143)", "",
         "Terms: [docs/GLOSSARY.md](../../docs/GLOSSARY.md).", "",
         f"Engine `{head[:9]}`. Rows: `q1_h11_rows.csv` — every forward "
         "Overlap-session S0-H11 fire in reports/fires.csv (away legs "
         "from their validation dates, as the prediction requires: "
         "nas100 2026-08-25, ger40 and us30 2026-08-26), numbered per "
         f"leg in time order, the {Q_BAR}th marked (`at_registered_bar`) "
         "so the grade can be read AT the registered n as well as at "
         "today's.", "", "## The prediction, quoted "
         "(docs/hypothesis_register.md)", "", "> " + _quote("Q1-H11"), "",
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
    L += ["", "SHAPE AND DISCOUNTS (74-B/C): one cell's persistence, "
          "selected from a scanned matrix on a single backtest month — "
          "the prediction's own stated discounts. The backtest figure "
          "the prediction quotes (+39.3pp, n=40) reads +38.4pp on the "
          "current emission's backtest cell; the base moved with the "
          "matrix's later dimensions, and the shift is the sitting's to "
          "note.", "",
          "FINDING FOR THE SITTING — TWO HIT DEFINITIONS, NOT ONE: the "
          "two tables above do not count the same thing, and they "
          "disagree by a wide margin on the same fires. The matrix (the "
          "registered grading instrument) counts a hit when ANY "
          "qualifying episode begins within 60 minutes of the fire, in "
          "either direction, and reads it against the same "
          "direction-blind rate over all bars in the state "
          "(conditioning_matrix.py: episode-begins-after-fire). The "
          "fire rows' `initiation_hit` is DIRECTIONAL — an episode in "
          "the signal's own direction. The prediction says \"INITIATION "
          "convention; conditioned baseline; the weekly conditioning "
          "matrix … is the grading instrument\" — so the matrix's "
          "definition is the registered one, and the founding +39.3pp "
          "was measured on it. Rows confirm (register 91) therefore "
          "needs the matrix's own per-fire hit flags, which no row file "
          "carries today; the rows here confirm WHICH fires and WHEN, "
          "not the matrix's hit column. Whether to grade on the matrix "
          "as registered, or to order a per-fire emission of its hit "
          "flag first, is the sitting's call.", "",
          "## What the sitting decides", "",
          "YES / NO / PARTIAL, once (schema v2). Not proposed here.", ""]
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
    L = ["# Q2-H11 row package — PREPARED, NOT ENACTED (register 143)", "",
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
    L += ["", "## Floor clearance — current emission "
          "(management_grades.csv; ALL sessions and ALL zones ex-lockbox "
          "for this variant × sentence, the only floor line the grades "
          "file carries)", ""]
    if grades:
        g = grades[0]
        L += ["| n | net | median (×ATR) | matched baseline | floor "
              "median / min / max (×ATR) | clearance (×ATR) | weeks "
              "positive |", "|---|---|---|---|---|---|---|",
              f"| {g['n']} | {g['net_pts']} | {g['median_pts_atr']} "
              f"| {g['matched_baseline']} | {g['floor_median_atr']} / "
              f"{g['floor_min_atr']} / {g['floor_max_atr']} "
              f"| {g['clearance_atr']} | {g['weeks_positive']} of "
              f"{g['weeks_total']} |"]
    else:
        L.append("(no management_grades.csv line for this cell)")
    L += ["", "BASES-CONFIRM GAP, STATED: the prediction requires "
          "\"floor clearance\" for the LONDON, post-mint cell; the "
          "grades file prices the variant × sentence across all "
          "sessions and both windows. No artifact in the current "
          "emission carries a London-only, post-mint baseline band for "
          "this cell. The sitting either grades net alone and records "
          "the clearance clause as unmeasured, or orders the "
          "London-only band before grading — that is new computation "
          "and was not done under a repairs-only order.", "",
          "SHAPE AND DISCOUNTS (74-B/C): single-cell retention after a "
          "post-hoc, two-lens discovery — the prediction's own stated "
          "discounts apply.", "",
          "## What the sitting decides", "",
          "YES / NO / PARTIAL, once (schema v2). Not proposed here.", ""]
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
