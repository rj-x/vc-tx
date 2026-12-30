"""Programme Plan D0.1 / D0.3 (register 158): the feed's shape pins fail
the sync on a malformed response, and the completeness pin fails it on a
session short of its minutes without a recorded cause."""
import io
import json
import os
import sys
import types

import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import collect            # noqa: E402
import feed_pins          # noqa: E402

FIX = json.load(open(os.path.join(ROOT, "tests", "fixtures", "D0",
                                  "feed_payloads.json")))
MALFORMED = sorted(k for k in FIX if k != "ok")


def test_the_live_shape_passes():
    rows = feed_pins.check_payload(FIX["ok"])
    assert len(rows) == 2 and all(len(r) == feed_pins.FIELD_COUNT
                                  for r in rows)
    assert feed_pins.PAGE_CAP == 5000
    assert feed_pins.PAYLOAD_KEYS == ("data", "last_offset")


@pytest.mark.parametrize("name", MALFORMED)
def test_every_malformed_payload_raises(name):
    with pytest.raises(feed_pins.ShapeError):
        feed_pins.check_payload(FIX[name])


def test_page_size_pin_over_a_walk():
    feed_pins.check_walk([5000, 5000, 1234])          # history ends short
    feed_pins.check_walk([3745])                      # one short page
    with pytest.raises(feed_pins.ShapeError):         # the cap halved again
        feed_pins.check_walk([2500, 2500, 100])
    with pytest.raises(feed_pins.ShapeError):
        feed_pins.check_walk([4999, 5000, 10])


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


@pytest.mark.parametrize("name", MALFORMED + ["not_json"])
def test_a_malformed_fixture_fails_the_sync(name, monkeypatch, tmp_path):
    """D0.3 Done-when: the SYNC exits non-zero, and nothing is merged."""
    body = (b"<html>maintenance</html>" if name == "not_json"
            else json.dumps(FIX[name]).encode())
    monkeypatch.setattr(collect.urllib.request, "urlopen",
                        lambda req, timeout=60: _Resp(body))
    monkeypatch.setattr(collect, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(collect, "MANIFEST", str(tmp_path / "_manifest.json"))
    args = types.SimpleNamespace(instr=["us30fut"], tf=["minute"],
                                 sides=["mid"], sleep=0)
    with pytest.raises(SystemExit) as e:
        collect.cmd_sync(args)
    assert e.value.code == 2
    assert not list(tmp_path.glob("*.csv"))           # nothing merged


def _store(days):
    """{(side, slug): frame} for a 09:30-16:00 New York session."""
    t = []
    for day, n in days.items():
        start = pd.Timestamp(f"{day} 09:30", tz="America/New_York")
        t += [start + pd.Timedelta(minutes=i) for i in range(n)]
    df = pd.DataFrame({"time": pd.DatetimeIndex(t).tz_convert("UTC")})
    return lambda tf, side, slug: df


SESS = {"us30fut": (9.5, 16.0)}
TZ = {"us30fut": "America/New_York"}


def test_completeness_pin_full_recorded_and_unexplained():
    # 2026-12-21 Mon .. 12-24 Thu; the first stored day is not judged
    load = _store({"2026-12-21": 390, "2026-12-22": 390,
                   "2026-12-23": 388, "2026-12-24": 224})
    causes = [{"date": "2026-12-24", "group": "US", "rows": 224,
               "cause": "early close"}]
    now = pd.Timestamp("2026-12-24 23:00", tz="UTC")
    recs, bad = feed_pins.completeness(["us30fut"], load, SESS, TZ, now=now,
                                       causes=causes)
    state = {(r["date"], r["side"]): r["state"] for r in recs}
    assert state[("2026-12-22", "mid")] == "full"
    assert state[("2026-12-24", "bid")] == "recorded"
    assert state[("2026-12-23", "ask")] == "UNEXPLAINED"
    assert {r["date"] for r in bad} == {"2026-12-23"} and len(bad) == 3
    # fewer rows than the record accepts is a NEW shortfall
    load2 = _store({"2026-12-21": 390, "2026-12-24": 200})
    _, bad2 = feed_pins.completeness(["us30fut"], load2, SESS, TZ, now=now,
                                     causes=causes)
    assert {r["date"] for r in bad2} >= {"2026-12-24"}


def test_a_weekday_with_no_rows_is_a_shortfall_and_today_is_not_judged():
    load = _store({"2026-12-21": 390, "2026-12-23": 390, "2026-12-24": 100})
    now = pd.Timestamp("2026-12-24 16:00", tz="UTC")     # session open
    recs, bad = feed_pins.completeness(["us30fut"], load, SESS, TZ, now=now,
                                       causes=[])
    assert {r["date"] for r in bad} == {"2026-12-22"}    # the empty Tuesday
    assert "2026-12-24" not in {r["date"] for r in recs}


def test_the_sync_runs_the_pins():
    src = open(os.path.join(ROOT, "scripts", "collect.py")).read()
    assert "feed_pins.check_payload(payload" in src
    assert "feed_pins.check_walk(" in src
    assert "complete = _completeness(slugs)" in src
    assert "if not complete:\n        sys.exit(1)" in src
    assert 'errors="coerce"' not in src


@pytest.mark.parametrize("tf", collect.TFS)
@pytest.mark.parametrize("side", ["mid", "bid", "ask"])
def test_a_planted_fetch_failure_fails_the_sync(tf, side, monkeypatch,
                                                tmp_path, capsys):
    """D0.4 Done-when (Order 02 item 0.e): a fetch that fails on ANY
    timeframe and side fails the sync, and nothing from that feed is
    merged — including the pages its walk had already fetched."""
    calls = {"n": 0}
    t0 = pd.Timestamp("2026-12-23T20:00:00+00:00")
    page = [(t0 - pd.Timedelta(minutes=k)).isoformat() + ",1,2,0.5,1.5,10"
            for k in range(feed_pins.PAGE_CAP)]

    def urlopen(req, timeout=60):
        # the first page arrives whole; the walk's second request dies
        calls["n"] += 1
        if calls["n"] == 1:
            return _Resp(json.dumps({"data": page,
                                     "last_offset": 0}).encode())
        raise OSError("planted: connection reset")
    monkeypatch.setattr(collect.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(collect.time, "sleep", lambda s: None)
    monkeypatch.setattr(collect, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(collect, "MANIFEST", str(tmp_path / "_manifest.json"))
    monkeypatch.setattr(collect, "_completeness", lambda slugs=None: True)
    args = types.SimpleNamespace(instr=["us30fut"], tf=[tf], sides=[side],
                                 sleep=0)
    with pytest.raises(SystemExit) as e:
        collect.cmd_sync(args)
    assert e.value.code == collect.FETCH_FAILED_RC == 3
    assert not list(tmp_path.glob("*.csv"))           # nothing merged
    assert not (tmp_path / "_manifest.json").exists()
    assert "FETCH FAILED on 1 feed(s)" in capsys.readouterr().out


def test_a_fetch_failure_on_one_feed_does_not_stop_the_others(monkeypatch,
                                                              tmp_path):
    """The failed feed merges nothing; the others still sync (a 1M bar
    not fetched today may be past the retention floor tomorrow); the
    sync still exits non-zero."""
    def urlopen(req, timeout=60):
        if "/ask" in req.full_url or "ask" in req.full_url.split("?")[0]:
            raise OSError("planted")
        return _Resp(json.dumps(FIX["ok"]).encode())
    monkeypatch.setattr(collect.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(collect.time, "sleep", lambda s: None)
    monkeypatch.setattr(collect, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(collect, "MANIFEST", str(tmp_path / "_manifest.json"))
    monkeypatch.setattr(collect, "_completeness", lambda slugs=None: True)
    args = types.SimpleNamespace(instr=["us30fut"], tf=["minute"],
                                 sides=["mid", "ask"], sleep=0)
    with pytest.raises(SystemExit) as e:
        collect.cmd_sync(args)
    assert e.value.code == 3
    names = sorted(f.name for f in tmp_path.glob("*.csv"))
    assert names == ["us30fut_minute_mid.csv"]
