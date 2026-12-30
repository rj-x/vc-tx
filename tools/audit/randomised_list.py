"""The artifacts a declared RNG re-base may move (Programme Plan B-A;
docs/B_A_DESIGN.md section 3). Written BEFORE the re-based fixture run.

    venv/bin/python tools/audit/randomised_list.py SOURCE_TREE [--write]

SOURCE_TREE is a checkout of the re-based source (the tree whose modules
import engine.rng). The list is derived, not judged:

  1. DRAWING FILES: every .py under engine/, backtest/, scripts/ that
     imports engine.rng, and every file that imports one of those,
     transitively (a module that calls a moved null draws through it).
  2. DRAWING MODULES: the artifact graph's modules whose source file is a
     drawing file. The campaign.* steps are the orchestrator and import
     everything; they are read by hand instead: campaign.stage0 makes one
     draw (backtest.expansion, written to *_expansion_study.json), so
     only that output is taken; the other campaign.* steps enter only
     through what they read (step 3).
  3. RANDOMISED ARTIFACTS: the outputs of the drawing modules, and the
     outputs of every module that reads one of them, to a fixed point,
     matched against the fixture's artifact list.

Step 1 over-includes on purpose (an import is not a call): an artifact
wrongly listed is reported with a zero delta; an artifact wrongly left
out fails the harness, which is the error worth catching.
"""
import ast
import fnmatch
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
SWEPT = ("engine", "backtest", "scripts")
STAGE0_DRAWS = ("reports/backtest_v1/*_expansion_study.json",)


def imports_of(path):
    out = set()
    try:
        tree = ast.parse(open(path, encoding="utf-8").read())
    except SyntaxError:
        return out
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            out.add(node.module)
            out.update(f"{node.module}.{a.name}" for a in node.names)
    return out


def drawing_files(src):
    mods = {}
    for d in SWEPT:
        for base, _, files in os.walk(os.path.join(src, d)):
            for f in files:
                if f.endswith(".py"):
                    p = os.path.join(base, f)
                    name = os.path.relpath(p, src)[:-3].replace(os.sep, ".")
                    mods[name] = imports_of(p)
    draws = {m for m, imp in mods.items()
             if "engine.rng" in imp and m != "engine.rng"}
    direct = set(draws)
    while True:
        more = {m for m, imp in mods.items()
                if m not in draws and imp & draws}
        if not more:
            return direct, draws
        draws |= more


def pat_match(pattern, rel):
    rx = re.escape(pattern).replace(r"\*\*", ".*").replace(r"\*", "[^/]*")
    return re.fullmatch(rx, rel) is not None


def main():
    src = os.path.abspath(sys.argv[1])
    graph = yaml.safe_load(open(os.path.join(ROOT, "docs",
                                             "ARTIFACT_GRAPH.yaml")))
    fx = json.load(open(os.path.join(ROOT, "tests", "parity", "P0",
                                     "FIXTURE.json")))
    direct, draws = drawing_files(src)

    def source_of(module):
        return None if module.startswith("campaign.") else module

    mods = graph["modules"]
    hot = {m for m in mods if source_of(m) in draws}
    hot_out = set(STAGE0_DRAWS)
    for m in hot:
        hot_out.update(mods[m].get("outputs") or [])
    while True:
        more = set()
        for m, e in mods.items():
            if m in hot:
                continue
            for i in e.get("inputs") or []:
                if any(i == o or fnmatch.fnmatch(i, o)
                       or fnmatch.fnmatch(o, i) for o in hot_out):
                    more.add(m)
                    break
        if not more:
            break
        hot |= more
        for m in more:
            hot_out.update(mods[m].get("outputs") or [])
    arts = sorted(a for a in fx["artifacts"]
                  if any(pat_match(o, a) for o in hot_out))
    det = sorted(set(fx["artifacts"]) - set(arts))
    doc = {
        "fixture": "P0",
        "why": "docs/B_A_DESIGN.md section 3: the artifacts a declared "
               "RNG re-base may move; written before the re-based run",
        "method": "tools/audit/randomised_list.py: files importing "
                  "engine.rng (transitively) -> graph modules -> their "
                  "outputs and everything downstream",
        "direct_drawing_files": sorted(direct),
        "drawing_modules": sorted(m for m in mods if source_of(m) in draws),
        "downstream_modules": sorted(
            m for m in hot if source_of(m) not in draws),
        "artifacts": arts,
        "deterministic": det,
    }
    print(f"direct drawing files {len(direct)}; drawing files with "
          f"importers {len(draws)}; graph modules {len(mods)}, "
          f"hot {len(hot)}")
    print(f"randomised {len(arts)} of {len(fx['artifacts'])}; "
          f"deterministic {len(det)}")
    for a in det:
        print("  det", a)
    if "--write" in sys.argv:
        p = os.path.join(ROOT, "tests", "parity", "P0", "RANDOMISED.json")
        with open(p, "w") as f:
            json.dump(doc, f, indent=1)
            f.write("\n")
        print("wrote", os.path.relpath(p, ROOT))


if __name__ == "__main__":
    main()
