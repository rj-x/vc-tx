"""Programme Plan B-0.ii (register 158): the dev slice is the identity in
production, restricts leg / seeds / scored span on a dev run, leaves the
lockbox mask alone, stamps every file `grade: DEV`, and the production
pages refuse a planted DEV file."""
import json
import os

import pandas as pd
import pytest

from engine import dev_slice as ds
from engine import store_loader as sl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEGS = ("uk100fut", "ger40fut", "nas100fut", "us30fut")
DEV_ENV = {"VC_DEV_SLICE": "1", "VC_DEV_LEG": "us30fut",
           "VC_DEV_SCORED_FROM": "2026-09-01",
           "VC_DEV_SCORED_TO": "2026-09-14", "VC_DEV_BOOK_SEEDS": "5",
           "VC_DEV_NULL_SEEDS": "10"}


@pytest.fixture
def dev(monkeypatch):
    for k, v in DEV_ENV.items():
        monkeypatch.setenv(k, v)


@pytest.fixture(autouse=True)
def _production_by_default(monkeypatch):
    for k in DEV_ENV:
        monkeypatch.delenv(k, raising=False)


def test_production_is_the_identity():
    assert not ds.active()
    assert ds.legs(LEGS) is LEGS
    seeds = tuple(range(60, 80))
    assert ds.book_seeds(seeds) is seeds and ds.null_seeds(seeds) is seeds
    assert ds.scored_span() is None
    assert not sl.is_sealed("2026-08-20")              # ordinary forward day
    assert not sl.is_sealed("2026-09-05")              # spent window
    assert sl.is_sealed("2027-03-05")                  # unspent window


def test_dev_run_restricts_leg_and_seeds_in_registered_order(dev):
    assert ds.legs(LEGS) == ("us30fut",)
    assert ds.legs(list(LEGS)) == ["us30fut"]
    assert ds.book_seeds(tuple(range(60, 80))) == (60, 61, 62, 63, 64)
    assert ds.null_seeds(tuple(range(100))) == tuple(range(10))


def test_dev_run_scores_only_the_scored_span(dev):
    assert not sl.is_sealed("2026-09-01 00:00")
    assert not sl.is_sealed("2026-09-14 23:59")
    assert sl.is_sealed("2026-08-31 23:59")            # before the span
    assert sl.is_sealed("2026-09-15 00:00")            # after it
    ix = pd.DatetimeIndex(["2026-08-20", "2026-09-07", "2026-09-15"],
                          tz="UTC")
    assert list(sl.sealed_mask(ix)) == [True, False, True]
    # the calendar fence is NOT widened: only a real sealed window refuses
    sl.refuse_if_sealed("2026-08-14 15:04", "forward readout start")
    with pytest.raises(SystemExit):
        sl.refuse_if_sealed("2027-03-05", "x")


def test_lockbox_is_masked_exactly_as_in_production(dev, monkeypatch):
    inside = [sl.in_lockbox_span(t) for t in
              ("2026-08-03 23:59", "2026-08-04", "2026-08-10",
               "2026-08-14 15:00", "2026-08-14 15:05")]
    for k in DEV_ENV:
        monkeypatch.delenv(k)
    assert inside == [sl.in_lockbox_span(t) for t in
                      ("2026-08-03 23:59", "2026-08-04", "2026-08-10",
                       "2026-08-14 15:00", "2026-08-14 15:05")]
    assert inside == [False, True, True, True, False]


def test_config_carries_the_dev_slice_as_ordered():
    from engine.config import load
    c = load().raw()["dev_slice"]
    assert c == {"scored_from": "2026-09-01", "scored_to": "2026-09-14",
                 "tape_from": "2026-07-13", "leg": "us30fut",
                 "book_seeds": 5, "null_seeds": 10}
    env = ds.env_for(c)
    assert env["VC_PERIOD_FROM"] == "2026-07-13"
    assert env["VC_PERIOD_TO"] == "2026-09-14 23:59:59"
    assert int(env["VC_DEV_CORES"]) == max(1, (os.cpu_count() or 2) // 2)


def test_every_format_is_stamped_and_detected(tmp_path):
    files = {"a.md": "# page\n", "b.json": '{"x": 1}', "c.json": "[1, 2]",
             "d.csv": "a,b\n1,2\n", "e.jsonl": '{"a": 1}\n',
             "f.png": None}
    for name, body in files.items():
        p = tmp_path / name
        if body is None:
            p.write_bytes(b"\x89PNG\x00\xff\xfe")
        else:
            p.write_text(body)
        assert not ds.carries_dev(str(p))
        ds.stamp_file(str(p))
        assert ds.carries_dev(str(p)), name
    assert json.load(open(tmp_path / "b.json"))["grade"] == "DEV"
    assert json.load(open(tmp_path / "c.json")) == {"grade": "DEV",
                                                    "data": [1, 2]}
    assert (tmp_path / "a.md").read_text().startswith("grade: DEV")


def test_the_refusal_pin_fires_on_a_planted_dev_file(tmp_path):
    """Done-when of B-0.ii."""
    rep = tmp_path / "reports" / "scoreboard"
    rep.mkdir(parents=True)
    (rep / "ok.md").write_text("# fine\n")
    ds.refuse_dev_files(str(tmp_path / "reports"), "the dashboard")  # clean
    planted = rep / "vol_regime.md"
    planted.write_text("# page\n")
    ds.stamp_file(str(planted))
    for who in ("the register check", "INSIGHTS", "the status step",
                "the dashboard"):
        with pytest.raises(SystemExit) as e:
            ds.refuse_dev_files(str(tmp_path / "reports"), who)
        assert "DEV FILE REFUSED by " + who in str(e.value)


def test_insights_dashboard_and_status_step_call_the_refusal():
    for mod, who in (("insights", "INSIGHTS"), ("dashboard", "the dashboard"),
                     ("status_step", "the status step")):
        src = open(os.path.join(ROOT, "backtest", mod + ".py")).read()
        assert "refuse_dev_files(os.path.join(ROOT, \"reports\")" in src \
            and who in src, mod


def test_the_register_and_the_production_reports_hold_no_dev_output():
    """The register's refusal: it cites no dev run, and no file under
    reports/ carries the grade."""
    reg = open(os.path.join(ROOT, "audit",
                            "strategy_findings_and_risks.md")).read()
    import re
    assert not re.search(r"runs/dev/20\d\d", reg)       # no dev run is cited
    ds.refuse_dev_files(os.path.join(ROOT, "reports"), "the register check")
