"""A4 append-invariance pin: the dev-slice campaign on three tapes.

  venv/bin/python tools/audit/a4_append.py run NAME [--cut "YYYY-MM-DD HH:MM:SS"]
      create the worktree runs/audit_a4/NAME at HEAD, physically remove
      every store row whose open stamp is after --cut (omit --cut to leave
      the store whole), and run the dev campaign's steps in plan order,
      one process at a time. Per-step exit codes and seconds go to
      review/A_fixtures/A4/append/NAME_steps.json.
  venv/bin/python tools/audit/a4_append.py remove NAME
      git worktree remove --force runs/audit_a4/NAME

The three tapes of the pin (environment IDENTICAL in all three: the
dev slice of config.yaml, scored 2026-09-01 -> 09-14, tape window
2026-07-13 -> 2026-09-14 23:59:59):

  D     --cut "2026-09-11 23:59:59"   the store ends at session D (Fri)
  D1    --cut "2026-09-14 23:59:59"   the store ends at session D+1 (Mon)
  WHOLE (no cut)                      the store as committed; only the
                                      loader's VC_PERIOD_TO limits it

D vs D1 is append-invariance. D1 vs WHOLE is the choke-point check: a
module that reads the store without going through the loader's period
limit sees bars after the dev tape's end in WHOLE and not in D1.

Nothing under the main tree is written except this pin's own fixtures.
It never calls `backtest.run start` or `dev`: the steps are run directly
so that no run lock, index or checkpoint is touched.
"""

import argparse
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, "runs", "audit_a4")
FIX = os.path.join(ROOT, "review", "A_fixtures", "A4", "append")
PY = os.path.join(ROOT, "venv", "bin", "python")


def git(*a, cwd=ROOT):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout.strip()


def cut_store(wt, cut):
    """Drop every row with open stamp > cut. Text mode: surviving rows
    are byte-identical to the committed store."""
    clean = os.path.join(wt, "clean_finsa")
    out = {}
    key = cut + "+00:00"
    for f in sorted(os.listdir(clean)):
        if not f.endswith(".csv"):
            continue
        p = os.path.join(clean, f)
        with open(p) as fh:
            lines = fh.readlines()
        keep = [lines[0]] + [l for l in lines[1:] if l[:25] <= key]
        with open(p, "w") as fh:
            fh.writelines(keep)
        out[f] = {"rows_before": len(lines) - 1, "rows_after": len(keep) - 1,
                  "last": keep[-1].split(",")[0] if len(keep) > 1 else None}
    return out


def run(name, cut):
    os.makedirs(BASE, exist_ok=True)
    os.makedirs(FIX, exist_ok=True)
    wt = os.path.join(BASE, name)
    if os.path.exists(wt):
        raise SystemExit(f"{wt} exists; remove it first")
    git("worktree", "add", "--detach", wt, "HEAD")
    rec = {"name": name, "cut": cut, "head": git("rev-parse", "HEAD"),
           "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if cut:
        rec["store_cut"] = {k: v for k, v in cut_store(wt, cut).items()
                            if k.startswith(("us30fut", "us30_"))}
    sys.path.insert(0, wt)
    from backtest import run as R                    # the worktree's own
    from engine import dev_slice
    from engine.config import load as load_cfg
    cfg = load_cfg(os.path.join(wt, "config.yaml"))
    env = dev_slice.env_for(cfg.raw()["dev_slice"])
    env.update({"VC_TAPE_CUTOFF_DATE": "2026-09-14",   # same in all three
                "VC_RUN_MANIFEST": os.path.join(wt, "manifest.json"),
                "VC_EMISSION": "0", "VC_RUN_ID": "a4-" + name,
                "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1"})
    rec["env"] = dict(env)
    full = {**os.environ, **env}
    full.pop("PYTHONPATH", None)
    logd = os.path.join(wt, "_a4_log")
    os.makedirs(logd, exist_ok=True)
    subprocess.run([PY, "-m", "backtest.campaign", "--only", "reset"],
                   cwd=wt, check=True, env=full)
    full["VC_PARTC_START"] = str(time.time())
    steps = R.plan("dev")
    rec["steps"] = {}
    for s in steps:
        t0 = time.time()
        cmd = R.command_for(s, "dev")
        cmd[0] = PY
        with open(os.path.join(logd, s + ".log"), "w") as lf:
            rc = subprocess.run(cmd, cwd=wt, env=full, stdout=lf,
                                stderr=subprocess.STDOUT).returncode
        rec["steps"][s] = {"exit": rc, "seconds": round(time.time() - t0, 1)}
        if rc:
            tail = open(os.path.join(logd, s + ".log")).read()[-1500:]
            rec["steps"][s]["log_tail"] = tail
        json.dump(rec, open(os.path.join(FIX, name + "_steps.json"), "w"),
                  indent=1)
    r = subprocess.run([PY, "-m", "backtest.campaign", "--only", "close-dev"],
                       cwd=wt, env=full, capture_output=True, text=True)
    rec["close_dev"] = {"exit": r.returncode,
                        "out": (r.stdout + r.stderr)[-600:]}
    rec["ended"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    json.dump(rec, open(os.path.join(FIX, name + "_steps.json"), "w"),
              indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "remove"))
    ap.add_argument("name")
    ap.add_argument("--cut")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.name, a.cut)
    else:
        git("worktree", "remove", "--force", os.path.join(BASE, a.name))


if __name__ == "__main__":
    main()
