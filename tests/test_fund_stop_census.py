"""Register 153: Q-FUND Stage 1 — the census arithmetic, the
UNMEASURABLE rule, and the pre-registration licence."""
import json

import pytest

import backtest.fund_stop_census as fc


def test_the_set_is_as_registered():
    assert fc.SIZE_GRID == (1, 2, 5, 10)
    assert fc.LADDER == (20, 25, 50, 75)
    assert fc.STAGE2_MIN_EXCEED == 10


def test_fund_percent_is_mae_in_atr_times_sizing():
    # 1 ATR costs 5% of the fund -> a 4 ATR excursion is 20% of the fund
    assert fc.fund_pct(4.0, 5) == 20.0
    assert fc.exceeds(4.0, 5, 20) and not fc.exceeds(3.99, 5, 20)
    assert fc.exceeds(2.0, 10, 20) and not fc.exceeds(2.0, 10, 25)


def test_rung_cell_counts_exceedances_and_their_winners():
    tr = [{"mae_atr": 5.0, "pts": 3.0}, {"mae_atr": 4.0, "pts": -9.0},
          {"mae_atr": 1.0, "pts": 2.0}]
    c = fc.rung_cell(tr, 5, 20)
    assert (c["n"], c["winners"], c["win_share"]) == (2, 1, 0.5)


def test_zero_exceedances_is_unmeasurable_never_a_zero_rate():
    c = fc.rung_cell([{"mae_atr": 1.0, "pts": 2.0}], 1, 75)
    assert c["n"] == 0 and c["win_share"] is None and not c["measurable"]
    assert fc._cell_txt(c) == "UNMEASURABLE"


def test_the_census_refuses_without_its_pre_registration(tmp_path):
    log = tmp_path / "trial_log.jsonl"
    log.write_text(json.dumps({"name": "prereg_other"}) + "\n")
    assert not fc.registered(str(log))
    log.write_text(json.dumps({"name": fc.PREREG}) + "\n")
    assert fc.registered(str(log))
    assert fc.registered()                  # the counted entry is in the log
