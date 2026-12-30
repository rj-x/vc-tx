"""D1 (Exploration Program v2.8 section 12 item 1): every register citation
in docs/backlog_status.md and docs/EXPLORATION_PROGRAM.md, set beside the
register entry it names. READ-ONLY; writes review/A_fixtures/D1/d1_citations.csv
and d1_register_index.csv.

    venv/bin/python tools/audit/d1_citations.py

The script establishes EXISTENCE mechanically. Whether the entry says what
the citing line claims is a reading judgement recorded by hand in
review/D1/citation_check.md; the CSV gives the reader both texts side by side.
"""
import csv
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REG = os.path.join(ROOT, "audit", "strategy_findings_and_risks.md")
OUT = os.path.join(ROOT, "review", "A_fixtures", "D1")
os.makedirs(OUT, exist_ok=True)

lines = open(REG, encoding="utf-8").read().split("\n")
# the main numbered series: "N. **title" at line start. The file restarts
# numbering in three early blocks; the main series is the LAST occurrence
# of each number that keeps the sequence increasing from entry 1 of the
# "findings" block (the block that reaches 13 and continues at 14).
heads = [(i, int(m.group(1)), m.group(2)) for i, l in enumerate(lines)
         for m in [re.match(r"^(\d+)\. \*\*(.*)", l)] if m]
entries = {}
for i, n, title in heads:
    entries.setdefault(n, []).append((i + 1, title))
main = {}
for n, occ in entries.items():
    # sub-blocks (1-2 at the top, 1-3 inside entry 13) are short runs; the
    # main series occurrence is the one whose predecessor n-1 lies before it
    # and whose successor n+1 lies after it (or it is the only occurrence)
    if len(occ) == 1:
        main[n] = occ[0]
    else:
        best = None
        for ln, title in occ:
            prev_ok = (n - 1 not in entries) or any(p < ln for p, _ in entries[n - 1])
            nxt_ok = (n + 1 not in entries) or any(q > ln for q, _ in entries[n + 1])
            if prev_ok and nxt_ok:
                best = best or (ln, title)
        # entries 1-13: the findings block is the one followed by 14 in order
        main[n] = best or occ[-1]
# explicit: the run that ends in 13 immediately before the "H9 worked
# example" sub-list and 14 is the main series for 1..13
run13 = [ln for ln, _ in entries.get(13, [])]
if run13:
    end = run13[-1]
    for n in range(1, 14):
        cands = [(ln, t) for ln, t in entries.get(n, []) if ln <= end]
        if cands:
            main[n] = cands[-1] if n != 1 else [c for c in cands][-1]
            # for 1..3 the nested sub-list sits AFTER 13; cands excludes it
order = sorted(main.items(), key=lambda kv: kv[1][0])
bounds = {}
for k, (n, (ln, title)) in enumerate(order):
    nxt = order[k + 1][1][0] if k + 1 < len(order) else len(lines) + 1
    bounds[n] = (ln, nxt - 1)
max_n = max(main)
missing = [n for n in range(1, max_n + 1) if n not in main]

with open(os.path.join(OUT, "d1_register_index.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["entry", "line", "title_first_200_chars"])
    for n in sorted(main):
        w.writerow([n, main[n][0], main[n][1][:200].replace("**", "")])

CITE = re.compile(r"[Rr]egisters?[- ](?:finding |entry |entries )?"
                  r"(\d{1,3}(?:(?:\s*(?:/|,|–|-|and|\+)\s*)\d{1,3}(?![\d.%×x]))*)")
rows = []
for rel in ("docs/backlog_status.md", "docs/EXPLORATION_PROGRAM.md"):
    text = open(os.path.join(ROOT, rel), encoding="utf-8").read().split("\n")
    for i, l in enumerate(text, 1):
        for m in CITE.finditer(l):
            grp = m.group(1)
            nums = [int(x) for x in re.findall(r"\d+", grp)]
            is_range = bool(re.search(r"\d\s*[–-]\s*\d", grp))
            if is_range and len(nums) == 2 and nums[0] < nums[1]:
                cited = [nums[0], nums[1]]
            else:
                cited = nums
            ctx = l[max(0, m.start() - 160): m.end() + 120].replace("\n", " ")
            for n in cited:
                rows.append({"file": rel, "line": i, "cited_as": m.group(0), "entry": n,
                             "exists": n in main,
                             "register_line": main[n][0] if n in main else "",
                             "register_title": (main[n][1][:180].replace("**", "") if n in main else "NO SUCH ENTRY"),
                             "citing_context": ctx})
# bare-number citation lists in the docket's section 12.1 ("including ... 37, 40, ...")
doc = open(os.path.join(ROOT, "docs/EXPLORATION_PROGRAM.md"), encoding="utf-8").read().split("\n")
for i, l in enumerate(doc, 1):
    m = re.search(r"including, not limited to: ([0-9/, ]+)\)", l)
    if m:
        for n in [int(x) for x in re.findall(r"\d+", m.group(1))]:
            rows.append({"file": "docs/EXPLORATION_PROGRAM.md", "line": i,
                         "cited_as": "section 12.1 list", "entry": n, "exists": n in main,
                         "register_line": main[n][0] if n in main else "",
                         "register_title": (main[n][1][:180].replace("**", "") if n in main else "NO SUCH ENTRY"),
                         "citing_context": "the list of citations section 12.1 names for re-verification"})
with open(os.path.join(OUT, "d1_citations.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

by_file = {}
for r in rows:
    by_file.setdefault(r["file"], []).append(r)
print("register main series: entries", min(main), "to", max_n, "| missing numbers:", missing)
for k, v in by_file.items():
    print(k, "citations:", len(v), "| distinct entries:", len({r["entry"] for r in v}),
          "| dangling:", sorted({r["entry"] for r in v if not r["exists"]}))
cited = {r["entry"] for r in rows}
print("entries 150-161 cited in backlog:",
      sorted(n for n in range(150, 162) if any(r["entry"] == n and r["file"].endswith("backlog_status.md") for r in rows)))
print("entries never cited by the backlog:",
      [n for n in sorted(main) if not any(r["entry"] == n and r["file"].endswith("backlog_status.md") for r in rows)])
