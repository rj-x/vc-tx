"""Register 156 (operator ruling 2026-12-23, item 7): the December row
review lays data out for the sitting. The points gap must be register
130's own; the ATR-unit gap is the same statistic on points / ATR; the
day-matched variant keeps only days that hold a top-bucket row."""
import numpy as np

import backtest.row_review as rr
import backtest.vol_regime as vr


def _rows(n_rest=40, n_top=12):
    rs = np.random.RandomState(7)
    out = []
    for i in range(n_rest + n_top):
        top = i >= n_rest
        day = f"2026-12-{1 + i % 6:02d}"
        atr = 40.0 if top else 10.0
        pts = float(rs.normal(-8.0 if top else -2.0, 3.0))
        out.append({"instrument": "uk100fut", "variant": "R-OP2",
                    "open_ts": f"{day} 09:{i:02d}:00+00:00",
                    "bucket": ">=95" if top else "<50", "pts": pts,
                    "stopped": pts < 0, "atr": atr, "pts_atr": pts / atr,
                    "path": f"{day} 09:{i:02d}|1|{pts}"})
    return out


def test_the_points_gap_is_register_130s_own():
    rows = _rows()
    g, top, rest = rr.gap_of(rows, "pts")
    g0, _sg, ct, cr = vr.degradation(rows)
    assert abs(g - g0) < 0.011
    assert (top["n"], rest["n"]) == (ct["n_distinct"], cr["n_distinct"])
    null = rr.stratum_null(rows, "pts")
    null0 = vr.stratum_null(rows)
    assert np.allclose(null, null0, atol=0.011, equal_nan=True)


def test_atr_units_divide_each_row_by_its_own_atr():
    rows = _rows()
    g_pts, _t, _r = rr.gap_of(rows, "pts")
    g_atr, top, rest = rr.gap_of(rows, "pts_atr")
    assert g_pts > 0                       # worse in points ...
    # ... and the unit matters: the top bucket's ATR is four times the
    # rest's here, so the ATR gap is not the points gap rescaled by one
    # number
    assert (top["atr"], rest["atr"]) == (40.0, 10.0)
    assert abs(g_atr - (rest["median"] - top["median"])) < 1e-12
    assert g_atr < g_pts / 10.0


def test_unmeasurable_below_the_matrix_floor():
    g, top, _rest = rr.gap_of(_rows(n_top=vr.MIN_TOP_N - 1), "pts")
    assert g is None and top["n"] == vr.MIN_TOP_N - 1


def test_day_matched_keeps_only_days_with_a_top_row():
    rows = _rows()
    extra = dict(rows[0], open_ts="2026-12-20 09:00:00+00:00",
                 path="x|1|0", bucket="<50")
    dm = rr.day_matched(rows + [extra])
    assert extra not in dm and len(dm) == len(rows)
    null = rr.day_null(dm, "pts_atr")
    assert len(null) == len(vr.NULL_SEEDS)
    # labels move only within a day: every day's top count is preserved
    assert rr.p95(null) is not None


def test_package_bands_are_quoted_not_recomputed(tmp_path):
    p = tmp_path / "pkg.md"
    p.write_text(
        "## Docket item 2 — scalp\n\n"
        "| arm | leg | net | member band med [min..max] | verdict |\n"
        "|---|---|---|---|---|\n"
        "| R-SCALP-X | uk100fut | -65.4 | -207.6 [-481.7..80.8] "
        "| inside band |\n\n"
        "## Docket item 3 — other\n\n| arm | leg |\n|---|---|\n"
        "| R-OP2 | uk100fut |\n\n## Docket item 4 — h1\n\n"
        "| leg | fires |\n|---|---|\n| uk100fut | 31 |\n\n"
        "| arm | leg | all three |\n|---|---|---|\n"
        "| R-H1-DELAY3 | uk100fut | YES |\n\n## Verdict table\n")
    b = rr.package_bands(str(p))
    assert b[("R-SCALP-X", "uk100fut")]["verdict"] == "inside band"
    assert b[("R-SCALP-X", "uk100fut")]["item"] == 2
    assert b[("R-H1-DELAY3", "uk100fut")]["all three"] == "YES"
    assert ("R-OP2", "uk100fut") not in b


def test_the_row_review_is_not_in_the_campaign():
    """It is sitting data, run by hand on the journal the read used."""
    import os
    src = open(os.path.join(os.path.dirname(rr.__file__),
                            "campaign.py")).read()
    assert "row_review" not in src
