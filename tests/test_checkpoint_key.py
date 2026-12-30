"""Order 02 item 0.c (Programme Plan Appendix 4, parity scope 3): the
checkpoint key's exclusions are DECLARED in docs/ARTIFACT_GRAPH.yaml and
pinned. Editing a declared file never invalidates a checkpoint; editing
any file in the key — every source file included — invalidates every
checkpoint; a tracked file in neither set fails here."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from backtest import artifact_graph as ag      # noqa: E402
from backtest import run as R                  # noqa: E402

GRAPH = ag.load(os.path.join(ROOT, "docs", "ARTIFACT_GRAPH.yaml"))
DECLARED = GRAPH["outside_checkpoint_key"]
PATTERNS = [d["pattern"] for d in DECLARED]


def _blobs():
    tree = subprocess.run(["git", "write-tree"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    head = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    return R.ls_tree(tree or head, cwd=ROOT)


BLOBS = _blobs()


def in_key(path):
    return path.startswith(R.SOURCE_PREFIXES) \
        or path.startswith(R.INPUT_PREFIXES)


def test_every_declared_exclusion_has_a_reason():
    for d in DECLARED:
        assert d.get("pattern") and len(d.get("why", "")) > 10, d


def test_every_tracked_file_is_in_the_key_or_declared_outside_it():
    stray = sorted(p for p in BLOBS
                   if not in_key(p) and not ag.matches(p, PATTERNS))
    assert not stray, ("tracked files neither in the checkpoint key nor "
                       "declared outside it (docs/ARTIFACT_GRAPH.yaml "
                       f"outside_checkpoint_key): {stray[:10]}")


def test_editing_each_declared_file_invalidates_nothing():
    key = R.checkpoint_key(BLOBS, "env", "production")
    outside = [p for p in BLOBS if not in_key(p)]
    assert len(outside) > 500
    for p in outside:
        edited = {**BLOBS, p: "0" * 40}                 # the file, edited
        assert R.checkpoint_key(edited, "env", "production") == key, p
    # a declared file that does not exist yet (a new fixture) likewise
    assert R.checkpoint_key({**BLOBS, "tests/fixtures/new.csv": "1" * 40},
                            "env", "production") == key


def test_editing_any_file_in_the_key_invalidates_every_checkpoint():
    key = R.checkpoint_key(BLOBS, "env", "production")
    inside = [p for p in BLOBS if in_key(p)]
    assert any(p.startswith("backtest/") for p in inside)
    for p in inside:
        edited = {**BLOBS, p: "0" * 40}
        assert R.checkpoint_key(edited, "env", "production") != key, p
    # an UNDECLARED source file — one not yet tracked — too
    assert R.checkpoint_key({**BLOBS, "backtest/brand_new.py": "1" * 40},
                            "env", "production") != key
    assert R.checkpoint_key(BLOBS, "env2", "production") != key


def test_a_declared_file_is_never_also_in_the_key():
    for pat in PATTERNS:
        if "*" not in pat:
            assert not in_key(pat), pat


def test_exclusions_a_module_reads_are_marked():
    """An excluded file that the graph says a module reads (and no module
    writes) must carry read_by_modules: true — the Found list."""
    ins, outs = set(GRAPH.get("common_inputs") or []) \
        | set(GRAPH.get("static_records") or []), set()
    for e in GRAPH["modules"].values():
        ins |= set(e.get("inputs") or [])
        outs |= set(e.get("outputs") or [])
    marked = [d["pattern"] for d in DECLARED if d.get("read_by_modules")]
    for p in BLOBS:
        if in_key(p) or not ag.matches(p, list(ins)) \
                or ag.matches(p, list(outs)):
            continue
        assert ag.matches(p, marked), (
            f"{p} is read by a module, is outside the checkpoint key, and "
            "is not marked read_by_modules")
