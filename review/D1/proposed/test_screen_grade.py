# MEANT FOR: tests/test_screen_grade.py (new test). Needs engine/screen_grade.py
# (review/D1/proposed/engine_screen_grade.py). Not placed by D1.
"""Exploration Program v2.8 section 12.8 — SCREEN-grade enforcement:
`grade = SCREEN` enum, router filter, and the pin that no SCREEN cell
appears in INSIGHTS "clears" or on the WATCH page (section 0.4).

The last test reads the two modules' source and fails until the filter is
called there (the code change described in
review/D1/proposed/screen_grade_code_change.md). The others pass as soon
as engine/screen_grade.py exists."""
import json
import os

import pytest

ROOT = os.environ.get("VC_TX_ROOT") or os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))
SB = os.path.join(ROOT, "reports", "scoreboard")
ROOTS = (SB, os.path.join(ROOT, "reports"), ROOT)


def test_screen_is_a_grade():
    from engine import screen_grade as sg
    assert sg.SCREEN == "SCREEN"
    assert "SCREEN" in sg.GRADES and "DEV" in sg.GRADES
    assert len(set(sg.GRADES)) == len(sg.GRADES)


def test_stamp_marks_every_file_kind_and_is_read_back(tmp_path):
    from engine import screen_grade as sg
    (tmp_path / "a.md").write_text("# organ screen\n")
    (tmp_path / "b.json").write_text('{"cells": {}}')
    (tmp_path / "c.csv").write_text("x,y\n1,2\n")
    (tmp_path / "d.parquet").write_bytes(b"\x00\x01")
    (tmp_path / "plain.md").write_text("# an ordinary report\n")
    for f in ("a.md", "b.json", "c.csv", "d.parquet"):
        sg.stamp(str(tmp_path / f))
        assert sg.carries_screen(str(tmp_path / f)), f
    assert json.load(open(tmp_path / "b.json"))["grade"] == "SCREEN"
    assert not sg.carries_screen(str(tmp_path / "plain.md"))


def test_router_filter_keeps_screen_cells_out(tmp_path):
    from engine import screen_grade as sg
    (tmp_path / "organ_screen.md").write_text("# organ screen\n")
    sg.stamp(str(tmp_path / "organ_screen.md"))
    (tmp_path / "event_clock.md").write_text("# event clock\n")
    entries = [
        {"key": "event:R-BE|open30|uk100fut", "source": "event_clock.md"},
        {"key": "organ:timing|hi_k|S0-H6|uk100fut", "source": "organ_screen.md"},
        {"key": "screen:path|path_eff|S0-H6|us30fut", "source": "event_clock.md"},
        {"key": "x", "source": "event_clock.md (via WATCH hand-offs)", "grade": "SCREEN"},
    ]
    kept, screened = sg.route(entries, (str(tmp_path),))
    assert [e["key"] for e in kept] == ["event:R-BE|open30|uk100fut"]
    assert len(screened) == 3


def test_the_pin_fires_on_a_planted_screen_cell(tmp_path):
    from engine import screen_grade as sg
    (tmp_path / "organ_screen.md").write_text("# organ screen\n")
    sg.stamp(str(tmp_path / "organ_screen.md"))
    (tmp_path / "event_clock.md").write_text("# event clock\n")
    clean = {"clearing": [{"key": "event:a", "source": "event_clock.md"}], "watch": []}
    ins = tmp_path / "insights.json"
    ins.write_text(json.dumps(clean))
    watch = tmp_path / "per_market_watch.json"
    watch.write_text(json.dumps({"cells": {}}))
    assert sg.assert_no_screen_routed(str(ins), str(watch), (str(tmp_path),))
    for section in ("clearing", "watch"):
        planted = {"clearing": list(clean["clearing"]), "watch": []}
        planted[section] = planted[section] + [
            {"key": "organ:timing|hi_k", "source": "organ_screen.md"}]
        ins.write_text(json.dumps(planted))
        with pytest.raises(SystemExit) as e:
            sg.assert_no_screen_routed(str(ins), str(watch), (str(tmp_path),))
        assert "SCREEN CELL ROUTED" in str(e.value)
    ins.write_text(json.dumps(clean))
    watch.write_text(json.dumps({"cells": {"screen:path|x": {"n": 3}}}))
    with pytest.raises(SystemExit):
        sg.assert_no_screen_routed(str(ins), str(watch), (str(tmp_path),))


def test_no_screen_cell_in_the_current_insights_clears_or_watch_page():
    from engine import screen_grade as sg
    ins = os.path.join(SB, "insights.json")
    if not os.path.exists(ins):
        pytest.skip("no INSIGHTS artifact")
    assert sg.assert_no_screen_routed(
        ins, os.path.join(SB, "per_market_watch.json"), ROOTS)


def test_every_insights_source_resolves_to_a_file():
    """The filter reads the grade off the source artifact; an entry whose
    source it cannot find would pass unexamined."""
    from engine import screen_grade as sg
    ins = os.path.join(SB, "insights.json")
    if not os.path.exists(ins):
        pytest.skip("no INSIGHTS artifact")
    art = json.load(open(ins))
    lost = sorted({str(e.get("source")) for s in ("clearing", "watch")
                   for e in art.get(s, [])
                   if sg._source_path(e.get("source"), ROOTS) is None})
    assert not lost, f"INSIGHTS sources with no file to read a grade from: {lost}"


def test_insights_and_the_watch_page_call_the_filter():
    """Fails until the code change is placed: INSIGHTS and the WATCH page
    must pass their entries through screen_grade.route, and the campaign's
    closing step must run the pin."""
    for rel in ("backtest/insights.py", "backtest/per_market_watch.py"):
        src = open(os.path.join(ROOT, rel)).read()
        assert "screen_grade.route(" in src, f"{rel} does not call the SCREEN router filter"
    src = open(os.path.join(ROOT, "backtest", "status_step.py")).read()
    assert "assert_no_screen_routed(" in src, "the status step does not run the SCREEN pin"
