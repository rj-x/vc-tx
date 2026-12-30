"""The programme status page (Programme Plan C.2-C.4; register 160).

  python -m backtest.program_status

GENERATED, NEVER TYPED. One row per record of status/ideas.yaml, joined
with the run's manifest (production runs only) and the artifact JSON.
Written by the run as its last step:

  reports/PROGRAM_STATUS.md              the page
  reports/status/program_status.json     the same rows, as data

RULES OF THE PAGE
  * A row's STATE is derived from its record's tag and from what the run
    emitted (derive_state) — the record's own `state` field, where one
    was typed, is not read.
  * Every column of every row is populated or says "unmeasurable: <why>"
    (the pin: tests/test_program_status.py).
  * The page prints no statistic of its own: a statistic is the one a
    stamped artifact already carries (the INSIGHTS ledger's clearing
    cells, the stop-fill census, the record's instrument key). The only
    numbers computed here are COUNTS of journal rows.
  * C.4, blind nightly: the human-facing statistics refresh at EMISSIONS
    only. An emission is the weekly forced full campaign (plan rule 7);
    the run says so through VC_EMISSION=1. On any other run the
    statistic columns are carried from the last emission's page and the
    header says which emission they are from.
"""

import csv
import glob
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDEAS = os.path.join(ROOT, "status", "ideas.yaml")
OUT_MD = os.path.join(ROOT, "reports", "PROGRAM_STATUS.md")
OUT_JSON = os.path.join(ROOT, "reports", "status", "program_status.json")
SB = os.path.join(ROOT, "reports", "scoreboard")
LEDGER = os.path.join(ROOT, "reports", "lab", "insights_ledger.jsonl")
TRADES = os.path.join(ROOT, "reports", "trades.csv")

ALPHA = 0.05                 # the per-cell test level of the luck budget
ROW_FLOOR = 45               # the registered forward row floor
SESSION_FLOOR = 20           # A3's proposed distinct-sessions floor
UNM = "unmeasurable: "

# (column key, heading). STAT columns refresh at emissions only (C.4).
COLUMNS = (
    ("state", "state"),
    ("counted_emissions", "counted emissions"),
    ("n", "n rows / distinct paths / distinct sessions (floors)"),
    ("n_split", "n backtest / forward / sealed"),
    ("statistic", "last statistic vs floor"),
    ("first_crossing", "first crossing; persistence"),
    ("mde", "MDE at n; n for the floor"),
    ("unit", "unit; other unit agrees"),
    ("cost", "clears at 0.5x / 1x / 1.5x / 2x cost"),
    ("fill_bracket", "fill bracket exposure"),
    ("blast_radius", "Stream A blast radius"),
    ("run", "run"),
    ("prediction", "prediction vs realised"),
)
STAT_COLUMNS = ("counted_emissions", "n", "n_split", "statistic",
                "first_crossing", "mde", "unit", "cost", "fill_bracket",
                "prediction")
STATES = ("UNBUILT", "RUNNING", "CLOCK", "HELD", "CLOSED", "EXPIRED")
ARCHIVE = ("CLOSED", "EXPIRED")


def _load(path):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return None


# ---- state: derived, never typed -------------------------------------------

_UNBUILT = ("BACKLOGGED", "NAMED", "PARKED", "DEFERRED", "UNBUILT", "MINTED")
_CLOSED = ("DROPPED", "READ (", "REGISTERED (", "DECISION", "FOUND",
           "RESOLVED", "CLOSED", "SUPERSEDED", "RETIRED", "STRUCK",
           "VERDICT READ", "RULING")
_BUILT = ("SIGNAL-LIVE", "TESTABLE-NOW", "REGISTERED QUESTION",
          "REGISTERED, NO ROW")


def tag_known(tag):
    """Does the mapping below name this tag? An unnamed tag falls to
    UNBUILT, and the page's header counts how many did."""
    t = str(tag or "").upper()
    return ("BUILT" in t or t.startswith("EXPIRED")
            or t.startswith(tuple(c.upper() for c in _CLOSED))
            or t.startswith(_UNBUILT) or t.startswith("PRE-REGISTERED")
            or t.startswith(_BUILT))


def derive_state(rec, emitting, on_clock, held):
    """Plan C.2's mapping. `emitting`: the record's artifact was written
    by this run; `on_clock`: it has a cell clearing on a >= 6-emission
    clock that has not yet run out; `held`: a sitting holds it."""
    tag = str(rec.get("tag") or "").upper()
    if tag.startswith("EXPIRED"):
        return "EXPIRED"
    if tag.startswith(tuple(c.upper() for c in _CLOSED)):
        return "CLOSED"
    built = ("BUILT" in tag and not tag.startswith("UNBUILT")) \
        or tag.startswith(_BUILT)
    if not built:
        return "UNBUILT"       # backlogged, named, parked, deferred, ...
    if held:
        return "HELD"
    if on_clock:
        return "CLOCK"
    return "RUNNING"


def rec_artifact(rec):
    return (rec.get("instrument") or {}).get("artifact")


def is_held(rec):
    txt = " ".join(str(b.get("status", "")) for b in rec.get("backlog") or [])
    return bool(re.search(r"\bHELD\b", str(rec.get("tag", "")) + " " + txt))


# ---- the journal: counts only -----------------------------------------------

def journal_counts(path=TRADES):
    """{variant: {window: {rows, paths, sessions}}} ex-lockbox, where
    window is backtest / forward / sealed (forward rows opened inside a
    spent sealed window). Counts, nothing else."""
    if not os.path.exists(path):
        return None
    import pandas as pd
    from backtest.journal_io import open_journal
    from engine import store_loader as sl
    boundary, gl = sl.lockbox_boundary(), sl.zones()["go_live"]
    out = {}
    for r in csv.DictReader(l for l in open_journal(path, __file__)
                            if not l.startswith("#")):
        ts = r["open_ts"]
        if sl.in_lockbox_span(ts):
            continue
        t = pd.Timestamp(ts)
        w = "backtest" if t < boundary else "forward" if gl is not None \
            and t >= gl else None
        if w is None:
            continue
        v = out.setdefault(r["variant"], {})
        wins = [w]
        if w == "forward" and t >= sl.SEALED_SCHEDULE_START \
                and t.month in sl.SEALED_MONTHS and t.day <= sl.SEALED_DAYS:
            wins.append("sealed")
        for k in wins:
            c = v.setdefault(k, {"rows": 0, "paths": set(), "sessions": set()})
            c["rows"] += 1
            # register 113: co-fired identical price paths count once
            c["paths"].add(f"{r['instrument']}|{ts}|{r['direction']}"
                           f"|{r['points']}")
            c["sessions"].add(f"{r['instrument']}|{ts[:10]}")
    return {v: {w: {"rows": c["rows"], "paths": len(c["paths"]),
                    "sessions": len(c["sessions"])}
                for w, c in d.items()} for v, d in out.items()}


# ---- INSIGHTS: clearing cells, first crossing, the clock --------------------

def load_ledger(path=LEDGER):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path) if l.strip()]


def key_tokens(key):
    return set(re.split(r"[|:;,\s]+", key))


def crossings(ledger):
    """[(date, crossed count)] per ledger line against the line before."""
    out, prev = [], None
    for l in ledger:
        cur = set(l.get("clearing") or [])
        out.append((l["date"], len(cur - prev) if prev is not None else 0))
        prev = cur
    return out


def persistence(ledger, key):
    """(first emission the key cleared, emissions it cleared since)."""
    hit = [l["date"] for l in ledger if key in (l.get("clearing") or [])]
    return (hit[0], len(hit)) if hit else (None, 0)


def field_sizes(sb=SB):
    """{artifact: sum of every `measurable_cells` it prints} — the
    defined cells of the luck budget. An artifact that does not print
    its field size is not counted, and is named."""
    sizes, silent = {}, []

    def walk(x):
        if isinstance(x, dict):
            return sum((v if k == "measurable_cells" and isinstance(v, int)
                        else walk(v)) for k, v in x.items())
        if isinstance(x, list):
            return sum(walk(v) for v in x)
        return 0
    for p in sorted(glob.glob(os.path.join(sb, "*.json"))):
        d = _load(p)
        n = walk(d) if d is not None else 0
        name = os.path.basename(p)
        if n:
            sizes[name] = n
        else:
            silent.append(name)
    return sizes, silent


# ---- the run ----------------------------------------------------------------

def module_of(artifact, graph):
    from backtest import artifact_graph as ag
    for m, e in (graph.get("modules") or {}).items():
        if ag.matches(artifact, e.get("outputs") or []):
            return m
    return None


def run_cell(rec, manifest, graph):
    """'computed in run X' / 'cached from run Y' for the record's
    artifact (plan B-0.iii), or why it cannot be said."""
    art = rec_artifact(rec)
    if not manifest:
        return UNM + "not generated inside a production run"
    if not art:
        return UNM + "no instrument artifact"
    mod = rec.get("module") or module_of(art, graph)
    m = (manifest.get("modules") or {}).get(mod or "")
    if not m:
        return UNM + f"{art} is written by no module of this run"
    src = m.get("cached_from")
    return (f"cached from run {src}" if src
            else f"computed in run {manifest['run_id']}")


# ---- rows -------------------------------------------------------------------

def build_rows(ideas, manifest, graph, emission, previous):
    ins = _load(os.path.join(SB, "insights.json")) or {}
    ledger = load_ledger()
    clearing = ins.get("clearing") or []
    clock = (ins.get("delta") or {}).get("clock") or {}
    counted = {fam: sum(e["counted"] for e in c) for fam, c in clock.items()}
    counts = journal_counts() or {}
    stop_fill = (_load(os.path.join(SB, "stop_fill.json")) or {}) \
        .get("cells") or []
    written = set()
    if manifest:
        for m in (manifest.get("modules") or {}):
            written.add(m)
    tokens = [(c, key_tokens(c["key"])) for c in clearing]
    prev_rows = {r["id"]: r for r in (previous or {}).get("rows", [])}
    rows = []
    for rec in ideas:
        rid = str(rec["id"])
        art = rec_artifact(rec)
        mod = rec.get("module") or (module_of(art, graph) if art else None)
        emitting = bool(art and (not manifest or mod in written)
                        and os.path.exists(os.path.join(ROOT, art)))
        mine = [c for c, t in tokens if rid in t]
        firsts = [persistence(ledger, c["key"]) for c in mine]
        firsts = [f for f in firsts if f[0]]
        on_clock = bool(firsts) and min(n for _, n in firsts) < 6
        row = {"id": rid, "kind": rec.get("kind"), "title": rec.get("title"),
               "tag": rec.get("tag"), "clearing_cells": len(mine),
               "state": derive_state(rec, emitting, on_clock, is_held(rec))}
        active = row["state"] in ("RUNNING", "CLOCK", "HELD")
        # counted emissions
        fam = "lagged" if (mod or "").split(".")[-1] in (
            "vol_regime", "vol_pause", "open_pause", "vol_floor",
            "stress_organ") else "current"
        row["counted_emissions"] = (
            f"{counted[fam]} of 6 ({fam} family, since the register-140 "
            "re-basing)" if active and fam in counted
            else UNM + ("not emitting" if not active
                        else "INSIGHTS printed no emission clock"))
        # n: journal arms only
        jc = counts.get(rid)
        if jc:
            f = jc.get("forward", {"rows": 0, "paths": 0, "sessions": 0})
            row["n"] = (f"forward {f['rows']:,} / {f['paths']:,} / "
                        f"{f['sessions']:,} (floors {ROW_FLOOR} rows; "
                        f"{SESSION_FLOOR} sessions proposed, A3)")
            b, s = jc.get("backtest", {}), jc.get("sealed", {})
            row["n_split"] = (f"{b.get('rows', 0):,} / {f['rows']:,} / "
                              f"{s.get('rows', 0):,}")
        else:
            why = ("not a journal arm" + (f"; cells in {art}" if art else "")
                   if counts else "no journal in this tree")
            row["n"] = UNM + why
            row["n_split"] = UNM + why
        # statistic: what INSIGHTS already carries for this idea
        if mine:
            best = mine[0]
            row["statistic"] = (
                f"{len(mine)} clearing cell(s) on INSIGHTS; first listed: "
                f"{best['cell']} — {best['statistic']} {best['value']}"
                + (f" (percentile {best['percentile']})"
                   if best.get("percentile") is not None else "")
                + f"; null: {best['null']}")
            d0 = min(f[0] for f in firsts) if firsts else None
            row["first_crossing"] = (
                f"{d0}; cleared on {max(n for _, n in firsts)} emission(s) "
                "since" if d0 else UNM + "the ledger does not date it")
        elif art:
            key = (rec.get("instrument") or {}).get("statistic_key")
            row["statistic"] = (
                "0 clearing cells on INSIGHTS; statistic in " + art
                + (f" [{key}]" if key else " (cell table)"))
            row["first_crossing"] = UNM + "no cell of this idea has crossed"
        else:
            row["statistic"] = UNM + "no instrument artifact"
            row["first_crossing"] = UNM + "no instrument artifact"
        row["mde"] = UNM + ("the null's variance per cell is not emitted "
                            "(A3)" if art else "no instrument artifact")
        unit = rec.get("unit")
        row["unit"] = (f"{unit}; other unit: " + UNM.rstrip(": ")
                       + " (no ATR-at-entry twin emitted, A2)") if unit \
            else UNM + "no unit on the record"
        row["cost"] = UNM + ("the cost bracket is not emitted (A1)" if jc
                             else "not a journal arm")
        sf = [c for c in stop_fill if c.get("variant") == rid
              and c.get("window") == "forward"]
        if sf:
            row["fill_bracket"] = (
                f"forward: {sum(c.get('affected', 0) for c in sf)} stop "
                "row(s) on release minutes; registered to bar-close net "
                f"{sum(c.get('delta', 0) or 0 for c in sf):+.1f} pts "
                "(stop_fill.json)")
        else:
            row["fill_bracket"] = UNM + ("not in the stop-fill census" if jc
                                         else "not a journal arm")
        row["blast_radius"] = str(
            rec.get("blast_radius")
            or "unassigned: no CONFIRMED Stream A finding names it")
        row["run"] = run_cell(rec, manifest, graph)
        pred = rec.get("prediction")
        row["prediction"] = (str(pred) if pred
                             else UNM + "no prediction recorded")
        # C.4: outside an emission the statistic columns are the last
        # emission's
        if not emission and rid in prev_rows:
            for c in STAT_COLUMNS:
                row[c] = prev_rows[rid].get(c, row[c])
        rows.append(row)
    return rows, ins, ledger


def header(rows, ins, ledger):
    sizes, silent = field_sizes()
    defined = sum(sizes.values())
    cr = crossings(ledger)
    since = [c for c in cr if c[0] >= "2026-11-17"]      # register 140
    return {
        "named": len(rows),
        "built": sum(r["state"] in ("RUNNING", "CLOCK", "HELD")
                     for r in rows),
        "cleared": sum(r["clearing_cells"] > 0 for r in rows),
        "tags_outside_the_mapping": sorted(
            {str(r["tag"])[:40] for r in rows if not tag_known(r["tag"])}),
        "alive": sum(r["state"] not in ARCHIVE for r in rows),
        "by_state": {s: sum(r["state"] == s for r in rows) for s in STATES},
        "defined_cells": defined,
        "defined_cells_by_artifact": sizes,
        "artifacts_printing_no_field_size": silent,
        "expected_false_crossings_per_emission": round(defined * ALPHA, 1),
        "observed_crossings_this_emission":
            len((ins.get("delta") or {}).get("crossed") or []),
        "observed_crossings_by_emission": since,
        "clearing_cells_on_insights": len(ins.get("clearing") or []),
    }


def emit(rows, head, meta):
    def cell(s):
        return str(s).replace("|", "/").replace("\n", " ")
    L = ["# Programme status", "",
         "Generated by the run from status/ideas.yaml, the run manifest "
         "and the artifact JSON (Programme Plan C.2-C.4). No cell on this "
         "page is typed by hand; a state is derived, and a cell that "
         "cannot be measured says why.", "",
         f"- Run: `{meta['run_id']}` · tape through {meta['tape_through']} "
         f"· emission: {'yes' if meta['emission'] else 'no'}"
         + ("" if meta["emission"] else
            f" — statistic columns are carried from the emission of "
            f"{meta['statistics_as_of']}"),
         f"- Named {head['named']} · built {head['built']} · cleared "
         f"{head['cleared']} · alive {head['alive']}",
         "- States: " + " · ".join(f"{s} {n}" for s, n in
                                   head["by_state"].items())
         + f". {len(head['tags_outside_the_mapping'])} tag(s) are not "
         "named by the state mapping and read UNBUILT: "
         + "; ".join(head["tags_outside_the_mapping"]),
         f"- Luck budget: {head['defined_cells']:,} defined cells x "
         f"{ALPHA} = **{head['expected_false_crossings_per_emission']} "
         "expected false crossings per emission**; observed crossings this "
         f"emission: **{head['observed_crossings_this_emission']}** "
         f"({head['clearing_cells_on_insights']} cells clear on INSIGHTS). "
         "Defined cells are the `measurable_cells` the artifacts print ("
         + "; ".join(f"{k} {v:,}" for k, v in
                     head["defined_cells_by_artifact"].items())
         + f"); {len(head['artifacts_printing_no_field_size'])} scoreboard "
         "artifacts print no field size and are not in the sum.",
         "- Crossings by emission since the register-140 re-basing: "
         + (", ".join(f"{d} {n}" for d, n in
                      head["observed_crossings_by_emission"]) or "none"),
         ""]
    heads = ["id", "kind"] + [h for _, h in COLUMNS]
    for title, pick in (("Active", lambda r: r["state"] not in ARCHIVE),
                        ("Archive (closed and expired, with their final "
                         "statistic)", lambda r: r["state"] in ARCHIVE)):
        sel = [r for r in rows if pick(r)]
        L += [f"## {title} — {len(sel)} rows", "",
              "| " + " | ".join(heads) + " |",
              "|" + "---|" * len(heads)]
        for r in sel:
            L.append("| " + " | ".join(
                [cell(r["id"]), cell(r["kind"])]
                + [cell(r[k]) for k, _ in COLUMNS]) + " |")
        L.append("")
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_MD, "w") as f:
        f.write("\n".join(L))
    with open(OUT_JSON, "w") as f:
        json.dump({"meta": meta, "header": head, "columns":
                   [k for k, _ in COLUMNS], "rows": rows}, f, indent=1,
                  sort_keys=True, default=str)


def main():
    from engine import dev_slice as _dev
    _dev.refuse_dev_files(os.path.join(ROOT, "reports"), "the status page")
    from backtest import artifact_graph as ag
    ideas = yaml.safe_load(open(IDEAS))["ideas"]
    graph = ag.load(os.path.join(ROOT, "docs", "ARTIFACT_GRAPH.yaml"))
    mp = os.environ.get("VC_RUN_MANIFEST")
    manifest = _load(mp) if mp else None
    if manifest and manifest.get("kind") != "production":
        manifest = None
    emission = os.environ.get("VC_EMISSION") == "1"
    previous = _load(OUT_JSON)
    rows, ins, ledger = build_rows(ideas, manifest, graph, emission,
                                   previous)
    head = header(rows, ins, ledger)
    if not emission and previous:
        # the header's statistics are the last emission's too
        keep = previous["header"]
        for k in ("cleared", "defined_cells", "defined_cells_by_artifact",
                  "artifacts_printing_no_field_size",
                  "expected_false_crossings_per_emission",
                  "observed_crossings_this_emission",
                  "observed_crossings_by_emission",
                  "clearing_cells_on_insights"):
            head[k] = keep.get(k, head[k])
    cutoff = os.environ.get("VC_TAPE_CUTOFF_DATE")
    if not cutoff:
        from backtest.insights import tape_cutoff_date
        cutoff = tape_cutoff_date(ROOT)
    meta = {"run_id": (manifest or {}).get("run_id") or "none (generated "
            "outside a run)", "tape_through": cutoff, "emission": emission,
            "statistics_as_of": cutoff if emission or not previous
            else previous["meta"].get("statistics_as_of")}
    emit(rows, head, meta)
    print(f"programme status -> reports/PROGRAM_STATUS.md ({len(rows)} rows; "
          + ", ".join(f"{s} {n}" for s, n in head["by_state"].items())
          + f"; emission: {'yes' if emission else 'no'})")


if __name__ == "__main__":
    sys.exit(main())
