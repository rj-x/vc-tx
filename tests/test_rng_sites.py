"""Programme Plan B-A (docs/B_A_DESIGN.md s.2): the nulls and the random
book after the re-base, at the sites. One representative of each kind —
a whole-field label permutation, a permutation within strata, a day-map
permutation — is deterministic, gives every existing row the SAME random
key when rows of a later day are appended (so the earlier rows keep
their relative order in the permutation), and does not depend on the
order strata are visited in. The B-RANDOM book keeps every complete
day's entries when tape is appended."""
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import rng      # noqa: E402


def _spy(monkeypatch):
    """Record every row_keys call the site makes: (artifact, seed) ->
    the keys it drew."""
    seen = {}
    real = rng.row_keys

    def row_keys(artifact, seed, *a, **kw):
        k = real(artifact, seed, *a, **kw)
        seen[(artifact, seed)] = k
        return k
    monkeypatch.setattr(rng, "row_keys", row_keys)
    return seen


def _earlier_rows_keep_their_keys_and_order(before, after, n):
    assert before and set(before) == set(after)
    for key, k1 in before.items():
        k2 = after[key]
        assert len(k1) == n and len(k2) > n
        assert (k2[:n] == k1).all()             # keys of existing rows
        p1, p2 = rng.permutation(k1), rng.permutation(k2)
        assert list(p2[p2 < n]) == list(p1)     # their relative order


# ------------------------------------------------- whole-field permutation

def _market_rows(days, per_day=12):
    rs = np.random.RandomState(0)
    rows = []
    for d in days:
        for i in range(per_day):
            rows.append({"instrument": "uk100fut",
                         "open_ts": f"{d} 09:{i:02d}:00+00:00",
                         "variant": ("A", "B", "C")[i % 3],
                         "session": ("london", "asia")[i % 2],
                         "slot": "none", "window": "forward",
                         "pts": float(rs.normal(1, 1)),
                         "week": "2026-W33"})
    return rows


def test_whole_field_null_is_deterministic_and_append_invariant(monkeypatch):
    import backtest.per_market_watch as pmw
    seen = _spy(monkeypatch)
    rows = _market_rows(["2026-08-10", "2026-08-11", "2026-08-12"])
    wr1, md1 = pmw.selection_null(rows)
    before = dict(seen)
    wr2, md2 = pmw.selection_null(rows)
    assert json.dumps([wr1.tolist(), md1.tolist()]) == \
        json.dumps([wr2.tolist(), md2.tolist()])
    assert {a for a, _s in before} == {pmw.SELECTION_NULL_STREAM}
    assert {s for _a, s in before} == set(pmw.NULL_SEEDS)
    seen.clear()
    later = _market_rows(["2026-08-13", "2026-08-14"])
    pmw.selection_null(rows + later)
    _earlier_rows_keep_their_keys_and_order(before, dict(seen), len(rows))
    # another leg's rows in the field (a worker's other half) move
    # nothing either
    seen.clear()
    other = [dict(r, instrument="ger40fut") for r in rows]
    pmw.selection_null(rows + other)
    _earlier_rows_keep_their_keys_and_order(before, dict(seen), len(rows))


# ---------------------------------------------- permutation within strata

def _journal(days, per_day=30):
    rs = np.random.RandomState(1)
    rows = []
    for d in days:
        for i in range(per_day):
            rows.append({"instrument": ("uk100fut", "us30fut")[i % 2],
                         "open_ts": f"{d} 10:{i:02d}:00+00:00",
                         "sentence_id": ("S0-H1", "S0-H2")[(i // 2) % 2],
                         "session": ("london", "newyork")[(i // 4) % 2],
                         "variant": ("R-A", "R-B", "R-C")[i % 3],
                         "points": float(rs.normal(0.5, 2.0))})
    return rows


def test_within_strata_null_is_deterministic_and_append_invariant(
        monkeypatch):
    import backtest.journal_survey as js
    monkeypatch.setattr(js, "MIN_CELL_N", 5)
    seen = _spy(monkeypatch)
    rows = _journal(["2026-08-10", "2026-08-11", "2026-08-12"])
    m1 = js.null_concentration(rows)
    before = dict(seen)
    assert m1 == js.null_concentration(rows)
    assert len(set(m1)) > 1                     # the shuffle does move
    assert {a for a, _s in before} == {js.CONCENTRATION_NULL_STREAM}
    seen.clear()
    js.null_concentration(rows + _journal(["2026-08-13"]))
    _earlier_rows_keep_their_keys_and_order(before, dict(seen), len(rows))


def test_within_strata_null_ignores_the_order_strata_are_visited_in():
    """Strata no longer share a generator. journal_survey builds its
    strata dictionary in first-appearance order: whole days swapped
    (every row keeps its place inside its own leg and day) visit the
    strata in another order and must give the same null."""
    import backtest.journal_survey as js
    a = [dict(r, sentence_id="S0-H1", session="london")
         for r in _journal(["2026-08-10"])]
    b = [dict(r, sentence_id="S0-H2", session="newyork")
         for r in _journal(["2026-08-11"])]
    old = js.MIN_CELL_N
    js.MIN_CELL_N = 5
    try:
        assert js.null_concentration(a + b) == js.null_concentration(b + a)
    finally:
        js.MIN_CELL_N = old


def test_reordering_the_strata_dictionary_changes_nothing():
    import backtest.narrative_survey as ns
    rs = np.random.RandomState(7)

    def pairs(n, off):
        return [(ns.CLASSES[(i + off) % 3], bool(rs.randint(2)), "uk100fut",
                 f"2026-08-{10 + i % 6}") for i in range(n)]
    cba = {("S0-Hx", 5, "backtest"): pairs(120, 0),
           ("S0-Hy", 5, "backtest"): pairs(90, 1),
           ("S0-Hx", 15, "backtest"): pairs(120, 2),
           ("S0-Hy", 15, "forward"): pairs(60, 0)}
    bases = {(W, w, c): 45.0 for W in (5, 15)
             for w in ("backtest", "forward") for c in ns.CLASSES}
    a = ns.survey_nulls(cba, bases)
    b = ns.survey_nulls(dict(reversed(list(cba.items()))), bases)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    assert len(set(a["_cons_counts"])) >= 1 and a["shuffles"] == \
        len(ns.NULL_SEEDS)


def test_permute_within_strata_matches_the_sites_idiom():
    """The sites take np.argsort(keys[idxs]) per stratum; that is
    rng.permute_within on the same keys."""
    legs = ["a"] * 12
    days = ["2026-09-01"] * 6 + ["2026-09-02"] * 6
    strata = ["x", "y", "z"] * 4
    keys = rng.row_keys("w", 3, legs, days)
    whole = rng.permute_within(keys, strata)
    for s in "xyz":
        idxs = [i for i, v in enumerate(strata) if v == s]
        perm = rng.permutation(keys[idxs])
        assert [idxs[j] for j in perm] == list(whole[idxs])


def test_row_groups_built_once_give_the_same_keys():
    legs = ["us30fut"] * 5 + ["uk100fut"] * 3
    days = ["2026-09-01"] * 2 + ["2026-09-02"] * 3 + ["2026-09-01"] * 3
    g = rng.row_groups(legs, days)
    for seed in range(5):
        assert (rng.row_keys("n", seed, legs, days)
                == rng.row_keys("n", seed, groups=g)).all()


# ------------------------------------------------------ day-map permutation

def _open_rows(days):
    from backtest.open_pause import stratum_of
    rs = np.random.RandomState(0)
    rows, pctls = [], {}
    for k, day in enumerate(days):
        hot = k % 4 == 0
        pctls[day] = 99.0 if hot else 40.0
        for j, p in enumerate(rs.normal(-6.0 if hot else 4.0, 1.0, 4)):
            rows.append({"instrument": "uk100fut", "pts": float(p),
                         "day": day, "open_pctl": pctls[day],
                         "in_open": True,
                         "stratum": stratum_of(pctls[day]),
                         "atr_pctl": pctls[day], "stopped": p < 0,
                         "path": f"{day}-{j}"})
    return rows, pctls


def test_day_map_null_is_deterministic_and_append_invariant(monkeypatch):
    import backtest.open_pause as op
    seen = _spy(monkeypatch)
    days = [str(d.date()) for d in pd.date_range("2026-07-01", periods=40)]
    rows, pctls = _open_rows(days)
    n1 = op.day_perm_null(rows, pctls)
    before = dict(seen)
    n2 = op.day_perm_null(rows, pctls)
    assert json.dumps(n1.tolist()) == json.dumps(n2.tolist())
    assert {a for a, _s in before} == {op.DAY_PERM_NULL_STREAM}
    # one key per (leg, day): the key of a day is the first number of
    # that day's own stream
    k0 = before[(op.DAY_PERM_NULL_STREAM, op.NULL_SEEDS[0])]
    assert k0[3] == rng.stream(op.DAY_PERM_NULL_STREAM, op.NULL_SEEDS[0],
                               "uk100fut", days[3]).random()
    seen.clear()
    more = [str(d.date()) for d in pd.date_range("2026-08-10", periods=5)]
    rows2, pctls2 = _open_rows(days + more)
    op.day_perm_null(rows2, pctls2)
    _earlier_rows_keep_their_keys_and_order(before, dict(seen), len(days))
    # the order the day map is written in does not matter
    seen.clear()
    n3 = op.day_perm_null(rows, dict(reversed(list(pctls.items()))))
    assert json.dumps(n1.tolist()) == json.dumps(n3.tolist())


# ------------------------------------------------------- the B-RANDOM book

def test_random_book_keeps_complete_days_when_tape_is_appended():
    from backtest.signal_points import random_book
    idx = pd.date_range("2026-09-01", "2026-09-05 23:59", freq="1min",
                        tz="UTC")
    idx = idx[(idx.hour >= 7) & (idx.hour < 21)]        # 840 bars a day
    ts = idx.as_unit("ns").asi8
    day = ts // 86_400_000_000_000
    cut = int(np.searchsorted(day, day[0] + 3))         # three days
    for seed in (60, 61, 79):
        i_all, d_all = random_book(ts, "us30fut", seed)
        i_cut, d_cut = random_book(ts[:cut], "us30fut", seed)
        again = random_book(ts, "us30fut", seed)
        assert (again[0] == i_all).all() and (again[1] == d_all).all()
        keep = i_all < cut
        assert len(i_cut) and (i_all[keep] == i_cut).all()
        assert (d_all[keep] == d_cut).all()
        assert set(d_all) <= {-1, 1} and (np.diff(i_all) > 0).all()
        # tape PREPENDED: the later days' entries are the same bars
        i_tail, d_tail = random_book(ts[cut:], "us30fut", seed)
        assert (i_all[~keep] - cut == i_tail).all()
        assert (d_all[~keep] == d_tail).all()
    assert list(random_book(ts, "uk100fut", 60)[0]) != \
        list(random_book(ts, "us30fut", 60)[0])
