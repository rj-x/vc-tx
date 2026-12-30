"""Register 130 pins: the bucket edges, the top-bucket degradation
statistic (rest-minus-top, one-sided, distinct paths, top-bucket
measurability), and the within-stratum permutation null (twin-run; a
real degradation clears, a flat world does not)."""
import json

import numpy as np

from backtest.vol_regime import (MIN_TOD_N, MIN_TOP_N, TOD_SLOT_MIN,
                                 TRAIL_SESSIONS, VOL_BUCKETS, _slot_of,
                                 bucket_of, cell, degradation,
                                 stratum_null)


def test_tod_slot_arithmetic():
    # register 134: 30-min clock buckets on close stamps; 13:56 sits in
    # the 13:30-14:00 slot, and a close at exactly 13:30 joins it
    m = 60_000_000_000
    assert (TOD_SLOT_MIN, MIN_TOD_N) == (30, 20)
    assert _slot_of((13 * 60 + 56) * m) == 27
    assert _slot_of((13 * 60 + 30) * m) == 27
    assert _slot_of((13 * 60 + 29) * m) == 26
    assert _slot_of(0) == 0


def test_tod_slots_are_native_across_both_2026_clock_changes():
    """Register 140 pin: the same NATIVE half-hour keeps one slot index
    on both sides of each clock change; the retired UTC slots do not."""
    import pandas as pd
    from backtest.vol_regime import _slots_of, native_tz
    import numpy as np
    ns = lambda s: pd.Timestamp(s + "+00:00").value
    assert native_tz("uk100fut") == "Europe/London"
    assert native_tz("ger40fut") == "Europe/Berlin"
    assert native_tz("nas100fut") == native_tz("us30fut") \
        == "America/New_York"
    # 10:00 New York = 14:00Z before Nov 1, 15:00Z after
    a, b = ns("2026-10-30 14:00"), ns("2026-11-02 15:00")
    assert _slot_of(a, "America/New_York") \
        == _slot_of(b, "America/New_York") == 20
    assert _slot_of(a) != _slot_of(b)                  # the defect
    # the divergence week: 14:00Z is 10:00 NY on Oct 27 AND Oct 23
    assert _slot_of(ns("2026-10-23 14:00"), "America/New_York") \
        == _slot_of(ns("2026-10-27 14:00"), "America/New_York")
    # 08:30 London = 07:30Z before Oct 25, 08:30Z after; Berlin likewise
    for tz, h in (("Europe/London", 8), ("Europe/Berlin", 9)):
        a, b = ns("2026-10-23 07:30"), ns("2026-10-26 08:30")
        assert _slot_of(a, tz) == _slot_of(b, tz) == (h * 60 + 30) // 30
    arr = np.array([ns("2026-10-30 14:00"), ns("2026-11-02 15:00")])
    assert list(_slots_of(arr, "America/New_York")) == [20, 20]
    assert list(_slots_of(arr, "UTC")) == [28, 30]


def _rows(spec, seed=0):
    rs = np.random.RandomState(seed)
    out, i = [], 0
    for bucket, base, n in spec:
        for p in rs.normal(base, 1.0, n):
            # instrument + open_ts: the row's random-stream key
            out.append({"bucket": bucket, "pts": float(p),
                        "instrument": "uk100fut",
                        "open_ts": f"2026-08-{10 + i % 5} 09:00:00+00:00",
                        "stopped": p < 0, "path": f"p{i}"})
            i += 1
    return out


def test_bucket_edges():
    assert [bucket_of(x) for x in (0, 49.9, 50, 79.9, 80, 94.9, 95,
                                   100)] == \
        ["<50", "<50", "50-80", "50-80", "80-95", "80-95", ">=95",
         ">=95"]
    assert bucket_of(None) is None
    assert (TRAIL_SESSIONS, VOL_BUCKETS) == (20, (50, 80, 95))


def test_degradation_direction_and_measurability():
    rows = _rows([("<50", 5.0, 30), ("50-80", 5.0, 30),
                  (">=95", -5.0, 15)])
    gap, sgap, ct, cr = degradation(rows)
    assert gap > 8 and sgap > 0.5          # top bucket worse, more stops
    thin = _rows([("<50", 5.0, 30), (">=95", -5.0, MIN_TOP_N - 1)])
    assert degradation(thin)[0] is None    # top bucket unmeasurable
    # duplicated paths count once (register 113 rides in)
    dup = _rows([(">=95", -5.0, 12)])
    for r in dup[1:]:
        r["path"] = dup[0]["path"]
    assert cell(dup)["n_distinct"] == 1


def test_stratum_null_twin_run_and_significance():
    hot = _rows([("<50", 5.0, 60), ("50-80", 5.0, 40),
                 (">=95", -6.0, 20)])
    n1, n2 = stratum_null(hot), stratum_null(hot)
    assert json.dumps(n1.tolist()) == json.dumps(n2.tolist())
    gap = degradation(hot)[0]
    valid = n1[~np.isnan(n1)]
    assert gap > np.percentile(valid, 95)          # a real split clears
    flat = _rows([("<50", 0.0, 60), ("50-80", 0.0, 40),
                  (">=95", 0.0, 20)], seed=3)
    gf = degradation(flat)[0]
    vf = stratum_null(flat)
    vf = vf[~np.isnan(vf)]
    assert not gf > np.percentile(vf, 95)          # a flat world stays quiet
