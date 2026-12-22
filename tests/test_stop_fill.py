"""Register 155 (operator ruling 2026-12-22, flag c): the pessimistic
stop fill is a SIDE column — the close of the stop bar on a High-release
minute — and the registered fill is untouched."""
import pandas as pd

import backtest.stop_fill as sf

M = sf.MINUTE_NS


def _ns(s):
    return pd.Timestamp(s, tz="UTC").value


REL = [(_ns("2026-10-02 12:30"), "USD", "High", "Non-Farm"),
       (_ns("2026-10-02 14:00"), "USD", "Medium", "ISM")]
BARS = sf.Bars(loader=lambda instr: {
    _ns("2026-10-02 12:30"): (51786.5, 51535.5, 51630.5),
    _ns("2026-10-02 14:00"): (51700.0, 51600.0, 51650.0)})


def _row(close_ts, reason="stop", direction=-1, close_price=51604.4,
         open_ts="2026-10-02 12:04:00+00:00"):
    return {"instrument": "us30fut", "open_ts": open_ts,
            "close_ts": close_ts, "exit_reason": reason,
            "direction": direction, "close_price": close_price,
            "points": -125.4}


def test_only_high_rows_make_a_release_minute():
    assert sf.release_minutes(REL) == {_ns("2026-10-02 12:30")}
    assert sf.RELEASE_IMPACT == "High"
    assert sf.STOP_REASONS == ("stop", "stop_gap")


def test_the_stop_bar_opens_one_minute_before_the_journal_close_stamp():
    assert sf.stop_bar_open("2026-10-02 12:31:00+00:00") \
        == _ns("2026-10-02 12:30")


def test_column_is_the_bar_close_and_blank_everywhere_else():
    mins, cov = sf.release_minutes(REL), (lambda day: True)
    rows = [_row("2026-10-02 12:31:00+00:00"),                 # priced
            _row("2026-10-02 12:31:00+00:00", reason="stop_gap"),
            _row("2026-10-02 12:31:00+00:00", reason="narrative"),
            _row("2026-10-02 12:32:00+00:00"),                 # next minute
            _row("2026-10-02 14:01:00+00:00"),                 # Medium row
            _row("2026-10-02 12:31:00+00:00",                  # lockbox span
                 open_ts="2026-08-05 10:00:00+00:00")]
    before = [(r["close_price"], r["points"]) for r in rows]
    assert sf.annotate(rows, mins, BARS, cov) == 2
    assert [r[sf.COLUMN] for r in rows] == [51630.5, 51630.5, "", "", "", ""]
    # the registered fill is untouched
    assert [(r["close_price"], r["points"]) for r in rows] == before
    # outside calendar coverage: not priced
    out = [_row("2026-10-02 12:31:00+00:00")]
    assert sf.annotate(out, mins, BARS, lambda day: False) == 0


def test_delta_is_signed_by_direction():
    short = _row("2026-10-02 12:31:00+00:00")
    # short stopped at 51604.4; the bar closed higher: worse for a short
    assert round(sf.delta_pts(short, 51630.5), 1) == -26.1
    long_ = _row("x", direction=1, close_price=51604.4)
    assert round(sf.delta_pts(long_, 51630.5), 1) == 26.1


def test_campaign_runs_the_page_after_the_trade_layer():
    import os
    src = open(os.path.join(os.path.dirname(sf.__file__),
                            "campaign.py")).read()
    assert src.index('"backtest.trade_layer"') \
        < src.index('"backtest.stop_fill"')
    tl = open(os.path.join(os.path.dirname(sf.__file__),
                           "trade_layer.py")).read()
    assert "cols.append(_SF_COL)" in tl
