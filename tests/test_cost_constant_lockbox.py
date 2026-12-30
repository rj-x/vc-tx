"""Programme Plan rule 2, DATA-INTEGRITY test (iii) (register 160): no bar
inside the Aug 4-14 lockbox span or inside an unspent sealed window
contributes to the per-leg cost constant."""
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from backtest import recipes as R            # noqa: E402
from engine import store_loader as sl        # noqa: E402


def _store(tmp_path, rows):
    d = tmp_path / "clean_finsa"
    d.mkdir()
    pd.DataFrame(rows, columns=["time", "spread", "in_cash"]).to_csv(
        d / "xxfut_1min.csv", index=False)


def test_lockbox_and_unspent_sealed_bars_do_not_enter_the_cost_constant(
        tmp_path, monkeypatch):
    rows = [(f"2026-07-2{d} 14:0{m}:00+00:00", 2.0, True)
            for d in range(1, 4) for m in range(5)]             # working set
    rows += [(f"2026-08-0{d} 14:0{m}:00+00:00", 50.0, True)
             for d in range(5, 9) for m in range(9)]            # LOCKBOX
    rows += [(f"2027-03-0{d} 14:0{m}:00+00:00", 70.0, True)
             for d in range(2, 6) for m in range(9)]            # unspent sealed
    rows += [("2026-07-21 02:00:00+00:00", 9.0, False)]         # not cash
    _store(tmp_path, rows)
    monkeypatch.setattr(R, "ROOT", str(tmp_path))
    assert "2027-03" not in sl.SPENT_SEALED
    assert R._spread_median("xxfut") == 2.0
    # a SPENT sealed window is ordinary tape (rule 2 iii, second clause)
    spent = [(f"2026-09-0{d} 14:0{m}:00+00:00", 4.0, True)
             for d in range(1, 9) for m in range(9)]
    (tmp_path / "clean_finsa" / "xxfut_1min.csv").unlink()
    (tmp_path / "clean_finsa").rmdir()
    _store(tmp_path, rows + spent)
    assert "2026-09" in sl.SPENT_SEALED
    assert R._spread_median("xxfut") == 4.0


def test_the_constant_is_unmoved_on_the_real_store():
    """The fix changed no number: the tariff is the same inside and
    outside the lockbox."""
    for leg, want in (("uk100fut", 1.3), ("ger40fut", 1.5),
                      ("nas100fut", 1.8), ("us30fut", 2.6)):
        assert R._spread_median(leg) == want


def test_the_dev_slice_does_not_narrow_the_constant(monkeypatch):
    monkeypatch.setenv("VC_DEV_SLICE", "1")
    monkeypatch.setenv("VC_DEV_SCORED_FROM", "2026-09-01")
    monkeypatch.setenv("VC_DEV_SCORED_TO", "2026-09-14")
    assert R._spread_median("us30fut") == 2.6
