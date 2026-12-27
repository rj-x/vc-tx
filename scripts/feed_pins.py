"""Feed pins (Programme Plan D0.1 and D0.3; register 158).

D0.3 SHAPE PINS on the charts-feed response. A response whose shape has
changed is not parsed, not merged and not skipped: it raises ShapeError
and the sync exits non-zero. Pinned:

  * the payload is a JSON object whose keys are exactly PAYLOAD_KEYS and
    whose "data" is a list of strings;
  * every row has exactly FIELD_COUNT comma-separated fields;
  * the first field parses as a timezone-aware UTC timestamp;
  * the other five parse as finite numbers;
  * no response holds more than PAGE_CAP rows, and a walk never shows two
    equal-length pages shorter than PAGE_CAP (that is a new, lower cap).

D0.1 COMPLETENESS PIN. Per (slug, native cash session, side): 1M rows in
the raw store against the session's expected minutes. A weekday session
short of its minutes needs a recorded per-day cause in
data/_completeness_causes.json; a shortfall with no cause fails the
sync. Printed at the end of every sync.
"""

import json
import math
import os
from datetime import datetime, timezone

import pandas as pd

from paths import ARCHIVED_CONTRACTS, DATA_DIR

# ---- D0.3 -----------------------------------------------------------------
PAYLOAD_KEYS = ("data", "last_offset")   # observed 2026-12-27
FIELD_COUNT = 6                          # time, open, high, low, close, volume
PAGE_CAP = 5000                          # rows per response, observed 2026-12-24


class ShapeError(RuntimeError):
    """The feed's response no longer has the pinned shape."""


def check_payload(payload, where=""):
    """Raise ShapeError unless the payload has the pinned shape. Returns
    the rows as lists of FIELD_COUNT strings."""
    tag = f" [{where}]" if where else ""
    if not isinstance(payload, dict):
        raise ShapeError(f"payload is {type(payload).__name__}, not an "
                         f"object{tag}")
    keys = tuple(sorted(payload))
    if keys != PAYLOAD_KEYS:
        raise ShapeError(f"payload keys {keys}, pinned {PAYLOAD_KEYS}{tag}")
    data = payload["data"]
    if not isinstance(data, list):
        raise ShapeError(f"'data' is {type(data).__name__}, not a list{tag}")
    if len(data) > PAGE_CAP:
        raise ShapeError(f"page size {len(data)} above the pinned cap "
                         f"{PAGE_CAP}{tag}")
    rows = []
    for i, line in enumerate(data):
        if not isinstance(line, str):
            raise ShapeError(f"row {i} is {type(line).__name__}, not a "
                             f"string{tag}")
        parts = line.split(",")
        if len(parts) != FIELD_COUNT:
            raise ShapeError(f"row {i} has {len(parts)} fields, pinned "
                             f"{FIELD_COUNT}: {line!r}{tag}")
        try:
            ts = pd.Timestamp(parts[0])
        except Exception:
            ts = pd.NaT
        if ts is pd.NaT or ts.tzinfo is None:
            raise ShapeError(f"row {i} timestamp does not parse as "
                             f"timezone-aware: {parts[0]!r}{tag}")
        for j, v in enumerate(parts[1:], 1):
            try:
                x = float(v)
            except ValueError:
                x = math.nan
            if not math.isfinite(x):
                raise ShapeError(f"row {i} field {j} is not a finite "
                                 f"number: {v!r}{tag}")
        rows.append(parts)
    return rows


def check_walk(page_sizes, where=""):
    """Page-size pin over one backwards walk. Two pages of the same
    length below PAGE_CAP mean the server is capping lower than pinned
    (the 2026-12-24 failure: 10,000 -> 5,000, found by accident)."""
    tag = f" [{where}]" if where else ""
    full = [n for n in page_sizes[:-1]]          # every page but the last
    for n in full:
        if n != PAGE_CAP:
            raise ShapeError(f"page size observed {n}, pinned {PAGE_CAP} "
                             f"(pages {page_sizes}){tag}")


# ---- D0.1 -----------------------------------------------------------------
CAUSES = os.path.join(DATA_DIR, "_completeness_causes.json")
PIN_DAYS = 10            # trailing weekdays the Done-when test reads
SIDES = ("mid", "bid", "ask")
# slug prefix -> market group, for causes shared by a venue's instruments
GROUPS = (("uk100", "UK"), ("ger40", "DE"), ("nas100", "US"),
          ("us30", "US"), ("us500", "US"), ("gold", "GOLD"),
          ("eurusd", "FX"))


def group_of(slug):
    for prefix, g in GROUPS:
        if slug.startswith(prefix):
            return g
    return slug


def load_causes(path=None):
    path = path or CAUSES
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return json.load(f)["causes"]


def cause_for(causes, slug, day, rows):
    """The recorded cause that accepts `rows` on (slug, day), or None.
    A record names a slug or a group, a date, and the row count it
    accepts; fewer rows than it accepts is a new shortfall."""
    for c in causes:
        if c["date"] != str(day):
            continue
        if c.get("slug", slug) != slug:
            continue
        if "group" in c and c["group"] != group_of(slug):
            continue
        if rows >= int(c["rows"]):
            return c["cause"]
    return None


def session_counts(times, slug, sessions, session_tz):
    """{local date: rows inside the native cash session}."""
    a, b = sessions[slug]
    loc = times.dt.tz_convert(session_tz.get(slug, "Europe/London"))
    lt = loc.dt.hour + loc.dt.minute / 60.0
    m = (lt >= a) & (lt < b)
    return loc[m].dt.date.value_counts().to_dict()


def completeness(slugs, load_fn, sessions, session_tz, now=None,
                 days=PIN_DAYS, causes=None, whole_store=False):
    """Rows vs expected minutes per (slug, session, side).

    Returns (records, unexplained). A session is judged once it has
    ended (its close is before `now`); the session in progress is
    listed, never failed. `days` trailing weekdays are judged unless
    whole_store."""
    now = pd.Timestamp(now or datetime.now(timezone.utc))
    causes = load_causes() if causes is None else causes
    records, unexplained = [], []
    for slug in slugs:
        if slug in ARCHIVED_CONTRACTS or slug not in sessions:
            continue
        a, b = sessions[slug]
        tz = session_tz.get(slug, "Europe/London")
        expected = int(round((b - a) * 60))
        per_side, first = {}, None
        for side in SIDES:
            df = load_fn("minute", side, slug)
            if df is None or df.empty:
                continue
            per_side[side] = session_counts(df["time"], slug, sessions,
                                            session_tz)
            f0 = df["time"].min().tz_convert(tz)
            # the first stored day is usually partial (retention floor
            # or a listing mid-session): judge from the day after
            first = max(first, f0.date()) if first else f0.date()
        if not per_side:
            continue
        today = now.tz_convert(tz)
        all_days = [d.date() for d in pd.bdate_range(
            pd.Timestamp(first) + pd.Timedelta(days=1), today.date())]
        ended = []
        for d in all_days:
            close = (pd.Timestamp(d, tz=tz)
                     + pd.Timedelta(minutes=int(round(b * 60))))
            if close <= today:
                ended.append(d)
        judged = ended if whole_store else ended[-days:]
        for d in judged:
            for side in SIDES:
                if side not in per_side:
                    continue
                rows = int(per_side[side].get(d, 0))
                rec = {"slug": slug, "date": str(d), "side": side,
                       "rows": rows, "expected": expected}
                if rows >= expected:
                    rec["state"] = "full"
                else:
                    why = cause_for(causes, slug, d, rows)
                    rec["state"] = "recorded" if why else "UNEXPLAINED"
                    rec["cause"] = why
                    if not why:
                        unexplained.append(rec)
                records.append(rec)
    return records, unexplained


def print_completeness(records, unexplained, days=PIN_DAYS):
    """One line per (slug, session): rows on mid / bid / ask against the
    expected minutes."""
    print(f"\nFEED COMPLETENESS PIN (D0.1) — 1M rows inside the native "
          f"cash session vs expected minutes, per slug x session, "
          f"mid / bid / ask; last {days} ended weekday sessions")
    by = {}
    for r in records:
        by.setdefault((r["slug"], r["date"]), {})[r["side"]] = r
    slug_w = max((len(s) for s, _ in by), default=8)
    for (slug, day), sides in sorted(by.items()):
        any_r = next(iter(sides.values()))
        counts = " / ".join(str(sides[s]["rows"]) if s in sides else "-"
                            for s in SIDES)
        states = {r["state"] for r in sides.values()}
        if states == {"full"}:
            note = "full"
        elif "UNEXPLAINED" in states:
            note = "!!! SHORTFALL, NO RECORDED CAUSE"
        else:
            note = "recorded: " + next(r["cause"] for r in sides.values()
                                       if r.get("cause"))
        print(f"  {slug:<{slug_w}}  {day}  {counts:>17} of "
              f"{any_r['expected']}  {note}")
    if unexplained:
        print(f"\n!!! COMPLETENESS PIN FAILED: {len(unexplained)} "
              f"(slug, session, side) short of expected minutes with no "
              f"recorded cause. Re-sync while the minutes are inside the "
              f"feed's retention window; if they are gone, record the day "
              f"in data/_completeness_causes.json as unrecoverable.")
    else:
        print("\ncompleteness pin: PASS — no unexplained shortfall")
    return not unexplained
