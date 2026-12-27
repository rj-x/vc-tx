"""Programme Plan D0.2 (register 158): the roll detector declares a basis
step that holds, ignores a spike that comes back, and never lets a bar
at or after t into its trailing window."""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import roll_detect as rd          # noqa: E402


def _basis(n=600, step_at=None, step=0.0, spike_at=None):
    rng = np.random.default_rng(7)
    v = 10 + rng.normal(0, 1.0, n)
    if step_at is not None:
        v[step_at:] += step
    if spike_at is not None:
        v[spike_at] += 50
    ix = pd.date_range("2026-12-15", periods=n, freq="1min", tz="UTC")
    return pd.Series(v, index=ix)


def test_a_step_that_holds_is_declared_at_the_close_of_its_first_bar():
    b = _basis(step_at=400, step=40.0)
    r = rd.detect(b, "2026-12-15", "2026-12-15", window=300, step=8,
                  persist=60)
    assert len(r) == 1
    assert r[0]["first_post_roll_bar_open"] == str(b.index[400])
    assert r[0]["declared_at"] == str(b.index[401])
    assert 38 < r[0]["step"] < 42


def test_a_spike_that_comes_back_is_not_a_roll():
    b = _basis(spike_at=400)
    assert rd.detect(b, "2026-12-15", "2026-12-15", window=300, step=8,
                     persist=60) == []


def test_trailing_window_is_strictly_prior():
    """Changing every bar from the roll on cannot move the 'before'
    statistics."""
    a = rd.detect(_basis(step_at=400, step=40.0), "2026-12-15",
                  "2026-12-15", window=300, step=8, persist=60)[0]
    c = rd.detect(_basis(step_at=400, step=90.0), "2026-12-15",
                  "2026-12-15", window=300, step=8, persist=60)[0]
    assert a["basis_before_median"] == c["basis_before_median"]
    assert a["basis_trailing_sd"] == c["basis_trailing_sd"]


def test_outright_hop():
    ix = pd.date_range("2026-12-15", periods=300, freq="1min", tz="UTC")
    out = pd.Series(100.0, index=ix)
    fut = out.copy()
    fut.iloc[:200] -= 25.0
    h = rd.outright_hop(fut, out, tol=1.0, persist=60)
    assert h["first_coinciding_bar_open"] == str(ix[200])
    assert h["common_bars_before"] == 200
    assert h["spread_before_median"] == -25.0
