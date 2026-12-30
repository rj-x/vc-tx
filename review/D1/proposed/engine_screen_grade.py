# MEANT FOR: engine/screen_grade.py (new module). Not placed by D1.
"""SCREEN grade (Exploration Program v2.8, section 0.4 and section 12.8).

A SCREEN-grade artifact is texture: it may be printed, and INSIGHTS may
list it in a separate Screen section, but it routes nothing. No cell of
it may appear in INSIGHTS "clears" or on the WATCH page, and nothing may
cite it as evidence.

Three parts, as v2.8 names them:
  enum    GRADES — the artifact grades a file may carry; SCREEN is one.
  filter  route(entries) — splits router entries into those that may go
          on (kept) and those whose source artifact is SCREEN (screened).
  pin     assert_no_screen_routed(...) — fails when a SCREEN cell is in
          INSIGHTS section A or B or in the WATCH page's artifact.

The marker follows the DEV-grade precedent in engine/dev_slice.py: first
line `grade: SCREEN` in a text file (`# grade: SCREEN` in csv/yaml), a
top-level "grade": "SCREEN" in JSON, or a `<file>.grade` sidecar.
"""
import json
import os
import re

GRADES = ("EVIDENCE", "SCREEN", "TRIAL", "DEV")
SCREEN = "SCREEN"
GRADE_LINE = "grade: SCREEN"
KEY_PREFIX = "screen:"          # INSIGHTS keys of the separate Screen section
_SRC = re.compile(r"([A-Za-z0-9_./-]+\.(?:md|json|csv))")


def stamp(path):
    """Mark `path` SCREEN-grade. Returns how it was marked."""
    low = path.lower()
    if low.endswith(".json"):
        d = json.load(open(path))
        d = {"grade": SCREEN, **d} if isinstance(d, dict) else {"grade": SCREEN, "data": d}
        json.dump(d, open(path, "w"), indent=1, default=str)
        return "top-level key"
    if low.endswith((".md", ".txt")):
        body = open(path).read()
        if not body.startswith(GRADE_LINE):
            open(path, "w").write(
                f"{GRADE_LINE} — screen texture, not graded; routes nothing "
                f"and is never cited as evidence\n\n" + body)
        return "first line"
    if low.endswith((".csv", ".yaml", ".yml")):
        body = open(path).read()
        if not body.startswith("# " + GRADE_LINE):
            open(path, "w").write(f"# {GRADE_LINE}\n" + body)
        return "first line"
    open(path + ".grade", "w").write(GRADE_LINE + "\n")
    return "sidecar"


def carries_screen(path, head=400):
    """True iff the file (or its sidecar) carries the SCREEN grade."""
    side = path + ".grade"
    if os.path.exists(side):
        try:
            if SCREEN in open(side).read(64):
                return True
        except OSError:
            pass
    try:
        with open(path, "rb") as f:
            h = f.read(head).decode("utf-8", "ignore")
    except OSError:
        return False
    s = h.lstrip()
    return (s.startswith(GRADE_LINE) or s.startswith("# " + GRADE_LINE)
            or bool(re.match(r'\{\s*"grade":\s*"SCREEN"', s)))


def _source_path(source, roots):
    m = _SRC.match(str(source or ""))
    if not m:
        return None
    for base in roots:
        p = os.path.join(base, m.group(1))
        if os.path.exists(p):
            return p
    return None


def is_screen_entry(entry, roots):
    """A router entry is SCREEN when it says so, when its key sits in the
    Screen section's namespace, or when the artifact it names carries the
    grade. An entry whose source cannot be found is NOT waved through: it
    is reported by the pin (see assert_no_screen_routed)."""
    if entry.get("grade") == SCREEN:
        return True
    if str(entry.get("key", "")).startswith(KEY_PREFIX):
        return True
    p = _source_path(entry.get("source"), roots)
    return bool(p and carries_screen(p))


def route(entries, roots):
    """THE ROUTER FILTER. -> (kept, screened). `kept` may go on to
    INSIGHTS section A/B or the WATCH page; `screened` may only be listed
    in the separate Screen section."""
    kept, screened = [], []
    for e in entries:
        (screened if is_screen_entry(e, roots) else kept).append(e)
    return kept, screened


def assert_no_screen_routed(insights_json, watch_json, roots, who="the SCREEN pin"):
    """THE PIN. Fails when a SCREEN cell is in INSIGHTS "clears" (section
    A, key `clearing`), in its WATCH section (key `watch`), or when the
    WATCH page's own artifact carries or names the grade."""
    bad = []
    art = json.load(open(insights_json))
    for section in ("clearing", "watch"):
        for e in art.get(section, []):
            if is_screen_entry(e, roots):
                bad.append(f"insights:{section}:{e.get('key')}")
    if watch_json and os.path.exists(watch_json):
        if carries_screen(watch_json):
            bad.append("the WATCH page artifact itself carries grade SCREEN")
        txt = open(watch_json).read()
        if re.search(r'"grade":\s*"SCREEN"', txt) or '"screen:' in txt:
            bad.append("a SCREEN cell inside the WATCH page artifact")
    if bad:
        raise SystemExit(
            f"SCREEN CELL ROUTED — refused by {who}: {len(bad)} place(s). "
            f"SCREEN-grade texture routes nothing (v2.8 section 0.4). First: {bad[0]}")
    return True
