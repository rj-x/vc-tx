"""Register 30: standing sealed-window schedule — first two weeks of each
quarter born sealed, anchored 2026-09-01 (months Sep/Dec/Mar/Jun, days 1-14
inclusive, UTC). Declared forward-only, by calendar never by content. The
Aug 4-14 legacy lockbox is separate and unchanged."""
import pandas as pd
import pytest

from engine.store_loader import is_sealed, refuse_if_sealed
from backtest.forward_migration import zone_fence


def test_schedule_truth_table():
    assert not is_sealed("2026-09-15 00:00+00:00")   # past window end
    assert not is_sealed("2026-08-20 12:00+00:00")   # pre-schedule
    assert is_sealed("2027-03-01 00:00+00:00")       # Mar window opens
    assert is_sealed("2027-03-14 23:59+00:00")       # last sealed Mar day
    assert not is_sealed("2027-03-15 00:00+00:00")   # Mar window closed
    assert is_sealed("2027-03-10 12:00+00:00")       # Mar window
    assert is_sealed("2027-06-01 12:00+00:00")       # Jun window
    assert not is_sealed("2026-06-05 12:00+00:00")   # before schedule start
    assert not is_sealed("2026-10-05 12:00+00:00")   # non-anchor month


def test_spent_window_is_readable():
    # register 138 (operator ruling 2026-09-19): the 2026-09 window was
    # spent by its one walk-forward evaluation — spent windows read as
    # ordinary record, and the spend is an explicit ledger entry
    from engine.store_loader import SPENT_SEALED
    # register 155 (operator ruling 2026-12-22): the 2026-12 window was
    # spent the same way, citing the signed docket
    assert SPENT_SEALED == ("2026-09", "2026-12")
    for d in ("2026-12-01 00:00", "2026-12-03 10:00", "2026-12-14 23:59"):
        assert not is_sealed(d + "+00:00")
    assert not is_sealed("2026-09-01 00:00+00:00")
    assert not is_sealed("2026-09-03 10:00+00:00")
    assert not is_sealed("2026-09-14 23:59+00:00")
    refuse_if_sealed("2026-09-03 10:00+00:00")       # no refusal, spent


def test_refusal_on_explicit_sealed_target():
    with pytest.raises(SystemExit, match="SEALED WINDOW"):
        refuse_if_sealed("2027-03-03 10:00+00:00")
    refuse_if_sealed("2026-09-20 10:00+00:00")       # open span passes


def test_forward_readout_fence_refuses_sealed_start():
    with pytest.raises(SystemExit, match="SEALED WINDOW"):
        zone_fence("2027-03-02 08:00+00:00")


def test_legacy_lockbox_untouched():
    # the Aug 4-14 lockbox is governed by lockbox.json, not this schedule
    assert not is_sealed("2026-08-10 12:00+00:00")


def test_sealed_mask_matches_is_sealed_register_151():
    """Base-rate denominators drop sealed bars (register 151): the
    vectorised mask agrees with is_sealed bar for bar, the spent
    September window included."""
    import numpy as np
    import pandas as pd
    from engine.store_loader import sealed_mask
    stamps = ["2026-08-20 12:00", "2026-09-05 12:00", "2026-09-15 00:00",
              "2026-11-30 23:59", "2026-12-01 00:00", "2026-12-14 23:59",
              "2026-12-15 00:00", "2027-03-10 12:00", "2027-04-02 09:00"]
    ts = np.array([pd.Timestamp(s, tz="UTC").value for s in stamps])
    assert list(sealed_mask(ts)) == [is_sealed(s + "+00:00") for s in stamps]
    assert list(sealed_mask(ts)) == [False, False, False, False, False,
                                     False, False, True, False]


# register 151, full scope (operator ruling 2026-12-21 item 3): every
# artifact that aggregates over a per-bar window drops sealed bars.
PER_BAR_BASE_MODULES = {
    "scoreboard": "sealed_mask", "conditioning_matrix": "sealed_mask",
    "narrative_survey": "sealed_mask", "sequel_census": "sealed_mask",
    "vwap_census": "sealed_mask", "zone_census": "sealed_mask",
    "zone_census_v3": "sealed_mask", "efficiency": "sealed_mask",
    "signed_volume": "sealed_mask", "drift_census": "sealed_mask",
    "aggregation_decay": "unsealed", "dwell_census": "unsealed",
    "zone_anatomy": "unsealed"}


def test_every_per_bar_window_drops_sealed_bars_register_151():
    """Two halves. (1) Each known per-bar-base module carries its mask.
    (2) A search: any backtest module that cuts a bar array into the
    backtest/forward windows must be on the list — a new artifact
    cannot add an unmasked base silently."""
    import glob
    import os
    import re
    root = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "backtest")
    for mod, token in PER_BAR_BASE_MODULES.items():
        src = open(os.path.join(root, mod + ".py")).read()
        assert token in src, f"{mod}: no {token} on its bar window"
    cut = re.compile(r"\b(ts|idx)\s*(>=|<)\s*\(?\s*"
                     r"(boundary|gl|golive|w_lo|w_hi|lo_ts|hi_ts|lo|hi)\b")
    found = set()
    for p in glob.glob(os.path.join(root, "*.py")):
        if cut.search(open(p).read()):
            found.add(os.path.basename(p)[:-3])
    # trade-level windows: `ts` there is one journal trade's entry time,
    # and the journal never opens a trade on a sealed day
    trade_level = {"vol_pause", "open_pause", "vol_floor"}
    extra = found - set(PER_BAR_BASE_MODULES) - trade_level
    assert not extra, f"unlisted per-bar windows: {sorted(extra)}"


def test_sealed_mask_accepts_a_datetime_index():
    import pandas as pd
    from engine.store_loader import sealed_mask
    ix = pd.DatetimeIndex(["2027-03-01 10:00", "2027-03-15 10:00"], tz="UTC")
    assert list(sealed_mask(ix)) == [True, False]
    assert list(sealed_mask(ix.as_unit("us"))) == [True, False]
