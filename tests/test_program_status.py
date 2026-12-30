"""Programme Plan C.2-C.4 (Order 02 item 9): the status page is generated;
a state is derived and never typed; every column of every row is populated
or says why it is unmeasurable; statistics refresh at emissions only."""
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from backtest import artifact_graph as ag          # noqa: E402
from backtest import program_status as PS          # noqa: E402

IDEAS = yaml.safe_load(open(os.path.join(ROOT, "status", "ideas.yaml")))["ideas"]
GRAPH = ag.load(os.path.join(ROOT, "docs", "ARTIFACT_GRAPH.yaml"))


def _rows(monkeypatch, emission=True, previous=None, manifest=None):
    monkeypatch.setattr(PS, "journal_counts", lambda path=None: {
        "R-OP2": {"forward": {"rows": 50, "paths": 40, "sessions": 30},
                  "backtest": {"rows": 7, "paths": 7, "sessions": 5},
                  "sealed": {"rows": 3, "paths": 3, "sessions": 2}}})
    return PS.build_rows(IDEAS, manifest, GRAPH, emission, previous)


def test_every_column_is_populated_or_says_why_it_is_unmeasurable(monkeypatch):
    rows, _, _ = _rows(monkeypatch)
    assert len(rows) == len(IDEAS)
    for r in rows:
        assert r["state"] in PS.STATES, r["id"]
        for col, _ in PS.COLUMNS:
            v = r[col]
            assert isinstance(v, str) and v.strip(), (r["id"], col)
            if v.startswith("unmeasurable"):
                assert len(v) > len(PS.UNM) + 5, (r["id"], col)  # a reason


def test_a_state_is_derived_from_the_tag_never_typed():
    d = PS.derive_state
    for tag in ("BACKLOGGED → Wave 1", "NAMED", "PARKED", "DEFERRED",
                "UNBUILT", "PRE-REGISTERED"):
        assert d({"tag": tag}, False, False, False) == "UNBUILT", tag
    assert d({"tag": "BUILT (journal arm)"}, True, False, False) == "RUNNING"
    assert d({"tag": "BUILT (journal arm)"}, True, True, False) == "CLOCK"
    assert d({"tag": "BUILT (journal arm)"}, True, True, True) == "HELD"
    assert d({"tag": "PRE-REGISTERED + BUILT"}, True, False, False) \
        == "RUNNING"
    assert d({"tag": "EXPIRED (measurement only)"}, True, True, True) \
        == "EXPIRED"
    assert d({"tag": "READ (window spent)"}, True, False, False) == "CLOSED"
    assert d({"tag": "DROPPED"}, False, False, False) == "CLOSED"
    # a typed state on the record is not read
    typed = {"tag": "BUILT", "state": "CLOSED"}
    assert d(typed, True, False, False) == "RUNNING"
    src = open(os.path.join(ROOT, "backtest", "program_status.py")).read()
    assert 'rec.get("state")' not in src and "rec['state']" not in src


def test_a_journal_arm_prints_counts_and_the_floors(monkeypatch):
    rows, _, _ = _rows(monkeypatch)
    r = next(x for x in rows if x["id"] == "R-OP2")
    assert r["n"].startswith("forward 50 / 40 / 30 (floors 45 rows; 20")
    assert r["n_split"] == "7 / 50 / 3"


def test_statistics_refresh_at_emissions_only(monkeypatch):
    rows, _, _ = _rows(monkeypatch)
    prev = {"rows": [{**r, **{c: "AS OF THE LAST EMISSION"
                              for c in PS.STAT_COLUMNS}} for r in rows]}
    nightly, _, _ = _rows(monkeypatch, emission=False, previous=prev)
    for r in nightly:
        for c in PS.STAT_COLUMNS:
            assert r[c] == "AS OF THE LAST EMISSION", (r["id"], c)
        assert r["state"] in PS.STATES            # machinery still fresh
    weekly, _, _ = _rows(monkeypatch, emission=True, previous=prev)
    assert all(r["n"] != "AS OF THE LAST EMISSION" for r in weekly)


def test_the_run_cell_says_computed_or_cached(monkeypatch):
    man = {"kind": "production", "run_id": "RID", "modules": {
        "backtest.recipes": {"cached_from": "OLD"},
        "backtest.scoreboard": {"cached_from": None}}}
    rec = {"instrument": {"artifact":
                          "reports/scoreboard/recipe_performance.json"}}
    assert PS.run_cell(rec, man, GRAPH) == "cached from run OLD"
    rec2 = {"instrument": {"artifact": None}}
    assert PS.run_cell(rec2, man, GRAPH).startswith("unmeasurable")
    assert PS.run_cell(rec, None, GRAPH).startswith("unmeasurable")


def test_the_page_is_a_run_step_and_the_dashboard_links_to_it():
    from backtest import run as R
    assert R.plan("production")[-1] == R.PAGE == "program.status"
    assert R.PAGE not in R.plan("dev")
    assert "program.status" in GRAPH["modules"]
    dash = open(os.path.join(ROOT, "backtest", "dashboard.py")).read()
    assert "reports/PROGRAM_STATUS.md" in dash


def test_the_luck_budget_names_what_it_cannot_count():
    sizes, silent = PS.field_sizes()
    assert sum(sizes.values()) > 0 and silent
    assert PS.ALPHA == 0.05
