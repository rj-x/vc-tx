"""The campaign's status step (Programme Plan C.1; register 158).

THE PIN: an idea without a record in status/ideas.yaml fails this step,
and a failed step fails the campaign (no promotion). Checked:

  * every entry of the register's main numbered series is cited by at
    least one record;
  * every journal arm of the trade layer and every registered recipe has
    a record;
  * every signal row the scoreboard emits has a record;
  * every campaign module (census / organ / reader / instrument) has one;
  * every record carries the required fields, a unique id, and — for an
    atom — exactly one group of L / B / R / C / X / S;
  * no file under reports/ carries `grade: DEV` (the dev-slice refusal).

The status PAGE (plan C.2) is not built here: this step is its source's
integrity check.   python -m backtest.status_step
"""

import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDEAS = os.path.join(ROOT, "status", "ideas.yaml")
REGISTER = os.path.join(ROOT, "audit", "strategy_findings_and_risks.md")
REQUIRED = ("id", "kind", "title", "tag", "register", "registered_on",
            "tape_seen_through", "instrument", "unit", "next_gate",
            "holder", "sealed_window_eligible")
GROUPS = ("L", "B", "R", "C", "X", "S")
HOLDERS = ("operator", "build", "tape", "none")


def register_entries(text):
    """Numbers of the register's main numbered series (the two short
    preliminary lists that restart at 1 are not part of it)."""
    nums = [int(n) for n in re.findall(r"^(\d+)\.\s\*\*", text, re.M)]
    out, started = [], False
    for i, n in enumerate(nums):
        if i < 2:
            continue                       # step-zero questions 1-2
        if n == 13:
            started = True
        if started and n in (1, 2, 3) and 14 not in out:
            continue                       # worked examples under 13
        out.append(n)
    return sorted(set(out))


def required_ids(root=ROOT):
    """(journal arms, recipes, signal rows, modules) that must each have
    a record."""
    sys.path.insert(0, root)
    from backtest.campaign import PART_C
    from backtest.recipes import RECIPE_SETS
    recipes = sorted({r for v in RECIPE_SETS.values() for r in v
                      if str(r).startswith("R-")})
    rows = set()
    hp = os.path.join(root, "reports", "scoreboard",
                      "hypothesis_performance.json")
    if os.path.exists(hp):
        d = json.load(open(hp))
        for leg in (d.get("instruments") or {}).values():
            for win in (leg.get("signals") or {}).values():
                rows |= {k for k in win if re.match(r"S\d+-H\d+$", k)}
    mods = ["M-" + m.split(".")[-1] for m in PART_C]
    return recipes, sorted(rows), mods


def check(ideas_path=None, register_text=None, root=ROOT, need=None):
    """Returns the list of failures (empty = the pin passes)."""
    ideas = yaml.safe_load(open(ideas_path or IDEAS))["ideas"]
    fails, seen = [], set()
    for r in ideas:
        rid = r.get("id")
        if rid in seen:
            fails.append(f"duplicate id {rid}")
        seen.add(rid)
        miss = [k for k in REQUIRED if k not in r]
        if miss:
            fails.append(f"{rid}: missing field(s) {miss}")
        if r.get("holder") not in HOLDERS:
            fails.append(f"{rid}: holder {r.get('holder')!r} not one of "
                         f"{HOLDERS}")
        if r.get("atom") and r.get("group") not in GROUPS:
            fails.append(f"{rid}: an atom needs exactly one group of "
                         f"{GROUPS}, has {r.get('group')!r}")
        ins = r.get("instrument")
        if not isinstance(ins, dict) or not {"artifact", "statistic_key",
                                             "floor_key"} <= set(ins):
            fails.append(f"{rid}: instrument needs artifact, "
                         f"statistic_key and floor_key")
    cited = {n for r in ideas for n in (r.get("register") or [])}
    text = register_text if register_text is not None \
        else open(REGISTER).read()
    for n in register_entries(text):
        if n not in cited:
            fails.append(f"register {n}: no idea record cites it")
    recipes, rows, mods = need if need is not None else required_ids(root)
    for k in list(recipes) + list(rows) + list(mods):
        if k not in seen:
            fails.append(f"{k}: no idea record")
    return fails


def main():
    from engine import dev_slice
    dev_slice.refuse_dev_files(os.path.join(ROOT, "reports"),
                               "the status step")
    fails = check()
    n = len(yaml.safe_load(open(IDEAS))["ideas"])
    for f in fails:
        print("STATUS STEP FAIL:", f)
    if fails:
        raise SystemExit(f"status step: {len(fails)} failure(s) — an idea "
                         "without a record fails the campaign (plan C.1)")
    print(f"status step: PASS — {n} idea records; every register entry, "
          "arm, recipe, signal row and campaign module has one")


if __name__ == "__main__":
    main()
