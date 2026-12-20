"""Register 137 pins: the inverted predicate (a LOW percentile gates,
None never does, the joint form needs both), the five-point grid, and
twin-run bit-identity of the cell accounting."""
import json

from backtest.vol_floor import (FLOOR_X, JOINT_X, gate_cell, gate_grid,
                                gated)


def test_grid_is_the_preregistered_five():
    assert (FLOOR_X, JOINT_X) == ((30, 50), 50)
    assert gate_grid() == (("pooled", 30), ("pooled", 50),
                           ("tod", 30), ("tod", 50), ("joint", 50))


def test_predicate_inversion_and_none_handling():
    # low volatility gates; high does not — the register-132 predicate
    # inverted
    assert gated(20.0, 90.0, "pooled", 30)
    assert not gated(80.0, 20.0, "pooled", 30)
    assert gated(90.0, 20.0, "tod", 30)
    assert not gated(20.0, 80.0, "tod", 30)
    # joint needs BOTH below
    assert gated(40.0, 45.0, "joint", 50)
    assert not gated(40.0, 55.0, "joint", 50)
    assert not gated(55.0, 40.0, "joint", 50)
    # a None percentile never gates, any form
    assert not gated(None, 10.0, "pooled", 50)
    assert not gated(10.0, None, "tod", 50)
    assert not gated(None, 10.0, "joint", 50)
    assert not gated(10.0, None, "joint", 50)


def _rows():
    out = []
    for i in range(40):
        pc = float(i * 2.5)            # 0 .. 97.5
        out.append({"atr_pctl": pc, "atr_pctl_tod": 100.0 - pc,
                    "pts": 10.0 if i % 2 else -8.0,
                    "stopped": i % 2 == 0, "path": f"p{i}"})
    return out


def test_cell_accounting_twin_run_and_direction():
    a = json.dumps(gate_cell(_rows(), "pooled", 50))
    b = json.dumps(gate_cell(_rows(), "pooled", 50))
    assert a == b
    c = gate_cell(_rows(), "pooled", 50)
    # rows 0..19 gate (pctl < 50): 10 winners of +10, 10 losers of -8
    assert c["skipped"] == 20
    assert c["foregone_win_pts"] == 100.0
    assert c["avoided_loss_pts"] == 80.0
    assert c["net_delta"] == -20.0
    # the joint form gates only the overlap (both < 50): pooled<50 is
    # i<20, tod<50 is i>20 — empty overlap here
    assert gate_cell(_rows(), "joint", 50)["skipped"] == 0


def test_q_bevol_predicate_split_and_weeks(tmp_path):
    """Register 146 pins: the joint TOP-of-distribution predicate
    (both strictly above 95, non-overlap, None never qualifies), the
    2026-12-01 graded boundary, the positive-week share over measurable
    weeks, and the licence — no pre-registration, no cell."""
    from backtest.vol_floor import (BEVOL_FROM, BEVOL_MIN_N, BEVOL_X,
                                    bevol_cell, bevol_qualifies,
                                    bevol_registered, bevol_split,
                                    bevol_stats)
    assert (BEVOL_X, BEVOL_FROM, BEVOL_MIN_N) == (95, "2026-12-01", 30)
    assert bevol_qualifies("ny_only", 96.0, 99.0)
    assert not bevol_qualifies("overlap", 96.0, 99.0)
    assert not bevol_qualifies("london", 95.0, 99.0)      # strict
    assert not bevol_qualifies("london", 99.0, 90.0)      # needs both
    assert not bevol_qualifies("london", None, 99.0)
    assert not bevol_qualifies("london", 99.0, None)
    assert bevol_split("2026-11-30 23:59:00+00:00") == "discovery"
    assert bevol_split("2026-12-01 00:00:00+00:00") == "graded"
    tr = ([{"open_ts": "2026-12-15 15:00:00+00:00", "pts": 5.0}] * 3
          + [{"open_ts": "2026-12-22 15:00:00+00:00", "pts": -1.0}] * 3
          + [{"open_ts": "2026-12-29 15:00:00+00:00", "pts": 9.0}] * 2)
    st = bevol_stats(tr)
    assert (st["n"], st["weeks_measurable"], st["weeks_positive"]) \
        == (8, 2, 1)                       # the 2-row week is unmeasured
    assert st["pos_week_share"] == 0.5 and st["median"] == 5.0
    log = tmp_path / "t.jsonl"
    log.write_text(json.dumps({"name": "prereg_vol_floor"}) + "\n")
    assert not bevol_registered(str(log))
    log.write_text(json.dumps({"name": "prereg_q_bevol"}) + "\n")
    assert bevol_registered(str(log))
    # the graded split stays PENDING below the floor and never grades
    rows = [{"instrument": "us30fut", "variant": "R-BE",
             "window": "forward", "session": "ny_only",
             "atr_pctl": 99.0, "atr_pctl_tod": 99.0,
             "open_ts": f"2026-12-15 15:{i:02d}:00+00:00",
             "pts": 4.0, "path": f"p{i}"} for i in range(5)]
    cell = bevol_cell(rows, {})
    assert cell["us30fut"]["graded"]["status"].startswith("PENDING")
    assert "clause_a" not in cell["us30fut"]["graded"]
    assert cell["nas100fut"]["graded"]["n"] == 0
    assert cell["us30fut"]["discovery"]["n"] == 0


def test_q_bevol_pooled_bar_register_147():
    """Register 147 (AMENDMENT_q_bevol_winrate_bar): clause (a)'s
    comparator is the pooled random book — the 95th percentile of win
    rate over 1000 seeded draws of size N; deterministic, bounded,
    None on an empty side; and the clause reads strictly above it."""
    from backtest.vol_floor import (BEVOL_BAR_DRAWS, BEVOL_BAR_PCTL,
                                    BEVOL_MIN_N, bevol_cell,
                                    bevol_pooled_bar)
    assert (BEVOL_BAR_DRAWS, BEVOL_BAR_PCTL) == (1000, 95)
    pool = [1.0] * 50 + [-1.0] * 50
    bar = bevol_pooled_bar(pool, 30)
    assert bar == bevol_pooled_bar(pool, 30)          # twin-run
    assert 0.5 < bar < 0.8                            # above the mean
    assert bevol_pooled_bar(pool, 300) < bar          # tightens with N
    assert bevol_pooled_bar([], 30) is None
    assert bevol_pooled_bar(pool, 0) is None
    assert bevol_pooled_bar([1.0] * 9, 30) == 1.0     # small pool is fine

    def rows(win_every):
        return [{"instrument": "us30fut", "variant": "R-BE",
                 "window": "forward", "session": "ny_only",
                 "atr_pctl": 99.0, "atr_pctl_tod": 99.0,
                 "open_ts": f"2026-12-{15 + i // 10:02d} "
                            f"15:{i % 60:02d}:00+00:00",
                 "pts": 4.0 if i % win_every else -1.0,
                 "path": f"p{i}"} for i in range(BEVOL_MIN_N)]
    bands = {"us30fut": {"graded": {"pool_pts": pool, "pool_n": 100,
                                    "pool_win_rate": 0.5}}}
    g = bevol_cell(rows(10), bands)["us30fut"]["graded"]
    assert g["win_rate"] == 0.9 and g["win_rate_bar"] == bar
    assert g["clause_a"] is True
    assert "pool_pts" not in g["member_band"]
    g = bevol_cell(rows(2), bands)["us30fut"]["graded"]   # 50% wins
    assert g["clause_a"] is False
