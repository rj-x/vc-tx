"""Wall-clock profile of a run (Programme Plan B-A; register 160): per
module, per leg, per book seed and per null seed, from the run's module
markers and the per-step profile lines every run writes.

    venv/bin/python tools/audit/profile_table.py <run id> [<run id> ...]

Prints markdown. Reads nothing but runs/<...>/<id>/manifest.json and
runs/<...>/<id>/_run/profile/*.jsonl.
"""
import collections
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(
    __file__))))


def find(rid):
    for sub in ("", "dev", "trial"):
        p = os.path.join(ROOT, "runs", sub, rid)
        if os.path.exists(os.path.join(p, "manifest.json")):
            return p
    raise SystemExit(f"no run {rid}")


def table(rid):
    rd = find(rid)
    m = json.load(open(os.path.join(rd, "manifest.json")))
    mods = {k: v for k, v in m["modules"].items()}
    prof = collections.defaultdict(lambda: collections.defaultdict(
        lambda: collections.defaultdict(float)))
    cnt = collections.defaultdict(lambda: collections.defaultdict(int))
    for f in glob.glob(os.path.join(rd, "_run", "profile", "*.jsonl")):
        mod = os.path.basename(f)[:-len(".jsonl")]
        for line in open(f):
            d = json.loads(line)
            prof[mod][d["dim"]][d["item"]] += d["seconds"]
            cnt[mod][d["dim"]] += 1
    total = sum(v.get("seconds") or 0 for v in mods.values())
    cached = sum(1 for v in mods.values() if v.get("cached_from"))
    L = [f"### Run `{rid}` ({m['kind']}"
         + (f", {m['trial']['label']}" if m.get("trial") else "")
         + f"; state {m['state']}; tape through "
         f"{max(m['tape_cutoff'].values())[:10]})", "",
         f"Modules: {len(mods)}; computed {len(mods) - cached}, restored "
         f"from checkpoints {cached}. Sum of module wall-clock: "
         f"**{total / 60:.1f} min** ({total / 3600:.2f} h). A dev run "
         "works its modules in parallel, so its elapsed time is shorter "
         "than this sum.", "",
         "| module | seconds | share | per leg (s) | book-seed loop (s; "
         "iterations) | null-seed loop (s; iterations) |",
         "|---|---|---|---|---|---|"]
    for mod, v in sorted(mods.items(), key=lambda kv: -(kv[1].get("seconds")
                                                        or 0)):
        s = v.get("seconds") or 0
        legs = prof[mod]["leg"]
        leg_txt = "; ".join(f"{k} {x:.0f}" for k, x in sorted(legs.items())) \
            or "—"
        b = sum(prof[mod]["book_seed"].values())
        n = sum(prof[mod]["null_seed"].values())
        L.append(f"| {mod.replace('backtest.', '')} | {s:.0f} "
                 f"| {100 * s / total if total else 0:.1f}% | {leg_txt} "
                 f"| {f'{b:.0f}; {cnt[mod]['book_seed']}' if b or cnt[mod]['book_seed'] else '—'} "
                 f"| {f'{n:.0f}; {cnt[mod]['null_seed']}' if n or cnt[mod]['null_seed'] else '—'} |")
    by_leg = collections.defaultdict(float)
    for mod in prof:
        for k, x in prof[mod]["leg"].items():
            by_leg[k] += x
    nulls = sum(sum(prof[mod]["null_seed"].values()) for mod in prof)
    books = sum(sum(prof[mod]["book_seed"].values()) for mod in prof)
    L += ["", "Totals inside timed loops (a module's leg loop may contain "
          "its seed loops, so these overlap and do not sum to the run):",
          "", "- per leg: " + ("; ".join(f"{k} {x / 60:.1f} min" for k, x in
                                         sorted(by_leg.items())) or "none"),
          f"- null-seed loops: {nulls / 60:.1f} min; book-seed loops: "
          f"{books / 60:.1f} min", ""]
    return "\n".join(L)


if __name__ == "__main__":
    print("\n".join(table(r) for r in sys.argv[1:]))
