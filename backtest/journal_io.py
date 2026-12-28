"""One door to the journal (register 154; operator ruling 2026-12-22).

Every reader of reports/trades.csv or reports/trades_enriched.csv opens
it through open_journal(), which records the SHA-256 of the file as
read. The campaign clears the record when Part C starts and, when it
ends, asserts that every reader saw the file's FINAL content — so a
module that runs before the trade layer rewrites the journal (the
register-151 campaign-order lag: five artifacts read the previous
campaign's journal for months) fails the run instead of emitting
quietly."""

import hashlib
import json
import os
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
READS = os.path.join(ROOT, "reports", "lab", "journal_reads.json")
JOURNAL_FILES = ("trades.csv", "trades_enriched.csv")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load(reads_path):
    try:
        with open(reads_path) as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return {}


def _entry():
    """The module this process was started as (python -m backtest.x)."""
    import sys
    spec = getattr(sys.modules.get("__main__"), "__spec__", None)
    if spec is not None and spec.name:
        return spec.name.split(".")[-1]
    return os.path.splitext(os.path.basename(sys.argv[0] or "?"))[0]


def record(path, reader, reads_path=None):
    """Record that `reader` read `path` at its current content."""
    if reads_path is None and os.path.abspath(path) not in {
            os.path.join(ROOT, "reports", n) for n in JOURNAL_FILES}:
        # register 156: a file that merely shares the journal's name (a
        # test's temporary trades.csv) is not the journal — recording it
        # at the real door printed a stale read that never happened
        return
    reads_path = reads_path or READS
    reader = os.path.splitext(os.path.basename(reader))[0]
    # keyed on the RUNNING module as well as the file that opened the
    # journal: vol_floor reads through vol_regime's function, and its
    # read must not overwrite (or be hidden by) vol_regime's own
    # read-modify-replace under an exclusive lock: a dev run executes
    # readers in parallel (Programme Plan B-0.ii) and an unlocked update
    # would lose a reader's record
    import fcntl
    with open(reads_path + ".lock", "w") as _lk:
        fcntl.flock(_lk, fcntl.LOCK_EX)
        d = _load(reads_path)
        d[f"{_entry()}:{reader}|{os.path.basename(path)}"] = {
            "sha256": sha256_of(path),
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        tmp = reads_path + f".{os.getpid()}.tmp"
        with open(tmp, "w") as f:
            json.dump(d, f, indent=1, sort_keys=True)
        os.replace(tmp, reads_path)


def open_journal(path, reader, reads_path=None):
    """open(path) for reading, recording the content hash read."""
    record(path, reader, reads_path)
    return open(path)


def reset(reads_path=None):
    reads_path = reads_path or READS
    if os.path.exists(reads_path):
        os.remove(reads_path)


def stale_readers(reads_path=None, root=None):
    """[(reader, file, hash read, final hash)] for every recorded read
    that did not see the file's current content."""
    base = os.path.join(root or ROOT, "reports")
    final, out = {}, []
    for key, rec in sorted(_load(reads_path or READS).items()):
        reader, name = key.split("|")
        if name not in final:
            final[name] = sha256_of(os.path.join(base, name))
        if rec["sha256"] != final[name]:
            out.append((reader, name, rec["sha256"][:12], final[name][:12]))
    return out


def assert_all_current(reads_path=None, root=None):
    """The campaign's closing assertion. Returns (n readers, {file:
    final hash}) or raises SystemExit naming every stale reader."""
    reads = _load(reads_path or READS)
    stale = stale_readers(reads_path, root)
    if stale:
        raise SystemExit(
            "STALE JOURNAL READ (register 154): "
            + "; ".join(f"{r} read {n} at {a}, final is {b}"
                        for r, n, a, b in stale)
            + " — a journal reader ran before the journal's writer.")
    base = os.path.join(root or ROOT, "reports")
    return len(reads), {n: sha256_of(os.path.join(base, n))[:12]
                        for n in sorted({k.split("|")[1] for k in reads})}
