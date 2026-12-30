"""Dev slice (Programme Plan B-0.ii; register 158).

A dev run is a SMALL campaign for fast iteration: one leg, a short scored
span, a few seeds. It is never evidence. `backtest/run.py dev` switches it
on by environment; with the environment unset every function here is the
identity and production is untouched.

  VC_DEV_SLICE=1            the switch
  VC_DEV_LEG                the one leg (config dev_slice.leg)
  VC_DEV_SCORED_FROM / _TO  scored span, UTC dates, inclusive
  VC_DEV_BOOK_SEEDS         how many B-RANDOM seeds, first-N in registered order
  VC_DEV_NULL_SEEDS         how many null seeds, first-N in registered order
  VC_PERIOD_FROM / _TO      the tape window (the loader's own choke point)

WHAT "SCORED" MEANS HERE. Every reader that honours the sealed mask
(engine.store_loader.is_sealed / sealed_mask) drops rows and bars outside
the scored span, because on a dev run that mask also returns True outside
it. The lockbox (Aug 4-14) is masked exactly as in production: nothing
here touches in_lockbox_span.

GRADE. Every file a dev run writes is stamped `grade: DEV`; the register,
INSIGHTS, the status step and the dashboard refuse any file carrying it
(refuse_dev_files).
"""

import json
import os

GRADE = "DEV"
GRADE_LINE = "grade: DEV"
_JSON_MARK = '"grade": "DEV"'


def active():
    return os.environ.get("VC_DEV_SLICE") == "1"


# ---- the profile (Programme Plan B-A) --------------------------------------
# Every module's leg loop and seed loop iterates a sequence that came
# through legs() / book_seeds() / null_seeds(). When a run sets
# VC_PROFILE_OUT, those sequences time their own iteration — wall-clock
# per leg, per book seed, per null seed — and append one JSON line per
# item to that file. Iteration order and values are untouched; with the
# variable unset the plain sequence is returned, as before.

def _profile_out():
    return os.environ.get("VC_PROFILE_OUT")


def _timed_iter(items, dim):
    import time
    out = _profile_out()
    for x in items:
        t0 = time.perf_counter()
        try:
            yield x
        finally:
            try:
                with open(out, "a") as f:
                    f.write(json.dumps({"dim": dim, "item": str(x),
                                        "seconds": round(
                                            time.perf_counter() - t0, 4),
                                        "pid": os.getpid()}) + "\n")
            except OSError:
                pass


class _TimedList(list):
    _dim = "leg"

    def __iter__(self):
        return _timed_iter(list.__iter__(self), self._dim)


class _TimedTuple(tuple):
    _dim = "leg"

    def __iter__(self):
        return _timed_iter(tuple.__iter__(self), self._dim)


def _timed(seq, dim):
    if not _profile_out() or not isinstance(seq, (list, tuple)):
        return seq
    cls = _TimedTuple if isinstance(seq, tuple) else _TimedList
    out = cls(seq)
    out._dim = dim
    return out


def legs(seq):
    """The leg list a module iterates: all of them in production; the one
    dev leg (if the module has it) on a dev run."""
    if not active():
        return _timed(seq, "leg")
    leg = os.environ["VC_DEV_LEG"]
    kept = [x for x in seq if x == leg]
    return _timed(type(seq)(kept) if isinstance(seq, (list, tuple))
                  else kept, "leg")


def _first(seq, env):
    if not active():
        return seq
    n = int(os.environ[env])
    return type(seq)(list(seq)[:n])


def book_seeds(seq):
    """B-RANDOM member seeds: the first N in registered order."""
    return _timed(_first(seq, "VC_DEV_BOOK_SEEDS"), "book_seed")


def null_seeds(seq):
    """Null / permutation seeds: the first N in registered order."""
    return _timed(_first(seq, "VC_DEV_NULL_SEEDS"), "null_seed")


def scored_span():
    """(from, to_exclusive) as UTC Timestamps, or None in production."""
    if not active():
        return None
    import pandas as pd
    a = pd.Timestamp(os.environ["VC_DEV_SCORED_FROM"], tz="UTC")
    b = (pd.Timestamp(os.environ["VC_DEV_SCORED_TO"], tz="UTC")
         + pd.Timedelta(days=1))
    return a, b


def env_for(cfg_dev, cores=None):
    """The environment a dev run's modules get, from config.dev_slice."""
    n = os.cpu_count() or 2
    return {
        "VC_DEV_SLICE": "1",
        "VC_DEV_LEG": cfg_dev["leg"],
        "VC_DEV_SCORED_FROM": str(cfg_dev["scored_from"]),
        "VC_DEV_SCORED_TO": str(cfg_dev["scored_to"]),
        "VC_DEV_BOOK_SEEDS": str(cfg_dev["book_seeds"]),
        "VC_DEV_NULL_SEEDS": str(cfg_dev["null_seeds"]),
        "VC_PERIOD_FROM": str(cfg_dev["tape_from"]),
        "VC_PERIOD_TO": f"{cfg_dev['scored_to']} 23:59:59",
        "VC_DEV_CORES": str(cores or max(1, n // 2)),
    }


# ---- the grade stamp and the refusal -------------------------------------

def stamp_file(path):
    """Stamp one file a dev run wrote. Returns the form used."""
    low = path.lower()
    try:
        if low.endswith(".md") or low.endswith(".txt"):
            body = open(path).read()
            if not body.startswith(GRADE_LINE):
                open(path, "w").write(
                    f"{GRADE_LINE} — dev slice output, never evidence; "
                    f"refused by the register, INSIGHTS, the status step "
                    f"and the dashboard\n\n" + body)
            return "first line"
        if low.endswith(".json"):
            d = json.load(open(path))
            if isinstance(d, dict):
                if d.get("grade") != GRADE:
                    d = {"grade": GRADE, **d}
            else:
                d = {"grade": GRADE, "data": d}
            json.dump(d, open(path, "w"), indent=1, default=str)
            return "top-level key"
        if low.endswith((".csv", ".jsonl", ".yaml", ".yml")):
            body = open(path).read()
            first = ('{"grade": "DEV"}\n' if low.endswith(".jsonl")
                     else f"# {GRADE_LINE}\n")
            if not body.startswith(first):
                open(path, "w").write(first + body)
            return "first line"
    except (UnicodeDecodeError, ValueError):
        pass
    open(path + ".grade", "w").write(GRADE_LINE + "\n")
    return "sidecar"


def carries_dev(path, head=400):
    """True iff the file (or its sidecar) carries the dev grade."""
    if os.path.exists(path + ".grade"):
        return True
    try:
        with open(path, "rb") as f:
            h = f.read(head).decode("utf-8", "ignore")
    except OSError:
        return False
    return (h.startswith(GRADE_LINE) or h.startswith("# " + GRADE_LINE)
            or h.lstrip().startswith('{"grade": "DEV"')
            or h.lstrip().startswith('{\n "grade": "DEV"'))


def dev_files(root):
    """Every file under `root` carrying the dev grade."""
    out = []
    # this is a guard scan, not a data read: the run tracer is paused so
    # the scan does not appear as the calling module's inputs
    prev = os.environ.get("VC_TRACE_PAUSE")
    os.environ["VC_TRACE_PAUSE"] = "1"
    try:
        for d, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [x for x in dirs
                       if not os.path.islink(os.path.join(d, x))]
            for f in files:
                p = os.path.join(d, f)
                if f.endswith(".grade") or carries_dev(p):
                    out.append(p)
    finally:
        if prev is None:
            os.environ.pop("VC_TRACE_PAUSE", None)
        else:
            os.environ["VC_TRACE_PAUSE"] = prev
    return sorted(out)


def refuse_dev_files(root, who):
    """THE PIN: `who` (register check, INSIGHTS, status step, dashboard)
    refuses to run while any file under `root` carries grade: DEV."""
    if active():
        return                      # a dev run reads its own dev files
    bad = dev_files(root)
    if bad:
        raise SystemExit(
            f"DEV FILE REFUSED by {who}: {len(bad)} file(s) under {root} "
            f"carry '{GRADE_LINE}' — dev slice output is never evidence "
            f"and never enters the production record. First: {bad[0]}")
