"""Register 152 (sitting 2026-12-21, ruling 4): the sealed-read
generator is committed, parameterised, fenced, and pinned on the
September page's stated definitions."""
import os

import pandas as pd
import pytest

import backtest.sealed_read as sr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEP_DOCKET = os.path.join(ROOT, "docs",
                          "sealed_docket_2026_09_reconstructed.md")
DEC_DOCKET = os.path.join(ROOT, "docs", "sealed_docket_2026_12.md")


def test_slice_is_the_first_fourteen_days_utc():
    lo, hi = sr.window_span("2026-09")
    assert str(lo) == "2026-09-01 00:00:00+00:00"
    assert str(hi) == "2026-09-15 00:00:00+00:00"       # half-open
    assert sr.in_slice("2026-09-14 23:59:00+00:00", lo, hi)
    assert not sr.in_slice("2026-09-15 00:00:00+00:00", lo, hi)
    assert not sr.in_slice("2026-08-31 23:59:00+00:00", lo, hi)


def test_an_unspent_window_is_refused_and_a_spent_one_is_not():
    sr.refuse_unless_spent(*sr.window_span("2026-09"))      # spent: fine
    with pytest.raises(SystemExit) as e:
        sr.refuse_unless_spent(*sr.window_span("2027-03"))
    assert "SEALED WINDOW" in str(e.value)
    with pytest.raises(SystemExit):                         # full build too
        sr.build("2027-03", SEP_DOCKET)
    # register 155: December was spent by ruling on 2026-12-22
    sr.refuse_unless_spent(*sr.window_span("2026-12"))


def _dec_unsigned():
    """The December docket as it stood before the signature."""
    s = open(DEC_DOCKET).read().replace("- [x] Signed", "- [ ] Signed")
    return s.replace("### ~~", "### ").replace("~~\n", "\n")


def test_an_unsigned_docket_is_refused():
    with pytest.raises(SystemExit) as e:
        sr.parse_docket(_dec_unsigned())
    assert "NOT SIGNED" in str(e.value)


def test_the_signed_december_docket_reads_six_items_register_155():
    """Operator signature 2026-12-22: items 1 and 7 struck, the luck
    budget accepted as printed."""
    text = open(DEC_DOCKET).read()
    items, struck = sr.parse_docket(text)
    assert [n for n, _t, _k in items] == [2, 3, 4, 5, 6, 8]
    assert [k for _n, _t, k in items] == [
        "scalp_band", "rop2", "h1_arms", "min_vol_gate", "track",
        "q_bevol"]
    assert [n for n, _t in struck] == [1, 7]
    accepted, table = sr.luck_budget(text)
    assert accepted and len(table) == 9          # header, rule, 7 rows
    assert "**72**" in table[-1] and "~3.5" in table[-1]
    assert sr.luck_budget(_dec_unsigned().replace(
        "- [x] Luck budget", "- [ ] Luck budget"))[0] is False


def test_docket_items_map_struck_items_skip_unknown_items_stop():
    items, struck = sr.parse_docket(open(SEP_DOCKET).read())
    assert [k for _n, _t, k in items] == [
        "clause3", "scalp_band", "track", "min_vol_gate", "rop2"]
    assert struck == []
    # every December heading maps to a section the generator builds
    dec = _dec_unsigned() + "\n- [x] Signed (operator)\n"
    items, _ = sr.parse_docket(dec)
    assert [k for _n, _t, k in items] == [
        "clause3", "scalp_band", "rop2", "h1_arms", "min_vol_gate",
        "track", "q_h11", "q_bevol"]
    assert all(k in sr.SECTIONS for _n, _t, k in items)
    # a struck heading is not read
    cut = dec.replace("### 7. Q1-H11 and Q2-H11",
                      "### ~~7. Q1-H11 and Q2-H11")
    cut = cut.replace("(registers 58, 88)", "(registers 58, 88)~~")
    items, struck = sr.parse_docket(cut)
    assert 7 not in [n for n, _t, _k in items]
    assert [n for n, _t in struck] == [7]
    # an item no section reads stops the run
    with pytest.raises(SystemExit) as e:
        sr.parse_docket(dec + "\n### 9. A new idea nobody built\n")
    assert "maps to no section" in str(e.value)


def _row(variant, leg, pts, ts, bucket="<50", path=None, session="london"):
    return {"variant": variant, "instrument": leg, "pts": pts,
            "open_ts": ts, "stopped": pts < 0, "bucket": bucket,
            "session": session, "atr_pctl": 10.0, "atr_pctl_tod": 10.0,
            "path": path or f"{ts}|1|{pts}"}


def test_rows_table_counts_distinct_paths_as_the_september_page_did():
    arm = sr.SCALP_ARMS[0]
    rows = [_row(arm, "uk100fut", 5.0, "2026-09-02 08:00", path="p1"),
            _row(arm, "uk100fut", 5.0, "2026-09-02 08:00", path="p1"),
            _row(arm, "uk100fut", -3.0, "2026-09-03 08:00", path="p2")]
    L = sr.sec_rows(rows)
    line = [x for x in L if x.startswith(f"| {arm} | uk100fut")][0]
    # n 3 raw, 2 distinct; net +2.0; median 1.0; win 0.5
    assert line == f"| {arm} | uk100fut | 3 (2) | +2.0 | 1.0 | 0.5 |"


def test_band_verdict_and_scalp_section_use_the_member_min_and_max():
    assert sr.band_verdict(10, -5, 9) == "ABOVE band max"
    assert sr.band_verdict(-6, -5, 9) == "below band min"
    assert sr.band_verdict(9, -5, 9) == "inside band"       # ties: inside
    arm = sr.SCALP_ARMS[0]
    rows = [_row(arm, leg, 7.0, "2026-09-02 08:00", path=leg)
            for leg in sr.LEGS]
    grid = sr.vf.gate_grid()
    stub = {a: {"nets": [-5.0, 0.0, 6.0],
                "deltas": {g: [0.0, 1.0] for g in grid}}
            for a in sr.SCALP_ARMS}
    ctx = {"rows": rows, "members": lambda leg: stub}
    L = sr.sec_scalp_band(ctx)
    hit = [x for x in L if x.startswith(f"| {arm} | uk100fut")][0]
    assert "| +7.0 | 0.0 [-5.0..6.0] | ABOVE band max |" in hit
    # the gate section counts a beat only strictly above the band maximum
    G = sr.sec_min_vol_gate(ctx)
    assert G[-1].startswith("Cells beating their band maximum: 0 of 40")


def test_rop2_needs_a_measurable_top_bucket_and_three_of_four_legs():
    rows = [_row(sr.OP2, "uk100fut", 1.0, f"2026-09-02 08:{i:02d}")
            for i in range(30)]
    L = sr.sec_rop2({"rows": rows})
    assert "not measurable" in [x for x in L if x.startswith("| uk100fut")][0]
    assert "0 clear / 0 measurable of 4 legs" in L[-1]


def test_the_page_header_states_every_seed_it_draws_on():
    """Addendum (c): the September script's seeds were lost with it."""
    from backtest.signal_points import BASELINE_SEEDS
    line = sr.seeds_line()
    assert f"{BASELINE_SEEDS[0]}..{BASELINE_SEEDS[-1]} (20 seeds)" in line
    assert "0..99 (100 seeds)" in line
    assert line.count("NULL_SEEDS") == 2 and "BASELINE_SEEDS" in line
    assert sr._span([3, 5, 8]) == "3, 5, 8"


def test_h1_arms_grade_against_the_member_maximum_register_154(tmp_path):
    """Docket item 4: clearance = cell median (xATR) minus the member
    MAXIMUM, and a cell clears only with a positive median too."""
    arm = sr.h1_arm_names()[0]
    assert all(a.startswith("R-H1-") for a in sr.h1_arm_names())
    assert len(sr.h1_arm_names()) == 5
    j = tmp_path / "trades.csv"
    hdr = ("instrument,variant,open_ts,direction,points,atr_entry\n")
    rows = "".join(f"uk100fut,{arm},2026-09-0{d} 08:00:00+00:00,1,{p},10\n"
                   for d, p in ((2, 6.0), (3, 4.0), (4, -1.0)))
    rows += f"uk100fut,{arm},2026-09-02 08:00:00+00:00,1,6.0,10\n"   # dup
    rows += f"uk100fut,{arm},2026-09-20 08:00:00+00:00,1,99,10\n"    # out
    j.write_text("# header\n" + hdr + rows)
    lo, hi = sr.window_span("2026-09")
    cells = sr.h1_cells(lo, hi, str(j))
    c = cells[(arm, "uk100fut")]
    assert c["n"] == 4 and c["pts"] == [6.0, 4.0, -1.0]      # distinct
    orig = sr.h1_cells
    sr.h1_cells = lambda lo_, hi_: cells
    try:
        def mem(mx):
            return lambda leg: {a: {"n": [3, 4], "nets": [-5.0, 2.0],
                                    "med_atr": [-0.2, mx]}
                                for a in sr.h1_arm_names()}
        L = sr.sec_h1_arms({"lo": lo, "hi": hi, "h1_members": mem(0.1)})
        row = [x for x in L if x.startswith(f"| {arm} | uk100fut")][0]
        assert "| +9.0 | 4.00 | +0.400 |" in row          # median 4 pts
        # 0.4 - 0.1; no slice emission given -> the two-component path
        assert row.endswith("| +0.300 | YES | not read | not read |")
        assert any(x.startswith("READING PATH — TWO COMPONENTS") for x in L)
        L = sr.sec_h1_arms({"lo": lo, "hi": hi, "h1_members": mem(0.5)})
        row = [x for x in L if x.startswith(f"| {arm} | uk100fut")][0]
        assert row.endswith("| -0.100 | no | not read | not read |")
        # register 155: with the slice emission, three components
        ini = {"engine": "abc", "legs": {
            leg: {"hits": 6, "of": 20, "pct": 30.0, "base": 21.5,
                  "lift": 8.5 if leg == "uk100fut" else -1.0}
            for leg in sr.LEGS}}
        ctx = {"lo": lo, "hi": hi, "h1_members": mem(0.1), "h1_init": ini}
        L = sr.sec_h1_arms(ctx)
        assert any(x.startswith("READING PATH — THREE COMPONENTS") for x in L)
        row = [x for x in L if x.startswith(f"| {arm} | uk100fut")][0]
        assert row.endswith("| +0.300 | YES | +8.5pp | YES |")
        v = [x for x in ctx["verdicts"] if x["leg"] == "uk100fut"
             and x["variant"] == arm][0]
        assert v["verdict"] == "CLEAR" and v["legs"] == ("h1", arm)
    finally:
        sr.h1_cells = orig


def test_near_miss_is_eighteen_of_twenty_and_the_ninetieth_percentile():
    """Register 155: fixed before the December slice was read."""
    assert (sr.NEAR_BEATS, sr.NEAR_NULL_PCTL) == (18, 90)
    band = list(range(20))                       # 0..19
    assert sr.near_band(17.5, band)              # beats 18 of 20
    assert not sr.near_band(17.0, band)          # beats 17: ties do not count
    assert sr.near_band(25, band)                # a clear is also "near"


def test_verdict_table_counts_concordant_and_isolated_clears():
    def v(key, verdict, twin=None, legs=None, cell="c"):
        return {"item": 2, "key": key, "cell": cell, "variant": "A",
                "leg": "L", "stat": "s", "yard": "y", "verdict": verdict,
                "twin": twin, "legs": legs}
    ctx = {"verdicts": [
        v("scalp_band", "CLEAR", twin=("scalp", "uk"), legs=("scalp", "a")),
        v("scalp_band", "CLEAR", twin=("scalp", "uk"), legs=("scalp", "b")),
        v("h1_arms", "CLEAR", legs=("h1", "x")),            # 1 of 4: isolated
        v("min_vol_gate", "no"), v("min_vol_gate", "near-miss"),
        v("track", "at floor, beats field null"),           # not budgeted
        v("rop2", "no", legs=("rop2",))]}
    L = sr.sec_verdicts(ctx, accepted=True)
    tally = [x for x in L if x.startswith("BAND AND NULL CELLS READ")][0]
    assert "CELLS READ: 6. CLEARS: 3 — 2 concordant, 1 isolated" in tally
    assert "NEAR-MISSES: 1" in tally and "3.5" in tally
    assert sum("| concordant |" in x for x in L) == 2
    assert sum("| isolated |" in x for x in L) == 1
    assert any(x.startswith("Not listed: 1 minimum-volatility") for x in L)
    assert "struck" in " ".join(sr.sec_verdicts(ctx, accepted=False))


def test_h1_initiation_reads_the_slice_emission_or_says_it_cannot(tmp_path):
    import json
    assert sr.h1_initiation("2026-12", str(tmp_path / "none.json")) is None
    blk = {sr.H1_SIGNAL: {"grading": "directional",
                          "initiation": {"hits": 6, "of": 20, "pct": 30.0},
                          "conditioned_chance_init_pct": None},
           "_moves": {"initiation_base_per_direction_pct": 21.5,
                      "initiation_base_either_pct": 40.0}}
    doc = {"engine_commit": "abcdef0123456",
           "instruments": {leg: {"signals_sealed_slice": {"2026-12": blk}}
                           for leg in sr.LEGS}}
    p = tmp_path / "perf.json"
    p.write_text(json.dumps(doc))
    got = sr.h1_initiation("2026-12", str(p))
    assert got["engine"] == "abcdef012"
    assert got["legs"]["us30fut"] == {"hits": 6, "of": 20, "pct": 30.0,
                                      "base": 21.5, "lift": 8.5}
    assert sr.h1_initiation("2026-09", str(p)) is None      # no such slice


def _jrow(open_ts, sid, pts, reason="stop", atr="12.5", var="R-OP2",
          leg="uk100fut"):
    return {"instrument": leg, "variant": var, "sentence_id": sid,
            "open_ts": open_ts, "close_ts": open_ts[:11] + "23:00:00+00:00",
            "direction": "1", "session": "london", "points": str(pts),
            "exit_reason": reason, "atr_entry": atr}


def test_every_exported_row_carries_the_fields_its_verdict_reads(tmp_path):
    """Register 156 (operator ruling 2026-12-23, item 6): atr_pctl and
    atr_pctl_tod on item-3 rows; exit_reason on item-6 rows; a row that
    cannot be joined to its fields refuses the export."""
    import csv
    assert set(sr.VERDICT_FIELDS["rop2"]) >= {"atr_pctl", "atr_pctl_tod"}
    assert "exit_reason" in sr.VERDICT_FIELDS["track"]
    lo, hi = pd.Timestamp("2026-12-01", tz="UTC"), \
        pd.Timestamp("2026-12-15", tz="UTC")
    a = _jrow("2026-12-02 09:00:00+00:00", "S0-H6", -4.0)
    b = _jrow("2026-12-02 09:00:00+00:00", "S0-H9", -4.0)   # co-fired path
    t1 = _jrow("2026-11-20 08:30:00+00:00", "S0-H6", 3.0, "target",
               var="R-SCALP-H6", leg="us30fut")
    t2 = _jrow("2026-12-03 08:30:00+00:00", "S0-H6", -2.0, "stop",
               var="R-SCALP-H6", leg="us30fut")
    pk = lambda r: f"{r['open_ts']}|{r['direction']}|{r['points']}"  # noqa
    journal = {("R-OP2", "uk100fut", pk(a)): [a, b],
               ("R-SCALP-H6", "us30fut", pk(t1)): [t1],
               ("R-SCALP-H6", "us30fut", pk(t2)): [t2]}
    vol = [{"variant": "R-OP2", "instrument": "uk100fut", "path": pk(a),
            "atr_pctl": 97.5, "atr_pctl_tod": 88.0}]
    ctx = {"lo": lo, "hi": hi, "verdicts": [
        {"item": 3, "key": "rop2", "variant": "R-OP2", "leg": "uk100fut",
         "cell": "R-OP2 x uk100fut", "verdict": "CLEAR"},
        {"item": 6, "key": "track", "variant": "R-SCALP-H6",
         "leg": "us30fut", "cell": "R-SCALP-H6 x us30fut x london x none",
         "verdict": "at floor, beats field null",
         "rows": [{"path": pk(t1), "instrument": "us30fut",
                   "variant": "R-SCALP-H6", "session": "london",
                   "slot": "none", "in_slice": False},
                  {"path": pk(t2), "instrument": "us30fut",
                   "variant": "R-SCALP-H6", "session": "london",
                   "slot": "none", "in_slice": True}]}]}
    out = tmp_path / "rows.csv"
    n = sr.export_rows(ctx, str(out), journal_fn=lambda w: journal,
                       vol_rows=vol)
    rows = list(csv.DictReader(open(out)))
    assert n == len(rows) == 4
    i3 = [r for r in rows if r["docket_item"] == "3"]
    assert [r["sentence_id"] for r in i3] == ["S0-H6", "S0-H9"]
    assert all(r["atr_pctl"] == "97.5" and r["atr_pctl_tod"] == "88.0"
               and r["atr_entry"] == "12.5" for r in i3)
    i6 = [r for r in rows if r["docket_item"] == "6"]
    assert [r["exit_reason"] for r in i6] == ["target", "stop"]
    assert all(r["close_ts"] and r["sentence_id"] and r["slot"] == "none"
               for r in i6)
    assert [r["in_slice"] for r in i6] == ["False", "True"]
    # a track row with no journal row behind it refuses
    ctx["verdicts"][1]["rows"].append(
        {"path": "2026-12-04 08:30:00+00:00|1|9.9", "instrument": "us30fut",
         "variant": "R-SCALP-H6", "session": "london", "slot": "none"})
    with pytest.raises(SystemExit, match="no journal row"):
        sr.export_rows(ctx, str(out), journal_fn=lambda w: journal,
                       vol_rows=vol)
    ctx["verdicts"][1]["rows"].pop()
    # an item-3 row absent from the volatility frame refuses
    with pytest.raises(SystemExit, match="volatility frame"):
        sr.export_rows(ctx, str(out), journal_fn=lambda w: journal,
                       vol_rows=[])
    # an item-6 row whose journal row has no exit reason refuses
    t2["exit_reason"] = ""
    with pytest.raises(SystemExit, match="exit_reason"):
        sr.export_rows(ctx, str(out), journal_fn=lambda w: journal,
                       vol_rows=vol)
