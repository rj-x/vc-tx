# MEANT FOR: tests/test_store_ny_session.py (new test) — the standing form of
# v2.8 section 12.3's assertion. Not placed by D1. D1 ran the same check
# read-only (tools/audit/d1_store_tables.py -> d1_ny_session_assertion.csv): passes.
"""Exploration Program v2.8 section 12.3: the store labels US cash hours
in America/New_York, asserted on 15M across the two prior misalignment
windows (2025-10-26 -> 2025-11-02 and 2026-03-08 -> 2026-03-29) and, as
the Wave-1 running check, on 1M across 2026-10-25 -> 2026-11-01."""
import os

import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WINDOWS = [("15min", "2025-10-26", "2025-11-02"),
           ("15min", "2026-03-08", "2026-03-29"),
           ("1min", "2026-10-25", "2026-11-01")]


@pytest.mark.parametrize("slug", ["nas100fut", "us30fut", "nas100", "us30"])
@pytest.mark.parametrize("tf,a,b", WINDOWS)
def test_in_cash_is_new_york_0930_1600(slug, tf, a, b):
    p = os.path.join(ROOT, "clean_finsa", f"{slug}_{tf}.csv")
    if not os.path.exists(p):
        pytest.skip("no store")
    d = pd.read_csv(p, usecols=["time", "in_cash"])
    d["time"] = pd.to_datetime(d["time"], utc=True)
    w = d[(d["time"] >= pd.Timestamp(a, tz="UTC"))
          & (d["time"] < pd.Timestamp(b, tz="UTC") + pd.Timedelta(days=1))]
    if w.empty:
        pytest.skip("window outside the store")
    ny = w["time"].dt.tz_convert("America/New_York")
    t = ny.dt.hour + ny.dt.minute / 60.0
    want = (t >= 9.5) & (t < 16.0)
    assert (w["in_cash"].values == want.values).all()
    # the window is a real misalignment: London wall-clock hours would differ
    lon = w["time"].dt.tz_convert("Europe/London")
    lt = lon.dt.hour + lon.dt.minute / 60.0
    assert ((lt >= 14.5) & (lt < 21.0)).values.tolist() != want.values.tolist()
