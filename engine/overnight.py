"""The overnight cost model's constants: schema and loader (Programme Plan
D3; register 160). Values come from the operator, later; this module only
loads them, checks their shape, and tells a consumer whether a leg's
overnight cells can be measured.

    from engine import overnight
    c = overnight.load()
    overnight.value(c, "us30fut", "overnight_spread")   # None while missing
    overnight.cell(c, "us30fut", lambda v: f"{v['overnight_spread']:.1f}")
        -> "unmeasurable: us30fut overnight_spread, roll_gap, financing
            missing in constants/overnight.yaml"

A value is PRESENT only with all of: value, source_url, retrieved_on,
initials. A number without its provenance is missing.
"""

import datetime as dt
import os

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "constants", "overnight.yaml")

FIELDS = {"future": ("roll_gap", "overnight_spread", "financing"),
          "cash": ("funding_benchmark", "funding_markup",
                   "ex_dividend_calendar")}
PROVENANCE = ("source_url", "retrieved_on", "initials")
FUTURES = ("uk100fut", "ger40fut", "nas100fut", "us30fut")
CASH = ("uk100", "ger40", "nas100", "us30")


class SchemaError(ValueError):
    """constants/overnight.yaml does not have the registered shape."""


def load(path=None):
    """The file, validated. Raises SchemaError on a wrong shape; missing
    VALUES are legal (the schema loads empty)."""
    d = yaml.safe_load(open(path or PATH))
    if not isinstance(d, dict) or d.get("schema") != 1 \
            or not isinstance(d.get("series"), dict):
        raise SchemaError("expected {schema: 1, series: {...}}")
    for slug in FUTURES + CASH:
        if slug not in d["series"]:
            raise SchemaError(f"no entry for {slug}")
    for slug, e in d["series"].items():
        st = e.get("series_type")
        if st not in FIELDS:
            raise SchemaError(f"{slug}: series_type {st!r}")
        want = ("future" if slug in FUTURES else "cash"
                if slug in CASH else st)
        if st != want:
            raise SchemaError(f"{slug}: series_type {st}, expected {want}")
        extra = set(e) - {"series_type"} - set(FIELDS[st])
        lack = set(FIELDS[st]) - set(e)
        if extra or lack:
            raise SchemaError(f"{slug}: unknown {sorted(extra)}, "
                              f"missing fields {sorted(lack)}")
        for f in FIELDS[st]:
            v = e[f]
            if not isinstance(v, dict):
                raise SchemaError(f"{slug}.{f}: not a mapping")
            if v.get("exempt"):
                if not v.get("why"):
                    raise SchemaError(f"{slug}.{f}: exempt without a why")
                continue
            for k in ("value",) + PROVENANCE:
                if k not in v:
                    raise SchemaError(f"{slug}.{f}: no `{k}` key")
            if v["value"] is not None:
                _check_present(slug, f, v)
    return d


def _check_present(slug, f, v):
    """A filled value must carry its whole provenance, well-formed."""
    for k in PROVENANCE:
        if not v.get(k):
            raise SchemaError(f"{slug}.{f}: a value without `{k}` "
                              "(a number without its provenance)")
    if not str(v["source_url"]).startswith(("http://", "https://")):
        raise SchemaError(f"{slug}.{f}: source_url is not a URL")
    try:
        dt.date.fromisoformat(str(v["retrieved_on"]))
    except ValueError:
        raise SchemaError(f"{slug}.{f}: retrieved_on is not YYYY-MM-DD")


def value(consts, slug, field):
    """The value, or None while it is missing. An exempt field is 0."""
    v = consts["series"][slug][field]
    if v.get("exempt"):
        return 0
    return v.get("value")


def missing(consts, slug):
    """The fields of this leg that have no value yet."""
    e = consts["series"][slug]
    return [f for f in FIELDS[e["series_type"]] if value(consts, slug, f)
            is None]


def measurable(consts, slug):
    return not missing(consts, slug)


def cell(consts, slug, compute):
    """A consumer's overnight cell: compute({field: value}) when every
    value of the leg is present, else the unmeasurable marker."""
    lack = missing(consts, slug)
    if lack:
        return (f"unmeasurable: {slug} {', '.join(lack)} missing in "
                "constants/overnight.yaml")
    e = consts["series"][slug]
    return compute({f: value(consts, slug, f)
                    for f in FIELDS[e["series_type"]]})


# ---- the close/open spread, measured from the store -------------------------
# FLAGGED / PROVISIONAL (register 160): the spread a position carried over
# the native cash close pays is read as the MEDIAN per-bar spread (ask
# close - bid close, the clean store's `spread` column) over the last
# CLOSE_OPEN_SPREAD_MIN minutes of the cash session, and likewise over
# the first CLOSE_OPEN_SPREAD_MIN minutes of the next one. Five minutes
# is a provisional choice with no authority beyond this order's "stated,
# FLAGGED recipe"; it is ratified or replaced with D3's values.
CLOSE_OPEN_SPREAD_MIN = 5


def close_open_spread(df, minutes=CLOSE_OPEN_SPREAD_MIN):
    """Per session date: the median spread over the last `minutes` 1M
    cash bars (close_spread) and the first `minutes` (open_spread).
    `df`: a clean-store 1M frame with ldate, in_cash, spread, time.
    A session with fewer than `minutes` cash bars at an end is skipped
    at that end (NaN), never padded."""
    import numpy as np
    import pandas as pd
    cash = df[df["in_cash"].astype(str).str.lower() == "true"] \
        if df["in_cash"].dtype == object else df[df["in_cash"]]
    rows = []
    for day, g in cash.sort_values("time").groupby("ldate", sort=True):
        s = g["spread"].astype(float)
        rows.append({"ldate": str(day),
                     "open_spread": float(np.median(s.iloc[:minutes]))
                     if len(s) >= minutes else np.nan,
                     "close_spread": float(np.median(s.iloc[-minutes:]))
                     if len(s) >= minutes else np.nan,
                     "cash_bars": int(len(s))})
    return pd.DataFrame(rows)
