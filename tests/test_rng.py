"""Programme Plan B-A (docs/B_A_DESIGN.md): the random streams.
A stream is a pure function of (artifact, seed, leg, session); a row's key
does not change when a session is appended; a permutation built from keys
is uniform; one session's random entries do not depend on any other."""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import rng      # noqa: E402


def test_a_stream_is_a_pure_function_of_its_key():
    a = rng.stream("x.null", 3, "us30fut", "2026-09-01").random(5)
    b = rng.stream("x.null", 3, "us30fut", 20260901).random(5)
    assert (a == b).all()
    for other in (("y.null", 3, "us30fut", 20260901),
                  ("x.null", 4, "us30fut", 20260901),
                  ("x.null", 3, "uk100fut", 20260901),
                  ("x.null", 3, "us30fut", 20260902)):
        assert not (rng.stream(*other).random(5) == a).all()


def test_the_key_hash_is_stable_across_processes():
    # crc32, not hash(): pinned values
    assert rng._h("signal_points.B-RANDOM") == 627431556
    assert rng._h("us30fut") == rng._h("us30fut")
    first = rng.stream("signal_points.B-RANDOM", 60, "us30fut",
                       20260901).random(3)
    assert np.allclose(first, rng.stream("signal_points.B-RANDOM", 60,
                                         "us30fut", "2026-09-01").random(3))


def test_appending_a_session_changes_no_earlier_rows_key():
    legs = ["us30fut"] * 5 + ["uk100fut"] * 2
    days = ["2026-09-01"] * 3 + ["2026-09-02"] * 2 + ["2026-09-01"] * 2
    k1 = rng.row_keys("n", 7, legs, days)
    k2 = rng.row_keys("n", 7, legs + ["us30fut"] * 4,
                      days + ["2026-09-03"] * 4)
    assert (k2[:7] == k1).all()
    # and dropping another leg's rows (a worker split) changes nothing
    k3 = rng.row_keys("n", 7, legs[:5], days[:5])
    assert (k3 == k1[:5]).all()


def test_a_permutation_from_keys_is_a_permutation_and_is_uniform():
    counts = {}
    for seed in range(3000):
        p = tuple(rng.permutation(rng.row_keys("u", seed, ["a"] * 3,
                                               ["2026-09-01"] * 3)))
        assert sorted(p) == [0, 1, 2]
        counts[p] = counts.get(p, 0) + 1
    assert len(counts) == 6
    assert min(counts.values()) > 400 and max(counts.values()) < 600


def test_permute_within_moves_rows_only_inside_their_stratum():
    legs = ["a"] * 8
    days = ["2026-09-01"] * 4 + ["2026-09-02"] * 4
    strata = ["x", "y", "x", "y", "x", "x", "y", "y"]
    moved = False
    for seed in range(20):
        p = rng.permute_within(rng.row_keys("w", seed, legs, days), strata)
        assert sorted(p) == list(range(8))
        for i, j in enumerate(p):
            assert strata[i] == strata[j]
        moved = moved or list(p) != list(range(8))
    assert moved


def test_one_sessions_random_entries_depend_on_nothing_else():
    idx, dirs = rng.session_choice("book", 60, "us30fut", "2026-09-01",
                                   390, 6)
    assert len(idx) == 6 == len(dirs) and list(idx) == sorted(set(idx))
    assert set(dirs) <= {-1, 1} and idx.max() < 390
    again, d2 = rng.session_choice("book", 60, "us30fut", 20260901, 390, 6)
    assert (again == idx).all() and (d2 == dirs).all()
    other, _ = rng.session_choice("book", 60, "us30fut", "2026-09-02",
                                  390, 6)
    assert list(other) != list(idx)
    none, nd = rng.session_choice("book", 60, "us30fut", 20260901, 30, 0)
    assert len(none) == 0 == len(nd)


def test_no_generator_is_made_outside_engine_rng():
    """The pin the re-base closes on: every site moved. Until the last
    site has moved, the sites still to move are listed here by file, and
    the list can only shrink."""
    import re
    pat = re.compile(r"RandomState\(|default_rng\(|np\.random\.(seed|rand|"
                     r"randn|randint|choice|permutation|shuffle)\(")
    found = {}
    for base in ("engine", "backtest", "scripts"):
        for d, _, files in os.walk(os.path.join(ROOT, base)):
            for f in files:
                p = os.path.join(d, f)
                if f.endswith(".py") and os.path.relpath(p, ROOT) \
                        != os.path.join("engine", "rng.py"):
                    n = len(pat.findall(open(p).read()))
                    if n:
                        found[os.path.relpath(p, ROOT)] = n
    assert set(found) <= STILL_TO_MOVE, sorted(set(found) - STILL_TO_MOVE)


STILL_TO_MOVE = {
    "backtest/signal_points.py", "backtest/underwater_census.py",
    "backtest/cofire_reread.py", "backtest/per_market_watch.py",
    "backtest/vol_regime.py", "backtest/row_review.py",
    "backtest/zone_census_v3.py", "backtest/capture_study.py",
    "backtest/journal_survey.py", "backtest/h6_refinement.py",
    "backtest/trade_forensics.py", "backtest/narrative_survey.py",
    "backtest/event_clock.py", "backtest/open_pause.py",
    "backtest/stress_organ.py", "backtest/zone_anatomy.py",
    "backtest/vol_floor.py", "backtest/expansion.py",
}
