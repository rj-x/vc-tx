"""Detached, checkpointed campaign runs (Programme Plan B-0; register 158).

  python -m backtest.run start [--force-full]   production campaign, detached
  python -m backtest.run dev [--sequential] [--wait] [--seed-graph]
                                                dev slice (config.dev_slice)
  python -m backtest.run status                 runs and their states
  python -m backtest.run parity RUN_A RUN_B     artifact parity of two runs
  python -m backtest.run adopt RUN_ID           copy a PROMOTED run's reports
                                                into this tree, for commit
  python -m backtest.run prune [--keep N]       remove old run worktrees

B-0.i — A RUN is a git worktree at runs/<id>/ (dev: runs/dev/<id>/) checked
out at the tree it runs, so every module reads and writes inside the run and
the store it sees cannot move: the TAPE CUTOFF is pinned by construction and
re-checked at the end. Production runs only from a clean, committed tree; a
dirty tree is refused. A dev run may run a dirty tree: it records
tree_hash = the tree of the working directory and is marked UNCOMMITTED.
runs/<id>/manifest.json hashes every input. CLEAN EXIT = every module exit 0
AND every pin passes; only then is reports/current (a symlink) replaced by
rename(2) to point at runs/<id>/reports. On failure the run directory stays,
with a FAILED marker naming the failing module; nothing is promoted; the run
is recorded MISSED in runs/index.jsonl. The production lock is a pid file
with a liveness check; the queue holds one pending request, which runs the
tree as it is when it actually starts.

B-0.iii — CHECKPOINTS. A module's completion marker is keyed on
hash(inputs, config, engine source tree, environment lock). A later run with
the same key copies the module's outputs from the run that computed them
("cached from run Y") instead of recomputing. ANY source change — a comment
— changes the key and invalidates every checkpoint. --force-full ignores
checkpoints; `parity` compares a forced full run against an incremental one.

B-0.ii — see engine/dev_slice.py.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "runs")
INDEX = os.path.join(RUNS, "index.jsonl")
LOCK = os.path.join(RUNS, ".lock")
QUEUE = os.path.join(RUNS, ".queue")
CURRENT = os.path.join(ROOT, "reports", "current")

# what the checkpoint key and the manifest hash, by tree path prefix
SOURCE_PREFIXES = ("engine/", "backtest/", "scripts/", "definitions/")
INPUT_PREFIXES = ("clean_finsa/", "data/macro_releases", "lockbox.json",
                  "config.yaml", "docs/parameter_registry.md",
                  "docs/VARIANTS.md", "audit/strategy_findings_and_risks.md",
                  "status/ideas.yaml", "definitions/", "constants/")
STAGE0, CLOSE, STATUS = "campaign.stage0", "campaign.close", "status.step"
PAGE = "program.status"       # the status page (plan C.2): the last step
# dev runs skip what is the home leg's by construction
DEV_SKIP = {STAGE0: "module 0 is the home leg (uk100fut) and its cash twin",
            CLOSE: "the report, dashboard and parameter registry are "
                   "production pages; the dashboard refuses DEV files",
            "backtest.forward_migration": "reads the home leg (uk100fut) "
                                          "only",
            PAGE: "the status page is a production page (it refuses DEV "
                  "files and joins production manifests only)"}
STAMP_OPEN = "<!-- run: "
# A TRIAL is a production-scale run that is never promoted (Programme Plan
# B-A, A4, A6; docs/B_A_DESIGN.md section 4): the current source on a
# frozen fixture's inputs (a FIXTURE RUN), or the current tree on a
# replaced tape (an ORACLE or ablation run). It starts through the start
# command, holds the production lock, writes under runs/trial/<id>/, and
# every file it writes carries the non-evidence grade.
TRIAL = "trial"
TRIAL_SKIP = {PAGE: "the status page joins production manifests only"}
LOCKED_KINDS = ("production", TRIAL)
# what a fixture run takes from HEAD; everything else is the fixture's
FIXTURE_SOURCE = SOURCE_PREFIXES + ("docs/ARTIFACT_GRAPH.yaml",)


# ---- small helpers --------------------------------------------------------

def _git(*args, cwd=None, env=None, check=True):
    r = subprocess.run(["git", *args], cwd=cwd or ROOT, env=env,
                       capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _alive(pid):
    try:
        os.kill(int(pid), 0)
    except (OSError, ValueError, TypeError):
        return False
    return True


def index_append(rec):
    os.makedirs(RUNS, exist_ok=True)
    with open(INDEX, "a") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")


def index_latest():
    """{run_id: latest record}, in first-seen order."""
    out = {}
    if os.path.exists(INDEX):
        for line in open(INDEX):
            if line.strip():
                r = json.loads(line)
                out[r["run_id"]] = {**out.get(r["run_id"], {}), **r}
    return out


def run_dir(run_id, kind=None):
    kind = kind or index_latest().get(run_id, {}).get("kind", "production")
    if kind in ("dev", TRIAL):
        return os.path.join(RUNS, kind, run_id)
    return os.path.join(RUNS, run_id)


# ---- tree, inputs, key ----------------------------------------------------

def tree_state():
    """(tree_hash, commit, dirty). A dirty tree is hashed through a
    temporary index, so the user's index is never touched."""
    dirty = bool(_git("status", "--porcelain"))
    head = _git("rev-parse", "HEAD")
    if not dirty:
        return _git("rev-parse", "HEAD^{tree}"), head, False
    tmp = os.path.join(RUNS, f".index.{os.getpid()}")
    os.makedirs(RUNS, exist_ok=True)
    env = {**os.environ, "GIT_INDEX_FILE": tmp}
    try:
        _git("read-tree", "HEAD", env=env)
        _git("add", "-A", env=env)
        tree = _git("write-tree", env=env)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    commit = _git("commit-tree", tree, "-p", head, "-m",
                  "UNCOMMITTED tree for a dev run (never pushed)")
    return tree, commit, True


def ls_tree(tree, cwd=None):
    """{path: blob sha} for the whole tree."""
    out = {}
    for line in _git("ls-tree", "-r", tree, cwd=cwd).splitlines():
        meta, path = line.split("\t", 1)
        out[path] = meta.split()[2]
    return out


def source_tree_hash(blobs):
    """Hash of the engine source tree: every tracked file under the
    source prefixes. A comment-only edit changes it."""
    src = sorted((p, h) for p, h in blobs.items()
                 if p.startswith(SOURCE_PREFIXES))
    return _sha(json.dumps(src))


def inputs_of(blobs):
    return {p: h for p, h in sorted(blobs.items())
            if p.startswith(INPUT_PREFIXES)}


def environment_lock():
    """Hash of the interpreter version and the installed packages."""
    fr = subprocess.run([sys.executable, "-m", "pip", "freeze"],
                        capture_output=True, text=True).stdout
    return _sha(sys.version + "\n" + fr)


def checkpoint_key(blobs, env_lock, mode):
    """hash(inputs, config, engine source tree, environment lock) + the
    run mode (a dev slice and a production run never share checkpoints)."""
    return _sha(json.dumps({
        "inputs": _sha(json.dumps(inputs_of(blobs))),
        "config": blobs.get("config.yaml"),
        "source": source_tree_hash(blobs),
        "environment": env_lock,
        "mode": mode}, sort_keys=True))


def tape_cutoff(wt):
    """max close_ts per instrument: last 1M bar's open + one minute."""
    import pandas as pd
    out = {}
    clean = os.path.join(wt, "clean_finsa")
    for f in sorted(os.listdir(clean)):
        if not f.endswith("_1min.csv"):
            continue
        with open(os.path.join(clean, f), "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 4096))
            last = fh.read().decode().strip().splitlines()[-1]
        ts = pd.Timestamp(last.split(",")[0])
        out[f[:-len("_1min.csv")]] = str(ts + pd.Timedelta(minutes=1))
    return out


def tape_cutoff_day(cutoff):
    """The UTC date of the latest 1M bar over every instrument of a
    pinned tape cutoff ({slug: close_ts}): the emission date."""
    import pandas as pd
    last = max(pd.Timestamp(v) for v in cutoff.values())
    return str((last - pd.Timedelta(minutes=1)).date())


# ---- the lock and the queue (production only) -----------------------------

def reconcile():
    """A RUNNING run whose process is gone was killed: mark it FAILED and
    MISSED. Called by every command, so a kill -9 never leaves a run
    looking alive."""
    for rid, r in index_latest().items():
        if r.get("state") == "RUNNING" and not _alive(r.get("pid")):
            mark_failed(rid, r.get("kind", "production"),
                        "killed (process gone)", module=None)
    if os.path.exists(LOCK):
        try:
            pid = json.load(open(LOCK)).get("pid")
        except (ValueError, OSError):
            pid = None
        if not _alive(pid):
            os.remove(LOCK)


def lock_holder():
    if not os.path.exists(LOCK):
        return None
    try:
        d = json.load(open(LOCK))
    except (ValueError, OSError):
        return None
    return d if _alive(d.get("pid")) else None


def mark_failed(run_id, kind, why, module=None):
    rd = run_dir(run_id, kind)
    if os.path.isdir(rd):
        marker = os.path.join(rd, "FAILED")
        if not os.path.exists(marker):
            with open(marker, "w") as f:
                json.dump({"run_id": run_id, "failed_at": _now(),
                           "failing_module": module, "why": why}, f, indent=1)
        mp = os.path.join(rd, "manifest.json")
        if os.path.exists(mp):
            m = json.load(open(mp))
            if m.get("state") != "FAILED":
                m.update(state="FAILED", failed=why, failing_module=module,
                         ended=_now())
                json.dump(m, open(mp, "w"), indent=1, sort_keys=True)
    rec = {"run_id": run_id, "kind": kind, "state": "FAILED", "why": why,
           "failing_module": module, "ended": _now()}
    if kind == "production":
        rec["emission"] = "MISSED"
    index_append(rec)


# ---- the module plan ------------------------------------------------------

def plan(kind):
    from backtest.campaign import PART_C
    steps = [STAGE0, *PART_C, STATUS, CLOSE, PAGE]
    if kind == "dev":
        return [s for s in steps if s not in DEV_SKIP]
    if kind == TRIAL:
        return [s for s in steps if s not in TRIAL_SKIP]
    return steps


def command_for(step, kind):
    py = sys.executable
    if step == STAGE0:
        return [py, "-m", "backtest.campaign", "--only", "stage0"]
    if step == CLOSE:
        return [py, "-m", "backtest.campaign", "--only", "close"]
    if step == STATUS:
        return [py, "-m", "backtest.status_step"]
    if step == PAGE:
        return [py, "-m", "backtest.program_status"]
    return [py, "-m", step]


def read_trace(path, wt):
    reads, writes = set(), set()
    if os.path.exists(path):
        for line in open(path):
            k, _, p = line.rstrip("\n").partition("\t")
            rel = os.path.relpath(p, wt)
            if rel.startswith(".."):
                continue
            (writes if k == "w" else reads).add(rel)
    return reads, writes


def strip_stamp(text):
    """Remove the run stamp a previous run appended to a markdown file."""
    i = text.rfind("\n" + STAMP_OPEN)
    if i >= 0:
        tail = text[i:].strip().split("\n")
        # the stamp line, optionally followed by the roll note
        if tail[0].endswith("-->") and all(
                not l or l.startswith("> ") for l in tail[1:]):
            return text[:i].rstrip("\n") + "\n"
    return text


def find_cache(key, kind, step, exclude):
    """The most recent run of the same kind and key that COMPUTED or
    cached `step` to completion. Returns (run_id, marker) or None."""
    for rid, r in reversed(list(index_latest().items())):
        if rid == exclude or r.get("kind") != kind or r.get("key") != key:
            continue
        mp = os.path.join(run_dir(rid, kind), "_run", "done",
                          step + ".json")
        if os.path.exists(mp):
            m = json.load(open(mp))
            if m.get("key") == key and m.get("state") == "DONE":
                return rid, m
    return None


def restore(step, src_id, marker, kind, wt):
    """Copy a checkpointed module's outputs from the run that holds them.
    Every file is verified against the hash its marker recorded."""
    src = run_dir(src_id, kind)
    # a dev run stamps its files with the grade at the end; its pristine
    # outputs are kept under _run/ckpt/ for exactly this copy
    ckpt = os.path.join(src, "_run", "ckpt")
    later = shared_writes(src, step)
    for rel, sha in marker["writes"].items():
        a = os.path.join(ckpt, rel)
        if not os.path.exists(a):
            a = os.path.join(src, rel)
        b = os.path.join(wt, rel)
        if not os.path.exists(a):
            raise RuntimeError(f"checkpoint {step}: {rel} missing in {src_id}")
        os.makedirs(os.path.dirname(b), exist_ok=True)
        if rel.endswith(".md"):
            text = strip_stamp(open(a).read())
            open(b, "w").write(text)
        else:
            shutil.copy2(a, b)
        # a file a LATER module of the source run also wrote (a shared
        # ledger) holds that module's content, not this one's
        if sha and sha_file(b) != sha and rel not in later:
            raise RuntimeError(f"checkpoint {step}: {rel} in {src_id} does "
                               f"not match its recorded hash")


def shared_writes(src, step):
    """Files written by `step` AND by another module of the run at src."""
    done = os.path.join(src, "_run", "done")
    out = set()
    for f in os.listdir(done):
        if f != step + ".json":
            out |= set(json.load(open(os.path.join(done, f)))
                       .get("writes") or {})
    return out


def run_step(step, ctx):
    """Run (or restore) one module. Returns its marker dict."""
    wt, kind, key, rid = ctx["wt"], ctx["kind"], ctx["key"], ctx["run_id"]
    done = os.path.join(wt, "_run", "done", step + ".json")
    t0 = time.time()
    hit = None if ctx["force_full"] else find_cache(key, kind, step, rid)
    if hit:
        src_id, marker = hit
        restore(step, src_id, marker, kind, wt)
        rec = {**marker, "module": step, "state": "DONE",
               "cached_from": marker.get("computed_in", src_id),
               "seconds": round(time.time() - t0, 2)}
        # the graph is re-read on every run: a checkpointed module's
        # recorded reads are checked against the CURRENT declarations
        from backtest import artifact_graph as _ag
        rec["undeclared_reads"], _ = _ag.undeclared_reads(
            step, rec.get("reads") or [], ctx["graph"], rec.get("writes"))
        json.dump(rec, open(done, "w"), indent=1, sort_keys=True)
        return rec
    trace = os.path.join(wt, "_run", "trace", step + ".txt")
    log = os.path.join(wt, "_run", "log", step + ".log")
    env = {**os.environ, **ctx["env"],
           "PYTHONPATH": os.path.join(wt, "backtest", "_trace"),
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1",
           "VC_TRACE_OUT": trace, "VC_TRACE_ROOT": wt, "VC_RUN_ID": rid,
           "VC_PROFILE_OUT": os.path.join(wt, "_run", "profile",
                                          step + ".jsonl"),
           "VC_PARTC_START": str(ctx["partc_start"])}
    with open(log, "w") as lf:
        rc = subprocess.run(command_for(step, kind), cwd=wt, env=env,
                            stdout=lf, stderr=subprocess.STDOUT).returncode
    reads, writes = read_trace(trace, wt)
    writes = {w for w in writes
              if os.path.isfile(os.path.join(wt, w))
              and not w.startswith("_run/")}
    from backtest import artifact_graph as ag
    rec = {"module": step, "key": key, "computed_in": rid,
           "exit": rc, "state": "DONE" if rc == 0 else "FAILED",
           "seconds": round(time.time() - t0, 1),
           "reads": sorted(r for r in reads if not ag.ignored(r)),
           "writes": {w: sha_file(os.path.join(wt, w))
                      for w in sorted(writes) if not ag.ignored(w)}}
    bad, why = ag.undeclared_reads(step, rec["reads"], ctx["graph"],
                                   rec["writes"])
    rec["undeclared_reads"] = bad
    if rc == 0:
        json.dump(rec, open(done, "w"), indent=1, sort_keys=True)
    return rec


# ---- the run ---------------------------------------------------------------

# Order 02 item 0.i (operator ruling 2026-12-29: the December roll is
# fixed in A8, not now): until the roll mask lands, every artifact on
# tape past the hop carries this note (Programme Plan Appendix 3 item 4).
ROLL_HOP = "2026-12-16"
ROLL_MASK_LANDED = False
ROLL_NOTE = ("ROLL CONTAMINATION NOTE (Programme Plan Appendix 3 item 4; "
             "register 159): this tape runs past the futures contract hop "
             "of 2026-12-16, which is NOT MASKED. Trades open across the "
             "hop carry the contract step in their P&L (128 trades, "
             "+12,624.1 points on the journal of 2026-12-24) and every "
             "futures-side base after the hop is on the March contract. "
             "Read every futures-side number here with that noted; the "
             "fix is on the A8 list.")


def roll_note(manifest):
    """The note, when this run's tape is past the unmasked hop."""
    if ROLL_MASK_LANDED:
        return None
    return ROLL_NOTE if tape_cutoff_day(manifest["tape_cutoff"]) \
        > ROLL_HOP else None


# the journal's two files, named once, by the journal door; the parquet
# copy is taken after the campaign has closed, at the final content
from backtest.journal_io import JOURNAL_FILES as _JOURNAL_FILES  # noqa: E402
JOURNAL_CSVS = tuple("reports/" + n for n in _JOURNAL_FILES)


def journal_to_parquet(csv_path, pq_path):
    """Order 02 item 0.h: the parquet copy of a journal file. Every
    column is kept AS TEXT, exactly as the CSV prints it, and the CSV's
    leading comment lines ride in the file metadata, so the CSV can be
    rebuilt from the parquet (parquet_to_journal). Returns the row
    count."""
    import pandas as pd
    import pyarrow as pa
    import pyarrow.parquet as pq
    comments, eol = [], "\n"
    with open(csv_path, newline="") as f:
        for line in f:
            if not line.startswith("#"):
                eol = "\r\n" if line.endswith("\r\n") else "\n"
                break
            comments.append(line)          # with its own line ending
    df = pd.read_csv(csv_path, comment=None, skiprows=len(comments),
                     dtype=str, keep_default_na=False, na_filter=False)
    t = pa.table({c: pa.array(df[c].tolist(), type=pa.string())
                  for c in df.columns})
    t = t.replace_schema_metadata(
        {"vc_comment_lines": json.dumps(comments),
         "vc_line_terminator": json.dumps(eol),
         "vc_source": os.path.basename(csv_path)})
    pq.write_table(t, pq_path, compression="zstd", compression_level=9)
    return len(df)


def parquet_to_journal(pq_path, csv_path):
    """Rebuild the journal CSV from its parquet copy."""
    import csv as _csv
    import pyarrow.parquet as pq
    t = pq.read_table(pq_path)
    meta = t.schema.metadata or {}
    comments = json.loads(meta.get(b"vc_comment_lines", b"[]"))
    cols = [t.column(i).to_pylist() for i in range(t.num_columns)]
    with open(csv_path, "w", newline="") as f:
        for c in comments:
            f.write(c)
        w = _csv.writer(f, lineterminator=json.loads(
            meta.get(b"vc_line_terminator", b'"\\n"')))
        w.writerow(t.column_names)
        w.writerows(zip(*cols))


def journal_parquets(wt):
    """Write the parquet copy of each journal file of a run; returns
    ({file: {csv_sha256, parquet, parquet_sha256, rows}}, [parquet paths])."""
    out, made = {}, []
    for rel in JOURNAL_CSVS:
        src = os.path.join(wt, rel)
        if not os.path.isfile(src):
            continue
        pq_rel = rel[:-len(".csv")] + ".parquet"
        rows = journal_to_parquet(src, os.path.join(wt, pq_rel))
        out[rel] = {"csv_sha256": sha_file(src), "parquet": pq_rel,
                    "parquet_sha256": sha_file(os.path.join(wt, pq_rel)),
                    "rows": rows}
        made.append(pq_rel)
    return out, made


def stamp_artifacts(wt, manifest, written):
    """Every artifact carries run_id, tree_hash, manifest_hash: markdown
    files as a closing comment line; every file (all formats) through
    reports/RUN_STAMP.json, which lists each artifact with its hash."""
    stamp = (f"{STAMP_OPEN}{manifest['run_id']} tree_hash: "
             f"{manifest['tree_hash']} manifest_hash: "
             f"{manifest['manifest_hash']} -->")
    note = roll_note(manifest)
    if note:
        # below the stamp line, so strip_stamp removes both
        stamp += "\n\n> " + note
    listed = {}
    for rel in sorted(written):
        p = os.path.join(wt, rel)
        if not os.path.isfile(p):
            continue
        if rel.endswith(".md"):
            text = strip_stamp(open(p).read())
            open(p, "w").write(text.rstrip("\n") + "\n\n" + stamp + "\n")
        listed[rel] = sha_file(p)
    out = os.path.join(wt, "reports", "RUN_STAMP.json")
    json.dump({**({"grade": manifest["grade"]} if manifest.get("grade")
                  else {}),
               "run_id": manifest["run_id"],
               "tree_hash": manifest["tree_hash"],
               "manifest_hash": manifest["manifest_hash"],
               "state_of_tree": manifest["tree_state"],
               **({"note": note} if note else {}),
               "artifacts": listed}, open(out, "w"), indent=1, sort_keys=True)


def promote(run_id):
    """Replace reports/current by rename(2): readers see the old run or
    the new one, never a mixture."""
    target = os.path.join("..", "runs", run_id, "reports")
    tmp = os.path.join(ROOT, "reports", ".current.tmp")
    if os.path.lexists(tmp):
        os.remove(tmp)
    os.symlink(target, tmp)
    os.replace(tmp, CURRENT)


def work(run_id, kind, opts):
    """The run itself (the detached worker)."""
    wt = run_dir(run_id, kind)
    m = json.load(open(os.path.join(wt, "manifest.json")))
    from backtest import artifact_graph as ag
    graph = ag.load(os.path.join(wt, "docs", "ARTIFACT_GRAPH.yaml"))
    env = {}
    if kind == "dev":
        from engine import dev_slice
        from engine.config import load as load_cfg
        cfg = load_cfg(os.path.join(wt, "config.yaml"))
        env = dev_slice.env_for(cfg.raw()["dev_slice"])
    # Order 02 item 0.g: the emission date is the tape cutoff this run
    # pinned at its start; every module is handed it, none reads a clock
    env["VC_TAPE_CUTOFF_DATE"] = tape_cutoff_day(m["tape_cutoff"])
    if (m.get("trial") or {}).get("emission_date"):
        # a fixture run prints the fixture's own emission date, so the
        # comparison is of content, not of dating
        env["VC_TAPE_CUTOFF_DATE"] = m["trial"]["emission_date"]
    # plan C.2 / C.4: the status page joins this run's manifest, and its
    # statistics refresh at EMISSIONS only — the weekly forced full run
    env["VC_RUN_MANIFEST"] = os.path.join(wt, "manifest.json")
    env["VC_EMISSION"] = "1" if (kind == "production"
                                 and opts.get("force_full")) else "0"
    m["emission"] = env["VC_EMISSION"] == "1"
    for d in ("done", "trace", "log", "profile"):
        os.makedirs(os.path.join(wt, "_run", d), exist_ok=True)
    ctx = {"wt": wt, "kind": kind, "key": m["checkpoint_key"],
           "run_id": run_id, "env": env, "graph": graph,
           "force_full": opts.get("force_full", False),
           "partc_start": time.time()}
    steps = plan(kind)
    records, failed = {}, None

    def finish(rec):
        records[rec["module"]] = rec
        m.setdefault("modules", {})[rec["module"]] = {
            k: rec.get(k) for k in ("state", "seconds", "exit",
                                    "cached_from", "computed_in",
                                    "undeclared_reads")}
        json.dump(m, open(os.path.join(wt, "manifest.json"), "w"),
                  indent=1, sort_keys=True)

    cores = int(env.get("VC_DEV_CORES", "1")) if kind == "dev" else 1
    if kind == "dev":
        # the journal door opens before any dev module (stage 0 is skipped)
        subprocess.run([sys.executable, "-m", "backtest.campaign", "--only",
                        "reset"], cwd=wt, check=True,
                       env={**os.environ, **env})
    if cores <= 1 or opts.get("sequential"):
        for step in steps:
            rec = run_step(step, ctx)
            finish(rec)
            if rec["state"] != "DONE":
                failed = step
                break
    else:
        deps = ag.dependencies(steps, graph)
        pending, running, done_set = list(steps), {}, set()
        with ThreadPoolExecutor(max_workers=cores) as ex:
            while (pending or running) and not failed:
                for s in [s for s in pending if deps[s] <= done_set]:
                    if len(running) >= cores:
                        break
                    running[ex.submit(run_step, s, ctx)] = s
                    pending.remove(s)
                if not running:
                    failed = pending[0]
                    break
                fin, _ = wait(list(running), return_when=FIRST_COMPLETED)
                for f in fin:
                    s = running.pop(f)
                    rec = f.result()
                    finish(rec)
                    if rec["state"] != "DONE":
                        failed = failed or s
                    else:
                        done_set.add(s)
    if kind == "dev" and not failed:
        r = subprocess.run([sys.executable, "-m", "backtest.campaign",
                            "--only", "close-dev"], cwd=wt,
                           env={**os.environ, **env}, capture_output=True,
                           text=True)
        open(os.path.join(wt, "_run", "log", "close-dev.log"),
             "w").write(r.stdout + r.stderr)
        if r.returncode:
            failed = "campaign.close-dev"
    if failed:
        mark_failed(run_id, kind, f"module {failed} did not exit 0",
                    module=failed)
        return 1
    # ---- pins ----
    pins = {}
    und = {s: r["undeclared_reads"] for s, r in records.items()
           if r.get("undeclared_reads")}
    pins["graph_check"] = {"pass": not und, "undeclared_reads": und}
    # plan rule 2(iv): no module reads a CAMPAIGN ARTIFACT (a path some
    # module of the graph declares as an output) that this run did not
    # itself write, or restore from a matching checkpoint, before the
    # read. A file no campaign module writes is a static record.
    produced = [p for e in (graph.get("modules") or {}).values()
                for p in (e.get("outputs") or [])]
    static = list(graph.get("static_records") or [])
    so_far, foreign = set(), {}
    for s in steps:
        r = records.get(s) or {}
        own = set(r.get("writes") or {})
        f = sorted(x for x in (r.get("reads") or [])
                   if x not in so_far and x not in own
                   and ag.matches(x, produced)
                   and not ag.matches(x, static))
        if f:
            foreign[s] = f
        so_far |= own
    pins["no_foreign_reads"] = {"pass": not foreign, "foreign_reads": foreign}
    moved = _git("status", "--porcelain", "--", "clean_finsa", "data",
                 "config.yaml", "lockbox.json", "definitions", cwd=wt)
    if m.get("trial"):
        # a trial's worktree differs from its commit by construction (the
        # overlaid tape or source): the pin is that it did not move
        # DURING the run
        moved = "" if _sha(moved) == m.get("tape_status_at_start") \
            else moved
    pins["tape_cutoff"] = {"pass": not moved and tape_cutoff(wt)
                           == m["tape_cutoff"], "moved": moved[:600]}
    if kind == "production":
        from engine import dev_slice
        bad = dev_slice.dev_files(os.path.join(wt, "reports"))
        pins["no_dev_files"] = {"pass": not bad, "files": bad[:5]}
    m["pins"] = pins
    written = set()
    for r in records.values():
        written |= set(r.get("writes") or {})
    m["artifacts_written"] = len(written)
    hard = [k for k, v in pins.items() if not v["pass"]]
    if opts.get("seed_graph"):
        hard = [k for k in hard if k != "graph_check"]
    if hard:
        json.dump(m, open(os.path.join(wt, "manifest.json"), "w"),
                  indent=1, sort_keys=True)
        mark_failed(run_id, kind, f"pin(s) failed: {hard}", module=None)
        return 1
    if kind in ("dev", TRIAL):
        from engine import dev_slice
        forms = {}
        for rel in sorted(written):
            p = os.path.join(wt, rel)
            if os.path.isfile(p):
                keep = os.path.join(wt, "_run", "ckpt", rel)
                os.makedirs(os.path.dirname(keep), exist_ok=True)
                shutil.copy2(p, keep)          # pristine, for checkpoints
                forms[rel] = dev_slice.stamp_file(p)
        m["dev_grade_stamped"] = len(forms)
        m["grade"] = dev_slice.GRADE
    if kind == "production":
        # Order 02 item 0.h: the journal's parquet copy, both hashes in
        # the manifest; adopt commits the parquet, never the CSV
        m["journal"], made = journal_parquets(wt)
        written |= set(made)
    stamp_artifacts(wt, m, written)
    if kind == "production" and ctx["force_full"]:
        pins["weekly_parity"] = weekly_parity(run_id, m["checkpoint_key"])
        if not pins["weekly_parity"]["pass"]:
            json.dump(m, open(os.path.join(wt, "manifest.json"), "w"),
                      indent=1, sort_keys=True)
            mark_failed(run_id, kind, "pin(s) failed: ['weekly_parity']",
                        module=None)
            return 1
    m.update(state="COMPLETE", ended=_now())
    if kind == "production":
        promote(run_id)
        m["state"] = "PROMOTED"
        m["promoted_at"] = _now()
    json.dump(m, open(os.path.join(wt, "manifest.json"), "w"), indent=1,
              sort_keys=True)
    index_append({"run_id": run_id, "kind": kind, "state": m["state"],
                  "ended": m["ended"]})
    return 0


def prepare(kind, opts):
    """Create the run: tree, worktree, manifest. Returns the run id."""
    tree, commit, dirty = tree_state()
    if kind in LOCKED_KINDS and dirty:
        raise SystemExit(
            "DIRTY TREE REFUSED: a production campaign runs a committed "
            "tree only. Commit (or stash) first:\n"
            + _git("status", "--porcelain")[:600])
    run_id = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-" + tree[:7]
    wt = run_dir(run_id, kind)
    os.makedirs(os.path.dirname(wt), exist_ok=True)
    # a dev run may also take a replaced tape (the oracle's dev stage)
    trial = dict(opts["trial"]) if kind in (TRIAL, "dev") \
        and opts.get("trial") else None
    base = commit
    if trial and trial.get("fixture"):
        fx = json.load(open(os.path.join(PARITY_DIR, trial["fixture"],
                                         "FIXTURE.json")))
        base = fx["run_commit"]
        trial.update(base_commit=base, source_commit=commit,
                     emission_date=fx.get("emission_date_printed"))
    _git("worktree", "add", "--detach", wt, base)
    blobs = ls_tree(tree)
    if trial and trial.get("fixture"):
        # the fixture's whole tree, with the SOURCE of HEAD laid over it
        old = ls_tree(base)
        for pth in old:
            if pth.startswith(FIXTURE_SOURCE) and pth not in blobs:
                os.remove(os.path.join(wt, pth))      # gone from HEAD
        _git("checkout", commit, "--",
             *sorted(k for k in blobs if k.startswith(FIXTURE_SOURCE)),
             cwd=wt)
        blobs = {**{k: v for k, v in old.items()
                    if not k.startswith(FIXTURE_SOURCE)},
                 **{k: v for k, v in blobs.items()
                    if k.startswith(FIXTURE_SOURCE)}}
    if trial and trial.get("tape_dir"):
        # the current tree on a replaced tape: every file of the given
        # directory is laid over clean_finsa/
        src = trial["tape_dir"]
        laid = {}
        for f in sorted(os.listdir(src)):
            if f.endswith(".csv"):
                dst = os.path.join(wt, "clean_finsa", f)
                shutil.copy2(os.path.join(src, f), dst)
                blobs["clean_finsa/" + f] = _git("hash-object", dst)
                laid[f] = sha_file(dst)
        trial["tape_files"] = laid
    env_lock = environment_lock()
    mode = kind
    if kind == "dev":
        import yaml
        mode = "dev:" + json.dumps(
            yaml.safe_load(open(os.path.join(wt, "config.yaml")))
            ["dev_slice"], sort_keys=True)
    if trial:
        mode = mode + "|trial:" + json.dumps(
            {k: trial.get(k) for k in ("label", "fixture", "tape_files")},
            sort_keys=True)
    inputs = inputs_of(blobs)
    manifest = {
        "run_id": run_id, "kind": kind, "state": "RUNNING",
        "started": _now(), "tree_hash": tree, "commit": commit,
        "tree_state": "UNCOMMITTED" if dirty else "committed",
        "inputs": inputs, "manifest_hash": _sha(json.dumps(inputs)),
        "source_tree_hash": source_tree_hash(blobs),
        "environment_lock": env_lock,
        "checkpoint_key": checkpoint_key(blobs, env_lock, mode),
        "tape_cutoff": tape_cutoff(wt),
        "force_full": bool(opts.get("force_full")),
        "queued_request": opts.get("queued_request"),
        "skipped": DEV_SKIP if kind == "dev" else TRIAL_SKIP
        if kind == TRIAL else {},
    }
    if trial:
        manifest["trial"] = trial
        manifest["tape_status_at_start"] = _sha(_git(
            "status", "--porcelain", "--", "clean_finsa", "data",
            "config.yaml", "lockbox.json", "definitions", cwd=wt))
    json.dump(manifest, open(os.path.join(wt, "manifest.json"), "w"),
              indent=1, sort_keys=True)
    return run_id, manifest


def supervise(run_id, kind, opts):
    """The detached parent: runs the worker, and if the worker dies for
    any reason (kill -9 included) leaves FAILED and promotes nothing."""
    args = [sys.executable, "-m", "backtest.run", "_work", run_id, kind,
            json.dumps(opts)]
    p = subprocess.Popen(args, cwd=ROOT, start_new_session=True)
    index_append({"run_id": run_id, "kind": kind, "state": "RUNNING",
                  "pid": p.pid, "supervisor": os.getpid()})

    def _term(signum, frame):
        try:
            os.killpg(p.pid, signal.SIGTERM)
        except OSError:
            pass
    signal.signal(signal.SIGTERM, _term)
    rc = p.wait()
    st = index_latest().get(run_id, {}).get("state")
    if rc != 0 and st not in ("FAILED",):
        try:
            os.killpg(p.pid, signal.SIGTERM)      # orphaned module process
        except OSError:
            pass
        mark_failed(run_id, kind, f"worker ended with status {rc} "
                    "(killed)", module=None)
    if kind in LOCKED_KINDS:
        try:
            mine = json.load(open(LOCK)).get("run_id") == run_id
        except (OSError, ValueError):
            mine = False
        if mine:
            os.remove(LOCK)
        if os.path.exists(QUEUE):
            req = json.load(open(QUEUE))
            os.remove(QUEUE)
            # the queued request runs the tree AS IT IS NOW
            launch(req.get("kind", "production"),
                   {**req.get("opts", {}), "queued_request": req},
                   _via=_VIA_START)        # queued BY the start command
    return rc


_VIA_START = object()     # handed to launch() by the start command only


def launch(kind, opts, wait_for=False, _via=None):
    # Order 02 item 0.d: a production run starts only through the start
    # command (or the one-deep queue the start command filled). The
    # direct call of 2026-12-28 is the one recorded exception.
    if kind in LOCKED_KINDS and _via is not _VIA_START:
        raise SystemExit(
            "REFUSED: a production run starts only through "
            "`python -m backtest.run start` (Order 02 item 0.d); an "
            "exception is ordered first")
    run_id, manifest = prepare(kind, opts)
    index_append({"run_id": run_id, "kind": kind, "state": "RUNNING",
                  "force_full": bool(opts.get("force_full")),
                  "started": manifest["started"],
                  "tree_hash": manifest["tree_hash"],
                  "tree_state": manifest["tree_state"],
                  "key": manifest["checkpoint_key"], "pid": os.getpid()})
    log = open(os.path.join(run_dir(run_id, kind), "run.log"), "w")
    p = subprocess.Popen([sys.executable, "-m", "backtest.run", "_supervise",
                          run_id, kind, json.dumps(opts)], cwd=ROOT,
                         stdout=log, stderr=subprocess.STDOUT,
                         start_new_session=True)
    index_append({"run_id": run_id, "kind": kind, "state": "RUNNING",
                  "pid": p.pid})
    if kind in LOCKED_KINDS:
        json.dump({"pid": p.pid, "run_id": run_id, "at": _now()},
                  open(LOCK, "w"))
    print(f"run {run_id} ({kind}, tree {manifest['tree_hash'][:9]} "
          f"{manifest['tree_state']}) started, pid {p.pid} — "
          f"{os.path.relpath(run_dir(run_id, kind), ROOT)}/")
    if wait_for:
        p.wait()
        st = index_latest()[run_id]["state"]
        print(f"run {run_id}: {st}")
        return run_id, st
    return run_id, "RUNNING"


# ---- commands ---------------------------------------------------------------

FULL_EVERY_DAYS = 7      # B-0.iii: a forced full production run weekly


def full_run_due(now=None):
    """True when no production run in the last FULL_EVERY_DAYS days was a
    forced full run that reached promotion."""
    now = now or time.time()
    for rid, r in index_latest().items():
        if r.get("kind") != "production" or r.get("state") != "PROMOTED" \
                or not r.get("force_full"):
            continue
        try:
            t = time.mktime(time.strptime(rid[:16], "%Y%m%dT%H%M%SZ"))
        except ValueError:
            continue
        if now - (t - time.timezone) < FULL_EVERY_DAYS * 86400:
            return False
    return True


def weekly_parity(run_id, key):
    """A forced full run is parity-checked against the latest promoted
    INCREMENTAL run of the same key (the incremental chain)."""
    for rid, r in reversed(list(index_latest().items())):
        if rid != run_id and r.get("kind") == "production" \
                and r.get("key") == key and r.get("state") == "PROMOTED" \
                and not r.get("force_full"):
            diffs, n, order_only, prov = parity(rid, run_id)
            return {"pass": not diffs, "against": rid, "artifacts": n,
                    "scope": "content; provenance beside, never failing",
                    "differ": diffs[:20],
                    "equal_after_canonical_sort": order_only,
                    "provenance_differs_in": len(prov),
                    "provenance": provenance_summary(prov)}
    return {"pass": True, "against": None,
            "note": "no promoted incremental run with this key to compare"}


def cmd_start(a):
    reconcile()
    kind = "production"
    if a.fixture or a.tape_dir:
        # a TRIAL: never promoted; resumes from its own checkpoints
        if not a.label:
            raise SystemExit("a trial needs --label (it names the run's "
                             "checkpoints and its report)")
        if a.fixture and a.tape_dir:
            raise SystemExit("--fixture or --tape-dir, not both")
        kind = TRIAL
        opts = {"force_full": a.force_full,
                "trial": {"label": a.label, "fixture": a.fixture,
                          "tape_dir": os.path.abspath(a.tape_dir)
                          if a.tape_dir else None}}
    else:
        opts = {"force_full": a.force_full or full_run_due()}
        if opts["force_full"] and not a.force_full:
            print(f"no forced full production run promoted in the last "
                  f"{FULL_EVERY_DAYS} days: this run is a FORCED FULL run")
    tree, commit, dirty = tree_state()
    if dirty:
        raise SystemExit(
            "DIRTY TREE REFUSED: a production campaign runs a committed "
            "tree only. Commit (or stash) first:\n"
            + _git("status", "--porcelain")[:600])
    held = lock_holder()
    if held:
        if os.path.exists(QUEUE):
            raise SystemExit(f"LOCKED by run {held['run_id']} and the queue "
                             "already holds one request: refused")
        json.dump({"requested_at": _now(), "opts": opts, "kind": kind},
                  open(QUEUE, "w"))
        print(f"LOCKED by run {held['run_id']}: request QUEUED (one deep); "
              "it will run the tree as it is when it starts")
        return
    launch(kind, opts, wait_for=a.wait, _via=_VIA_START)


def cmd_dev(a):
    reconcile()
    opts = {"force_full": a.force_full, "sequential": a.sequential,
            "seed_graph": a.seed_graph}
    if a.tape_dir:
        if not a.label:
            raise SystemExit("--tape-dir needs --label")
        opts["trial"] = {"label": a.label, "fixture": None,
                         "tape_dir": os.path.abspath(a.tape_dir)}
    launch("dev", opts, wait_for=a.wait)


def cmd_status(a):
    reconcile()
    cur = os.readlink(CURRENT) if os.path.islink(CURRENT) else None
    print(f"reports/current -> {cur}")
    h = lock_holder()
    print(f"production lock: {h['run_id'] if h else 'free'}; queue: "
          f"{'one request pending' if os.path.exists(QUEUE) else 'empty'}")
    for rid, r in index_latest().items():
        extra = ""
        if r.get("emission"):
            extra += f"  emission {r['emission']}"
        if r.get("failing_module"):
            extra += f"  failing module {r['failing_module']}"
        print(f"  {rid}  {r.get('kind', '?'):<10} {r.get('state', '?'):<9} "
              f"tree {str(r.get('tree_hash'))[:9]} "
              f"{r.get('tree_state', '')}{extra}")


def canonical(obj):
    """Canonical form for parity (plan rule 4: fields identical AFTER
    CANONICAL SORT): dict keys sorted; a list sorted by its members'
    canonical text. Order that only reflects set or hash iteration is
    not a difference; a changed value is."""
    if isinstance(obj, dict):
        return {k: canonical(obj[k]) for k in sorted(obj, key=str)}
    if isinstance(obj, list):
        return sorted((canonical(x) for x in obj),
                      key=lambda x: json.dumps(x, sort_keys=True,
                                               default=str))
    return obj


# ---- parity: CONTENT, with provenance beside it --------------------------
# Operator ruling 2026-12-29 (Order 02 item 0.f; Programme Plan Appendix 4):
# PARITY COMPARES CONTENT. Provenance fields — the commit an artifact
# prints, a run id, a generated-at time, the emission date — are taken
# out before the comparison, compared separately and REPORTED BESIDE the
# result; they never fail it. What counts as provenance is this table and
# nothing else:
#   every artifact     the commit of the run (and of the runs its
#                      checkpoints were computed in), at any printed
#                      length >= 7; any run id
#   reports/DASHBOARD.md            its "page generated ... UTC" time
#   reports/lab/journal_reads.json  the "at" time of each journal read
#   the INSIGHTS trio (INSIGHTS.md, insights.json, insights_ledger.jsonl)
#                      the emission date, and the ages counted from it
#                      (age_weeks, age_days; the age columns of the page)
RUN_ID_RE = re.compile(r"20\d{6}T\d{6}Z-[0-9a-f]{7}")
GENERATED_RE = re.compile(r"page generated \d{4}-\d\d-\d\d \d\d:\d\d UTC")
READ_AT_RE = re.compile(r'"at": "[^"]*"')
AGE_JSON_RE = re.compile(r'"(age_weeks|age_days)": -?\d+')
AGE_MD_LAST_RE = re.compile(r"\| -?\d+ \|$", re.M)
AGE_MD_PAIR_RE = re.compile(r"\| (\d+) / -?\d+ \|")
INSIGHTS_TRIO = ("reports/INSIGHTS.md", "reports/scoreboard/insights.json",
                 "reports/lab/insights_ledger.jsonl")


def split_provenance(text, rel, commits=(), emission=None):
    """(content text, {provenance field: sorted distinct values})."""
    prov = {}

    def take(field, rx, repl):
        nonlocal text
        def _f(m):
            prov.setdefault(field, set()).add(m.group(0))
            return m.expand(repl) if "\\" in repl else repl
        text = rx.sub(_f, text)
    cs = sorted({c[:7] for c in commits if c})
    if cs:
        take("commit", re.compile(
            r"(?<![0-9a-f])(?:" + "|".join(cs) + r")[0-9a-f]{0,33}"
            r"(?![0-9a-f])"), "<commit>")
    take("run id", RUN_ID_RE, "<run>")
    if rel == "reports/DASHBOARD.md":
        take("generated-at", GENERATED_RE, "page generated <at>")
    if rel.endswith("journal_reads.json"):
        take("generated-at", READ_AT_RE, '"at": "<at>"')
    if rel in INSIGHTS_TRIO and emission:
        take("emission date", re.compile(re.escape(emission)), "<emission>")
        take("ages from the emission date", AGE_JSON_RE, r'"\1": 0')
        if rel.endswith(".md"):
            take("ages from the emission date", AGE_MD_LAST_RE, "| <age> |")
            take("ages from the emission date", AGE_MD_PAIR_RE,
                 r"| \1 / <age> |")
    return text, {k: sorted(v) for k, v in prov.items()}


def artifact_digest(path, rel, commits=(), emission=None):
    """(content digest, provenance) of one artifact. Content: markdown
    without the run stamp; JSON and JSON-lines in canonical form; CSV as
    sorted lines; anything else as bytes — each with its provenance
    fields taken out first."""
    try:
        if rel.endswith((".md", ".json", ".jsonl", ".csv")):
            text = open(path).read()
            grade = None
            if rel.endswith(".md"):
                text = strip_stamp(text)
                # the grade line of a dev or trial run is the run's grade,
                # not the artifact's content: reported beside
                if text.startswith("grade: "):
                    grade, _, text = text.partition("\n")
                    text = text.lstrip("\n")
                # a page read before its stamp (a checkpoint copy) and one
                # read after it must end alike
                text = text.rstrip("\n") + "\n"
            text, prov = split_provenance(text, rel, commits, emission)
            if grade:
                prov = {**prov, "grade": [grade.split(" — ")[0]]}
            if rel.endswith(".md"):
                return _sha(text), prov
            if rel.endswith(".json"):
                return _sha(json.dumps(canonical(json.loads(text)),
                                       sort_keys=True, default=str)), prov
            if rel.endswith(".jsonl"):
                return _sha("\n".join(sorted(
                    json.dumps(canonical(json.loads(l)), sort_keys=True,
                               default=str)
                    for l in text.splitlines() if l.strip()))), prov
            return _sha("\n".join(sorted(text.splitlines()))), prov
    except (ValueError, UnicodeDecodeError):
        pass
    return sha_file(path), {}


def run_commits(rid):
    """The commits a run's artifacts may print: its own, and those of the
    runs its checkpoints were computed in."""
    rd, out = run_dir(rid), set()

    def _commit(r):
        try:
            return json.load(open(os.path.join(
                run_dir(r), "manifest.json"))).get("commit")
        except (OSError, ValueError):
            return None
    out.add(_commit(rid))
    done = os.path.join(rd, "_run", "done")
    if os.path.isdir(done):
        for f in os.listdir(done):
            try:
                src = json.load(open(os.path.join(done, f))) \
                    .get("computed_in")
            except (OSError, ValueError):
                continue
            if src and src != rid:
                out.add(_commit(src))
    return {c for c in out if c}


def run_emission(rid):
    """The emission date a run's INSIGHTS carries, if it emitted one."""
    for base in (os.path.join("_run", "ckpt"), ""):
        p = os.path.join(run_dir(rid), base, "reports", "scoreboard",
                         "insights.json")
        if os.path.exists(p):
            try:
                return json.load(open(p)).get("date")
            except ValueError:
                return None
    return None


def artifacts_of(rid, commits=None):
    """{artifact: (content digest, byte digest, provenance)} for a
    finished run. A dev run is read from its pristine checkpoint copies
    (before the grade stamp)."""
    rd = run_dir(rid)
    st = json.load(open(os.path.join(rd, "reports", "RUN_STAMP.json")))
    commits = run_commits(rid) if commits is None else commits
    emission = run_emission(rid)
    out = {}
    for rel in st["artifacts"]:
        p = os.path.join(rd, "_run", "ckpt", rel)
        if not os.path.exists(p):
            p = os.path.join(rd, rel)
        raw = _sha(strip_stamp(open(p).read())) if rel.endswith(".md") \
            else sha_file(p)
        dig, prov = artifact_digest(p, rel, commits, emission)
        out[rel] = (dig, raw, prov)
    return out


def parity(a_id, b_id, ignore=()):
    """Content parity of two runs. Returns (content differences, number
    of artifacts, artifacts equal only after canonical sort, provenance
    differences {artifact: {field: (values in a, values in b)}}).
    Provenance differences never fail the comparison."""
    commits = run_commits(a_id) | run_commits(b_id)
    A, B = artifacts_of(a_id, commits), artifacts_of(b_id, commits)
    diffs, order_only, prov = [], [], {}
    for rel in sorted(set(A) | set(B)):
        if any(rel.startswith(i) for i in ignore):
            continue
        if rel not in A or rel not in B:
            diffs.append((rel, "only in " + (a_id if rel in A else b_id)))
            continue
        pa, pb = A[rel][2], B[rel][2]
        d = {f: (pa.get(f, []), pb.get(f, []))
             for f in sorted(set(pa) | set(pb)) if pa.get(f) != pb.get(f)}
        if d:
            prov[rel] = d
        if A[rel][0] != B[rel][0]:
            diffs.append((rel, "content differs"))
        elif A[rel][1] != B[rel][1] and not d:
            order_only.append(rel)
    return diffs, len(set(A) | set(B)), order_only, prov


def provenance_summary(prov):
    """Lines for a report: per provenance field, how many artifacts
    differ in it and one example."""
    by = {}
    for rel, d in prov.items():
        for f, (va, vb) in d.items():
            by.setdefault(f, []).append((rel, va, vb))
    out = []
    for f, rows in sorted(by.items()):
        rel, va, vb = rows[0]
        ex = (f"{va[0] if va else '-'} | {vb[0] if vb else '-'}"
              if f != "ages from the emission date"
              else f"{len(va)} | {len(vb)} distinct age cells")
        out.append(f"  PROVENANCE {f}: {len(rows)} artifact(s) differ "
                   f"(e.g. {rel}: {ex})")
    return out


def cmd_parity(a):
    diffs, n, order_only, prov = parity(a.run_a, a.run_b)
    for rel, why in diffs:
        print(f"  DIFF {rel}: {why}")
    for rel in order_only:
        print(f"  same after canonical sort, bytes differ: {rel}")
    print(f"content parity {a.run_a} vs {a.run_b}: {n} artifacts, "
          f"{len(diffs)} differ — {'FAIL' if diffs else 'PASS'}"
          + (f" ({len(order_only)} equal only after canonical sort)"
             if order_only else ""))
    print(f"provenance, reported beside the result, never failing it: "
          f"{len(prov)} artifact(s) differ in a provenance field")
    for line in provenance_summary(prov):
        print(line)
    sys.exit(1 if diffs else 0)


def cmd_adopt(a):
    """Copy a PROMOTED run's artifacts into this tree (and its manifest
    to reports/run_manifests/) and COMMIT them. The journal is committed
    as its parquet copy (Order 02 item 0.h): the journal CSVs are copied
    for local readers and stay untracked (.gitignore)."""
    r = index_latest().get(a.run_id, {})
    if r.get("state") != "PROMOTED":
        raise SystemExit(f"run {a.run_id} is {r.get('state')}, not PROMOTED: "
                         "nothing is adopted from it")
    rd = run_dir(a.run_id)
    st = json.load(open(os.path.join(rd, "reports", "RUN_STAMP.json")))
    man = json.load(open(os.path.join(rd, "manifest.json")))
    n, tracked = 0, []
    for rel in list(st["artifacts"]) + ["reports/RUN_STAMP.json"]:
        src, dst = os.path.join(rd, rel), os.path.join(ROOT, rel)
        if os.path.isfile(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if rel.endswith(".md") and not rel.startswith("reports/"):
                # a generated doc outside reports/ is a campaign INPUT
                # (checkpoint key) and is pinned to its generator's exact
                # output: it is adopted without the run stamp
                open(dst, "w").write(strip_stamp(open(src).read()))
            else:
                shutil.copy2(src, dst)
            n += 1
            if rel not in JOURNAL_CSVS:
                tracked.append(rel)
    md = os.path.join(ROOT, "reports", "run_manifests")
    os.makedirs(md, exist_ok=True)
    mrel = os.path.join("reports", "run_manifests", a.run_id + ".json")
    shutil.copy2(os.path.join(rd, "manifest.json"), os.path.join(ROOT, mrel))
    tracked.append(mrel)
    print(f"adopted {n} artifacts from run {a.run_id}; manifest -> {mrel}")
    for rel, j in sorted((man.get("journal") or {}).items()):
        print(f"  journal {rel}: {j['rows']:,} rows, csv sha256 "
              f"{j['csv_sha256'][:12]} (local, untracked), parquet "
              f"{j['parquet']} sha256 {j['parquet_sha256'][:12]}")
    if a.no_commit:
        return
    _git("add", "--", *tracked)
    msg = (f"Adopt run {a.run_id}: {n} artifacts, tape through "
           f"{tape_cutoff_day(man['tape_cutoff'])}; journal as parquet")
    if a.trailer:
        msg += "\n\n" + a.trailer
    if _git("diff", "--cached", "--name-only", "--", *tracked):
        _git("commit", "-q", "-m", msg, "--", *tracked)
        print("committed: " + _git("log", "--oneline", "-1")[:100])
    else:
        print("nothing to commit: the tree already holds this run")


def cmd_restore_journal(a):
    """Rebuild the local journal CSVs from the committed parquet copies
    (a fresh clone has no CSV), verified against the hash the adopted
    run's manifest recorded."""
    st = json.load(open(os.path.join(ROOT, "reports", "RUN_STAMP.json")))
    man = json.load(open(os.path.join(ROOT, "reports", "run_manifests",
                                      st["run_id"] + ".json")))
    for rel, j in sorted(man["journal"].items()):
        dst = os.path.join(ROOT, rel)
        parquet_to_journal(os.path.join(ROOT, j["parquet"]), dst)
        ok = sha_file(dst) == j["csv_sha256"]
        print(f"{rel}: rebuilt from {j['parquet']} — "
              f"{'matches' if ok else 'DOES NOT MATCH'} the manifest's "
              f"csv sha256 ({st['run_id']})")
        if not ok:
            raise SystemExit(1)


# ---- parity fixtures (Programme Plan rule 4, B-A) -------------------------
PARITY_DIR = os.path.join(ROOT, "tests", "parity")


def cmd_freeze(a):
    """Freeze a PROMOTED run as a parity fixture under tests/parity/<name>/:
    tape snapshot hash, commit, and per artifact its byte hash, its content
    digest (provenance taken out) and its provenance values. The bytes
    themselves stay in git at --artifacts-commit (the commit that adopted
    the run), named by blob id."""
    r = index_latest().get(a.run_id, {})
    if r.get("state") != "PROMOTED":
        raise SystemExit(f"run {a.run_id} is {r.get('state')}, not PROMOTED")
    out = os.path.join(PARITY_DIR, a.name)
    if os.path.exists(os.path.join(out, "FIXTURE.json")) and not a.force:
        raise SystemExit(f"fixture {a.name} exists: a frozen fixture is "
                         "not re-frozen")
    rd = run_dir(a.run_id)
    man = json.load(open(os.path.join(rd, "manifest.json")))
    commits = run_commits(a.run_id)
    arts = artifacts_of(a.run_id, commits)
    held = ls_tree(a.artifacts_commit) if a.artifacts_commit else {}
    listed, missing = {}, []
    for rel, (content, _raw, prov) in sorted(arts.items()):
        p = os.path.join(rd, rel)
        blob = _git("hash-object", p)
        rec = {"sha256": sha_file(p), "content": content,
               "git_blob": blob, "provenance": prov}
        if held:
            if held.get(rel) == blob:
                rec["bytes_at"] = a.artifacts_commit
            elif rel in held:
                rec["bytes_at"] = a.artifacts_commit
                rec["adopted_blob"] = held[rel]      # adopted unstamped
            else:
                missing.append(rel)
        listed[rel] = rec
    computed = sorted({json.load(open(os.path.join(rd, "_run", "done", f)))
                       .get("computed_in") or a.run_id
                       for f in os.listdir(os.path.join(rd, "_run", "done"))})
    tape = {p: h for p, h in man["inputs"].items()
            if p.startswith("clean_finsa/")}
    fx = {"name": a.name, "frozen_on": a.date, "run_id": a.run_id,
          "run_commit": man["commit"], "tree_hash": man["tree_hash"],
          "computed_in": {c: json.load(open(os.path.join(
              run_dir(c), "manifest.json")))["commit"] for c in computed},
          "source_tree_hash": man["source_tree_hash"],
          "environment_lock": man["environment_lock"],
          "checkpoint_key": man["checkpoint_key"],
          "manifest_hash": man["manifest_hash"],
          "tape": {"snapshot_hash": _sha(json.dumps(sorted(tape.items()))),
                   "files": len(tape), "cutoff": man["tape_cutoff"],
                   "cutoff_date": tape_cutoff_day(man["tape_cutoff"])},
          "emission_date_printed": run_emission(a.run_id),
          "artifacts_commit": a.artifacts_commit,
          "artifacts_not_in_that_commit": missing,
          "scope": "content parity; provenance beside (register 160)",
          "artifacts": listed}
    os.makedirs(out, exist_ok=True)
    json.dump(fx, open(os.path.join(out, "FIXTURE.json"), "w"), indent=1,
              sort_keys=True)
    shutil.copy2(os.path.join(rd, "manifest.json"),
                 os.path.join(out, "run_manifest.json"))
    print(f"fixture {a.name}: run {a.run_id}, {len(listed)} artifacts, "
          f"tape snapshot {fx['tape']['snapshot_hash'][:12]} through "
          f"{fx['tape']['cutoff_date']}, commit {man['commit'][:9]} -> "
          f"{os.path.relpath(out, ROOT)}/"
          + (f"; NOT in {a.artifacts_commit}: {missing}" if missing else ""))


def fixture_parity(name, run_id):
    """A run against a frozen fixture, on content. Returns (differences,
    n, provenance differences, per-artifact class) — class from the
    fixture's RANDOMISED.json when it exists (B-A's RNG re-base)."""
    fx = json.load(open(os.path.join(PARITY_DIR, name, "FIXTURE.json")))
    commits = run_commits(run_id) | {fx["run_commit"]} \
        | set(fx["computed_in"].values())
    R = artifacts_of(run_id, commits)
    rp = os.path.join(PARITY_DIR, name, "RANDOMISED.json")
    randomised = set(json.load(open(rp))["artifacts"]) \
        if os.path.exists(rp) else set()
    diffs, prov = [], {}
    for rel in sorted(set(R) | set(fx["artifacts"])):
        cls = "randomised" if rel in randomised else "deterministic"
        if rel not in R or rel not in fx["artifacts"]:
            diffs.append((rel, "only in " + (run_id if rel in R else name),
                          cls))
            continue
        f = fx["artifacts"][rel]
        pa, pb = f["provenance"], R[rel][2]
        d = {k: (pa.get(k, []), pb.get(k, []))
             for k in sorted(set(pa) | set(pb)) if pa.get(k) != pb.get(k)}
        if d:
            prov[rel] = d
        if f["content"] != R[rel][0]:
            diffs.append((rel, "content differs", cls))
    return diffs, len(set(R) | set(fx["artifacts"])), prov


def cmd_parity_fixture(a):
    diffs, n, prov = fixture_parity(a.name, a.run_id)
    det = [d for d in diffs if d[2] == "deterministic"]
    rnd = [d for d in diffs if d[2] == "randomised"]
    for rel, why, cls in diffs:
        print(f"  DIFF [{cls}] {rel}: {why}")
    print(f"content parity {a.run_id} vs fixture {a.name}: {n} artifacts; "
          f"deterministic differing {len(det)} — "
          f"{'FAIL' if det else 'PASS'}; randomised differing {len(rnd)} "
          "(a declared re-base's delta, reported, not failed)")
    print(f"provenance beside: {len(prov)} artifact(s) differ in a "
          "provenance field")
    for line in provenance_summary(prov):
        print(line)
    sys.exit(1 if det else 0)


def cmd_prune(a):
    reconcile()
    cur = os.readlink(CURRENT) if os.path.islink(CURRENT) else ""
    runs = list(index_latest().items())
    keep = {rid for rid, r in runs[-a.keep:]}
    for rid, r in runs:
        rd = run_dir(rid, r.get("kind"))
        if rid in keep or rid in cur or r.get("state") == "RUNNING" \
                or not os.path.isdir(rd):
            continue
        _git("worktree", "remove", "--force", rd, check=False)
        print(f"pruned {rid}")
    _git("worktree", "prune", check=False)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("start")
    p.add_argument("--force-full", action="store_true")
    p.add_argument("--wait", action="store_true")
    p.add_argument("--fixture", default=None,
                   help="TRIAL: the current source on this parity "
                        "fixture's inputs (never promoted)")
    p.add_argument("--tape-dir", default=None,
                   help="TRIAL: the current tree with this directory's "
                        "CSVs laid over clean_finsa/ (never promoted)")
    p.add_argument("--label", default=None, help="the trial's name")
    p.set_defaults(f=cmd_start)
    p = sub.add_parser("dev")
    p.add_argument("--force-full", action="store_true")
    p.add_argument("--sequential", action="store_true")
    p.add_argument("--tape-dir", default=None,
                   help="lay this directory's CSVs over clean_finsa/ "
                        "(the oracle's dev stage)")
    p.add_argument("--label", default=None)
    p.add_argument("--seed-graph", action="store_true",
                   help="do not fail the run on an undeclared read "
                        "(used once, to write the graph's first entries)")
    p.add_argument("--wait", action="store_true")
    p.set_defaults(f=cmd_dev)
    sub.add_parser("status").set_defaults(f=cmd_status)
    p = sub.add_parser("parity")
    p.add_argument("run_a")
    p.add_argument("run_b")
    p.set_defaults(f=cmd_parity)
    p = sub.add_parser("adopt")
    p.add_argument("run_id")
    p.add_argument("--no-commit", action="store_true")
    p.add_argument("--trailer", default="",
                   help="text appended to the commit message")
    p.set_defaults(f=cmd_adopt)
    sub.add_parser("restore-journal").set_defaults(f=cmd_restore_journal)
    p = sub.add_parser("freeze")
    p.add_argument("name")
    p.add_argument("run_id")
    p.add_argument("--artifacts-commit", default=None)
    p.add_argument("--date", required=True, help="the freeze date")
    p.add_argument("--force", action="store_true")
    p.set_defaults(f=cmd_freeze)
    p = sub.add_parser("parity-fixture")
    p.add_argument("name")
    p.add_argument("run_id")
    p.set_defaults(f=cmd_parity_fixture)
    p = sub.add_parser("prune")
    p.add_argument("--keep", type=int, default=3)
    p.set_defaults(f=cmd_prune)
    for internal in ("_supervise", "_work"):
        p = sub.add_parser(internal)
        p.add_argument("run_id")
        p.add_argument("kind")
        p.add_argument("opts")
    a = ap.parse_args(argv)
    if a.cmd == "_supervise":
        sys.exit(supervise(a.run_id, a.kind, json.loads(a.opts)))
    if a.cmd == "_work":
        sys.exit(work(a.run_id, a.kind, json.loads(a.opts)))
    a.f(a)


if __name__ == "__main__":
    main()
