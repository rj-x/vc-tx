"""Register 141 pins (register 104 part 3 amended; EUR joined by the
2026-11-28 ruling, a redefinition under 141): High USD/GBP/EUR staged
rows merge into the live calendar automatically with a dated log entry;
everything else stays staged; the gate fails only on unmerged High
USD/GBP rows or a lapsed current-week fetch, and warns on week holes.
THE INCIDENT IS THE PIN: the human gate lapsed 2026-08-28 -> 09-16 and
again from 2026-09-18 through the 51-day freeze."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from macro_fetch import auto_merge, calendar_gate, week_holes


def _w(tmp_path, name, rows, extra=""):
    p = tmp_path / name
    p.write_text("utc_time,currency,impact,name" + extra + "\n"
                 + "\n".join(rows) + "\n")
    return str(p)


def _stg(tmp_path):
    return _w(tmp_path, "stg.csv", [
        "2026-08-28T14:00:00Z,USD,High,a,,",
        "2026-09-02T12:30:00Z,USD,High,b,1,2",
        "2026-09-02T13:00:00Z,EUR,High,ecb,,",
        "2026-09-02T13:30:00Z,AUD,High,rba,,",
        "2026-09-03T06:00:00Z,GBP,High,c,,",
        "2026-09-03T12:30:00Z,USD,Medium,d,,"], ",forecast,previous")


def test_auto_merge_moves_only_high_usd_gbp_eur_and_logs(tmp_path):
    live = _w(tmp_path, "live.csv", ["2026-08-28T14:00:00Z,USD,High,a"])
    log = str(tmp_path / "log.md")
    rows = auto_merge(live, _stg(tmp_path), log, now="2026-09-01T10:00Z")
    assert [r["name"] for r in rows] == ["b", "ecb", "c"]   # AUD stays
    got = open(live).read().splitlines()
    assert got[0] == "utc_time,currency,impact,name"       # lean schema
    assert [l.split(",")[3] for l in got[1:]] == ["a", "b", "ecb", "c"]
    text = open(log).read()
    assert "2026-09-01 — AUTO-MERGE (register 141): 3 High USD/GBP/EUR" in text
    assert "2026-09-03T06:00:00Z GBP c" in text
    # idempotent: a second run merges nothing and logs nothing
    assert auto_merge(live, _stg(tmp_path), log) == []
    assert open(log).read() == text


def test_gate_fails_on_unmerged_high_then_clears_after_merge(tmp_path):
    live = _w(tmp_path, "live.csv", ["2026-08-28T14:00:00Z,USD,High,a"])
    stg = _stg(tmp_path)
    rc, msgs = calendar_gate(live, stg, now="2026-09-01T10:00:00Z")
    assert rc == 1 and any("UNMERGED HIGH USD/GBP/EUR: 3" in m for m in msgs)
    auto_merge(live, stg, None)
    # a live max in the PAST no longer fails (the retired register-104
    # rule): Saturday after the week's last High row
    rc, msgs = calendar_gate(live, stg, now="2026-09-05T10:00:00Z")
    assert rc == 0 and any("calendar ok" in m for m in msgs)
    assert not any("STALE" in m or "UNMERGED" in m for m in msgs)


def test_gate_fails_when_current_week_unfetched_and_warns_holes(tmp_path):
    live = _w(tmp_path, "live.csv", ["2026-08-28T14:00:00Z,USD,High,a"])
    stg = _stg(tmp_path)
    auto_merge(live, stg, None)
    rc, msgs = calendar_gate(live, stg, now="2026-09-16T10:00:00Z")
    assert rc == 1 and any("CALENDAR FETCH LAPSED" in m for m in msgs)
    assert any("WEEK HOLE: the week of 2026-09-06" in m for m in msgs)


def test_week_holes_finds_the_2026_11_08_shape():
    # the incident: fetched Fri Nov 6 and Sun Nov 15 — the feed week
    # Sun Nov 8 -> Sat Nov 14 was never captured (weeks are Sunday-start)
    import pandas as pd
    st = pd.DataFrame({"utc_time": ["2026-11-06T21:45:00Z",
                                    "2026-11-15T21:30:00Z",
                                    "2026-11-16T00:01:00Z"]})
    assert week_holes(st, pd.Timestamp("2026-11-17T10:00Z")) \
        == ["2026-11-08"]


def test_adp_row_does_not_trip_the_nfp_anchor(tmp_path):
    """THE INCIDENT IS THE PIN (2026-11-28 sync): an ADP Non-Farm row
    at 12:15Z failed staging validation, so the fetch raised before the
    automatic merge ran. The anchor belongs to the BLS release only."""
    import pytest
    from engine.macro import MacroCalendarError, load_and_validate
    ok = _w(tmp_path, "ok.csv", [
        "2026-09-30T12:15:00Z,USD,Medium,ADP Non-Farm Employment Change",
        "2026-10-02T12:30:00Z,USD,High,Non-Farm Employment Change"])
    assert len(load_and_validate(ok, warn_fn=lambda *_a: None)) == 2
    bad = _w(tmp_path, "bad.csv", [
        "2026-10-02T12:15:00Z,USD,High,Non-Farm Employment Change"])
    with pytest.raises(MacroCalendarError):
        load_and_validate(bad, warn_fn=lambda *_a: None)


def test_dedup_key_is_date_currency_name_within_five_minutes_register_152():
    """Operator ruling 2026-12-21 2c: a release re-timed by a minute is
    one row (the later one kept); a different currency at the same
    minute and name is a different row; six minutes apart is two rows."""
    import pandas as pd
    import macro_fetch as mf
    rows = [("2026-10-06T12:14:00Z", "USD", "Low", "ADP Weekly", "", "20.0K"),
            ("2026-10-06T12:15:00Z", "USD", "Low", "ADP Weekly", "", "22.5K"),
            ("2026-12-04T13:30:00Z", "USD", "High", "Unemployment Rate", "", ""),
            ("2026-12-04T13:30:00Z", "CAD", "High", "Unemployment Rate", "", ""),
            ("2026-12-07T09:00:00Z", "EUR", "Low", "Speaks", "", ""),
            ("2026-12-07T09:06:00Z", "EUR", "Low", "Speaks", "", "")]
    df = pd.DataFrame(rows, columns=["utc_time", "currency", "impact",
                                     "name", "forecast", "previous"])
    out = mf.dedup_rows(df)
    assert len(out) == 5
    adp = out[out["name"] == "ADP Weekly"]
    assert list(adp["utc_time"]) == ["2026-10-06T12:15:00Z"]
    assert list(adp["previous"]) == ["22.5K"]
    assert set(out[out["name"] == "Unemployment Rate"]["currency"]) \
        == {"USD", "CAD"}
    # a fresh fetch that re-times a row EARLIER still wins (arrival order)
    fresh = pd.DataFrame([("2026-10-06T12:13:00Z", "USD", "Low",
                           "ADP Weekly", "", "21.0K")], columns=df.columns)
    out2 = mf.dedup_rows(pd.concat([out, fresh], ignore_index=True))
    assert list(out2[out2["name"] == "ADP Weekly"]["utc_time"]) \
        == ["2026-10-06T12:13:00Z"]
