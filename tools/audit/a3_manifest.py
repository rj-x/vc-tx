"""A3 — MANIFEST.json for review/A_fixtures/A3/: sha256 of the inputs
read, of the campaign code the write-up cites, of the audit scripts,
and of every fixture and manifest draft.

    venv/bin/python tools/audit/a3_manifest.py
"""
import hashlib
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "review", "A_fixtures", "A3")

INPUTS = ["reports/trades.csv", "reports/management_grades.csv",
          "reports/scoreboard/insights.json",
          "reports/scoreboard/per_market_watch.json",
          "reports/scoreboard/event_clock.json",
          "reports/scoreboard/journal_baselines.json",
          "reports/scoreboard/bar_persistence_fires.csv",
          "data/macro_releases.csv", "lockbox.json",
          "tests/fixtures/A0/brandom_book_us30fut_seed60.csv",
          "review/A_fixtures/A2/a2_gap.csv",
          "review/A_fixtures/A5/demo_split_width_event_clock.csv"]
CODE = ["backtest/signal_points.py", "backtest/trade_layer.py",
        "backtest/recipes.py", "backtest/per_market_watch.py",
        "backtest/event_clock.py", "backtest/insights.py",
        "tools/audit/a3_nulls.py", "tools/audit/a3_books.py",
        "tools/audit/a3_env.py"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    man = {"brief": "A3 nulls and floors", "audit_seed": 3003,
           "head_at_manifest": subprocess.run(
               ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
               text=True).stdout.strip(),
           "inputs": {p: sha(os.path.join(ROOT, p)) for p in INPUTS
                      if os.path.exists(os.path.join(ROOT, p))},
           "code": {p: sha(os.path.join(ROOT, p)) for p in CODE},
           "outputs": {}}
    for d, _dirs, files in os.walk(OUT):
        for f in sorted(files):
            if f == "MANIFEST.json":
                continue
            p = os.path.join(d, f)
            man["outputs"][os.path.relpath(p, OUT)] = sha(p)
    json.dump(man, open(os.path.join(OUT, "MANIFEST.json"), "w"),
              indent=1, sort_keys=True)
    print(f"{len(man['outputs'])} outputs hashed")


if __name__ == "__main__":
    main()
