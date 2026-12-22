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
        sr.refuse_unless_spent(*sr.window_span("2026-12"))
    assert "SEALED WINDOW" in str(e.value)
    with pytest.raises(SystemExit):                         # full build too
        sr.build("2026-12", SEP_DOCKET)


def test_the_unsigned_december_draft_is_refused():
    with pytest.raises(SystemExit) as e:
        sr.parse_docket(open(DEC_DOCKET).read())
    assert "NOT SIGNED" in str(e.value)


def test_docket_items_map_struck_items_skip_unknown_items_stop():
    items, struck = sr.parse_docket(open(SEP_DOCKET).read())
    assert [k for _n, _t, k in items] == [
        "clause3", "scalp_band", "track", "min_vol_gate", "rop2"]
    assert struck == []
    # every December heading maps to a section the generator builds
    dec = open(DEC_DOCKET).read() + "\n- [x] Signed (operator)\n"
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
        assert row.endswith("| +0.300 | YES |")           # 0.4 - 0.1
        L = sr.sec_h1_arms({"lo": lo, "hi": hi, "h1_members": mem(0.5)})
        row = [x for x in L if x.startswith(f"| {arm} | uk100fut")][0]
        assert row.endswith("| -0.100 | no |")
    finally:
        sr.h1_cells = orig
