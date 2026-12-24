"""Register 109 pins: the INSIGHTS ledger indexes only what its sources
say (a WATCH cell clears exactly the statistics its flags say; a
tail-carried cell never indexes), the DELTA is a set difference against
the previous ledger line with first-seen dates riding forward, ages are
whole weeks, and a same-date re-emission replaces its own line (twin
runs idempotent)."""
import json
import os

from backtest.insights import (age_weeks, clearing_cells, delta,
                               load_ledger, watch_entries, write_ledger)


def _pmw():
    cell = {"variant": "R-ARM15", "session": "dead", "slot": "none", "n": 35,
            "median": 21.74, "win_rate": 0.63, "weeks_pos": 2,
            "weeks_meas": 2, "net_pts": 612.5, "max_win_share": 0.22,
            "tail_carried": False, "sel_pct_win": 96.0,
            "sel_pct_median": 100.0, "beats_field_null_win": True,
            "beats_field_null_median": False}
    tail = dict(cell, variant="R-NOTRAIL", tail_carried=True,
                beats_field_null_median=True)
    return {"markets": {"ger40fut|backtest": {"cells": [cell, tail]}},
            "ladder_handoffs": [{"instrument": "uk100fut", "arm": "R-SCALP-H6",
                                 "statistic": "win_rate", "rung": 0.25,
                                 "n": 47, "value": 0.872, "sel_pct": 100.0,
                                 "beats_field_null": True,
                                 "null_kind": "members' best-over-rungs"}],
            "census_watch": [{"instrument": "ger40fut", "signal": "S0-H6",
                              "window": "forward", "n": 96,
                              "net_reach_pct": 32.3, "sel_pct": 100.0,
                              "beats_field_null": True, "measurable": True,
                              "n_to_measurable": 0}],
            "candidate_pool": [{"cell": "x", "legs": "ger40fut",
                                "mechanism": ""}]}


def test_clearing_cells_follow_source_flags():
    out = clearing_cells(_pmw(), {}, {}, {}, {}, {}, {}, {})
    keys = [c["key"] for c in out]
    assert "pmw:ger40fut|backtest|R-ARM15|dead|none:win_rate" in keys
    assert "pmw:ger40fut|backtest|R-ARM15|dead|none:median" not in keys
    assert not any("R-NOTRAIL" in k for k in keys)      # tail-carried
    assert "handoff:uk100fut|R-SCALP-H6|win_rate" in keys
    assert "census:ger40fut|forward|S0-H6" in keys
    # a field-level reading indexes only when the source says significant
    survey = {"results": [{"instrument": "uk100fut", "cells": {},
                           "null": {"consistency": {
                               "field_significant": False,
                               "percentile_vs_null": 89.0}}}]}
    assert not any(c["key"].startswith("survey-field")
                   for c in clearing_cells({}, survey, {}, {}, {}, {}, {}, {}))
    survey["results"][0]["null"]["consistency"]["field_significant"] = True
    assert any(c["key"] == "survey-field:uk100fut:consistency"
               for c in clearing_cells({}, survey, {}, {}, {}, {}, {}, {}))


def test_delta_and_ages():
    prev = {"date": "2026-08-23", "clearing": ["a", "b"], "watch": ["w1"],
            "first_seen": {"a": "2026-08-16", "b": "2026-08-23",
                           "w1": "2026-08-23"}}
    d = delta(prev, ["b", "c"], ["w1", "w2"], "2026-08-30")
    assert (d["crossed"], d["aged"], d["died"]) == (["c"], ["b"], ["a"])
    assert (d["watch_new"], d["watch_died"]) == (["w2"], [])
    assert d["first_seen"]["a"] == "2026-08-16"        # rides forward
    assert d["first_seen"]["c"] == "2026-08-30"
    assert age_weeks(d["first_seen"], "a", "2026-08-30") == 2
    assert age_weeks(d["first_seen"], "c", "2026-08-30") == 0
    d0 = delta(None, ["b"], [], "2026-08-30")
    assert d0["crossed"] == ["b"] and d0["previous_date"] is None


def test_ledger_same_date_replaces(tmp_path):
    p = str(tmp_path / "ledger.jsonl")
    art = {"date": "2026-08-30", "clearing": [{"key": "a"}],
           "watch": [{"key": "w"}], "delta": {"first_seen": {"a": "2026-08-30",
                                                             "w": "2026-08-30"}}}
    write_ledger(art, "abc", p)
    write_ledger(art, "abc", p)
    lines = load_ledger(p)
    assert len(lines) == 1 and lines[0]["clearing"] == ["a"]
    art2 = dict(art, date="2026-09-06", clearing=[])
    write_ledger(art2, "abc", p)
    assert [l["date"] for l in load_ledger(p)] == ["2026-08-30", "2026-09-06"]


def test_watch_entries_carry_pool_and_census():
    w, fw = watch_entries(_pmw(), {}, {}, {}, {})
    kinds = {e["kind"] for e in w}
    assert {"candidate pool", "HELD sentence", "ladder hand-off",
            "census clear"} <= kinds
    assert any("EMPTY" in e["status"] for e in w if e["kind"] == "candidate pool")
    assert fw == {}


def test_slot_keyed_clocks_restart_at_register_140():
    """Register 148 (operator ruling 2026-11-28 item 2): slot-keyed
    cells restart their emission clock at the register-140 re-basing;
    that emission's delta is a re-basing, never crossed/died."""
    from backtest.insights import REBASE, rebase_record, slot_keyed
    assert REBASE == ("2026-11-17", 140)
    assert slot_keyed("event:R-ARM15|close15|nas100fut")
    assert slot_keyed("pmw:us30fut|forward|R-BE|london|none:median")
    assert not slot_keyed("event:R-BE|held:high|ger40fut")
    assert not slot_keyed("event:R-ARM15|news30:native|uk100fut")
    assert not slot_keyed("survey:x|y")
    prev = {"date": "2026-11-09", "clearing": ["event:A|open15|x", "survey:s"],
            "watch": [], "first_seen": {"event:A|open15|x": "2026-08-30",
                                        "survey:s": "2026-08-30"}}
    d = delta(prev, ["event:A|open15|x", "survey:s"], [], "2026-11-17")
    assert d["rebased"] is True
    assert d["first_seen"]["event:A|open15|x"] == "2026-11-17"   # restarted
    assert d["first_seen"]["survey:s"] == "2026-08-30"           # untouched
    later = delta({"date": "2026-11-17", "clearing": [], "watch": [],
                   "first_seen": d["first_seen"]}, [], [], "2026-12-21")
    assert later["rebased"] is False
    rb = rebase_record([{"date": "2026-11-09", "clearing": ["a", "b"]},
                        {"date": "2026-11-17", "clearing": ["b", "c", "d"]},
                        {"date": "2026-12-21", "clearing": ["b"]}])
    assert (rb["entered"], rb["left"], rb["carried"]) == (2, 1, 1)
    assert rb["emissions_since"] == 2 and rb["previous_date"] == "2026-11-09"
    assert rebase_record([{"date": "2026-11-01", "clearing": []}]) is None


def _weekdays(lo, hi):
    import pandas as pd
    return [str(d.date()) for d in pd.bdate_range(lo, hi)]


def test_same_tape_reruns_do_not_count_register_154():
    """Rule 1 (operator ruling 2026-12-22): an emission counts toward a
    >= 6 clock only when its inputs hold tape absent from the last
    counted emission. RE-KEYED by the ruling of 2026-12-23 (register
    156): the stamp is a hash of the session dates in the inputs, so
    the post-spend emission of 2026-12-23 counts — the journal's last
    open day did not move, its inputs gained the unsealed fortnight.
    All families read 3 of 6."""
    from backtest.insights import counted, emission_clock, sessions_stamp
    days = lambda: _weekdays("2026-10-01", "2026-12-18")   # noqa: E731
    led = [{"date": d} for d in ("2026-11-09", "2026-11-17", "2026-12-20",
                                 "2026-12-22", "2026-12-23")]
    cur = emission_clock(led, "current", dates_fn=days)
    assert [(e["date"], e["counted"]) for e in cur] == [
        ("2026-11-17", True), ("2026-12-20", True), ("2026-12-22", False),
        ("2026-12-23", True)]
    assert cur[2]["why"].startswith("same session dates")
    # the post-spend stamp holds exactly the ten sealed weekdays more
    n = lambda e: int(e["tape"].split(":")[1])              # noqa: E731
    assert n(cur[3]) - n(cur[2]) == len(_weekdays("2026-12-01",
                                                  "2026-12-14"))
    lag = emission_clock(led, "lagged", dates_fn=days)
    assert [(e["date"], e["counted"]) for e in lag] == [
        ("2026-11-17", False), ("2026-12-20", True), ("2026-12-22", True),
        ("2026-12-23", True)]
    assert lag[0]["why"].startswith("stale journal")
    assert counted(led, "current", dates_fn=days) == 3
    assert counted(led, "lagged", dates_fn=days) == 3
    # a stamped later emission: a re-run does not count, new dates do
    same = cur[3]["tape"]
    rerun = led + [{"date": "2026-12-24",
                    "tape": {"current": same, "lagged": same}}]
    assert counted(rerun, "current", dates_fn=days) == 3
    assert counted(rerun, "lagged", dates_fn=days) == 3
    more = sessions_stamp(_weekdays("2026-10-01", "2026-12-24"))
    fresh = rerun + [{"date": "2026-12-29",
                      "tape": {"current": more, "lagged": more}}]
    assert counted(fresh, "current", dates_fn=days) == 4
    assert counted(fresh, "lagged", dates_fn=days) == 4


def test_the_stamp_is_the_session_dates_not_the_last_day_register_156():
    from backtest.insights import input_dates, sessions_stamp
    days = _weekdays("2026-11-20", "2026-12-18")
    sealed = input_dates(days, spent=("2026-09",))
    spent = input_dates(days, spent=("2026-09", "2026-12"))
    assert max(sealed) == max(spent) == "2026-12-18"     # same last day
    assert sorted(spent - sealed) == _weekdays("2026-12-01", "2026-12-14")
    assert sessions_stamp(sealed) != sessions_stamp(spent)
    assert sessions_stamp(reversed(days)) == sessions_stamp(days)
    assert input_dates(days, through="2026-11-30", spent=()) \
        == set(_weekdays("2026-11-20", "2026-11-30"))


def test_clock_family_of_a_key():
    from backtest.insights import clock_family
    assert clock_family("vol:R-OP2|vol>=95|us30fut") == "lagged"
    assert clock_family("stress:x") == "lagged"
    assert clock_family("event:R-BE|open15|ger40fut") == "current"
