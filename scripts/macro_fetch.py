#!/usr/bin/env python3
"""Forward-population of the macro release calendar (takes over from the
manual backfill after 2026-08-19).

Source: ForexFactory's official machine-readable feed via FairEconomy —
ff_calendar_thisweek.json ONLY (the nextweek variant does not exist; 404
confirmed 2026-08-12), with cdn-nfs.faireconomy.media as fallback mirror.
Deliberately NOT the forexfactory.com HTML (ToS, Cloudflare, and
session-dependent timezone rendering — the silent-mistagging failure mode
this design avoids).

Operational contract:
- Run alongside the daily sync. Each fetch covers the full current week;
  staging UPSERTS on (utc_time, name), so repeated daily fetches are
  idempotent and any one successful run per week suffices.
- The feed is rate-limited (2 requests / 5 min) and returns a "Request
  Denied" HTML page WITH NO ERROR STATUS when exceeded: the response must
  parse as JSON before staging is touched; HTML/non-JSON = failed fetch
  (log, exit nonzero, never write). Exactly one request per run, one retry
  via the mirror on failure — nothing more aggressive.
- Writes data/macro_releases_staging.csv, then AUTO-MERGES High-impact
  USD/GBP/EUR rows into the live file with a dated merge-log entry
  (register 141, amending register 104 part 3: the human gate lapsed
  twice and was the wrong design; EUR joined by the 2026-11-28 ruling,
  logged as a redefinition under 141). Every other currency and tier stays
  staged; a hand merge of those remains the operator's call.

Usage: venv/bin/python scripts/macro_fetch.py           # fetch + merge
       venv/bin/python scripts/macro_fetch.py --merge   # merge staged only
       venv/bin/python scripts/macro_fetch.py --gate    # the sync's check
"""

import json
import os
import sys
import urllib.request

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.macro import load_and_validate          # noqa: E402
from paths import ROOT                              # noqa: E402

PRIMARY = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
MIRROR = "https://cdn-nfs.faireconomy.media/ff_calendar_thisweek.json"
STAGING = os.path.join(ROOT, "data", "macro_releases_staging.csv")


def fetch_json(url):
    """One request. Returns parsed JSON list or raises — a rate-limit
    'Request Denied' HTML page arrives with 200, so JSON-parseability IS
    the success check."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode()
    data = json.loads(raw)                  # non-JSON (HTML) raises here
    if not isinstance(data, list):
        raise ValueError(f"unexpected payload shape: {type(data)}")
    return data


LIVE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "data", "macro_releases.csv")


MERGE_LOG = os.path.join(os.path.dirname(LIVE), "macro_releases_log.md")
AUTO_MERGE_IMPACT = "High"              # register 141: what merges itself
# register 141 REDEFINITION (operator ruling 2026-11-28 item 4): EUR
# joins the automatic set. Before it, EUR High rows reached the live
# file only by the operator's hand merges (first on 2026-09-16).
AUTO_MERGE_CCY = ("USD", "GBP", "EUR")
AUTO_MERGE_LABEL = "/".join(AUTO_MERGE_CCY)


DEDUP_TOLERANCE_MIN = 5     # register 152 (operator ruling 2026-12-21 2c)


def dedup_rows(df):
    """Register 152: one row per (UTC date, currency, name) within a
    5-minute tolerance, keeping the LATER row. The feed re-times some
    releases by a minute between fetches (ADP Weekly 12:14 -> 12:15), and
    the old exact-minute key kept both. "Later" is arrival order: rows
    are read in the order given (the staging file, time-sorted, then the
    fresh fetch), and a row replaces any kept row of the same date,
    currency and name within the tolerance. Rows are returned
    time-sorted."""
    tol = pd.Timedelta(minutes=DEDUP_TOLERANCE_MIN)
    t = pd.to_datetime(df["utc_time"], utc=True)
    kept = {}                   # (date, ccy, name) -> [(ts, position)]
    for pos, (ts, ccy, name) in enumerate(zip(t, df["currency"],
                                               df["name"])):
        slot = kept.setdefault((ts.date(), ccy, name), [])
        slot[:] = [(k, p) for k, p in slot if abs(ts - k) > tol]
        slot.append((ts, pos))
    keep = sorted(p for slot in kept.values() for _k, p in slot)
    return (df.iloc[keep]
              .sort_values(["utc_time", "currency", "name"], kind="stable")
              .reset_index(drop=True))


def _pending(live, st):
    """Staged rows the automatic gate owns (High x AUTO_MERGE_CCY) that the
    live file does not hold. Held = same (utc_time, name), or (register
    152) the same date, currency and name within the dedup tolerance — a
    re-timed release is not merged twice."""
    have = set(zip(live["utc_time"], live["name"]))
    tol = pd.Timedelta(minutes=DEDUP_TOLERANCE_MIN)
    lt = pd.to_datetime(live["utc_time"], utc=True)
    near = {}
    for ts, ccy, name in zip(lt, live["currency"], live["name"]):
        near.setdefault((ts.date(), ccy, name), []).append(ts)

    def held(u, ccy, n):
        if (u, n) in have:
            return True
        ts = pd.Timestamp(u)
        return any(abs(ts - k) <= tol
                   for k in near.get((ts.date(), ccy, n), ()))
    m = ((st["impact"] == AUTO_MERGE_IMPACT)
         & st["currency"].isin(AUTO_MERGE_CCY)
         & ~pd.Series([held(u, c, n) for u, c, n in
                       zip(st["utc_time"], st["currency"], st["name"])],
                      index=st.index))
    return st[m]


def auto_merge(live_path=LIVE, staging_path=None, log_path=MERGE_LOG,
               now=None):
    """Register 141 (operator order 2026-11-10; register 104 part 3
    AMENDED): the merge gate is AUTOMATIC for High-impact USD/GBP rows —
    they move from staging into the live file on every fetch, validated
    on the live bar, written atomically, with a dated entry in the merge
    log. Everything else (other currencies, Medium/Low/Holiday) stays
    staged. The human gate lapsed twice (2026-08-28 -> 09-16, and
    2026-09-18 onward through the 51-day freeze); a gate that needs a
    person every week was the wrong design. Returns the merged rows."""
    staging_path = staging_path or STAGING
    now = pd.Timestamp(now) if now is not None else pd.Timestamp.now("UTC")
    if not os.path.exists(staging_path):
        return []
    live = pd.read_csv(live_path)
    add = _pending(live, pd.read_csv(staging_path))[list(live.columns)]
    if add.empty:
        return []
    merged = (pd.concat([live, add], ignore_index=True)
              .drop_duplicates(subset=["utc_time", "name"], keep="first")
              .sort_values(["utc_time"], kind="stable")
              .reset_index(drop=True))
    tmp = live_path + ".tmp"
    merged.to_csv(tmp, index=False)
    try:
        load_and_validate(tmp, warn_fn=lambda *_a: None)   # the live bar
    except Exception:
        os.remove(tmp)
        raise
    os.replace(tmp, live_path)
    rows = add.to_dict("records")
    if log_path:
        with open(log_path, "a") as f:
            f.write(f"\n## {now:%Y-%m-%d} — AUTO-MERGE (register 141): "
                    f"{len(rows)} High {AUTO_MERGE_LABEL} row(s) staged -> live\n")
            for r in rows:
                f.write(f"- {r['utc_time']} {r['currency']} "
                        f"{r['name']}\n")
    return rows


def _feed_week(t):
    """The source's week: SUNDAY-start (the feed's this-week file runs
    Sunday -> Saturday), as the Sunday's date."""
    d = pd.Timestamp(t).normalize()
    return d - pd.Timedelta(days=(d.dayofweek + 1) % 7)


def week_holes(st, now):
    """Feed weeks (Sunday-start) inside the staging span and before the
    current one holding zero staged rows — the this-week-only fetcher
    was not run that week; unrecoverable by fetcher. Returned as the
    week's Sunday date strings."""
    t = pd.to_datetime(st["utc_time"], utc=True)
    if t.empty:
        return []
    have = {_feed_week(x) for x in t}
    wk, this_week, out = _feed_week(t.min()), _feed_week(now), []
    while wk < this_week:
        if wk not in have:
            out.append(wk.strftime("%Y-%m-%d"))
        wk += pd.Timedelta(days=7)
    return out


def calendar_gate(live_path=LIVE, staging_path=None, now=None):
    """The calendar gate after register 141. The merge is automatic, so
    the gate no longer asks whether a person merged; it FAILS only on
    what a person must still act on: (i) High USD/GBP rows staged but
    not live (the automatic merge did not run or refused); (ii) the
    fetcher has lapsed for the CURRENT week (staging holds nothing from
    this Sunday-start feed week on — the source is this-week-only, so an unfetched
    week is a permanent hole). It WARNS on past week holes and on the
    rows staged-only by design. Returns (rc, messages)."""
    staging_path = staging_path or STAGING
    now = pd.Timestamp(now) if now is not None else pd.Timestamp.now("UTC")
    if now.tzinfo is None:
        now = now.tz_localize("UTC")
    msgs, rc = [], 0
    live = pd.read_csv(live_path)
    live_max = pd.to_datetime(live["utc_time"], utc=True).max()
    if not os.path.exists(staging_path):
        return 1, ["!!! CALENDAR: no staging file — run "
                   "scripts/macro_fetch.py"]
    st = pd.read_csv(staging_path)
    pend = _pending(live, st)
    if len(pend):
        rc = 1
        msgs.append(f"!!! UNMERGED HIGH {AUTO_MERGE_LABEL}: {len(pend)} staged "
                    "row(s) not in the live calendar — the automatic "
                    "merge did not run; run scripts/macro_fetch.py "
                    "--merge")
    week_start = _feed_week(now)
    st_max = pd.to_datetime(st["utc_time"], utc=True).max()
    if pd.isna(st_max) or st_max < week_start:
        rc = 1
        msgs.append(f"!!! CALENDAR FETCH LAPSED: staging ends {st_max} — "
                    f"nothing fetched for the week of {week_start:%Y-%m-%d}"
                    " (this-week-only source: an unfetched week is "
                    "unrecoverable by fetcher; run scripts/macro_fetch.py)")
    for wk in week_holes(st, now):
        msgs.append(f"!! CALENDAR WEEK HOLE: the week of {wk} "
                    "(Sunday-start) was never fetched — "
                    "verify by hand and record in "
                    "data/macro_releases_log.md (the event clock excludes "
                    "unverified days)")
    if rc == 0:
        n_staged = int((pd.to_datetime(st["utc_time"], utc=True)
                        > live_max).sum())
        msgs.append(f"calendar ok: live max {live_max:%Y-%m-%dT%H:%MZ}; "
                    f"High {AUTO_MERGE_LABEL} merged automatically; "
                    f"{n_staged} later row(s) staged-only by design")
    return rc, msgs


def main():
    if "--gate" in sys.argv:
        rc, msgs = calendar_gate()
        for m in msgs:
            print(m)
        sys.exit(rc)
    if "--dedup" in sys.argv:           # re-key staging in place, no fetch
        old = pd.read_csv(STAGING)
        new = dedup_rows(old)
        new.to_csv(STAGING, index=False)
        load_and_validate(STAGING)
        print(f"dedup: {len(old)} -> {len(new)} staged rows")
        sys.exit(0)
    if "--merge" in sys.argv:           # merge what is staged, no fetch
        rows = auto_merge()
        print(f"auto-merge: {len(rows)} High {AUTO_MERGE_LABEL} row(s) "
              "-> live")
        sys.exit(0)
    data = None
    for url in (PRIMARY, MIRROR):           # one request + one mirror retry
        try:
            data = fetch_json(url)
            print(f"fetched {url}: {len(data)} events")
            break
        except Exception as e:
            print(f"WARN: fetch failed {url}: {e}")
    if data is None:
        sys.exit("FETCH FAILED on primary and mirror — staging untouched")

    rows = []
    for ev in data:                       # CAPTURE-ALL (2026-08-14): every
        ts = pd.Timestamp(ev["date"])     # currency and impact is staged;
        if ts.tzinfo is None:             # consumption filters per instrument
            sys.exit(f"REFUSING offset-less timestamp: {ev} — staging untouched")
        rows.append({"utc_time": ts.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "currency": ev["country"],
                     "impact": ev.get("impact", ""),
                     "name": ev.get("title", "").strip(),
                     "forecast": ev.get("forecast", ""),   # staging-only cols;
                     "previous": ev.get("previous", "")})  # live file stays lean
    new = pd.DataFrame(rows, columns=["utc_time", "currency", "impact",
                                      "name", "forecast", "previous"])
    print(f"captured {len(new)} (all currencies/impacts)")

    # upsert into staging on (date, currency, name) within 5 minutes
    # (register 152): fresh rows win, prior weeks kept
    if os.path.exists(STAGING):
        old = pd.read_csv(STAGING)
        merged = pd.concat([old, new], ignore_index=True)
    else:
        merged = new
    merged = dedup_rows(merged)
    merged.to_csv(STAGING, index=False)

    load_and_validate(STAGING)              # same bar as the live calendar
    print(f"\nStaging: {len(merged)} rows ({len(new)} upserted) -> {STAGING} "
          f"(validated).")
    print("\nStaged rows by currency/impact (merge-gate view):")
    for (cur, imp), g in merged.groupby(["currency", "impact"]):
        print(f"  {cur}/{imp}: {len(g)}")
        for _, r in g.iterrows():
            print(f"    {r['utc_time']} {r['name'][:60]}")
    rows = auto_merge()                     # register 141
    print(f"\nAUTO-MERGE (register 141): {len(rows)} High "
          f"{AUTO_MERGE_LABEL} row(s) "
          "-> data/macro_releases.csv (logged in "
          "data/macro_releases_log.md); other currencies and tiers stay "
          "staged.")
    for r in rows:
        print(f"    + {r['utc_time']} {r['currency']} {r['name'][:60]}")


if __name__ == "__main__":
    main()
