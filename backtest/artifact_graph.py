"""The artifact graph (Programme Plan A0; register 158).

docs/ARTIFACT_GRAPH.yaml declares, per campaign module, the files it
reads (inputs), the files it writes (outputs) and the register entries
that read those outputs. This module loads it and CHECKS a traced run
against it: a module that opened a file its entry does not declare fails
the campaign.

  python -m backtest.artifact_graph check <run_dir>     re-check a run
  python -m backtest.artifact_graph seed <run_dir>...   propose entries
                                                         from traces

Paths are repo-relative; `*` matches within a path segment and `**`
across segments (fnmatch on the whole path for `**`).
"""

import fnmatch
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRAPH = os.path.join(ROOT, "docs", "ARTIFACT_GRAPH.yaml")

# never an artifact read: source, caches, git internals, the run's own
# bookkeeping
IGNORE = ("*.py", "*.pyc", "**/__pycache__/**", ".git", ".git/**",
          "_run/**", "venv/**", "**/*.tmp", "*.tmp",
          "reports/lab/journal_reads.json.lock")

_SLUGS = ("uk100fut", "ger40fut", "nas100fut", "us30fut", "uk100sep26",
          "uk100mar27", "ger40mar27", "nas100mar27", "us30mar27",
          "uk100", "ger40", "nas100", "us30", "us500", "goldvar", "gold",
          "eurusd")


def load(path=None):
    with open(path or GRAPH) as f:
        return yaml.safe_load(f)


def _match(path, pattern):
    if "**" in pattern:
        return fnmatch.fnmatchcase(path, pattern)
    ps, qs = path.split("/"), pattern.split("/")
    return len(ps) == len(qs) and all(fnmatch.fnmatchcase(a, b)
                                      for a, b in zip(ps, qs))


def matches(path, patterns):
    return any(_match(path, p) for p in patterns)


def ignored(path):
    return matches(path, IGNORE) or path.endswith(".py")


def undeclared_reads(module, reads, graph, own_writes=()):
    """Traced reads of `module` that its entry does not declare."""
    entry = (graph.get("modules") or {}).get(module)
    if entry is None:
        return sorted(r for r in reads if not ignored(r)), "no entry"
    allowed = (list(entry.get("inputs") or [])
               + list(entry.get("outputs") or [])
               + list(graph.get("common_inputs") or []))
    own = set(own_writes)
    bad = sorted(r for r in reads
                 if not ignored(r) and r not in own
                 and not matches(r, allowed))
    return bad, None


def undeclared_writes(module, writes, graph):
    entry = (graph.get("modules") or {}).get(module) or {}
    allowed = list(entry.get("outputs") or [])
    return sorted(w for w in writes
                  if not ignored(w) and not matches(w, allowed))


def dependencies(order, graph, shared=("reports/lab/journal_reads.json",)):
    """{module: set(earlier modules it must wait for)} — an earlier module
    is a dependency when one of its declared outputs can match one of
    this module's declared inputs or outputs (same pattern text or
    fnmatch either way). Used to run a dev slice in parallel."""
    mods = graph.get("modules") or {}

    def pats(m, k):
        return [p for p in (mods.get(m, {}).get(k) or []) if p not in shared]

    def overlap(a, b):
        return a == b or _match(a, b) or _match(b, a)

    deps = {}
    for i, m in enumerate(order):
        need = pats(m, "inputs") + pats(m, "outputs")
        deps[m] = {e for e in order[:i]
                   if any(overlap(o, n) for o in pats(e, "outputs")
                          for n in need)}
    return deps


def generalise(path):
    """A traced path -> a pattern: a leg slug becomes `*` (the timeframe
    stays literal: a module that reads 1M bars does not thereby declare
    the daily file)."""
    d, base = os.path.split(path)
    for s in _SLUGS:
        base = re.sub(rf"(?<![a-z0-9]){s}(?![a-z0-9])", "*", base)
    return os.path.join(d, base) if d else base


def seed(run_dirs):
    """Propose module entries from the traces of one or more runs."""
    out = {}
    for rd in run_dirs:
        done = os.path.join(rd, "_run", "done")
        for f in sorted(os.listdir(done)):
            rec = json.load(open(os.path.join(done, f)))
            e = out.setdefault(rec["module"], {"inputs": set(),
                                               "outputs": set()})
            w = set(rec.get("writes") or {})
            for p in w:
                if not ignored(p):
                    e["outputs"].add(generalise(p))
            for p in rec.get("reads") or []:
                if not ignored(p) and p not in w:
                    e["inputs"].add(generalise(p))
    return {m: {"inputs": sorted(v["inputs"] - v["outputs"]),
                "outputs": sorted(v["outputs"])} for m, v in out.items()}


def check_run(run_dir, graph=None):
    """Re-check a finished run's traces. Returns {module: [paths]}."""
    graph = graph or load(os.path.join(run_dir, "docs",
                                       "ARTIFACT_GRAPH.yaml"))
    bad = {}
    done = os.path.join(run_dir, "_run", "done")
    for f in sorted(os.listdir(done)):
        rec = json.load(open(os.path.join(done, f)))
        b, _ = undeclared_reads(rec["module"], rec.get("reads") or [],
                                graph, rec.get("writes") or {})
        if b:
            bad[rec["module"]] = b
    return bad


if __name__ == "__main__":
    cmd, dirs = sys.argv[1], sys.argv[2:]
    if cmd == "seed":
        print(yaml.safe_dump({"modules": seed(dirs)}, sort_keys=True,
                             width=200))
    elif cmd == "check":
        bad = check_run(dirs[0])
        for m, paths in bad.items():
            print(f"UNDECLARED READ {m}: {paths}")
        print("graph check:", "FAIL" if bad else "PASS")
        sys.exit(1 if bad else 0)
