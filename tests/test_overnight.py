"""Programme Plan D3 (Order 02 item 12): the overnight schema loads empty,
a missing value makes a consumer's cell unmeasurable, a value without its
provenance is refused, and the close/open spread recipe is pinned."""
import copy
import os
import sys

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import overnight as O       # noqa: E402


def test_the_schema_loads_empty():
    c = O.load()
    assert set(O.FUTURES + O.CASH) <= set(c["series"])
    for slug in O.FUTURES + O.CASH:
        assert not O.measurable(c, slug)
    assert O.value(c, "us30fut", "overnight_spread") is None
    assert O.value(c, "ger40", "ex_dividend_calendar") == 0     # exempt
    assert "ex_dividend_calendar" not in O.missing(c, "ger40")


def test_a_consumer_with_missing_values_marks_its_cell_unmeasurable():
    c = O.load()
    out = O.cell(c, "us30fut", lambda v: "never called")
    assert out.startswith("unmeasurable: us30fut")
    assert "overnight_spread" in out and "roll_gap" in out


def _filled(c, slug):
    c = copy.deepcopy(c)
    for f in O.FIELDS[c["series"][slug]["series_type"]]:
        if not c["series"][slug][f].get("exempt"):
            c["series"][slug][f].update(
                value=1.5, source_url="https://example.invalid/terms",
                retrieved_on="2027-01-05", initials="XX")
    return c


def test_filled_values_reach_the_consumer(tmp_path):
    c = _filled(O.load(), "us30fut")
    p = tmp_path / "o.yaml"
    p.write_text(yaml.safe_dump(c))
    c2 = O.load(str(p))
    assert O.measurable(c2, "us30fut") and not O.measurable(c2, "uk100fut")
    assert O.cell(c2, "us30fut",
                  lambda v: f"{v['overnight_spread']:.1f}") == "1.5"


@pytest.mark.parametrize("drop", ["source_url", "retrieved_on", "initials"])
def test_a_value_without_its_provenance_is_refused(tmp_path, drop):
    c = _filled(O.load(), "us30fut")
    c["series"]["us30fut"]["roll_gap"][drop] = None
    p = tmp_path / "o.yaml"
    p.write_text(yaml.safe_dump(c))
    with pytest.raises(O.SchemaError):
        O.load(str(p))


def test_a_wrong_shape_is_refused(tmp_path):
    c = O.load()
    bad = copy.deepcopy(c)
    bad["series"]["us30fut"]["series_type"] = "cash"
    worse = copy.deepcopy(c)
    del worse["series"]["uk100"]
    odd = copy.deepcopy(c)
    odd["series"]["us30"]["made_up"] = {"value": 1}
    for i, d in enumerate((bad, worse, odd, {"schema": 2, "series": {}})):
        p = tmp_path / f"{i}.yaml"
        p.write_text(yaml.safe_dump(d))
        with pytest.raises(O.SchemaError):
            O.load(str(p))


def test_the_close_open_spread_recipe_is_pinned():
    assert O.CLOSE_OPEN_SPREAD_MIN == 5
    t0 = pd.Timestamp("2026-09-01 13:30", tz="UTC")
    n = 20
    df = pd.DataFrame({
        "time": [t0 + pd.Timedelta(minutes=i) for i in range(n)],
        "ldate": ["2026-09-01"] * n,
        "in_cash": [True] * n,
        # the first five bars are wide, the last five narrow, the rest 9
        "spread": [4, 5, 6, 7, 8] + [9.0] * 10 + [1, 2, 3, 2, 1]})
    out = O.close_open_spread(pd.concat([
        df, pd.DataFrame({"time": [t0 - pd.Timedelta(minutes=1)],
                          "ldate": ["2026-09-01"], "in_cash": [False],
                          "spread": [99.0]})]))          # not a cash bar
    r = out.iloc[0]
    assert r["open_spread"] == 6 and r["close_spread"] == 2
    assert r["cash_bars"] == n
    short = O.close_open_spread(df.iloc[:3])
    assert np.isnan(short.iloc[0]["open_spread"])       # never padded
