"""Programme Plan B-A (Order 02 item 8): the P0 parity fixture is frozen —
tape snapshot hash, commit, artifact hashes — and its bytes are still in
git where the fixture says they are."""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from backtest import run as R      # noqa: E402

FX = json.load(open(os.path.join(ROOT, "tests", "parity", "P0",
                                 "FIXTURE.json")))


def _git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout


def test_p0_names_its_run_tape_and_commit():
    assert FX["run_id"] == "20261228T214002Z-40758b0"
    assert FX["run_commit"].startswith("8d465be")
    assert FX["tape"]["cutoff_date"] == "2026-12-24"
    assert len(FX["tape"]["snapshot_hash"]) == 64
    assert len(FX["artifacts"]) == 129
    for rel, a in FX["artifacts"].items():
        assert len(a["sha256"]) == 64 and len(a["content"]) == 64, rel


def test_p0_tape_snapshot_is_the_store_at_its_commit():
    tree = R.ls_tree(FX["run_commit"], cwd=ROOT)
    tape = {p: h for p, h in tree.items() if p.startswith("clean_finsa/")}
    assert R._sha(json.dumps(sorted(tape.items()))) \
        == FX["tape"]["snapshot_hash"]


def test_p0_bytes_are_in_git_where_the_fixture_says():
    held = R.ls_tree(FX["artifacts_commit"], cwd=ROOT)
    assert not FX["artifacts_not_in_that_commit"]
    for rel, a in FX["artifacts"].items():
        assert held.get(rel) == a.get("adopted_blob", a["git_blob"]), rel


def test_a_frozen_fixture_is_not_refrozen(monkeypatch):
    monkeypatch.setattr(R, "index_latest",
                        lambda: {FX["run_id"]: {"state": "PROMOTED"}})
    with pytest.raises(SystemExit) as e:
        R.main(["freeze", "P0", FX["run_id"], "--date", "2027-01-01"])
    assert "not re-frozen" in str(e.value)
