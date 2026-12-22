"""Register 154: Q-FUND Stage 2 — one cell, descriptive. The stop swap
and the fund arithmetic."""
import pytest

import backtest.fund_stop_replay as fr


def test_the_fund_stop_is_rung_over_sizing():
    assert fr.SIZE_ATR_PCT == 10 and fr.RUNG == 50
    assert fr.FUND_STOP_ATR == 5.0
    assert fr.fund_pct(-100.0, 40.0) == -25.0      # 2.5 ATR lost = 25%
    assert fr.fund_pct(-200.0, 40.0) == -50.0      # 5 ATR lost = the rung


def test_only_the_stop_is_replaced():
    from backtest.recipes import (RECIPE_SET_VERSION, RECIPE_SETS,
                                  specialize)
    reg = specialize(RECIPE_SETS[RECIPE_SET_VERSION][fr.ARM], fr.LEG)
    wide = fr.fund_recipe(reg)
    assert reg["stages"][0]["stop"] == [("atr", 2.5, "15min")]   # untouched
    assert wide["stages"][0]["stop"] == [("atr", 5.0, "15min")]
    assert wide["stages"][0]["target"] is None and len(wide["stages"]) == 1
    assert {k: v for k, v in wide.items() if k != "stages"} \
        == {k: v for k, v in reg.items() if k != "stages"}
    multi = specialize(RECIPE_SETS[RECIPE_SET_VERSION]["R-OP2"], fr.LEG)
    with pytest.raises(ValueError):
        fr.fund_recipe(multi)


def test_stage2_is_licensed_by_the_counted_ruling():
    assert fr.licensed()
