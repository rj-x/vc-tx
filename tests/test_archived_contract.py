"""Register 144 pins: an expired dated contract's id is a tripwire —
bars at/after its archive date are dropped, never union-merged (DATA.md
scenario B); earlier bars still merge; live slugs are untouched."""
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from collect import drop_recycled
from paths import ARCHIVED_CONTRACTS


def _f(times):
    return pd.DataFrame({"time": pd.to_datetime(times, utc=True),
                         "close": 1.0})


def test_uk100sep26_is_archived_at_its_expiry():
    assert ARCHIVED_CONTRACTS == {"uk100sep26": "2026-09-19"}


def test_recycled_bars_dropped_and_earlier_bars_kept():
    new = _f(["2026-09-17 20:00", "2026-09-21 08:00", "2026-11-06 09:00"])
    out = drop_recycled("uk100sep26", new, verbose=False)
    assert list(out["time"].dt.strftime("%Y-%m-%d")) == ["2026-09-17"]
    assert drop_recycled("uk100sep26", _f(["2026-10-01 08:00"]),
                         verbose=False) is None


def test_live_slugs_pass_through_untouched():
    new = _f(["2026-11-06 09:00"])
    assert drop_recycled("uk100fut", new, verbose=False) is new
