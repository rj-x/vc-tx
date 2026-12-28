"""Programme Plan B-0.i / B-0.iii / A0 (register 158): the detached-run
machinery's pins — dirty tree refused, promotion by symlink flip, FAILED
and MISSED on failure, the one-deep queue, checkpoint invalidation on any
source change, and the artifact-graph check."""
import json
import os
import subprocess
import sys

import pytest

import backtest.artifact_graph as ag
import backtest.run as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _g(repo, *a):
    return subprocess.run(["git", *a], cwd=repo, capture_output=True,
                          text=True, check=True).stdout.strip()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A throwaway git repository standing in for the project root."""
    r = tmp_path / "repo"
    for d in ("backtest", "engine", "docs", "audit", "reports", "status"):
        (r / d).mkdir(parents=True)
    (r / "backtest" / "m.py").write_text("X = 1\n")
    (r / "config.yaml").write_text("a: 1\n")
    (r / "docs" / "ARTIFACT_GRAPH.yaml").write_text("modules: {}\n")
    (r / "audit" / "strategy_findings_and_risks.md").write_text("1. **a**\n")
    (r / "reports" / "x.md").write_text("old\n")
    (r / ".gitignore").write_text("runs/\nreports/current\n")
    _g(r, "init", "-q")
    _g(r, "config", "user.email", "t@example.invalid")
    _g(r, "config", "user.name", "t")
    _g(r, "add", "-A")
    _g(r, "commit", "-q", "-m", "one")
    monkeypatch.setattr(R, "ROOT", str(r))
    monkeypatch.setattr(R, "RUNS", str(r / "runs"))
    monkeypatch.setattr(R, "INDEX", str(r / "runs" / "index.jsonl"))
    monkeypatch.setattr(R, "LOCK", str(r / "runs" / ".lock"))
    monkeypatch.setattr(R, "QUEUE", str(r / "runs" / ".queue"))
    monkeypatch.setattr(R, "CURRENT", str(r / "reports" / "current"))
    return r


def _key(repo):
    tree, _, _ = R.tree_state()
    return R.checkpoint_key(R.ls_tree(tree), "env", "production")


# ---- B-0.iii: any source change invalidates every checkpoint -------------

def test_a_comment_only_edit_changes_the_checkpoint_key(repo):
    k1 = _key(repo)
    (repo / "backtest" / "m.py").write_text("X = 1\n# a comment\n")
    _g(repo, "commit", "-qam", "comment only")
    assert _key(repo) != k1


def test_a_register_or_config_change_changes_the_key_and_docs_do_not(repo):
    k1 = _key(repo)
    (repo / "docs" / "ARTIFACT_GRAPH.yaml").write_text("modules: {a: {}}\n")
    _g(repo, "commit", "-qam", "graph only")
    assert _key(repo) == k1            # the graph is not an engine input
    (repo / "audit" / "strategy_findings_and_risks.md").write_text("2. x\n")
    _g(repo, "commit", "-qam", "register")
    k2 = _key(repo)
    assert k2 != k1
    (repo / "config.yaml").write_text("a: 2\n")
    _g(repo, "commit", "-qam", "config")
    assert _key(repo) not in (k1, k2)


def test_the_environment_lock_and_the_mode_are_in_the_key(repo):
    tree, _, _ = R.tree_state()
    b = R.ls_tree(tree)
    assert R.checkpoint_key(b, "env-a", "production") \
        != R.checkpoint_key(b, "env-b", "production")
    assert R.checkpoint_key(b, "env-a", "production") \
        != R.checkpoint_key(b, "env-a", "dev:{}")


def test_a_changed_key_forces_a_full_recompute(repo):
    """The invalidation pin: a checkpoint is found only under its key."""
    rd = repo / "runs" / "RUN1" / "_run" / "done"
    rd.mkdir(parents=True)
    (rd / "backtest.x.json").write_text(json.dumps(
        {"module": "backtest.x", "key": "K1", "state": "DONE",
         "writes": {}}))
    R.index_append({"run_id": "RUN1", "kind": "production", "key": "K1",
                    "state": "PROMOTED"})
    assert R.find_cache("K1", "production", "backtest.x", "RUN2")[0] == "RUN1"
    assert R.find_cache("K2", "production", "backtest.x", "RUN2") is None
    assert R.find_cache("K1", "dev", "backtest.x", "RUN2") is None
    assert R.find_cache("K1", "production", "backtest.x", "RUN1") is None


# ---- B-0.i ------------------------------------------------------------------

def test_a_dirty_tree_is_refused_for_production(repo):
    (repo / "backtest" / "m.py").write_text("X = 2\n")
    with pytest.raises(SystemExit) as e:
        R.prepare("production", {})
    assert "DIRTY TREE REFUSED" in str(e.value)
    assert not (repo / "runs").exists() or not any(
        p.is_dir() and p.name != "dev" for p in (repo / "runs").iterdir())


def test_a_dirty_tree_may_run_dev_and_is_marked_uncommitted(repo):
    (repo / "backtest" / "m.py").write_text("X = 2\n")
    (repo / "config.yaml").write_text("dev_slice: {leg: us30fut}\n")
    (repo / "clean_finsa").mkdir()
    (repo / "clean_finsa" / "us30fut_1min.csv").write_text(
        "time,close\n2026-09-14 20:59:00+00:00,1\n")
    head = _g(repo, "rev-parse", "HEAD")
    rid, m = R.prepare("dev", {})
    assert m["tree_state"] == "UNCOMMITTED"
    assert m["tree_hash"] != _g(repo, "rev-parse", "HEAD^{tree}")
    assert _g(repo, "rev-parse", "HEAD") == head       # nothing committed
    assert _g(repo, "status", "--porcelain") != ""     # index untouched
    wt = repo / "runs" / "dev" / rid
    assert (wt / "backtest" / "m.py").read_text() == "X = 2\n"
    assert m["tape_cutoff"] == {"us30fut": "2026-09-14 21:00:00+00:00"}
    assert "config.yaml" in m["inputs"] and m["manifest_hash"]


def test_promotion_is_a_symlink_flip(repo):
    for rid in ("A", "B"):
        (repo / "runs" / rid / "reports").mkdir(parents=True)
        (repo / "runs" / rid / "reports" / "x.md").write_text(rid)
    R.promote("A")
    cur = repo / "reports" / "current"
    assert os.path.islink(cur) and (cur / "x.md").read_text() == "A"
    R.promote("B")                                     # rename(2) over it
    assert os.readlink(cur) == os.path.join("..", "runs", "B", "reports")
    assert (cur / "x.md").read_text() == "B"
    assert not os.path.lexists(repo / "reports" / ".current.tmp")
    src = open(R.__file__).read()
    assert "os.replace(tmp, CURRENT)" in src


def test_a_failed_run_leaves_failed_is_missed_and_promotes_nothing(repo):
    rd = repo / "runs" / "RUNF"
    (rd / "reports").mkdir(parents=True)
    (rd / "manifest.json").write_text(json.dumps({"state": "RUNNING"}))
    R.index_append({"run_id": "RUNF", "kind": "production",
                    "state": "RUNNING", "pid": 0})
    R.mark_failed("RUNF", "production", "module backtest.x did not exit 0",
                  module="backtest.x")
    marker = json.load(open(rd / "FAILED"))
    assert marker["failing_module"] == "backtest.x"
    latest = R.index_latest()["RUNF"]
    assert latest["state"] == "FAILED" and latest["emission"] == "MISSED"
    assert json.load(open(rd / "manifest.json"))["state"] == "FAILED"
    assert not os.path.lexists(repo / "reports" / "current")


def test_a_killed_run_is_reconciled_to_failed(repo):
    rd = repo / "runs" / "RUNK"
    rd.mkdir(parents=True)
    R.index_append({"run_id": "RUNK", "kind": "production",
                    "state": "RUNNING", "pid": 2 ** 22 + 12345})  # no such pid
    R.reconcile()
    assert R.index_latest()["RUNK"]["state"] == "FAILED"
    assert (rd / "FAILED").exists()


def test_the_lock_is_a_pid_file_with_a_liveness_check_and_a_one_deep_queue(
        repo, capsys):
    os.makedirs(R.RUNS, exist_ok=True)
    json.dump({"pid": 2 ** 22 + 54321, "run_id": "DEAD"}, open(R.LOCK, "w"))
    assert R.lock_holder() is None                     # dead holder
    json.dump({"pid": os.getpid(), "run_id": "LIVE"}, open(R.LOCK, "w"))
    assert R.lock_holder()["run_id"] == "LIVE"

    class A:
        force_full = False
        wait = False
    R.cmd_start(A())                                   # locked -> queued
    assert os.path.exists(R.QUEUE)
    assert "QUEUED" in capsys.readouterr().out
    with pytest.raises(SystemExit) as e:               # the queue is full
        R.cmd_start(A())
    assert "queue" in str(e.value)


def test_markdown_stamp_round_trips():
    body = "# page\n\ntext\n"
    stamped = body.rstrip("\n") + "\n\n" + R.STAMP_OPEN + "ID tree_hash: t " \
        "manifest_hash: m -->\n"
    assert R.strip_stamp(stamped) == body
    assert R.strip_stamp(body) == body


# ---- A0: the artifact graph -------------------------------------------------

GRAPH = {"common_inputs": ["config.yaml"],
         "modules": {"backtest.a": {"inputs": ["clean_finsa/*_1min.csv"],
                                    "outputs": ["reports/a/*.json"]},
                     "backtest.b": {"inputs": ["reports/a/*.json"],
                                    "outputs": ["reports/b.md"]}}}


def test_an_undeclared_read_is_caught():
    reads = ["clean_finsa/us30fut_1min.csv", "config.yaml",
             "backtest/a.py", "clean_finsa/us30fut_1d.csv",
             "reports/b.md"]
    bad, _ = ag.undeclared_reads("backtest.a", reads, GRAPH)
    assert bad == ["clean_finsa/us30fut_1d.csv", "reports/b.md"]
    ok, _ = ag.undeclared_reads("backtest.b", ["reports/a/us30fut.json"],
                                GRAPH)
    assert ok == []
    bad, why = ag.undeclared_reads("backtest.zzz", ["x.csv"], GRAPH)
    assert bad == ["x.csv"] and why == "no entry"


def test_dependencies_follow_declared_outputs():
    d = ag.dependencies(["backtest.a", "backtest.b"], GRAPH)
    assert d == {"backtest.a": set(), "backtest.b": {"backtest.a"}}


def test_generalise_keeps_the_timeframe():
    assert ag.generalise("clean_finsa/us30fut_1min.csv") \
        == "clean_finsa/*_1min.csv"
    assert ag.generalise("reports/forensics/nas100.md") \
        == "reports/forensics/*.md"


def test_the_committed_graph_has_an_entry_for_every_campaign_step():
    g = ag.load()
    for step in R.plan("production"):
        e = g["modules"].get(step)
        assert e is not None, f"{step} has no entry in ARTIFACT_GRAPH.yaml"
        assert {"inputs", "outputs", "register"} <= set(e)


def test_the_tracer_records_reads_and_writes(tmp_path):
    (tmp_path / "in.txt").write_text("x")
    trace = tmp_path / "t.txt"
    env = {**os.environ, "VC_TRACE_OUT": str(trace),
           "VC_TRACE_ROOT": str(tmp_path),
           "PYTHONPATH": os.path.join(ROOT, "backtest", "_trace")}
    code = ("import os\nopen('in.txt').read()\nopen('out.txt','w').write('y')\n"
            "open('o.tmp2','w').write('z'); os.replace('o.tmp2','final.txt')\n")
    subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env=env,
                   check=True)
    reads, writes = R.read_trace(str(trace), os.path.realpath(tmp_path))
    if not reads:                       # macOS /private prefix
        reads, writes = R.read_trace(str(trace), str(tmp_path))
    assert "in.txt" in reads
    assert {"out.txt", "final.txt"} <= writes


# ---- B-0.iii: parity of a forced full run against the incremental chain ----

def _fake_run(repo, rid, files, force_full=False, key="K"):
    rd = repo / "runs" / rid
    listed = {}
    for rel, body in files.items():
        p = rd / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
        listed[rel] = "x"
    (rd / "reports").mkdir(parents=True, exist_ok=True)
    (rd / "reports" / "RUN_STAMP.json").write_text(
        json.dumps({"artifacts": listed}))
    R.index_append({"run_id": rid, "kind": "production", "key": key,
                    "state": "PROMOTED", "force_full": force_full})


def test_parity_is_after_canonical_sort_and_catches_a_changed_value(repo):
    a = {"reports/a.json": json.dumps({"k": [3, 1, 2], "z": {"b": 1, "a": 2}}),
         "reports/b.md": "# p\n\n" + R.STAMP_OPEN + "A tree_hash: t "
                         "manifest_hash: m -->\n",
         "reports/c.csv": "h\n1\n2\n",
         "reports/lab/journal_reads.json": json.dumps(
             {"r|trades.csv": {"sha256": "s", "at": "T1"}})}
    b = {"reports/a.json": json.dumps({"z": {"a": 2, "b": 1}, "k": [1, 2, 3]}),
         "reports/b.md": "# p\n\n" + R.STAMP_OPEN + "B tree_hash: t "
                         "manifest_hash: m -->\n",
         "reports/c.csv": "h\n2\n1\n",
         "reports/lab/journal_reads.json": json.dumps(
             {"r|trades.csv": {"sha256": "s", "at": "T2"}})}
    _fake_run(repo, "INC", a)
    _fake_run(repo, "FULL", b, force_full=True)
    diffs, n, order_only = R.parity("INC", "FULL")
    assert diffs == [] and n == 4
    assert "reports/a.json" in order_only
    w = R.weekly_parity("FULL", "K")
    assert w["pass"] and w["against"] == "INC"
    c = dict(b)
    c["reports/a.json"] = json.dumps({"k": [1, 2, 4], "z": {"a": 2, "b": 1}})
    _fake_run(repo, "FULL2", c, force_full=True)
    diffs, _, _ = R.parity("INC", "FULL2")
    assert diffs == [("reports/a.json", "content differs")]
    assert not R.weekly_parity("FULL2", "K")["pass"]


def test_a_forced_full_run_is_due_weekly(repo):
    import time
    assert R.full_run_due()                       # none on record
    rid = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-abc1234"
    R.index_append({"run_id": rid, "kind": "production",
                    "state": "PROMOTED", "force_full": True})
    assert not R.full_run_due()
    assert R.full_run_due(now=time.time() + 8 * 86400)
