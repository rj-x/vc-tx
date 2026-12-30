"""D1 (Exploration Program v2.8 section 12 item 8): where does anything
carry `grade = SCREEN` today, and can a SCREEN-grade artifact reach
INSIGHTS "clears" or the WATCH page? READ-ONLY: walks reports/ (never
runs/, never through the reports/current symlink), reads insights.json,
per_market_watch.json, the INSIGHTS ledger, the register, the backlog and
status/ideas.yaml. Writes review/A_fixtures/D1/d1_screen_check.json.

    venv/bin/python tools/audit/d1_screen_check.py

The grade marker tested is the one the proposed enforcement uses, built
on the DEV-grade precedent (engine/dev_slice.py): first line
`grade: SCREEN` (or `# grade: SCREEN`) in a text file, or a top-level
`"grade": "SCREEN"` in a JSON file, or a `<file>.grade` sidecar holding
SCREEN.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORTS = os.path.join(ROOT, "reports")
OUT = os.path.join(ROOT, "review", "A_fixtures", "D1")
SCREEN_ARTIFACTS = ("organ_screen",)      # v2.8 section 1.6: reports/organ_screen.md|.json


def carries_screen(path, head=400):
    side = path + ".grade"
    if os.path.exists(side):
        try:
            if "SCREEN" in open(side).read(64):
                return True
        except OSError:
            pass
    try:
        with open(path, "rb") as f:
            h = f.read(head).decode("utf-8", "ignore")
    except OSError:
        return False
    s = h.lstrip()
    return (s.startswith("grade: SCREEN") or s.startswith("# grade: SCREEN")
            or bool(re.match(r'\{\s*"grade":\s*"SCREEN"', s)))


def screen_files(root):
    out = []
    for d, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [x for x in dirs if not os.path.islink(os.path.join(d, x))]
        for f in files:
            p = os.path.join(d, f)
            if carries_screen(p):
                out.append(os.path.relpath(p, ROOT))
    return sorted(out)


def source_file(src):
    """INSIGHTS 'source' strings name a report file, sometimes with a note."""
    m = re.match(r"([A-Za-z0-9_./-]+\.(?:md|json|csv))", str(src))
    if not m:
        return None
    name = m.group(1)
    for base in (os.path.join(REPORTS, "scoreboard"), REPORTS, ROOT):
        p = os.path.join(base, name)
        if os.path.exists(p):
            return p
    return None


res = {"files_carrying_grade_SCREEN_under_reports": screen_files(REPORTS)}
res["screen_artifacts_present"] = [
    os.path.relpath(os.path.join(d, f), ROOT)
    for d, dirs, files in os.walk(REPORTS, followlinks=False)
    if not os.path.islink(d)
    for f in files if any(f.startswith(a) for a in SCREEN_ARTIFACTS)]

ins = json.load(open(os.path.join(REPORTS, "scoreboard", "insights.json")))
viol, unresolved, sources = [], set(), {}
for section in ("clearing", "watch"):
    for e in ins.get(section, []):
        src = e.get("source")
        sources[src] = sources.get(src, 0) + 1
        p = source_file(src)
        if p is None:
            unresolved.add(str(src))
        key = str(e.get("key", ""))
        if (p and carries_screen(p)) or key.startswith("screen:") \
                or any(a in str(src) for a in SCREEN_ARTIFACTS):
            viol.append({"where": f"insights.json:{section}", "key": key, "source": src})
res["insights_entries_checked"] = {s: len(ins.get(s, [])) for s in ("clearing", "watch")}
res["insights_sources"] = sources
res["insights_sources_not_resolved_to_a_file"] = sorted(unresolved)

pmw_p = os.path.join(REPORTS, "scoreboard", "per_market_watch.json")
pmw_txt = open(pmw_p).read()
res["per_market_watch_mentions_screen_artifact"] = any(a in pmw_txt for a in SCREEN_ARTIFACTS)
res["per_market_watch_carries_grade_key"] = bool(re.search(r'"grade":\s*"SCREEN"', pmw_txt))
if res["per_market_watch_mentions_screen_artifact"] or res["per_market_watch_carries_grade_key"]:
    viol.append({"where": "per_market_watch.json", "key": "", "source": "per_market_watch.json"})

led = os.path.join(REPORTS, "lab", "insights_ledger.jsonl")
n_lines, n_screen = 0, 0
for line in open(led):
    n_lines += 1
    if "screen:" in line or "organ_screen" in line or '"grade": "SCREEN"' in line:
        n_screen += 1
res["insights_ledger_lines"] = n_lines
res["insights_ledger_lines_naming_a_screen_cell"] = n_screen
res["insights_ledger_has_grade_field"] = any('"grade"' in l for l in open(led))

cites = {}
for rel in ("audit/strategy_findings_and_risks.md", "docs/backlog_status.md",
            "docs/hypothesis_register.md", "status/ideas.yaml", "reports/INSIGHTS.md",
            "reports/DASHBOARD.md"):
    t = open(os.path.join(ROOT, rel), encoding="utf-8").read()
    cites[rel] = {"organ_screen_path_mentions": len(re.findall(r"organ_screen", t)),
                  "SCREEN_grade_mentions": len(re.findall(r"SCREEN[- ]grade", t))}
res["citations_of_screen_artifacts"] = cites

code = {}
for d in ("engine", "backtest", "scripts", "tests"):
    for dd, _, files in os.walk(os.path.join(ROOT, d)):
        if "__pycache__" in dd or "_trace" in dd:
            continue
        for f in files:
            if f.endswith(".py"):
                t = open(os.path.join(dd, f), encoding="utf-8", errors="ignore").read()
                n = len(re.findall(r"""['"]SCREEN['"]|grade: SCREEN""", t))
                if n:
                    code[os.path.relpath(os.path.join(dd, f), ROOT)] = n
res["code_files_naming_the_SCREEN_grade"] = code
res["violations"] = viol
json.dump(res, open(os.path.join(OUT, "d1_screen_check.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
