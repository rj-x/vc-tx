"""A4 clock fixtures per leg.

  venv/bin/python tools/audit/a4_clocks.py

Writes review/A_fixtures/A4/clocks/:
  clock_fixtures.csv          one row per leg x date class: the expected
                              native cash session in UTC against what the
                              store's in_cash / ldate / ltime say and what
                              session labels the journal carries that day
  provider_day_boundary.csv   the store's 1d bar against 1M bars summed over
                              the provider day (22:00 -> 21:00 UTC) and over
                              the UTC calendar day; and where the London
                              date, the engine trading day and the provider
                              day each change
  tod_bin_cash_open.csv       the engine's time-of-day bin (minutes since
                              the 21:30 London anchor) of each leg's native
                              cash open, per date class
  session_label_skew.csv      journal rows whose session label differs
                              between the stamp it is computed on (open_ts,
                              the entry bar's CLOSE) and the fill minute
                              (open_ts - 1 min); counts per leg and label
  emission_clock_key.csv      the dates the emission clock's key is built
                              from, per leg and weekday

Reads the store and reports/trades.csv directly (not through the journal
door: nothing is recorded in reports/lab/journal_reads.json).

EXPECTED SESSIONS. Regular hours are the store's own map (scripts/store.py
SESSIONS, SESSION_TZ): UK 08:00-16:30 London, DE 09:00-17:30 Berlin, US
09:30-16:00 New York. Closures and early closes on the fixture dates are
DATA.md's recorded causes where it has them (2026-08-31 UK, 2026-11-27 US)
and otherwise general knowledge of the exchange calendars, which the
repository does not hold: marked "gk" in the source column.
"""

import csv
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
OUT = os.path.join(ROOT, "review", "A_fixtures", "A4", "clocks")

import store as store_mod                                     # noqa: E402
from backtest.sessions import session_of, sessions_of_index   # noqa: E402
from engine.resample import canonical_tod                     # noqa: E402

LEGS = ("uk100fut", "ger40fut", "nas100fut", "us30fut")
MARKET = {"uk100fut": "UK", "ger40fut": "DE", "nas100fut": "US",
          "us30fut": "US"}
# (class, native date, timeframe used)
CLASSES = [
    ("summer", "2026-07-22", "1min"),
    ("winter", "2026-12-09", "1min"),
    ("misalignment week (UK/EU off DST, US on)", "2026-10-28", "1min"),
    ("half-day (US, day after Thanksgiving)", "2026-11-27", "1min"),
    ("non-native holiday (UK summer bank holiday)", "2026-08-31", "1min"),
    # two dates the plan does not list; added because the store labels
    # them and one (Sep 7) lies inside the dev slice
    ("extra: US holiday, cash closed, futures short session (Labor Day)",
     "2026-09-07", "1min"),
    ("extra: US holiday, cash closed, futures short session (Thanksgiving)",
     "2026-11-26", "1min"),
    ("year boundary: Dec 31", "2025-12-31", "15min"),
    ("year boundary: Jan 1", "2026-01-01", "15min"),
    ("year boundary: Jan 2", "2026-01-02", "15min"),
]
# market -> date -> (state, local close "HH:MM" or None, source)
SPECIAL = {
    "UK": {"2026-08-31": ("closed", None, "DATA.md"),
           "2025-12-31": ("half-day", "12:30", "gk"),
           "2026-01-01": ("closed", None, "gk")},
    "DE": {"2025-12-31": ("closed", None, "gk"),
           "2026-01-01": ("closed", None, "gk")},
    "US": {"2026-11-27": ("half-day", "13:00", "DATA.md"),
           "2026-09-07": ("closed", None, "DATA.md"),
           "2026-11-26": ("closed", None, "DATA.md"),
           "2026-01-01": ("closed", None, "gk")},
}


def hhmm(x):
    return f"{int(x):02d}:{int(round((x % 1) * 60)):02d}"


def expected(leg, date):
    a, b = store_mod.SESSIONS[leg]
    tz = store_mod.SESSION_TZ.get(leg, store_mod.LONDON)
    state, close, src = SPECIAL[MARKET[leg]].get(date, ("normal", None,
                                                       "store.py SESSIONS"))
    if state == "closed":
        return state, None, None, 0, src, tz
    o = pd.Timestamp(f"{date} {hhmm(a)}", tz=tz).tz_convert("UTC")
    c = pd.Timestamp(f"{date} {close or hhmm(b)}", tz=tz).tz_convert("UTC")
    return state, o, c, int((c - o).total_seconds() // 60), src, tz


def load(leg, tf):
    df = pd.read_csv(os.path.join(ROOT, "clean_finsa", f"{leg}_{tf}.csv"),
                     parse_dates=["time"])
    return df


def journal():
    p = os.path.join(ROOT, "reports", "trades.csv")
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith("#")))
    df = pd.DataFrame(rows)[["instrument", "variant", "sentence_id",
                             "open_ts", "direction", "session"]]
    df["t"] = pd.to_datetime(df["open_ts"], utc=True)
    return df


def fixtures(frames, jr):
    out = []
    for cls, date, tf in CLASSES:
        step = 1 if tf == "1min" else 15
        for leg in LEGS:
            state, o, c, mins, src, tz = expected(leg, date)
            df = frames[(leg, tf)]
            loc = df["time"].dt.tz_convert(tz)
            day = df[loc.dt.strftime("%Y-%m-%d") == date]
            cash = day[day["in_cash"]]
            row = {"leg": leg, "class": cls, "native_date": date,
                   "native_tz": tz, "timeframe": tf,
                   "expected_state": state, "expected_source": src,
                   "expected_open_utc": str(o)[:16] if o is not None else "",
                   "expected_close_utc": str(c)[:16] if c is not None else "",
                   "expected_bars": mins // step,
                   "store_bars_native_date": len(day),
                   "store_in_cash_bars": len(cash),
                   "store_in_cash_first_open_utc":
                       str(cash["time"].iloc[0])[:16] if len(cash) else "",
                   "store_in_cash_last_open_utc":
                       str(cash["time"].iloc[-1])[:16] if len(cash) else "",
                   "ldate_of_first_in_cash":
                       str(cash["ldate"].iloc[0])[:10] if len(cash) else "",
                   "ltime_of_first_in_cash":
                       round(float(cash["ltime"].iloc[0]), 2)
                       if len(cash) else "",
                   "ltime_of_last_in_cash":
                       round(float(cash["ltime"].iloc[-1]), 2)
                       if len(cash) else ""}
            if o is not None:
                inside = (cash["time"] >= o) & (cash["time"] < c)
                row["in_cash_bars_inside_expected"] = int(inside.sum())
                row["in_cash_bars_outside_expected"] = int((~inside).sum())
                row["session_label_at_open"] = session_of(o)
                row["session_label_at_last_minute"] = session_of(
                    c - pd.Timedelta(minutes=1))
            else:
                row["in_cash_bars_inside_expected"] = 0
                row["in_cash_bars_outside_expected"] = len(cash)
                row["session_label_at_open"] = ""
                row["session_label_at_last_minute"] = ""
            j = jr[(jr["instrument"] == leg)
                   & (jr["t"].dt.tz_convert(tz).dt.strftime("%Y-%m-%d")
                      == date)]
            row["journal_rows_native_date"] = len(j)
            row["journal_session_counts"] = json.dumps(
                j["session"].value_counts().sort_index().to_dict())
            if o is not None and len(j):
                fill = j["t"] - pd.Timedelta(minutes=1)
                inc = j[(fill >= o) & (fill < c)]
                row["journal_rows_filled_in_expected_session"] = len(inc)
            else:
                row["journal_rows_filled_in_expected_session"] = 0
            mm = []
            if state == "closed" and len(cash):
                mm.append(f"in_cash is True on {len(cash)} bars of a day the "
                          f"native cash market is closed")
            if state != "closed":
                if row["in_cash_bars_outside_expected"]:
                    mm.append(f"in_cash is True on "
                              f"{row['in_cash_bars_outside_expected']} bars "
                              f"outside the expected session")
                if row["in_cash_bars_inside_expected"] != row["expected_bars"]:
                    mm.append(f"{row['in_cash_bars_inside_expected']} in_cash "
                              f"bars inside the expected session against "
                              f"{row['expected_bars']} expected")
            if state == "closed" and len(j):
                mm.append(f"{len(j)} journal rows open on the native date; "
                          f"their session labels are clock labels "
                          f"({row['journal_session_counts']})")
            row["mismatch"] = "; ".join(mm)
            out.append(row)
    return out


def provider_day(frames):
    """Which span of 1M bars is the store's 1d bar? And where do the three
    'days' change?"""
    out = []
    for leg in LEGS:
        d1 = pd.read_csv(os.path.join(ROOT, "clean_finsa", f"{leg}_1d.csv"),
                         parse_dates=["time"])
        m = frames[(leg, "1min")].set_index("time")
        for date in ("2026-07-22", "2026-10-28", "2026-12-09"):
            lab = pd.Timestamp(date, tz="UTC")
            b = d1[d1["time"] == lab]
            if b.empty:
                continue
            b = b.iloc[0]
            spans = {
                "utc_calendar_day": (lab, lab + pd.Timedelta(days=1)),
                "provider_day_22_to_21": (lab - pd.Timedelta(hours=2),
                                          lab + pd.Timedelta(hours=21)),
                "provider_day_23_to_22": (lab - pd.Timedelta(hours=1),
                                          lab + pd.Timedelta(hours=22)),
                "engine_trading_day_2130_london": (
                    (pd.Timestamp(date + " 21:30", tz="Europe/London")
                     - pd.Timedelta(days=1)).tz_convert("UTC"),
                    pd.Timestamp(date + " 21:30",
                                 tz="Europe/London").tz_convert("UTC")),
            }
            for name, (s, e) in spans.items():
                g = m[(m.index >= s) & (m.index < e)]
                if g.empty:
                    continue
                out.append({
                    "leg": leg, "daily_bar_label": date, "span": name,
                    "span_from_utc": str(s)[:16], "span_to_utc": str(e)[:16],
                    "d1_open": b["open"], "m1_first_open": g["open"].iloc[0],
                    "d1_high": b["high"], "m1_high": g["high"].max(),
                    "d1_low": b["low"], "m1_low": g["low"].min(),
                    "d1_close": b["close"], "m1_last_close": g["close"].iloc[-1],
                    "d1_volume": b["volume"], "m1_volume": g["volume"].sum(),
                    "ohlc_match": bool(
                        abs(b["open"] - g["open"].iloc[0]) < 1e-6
                        and abs(b["high"] - g["high"].max()) < 1e-6
                        and abs(b["low"] - g["low"].min()) < 1e-6
                        and abs(b["close"] - g["close"].iloc[-1]) < 1e-6),
                    "d1_in_cash_flag": bool(b["in_cash"]),
                    "d1_ldate": str(b["ldate"])[:10]})
    return out


def tod_bins():
    out = []
    for cls, date, _tf in CLASSES[:5]:
        for leg in LEGS:
            state, o, c, _m, _s, tz = expected(leg, date)
            if o is None:
                a, _b = store_mod.SESSIONS[leg]
                o = pd.Timestamp(f"{date} {hhmm(a)}", tz=tz).tz_convert("UTC")
            tod, tday = canonical_tod(o)
            out.append({"leg": leg, "class": cls, "native_date": date,
                        "cash_open_utc": str(o)[:16],
                        "tod_bin_minutes_since_anchor": tod,
                        "engine_trading_day": str(tday)[:10]})
    return out


def label_skew(jr):
    t = pd.DatetimeIndex(jr["t"])
    at_stamp = sessions_of_index(t)
    at_fill = sessions_of_index(t - pd.Timedelta(minutes=1))
    jr = jr.assign(label_at_open_ts=at_stamp, label_at_fill=at_fill)
    assert (jr["label_at_open_ts"] == jr["session"]).all(), \
        "journal session is not session_of(open_ts)"
    sk = jr[jr["label_at_open_ts"] != jr["label_at_fill"]]
    g = (sk.groupby(["instrument", "label_at_fill", "label_at_open_ts"])
         .size().reset_index(name="journal_rows"))
    tot = jr.groupby("instrument").size().to_dict()
    g["leg_rows_total"] = g["instrument"].map(tot)
    sample = sk.head(40)[["instrument", "variant", "sentence_id", "open_ts",
                          "direction", "label_at_fill", "label_at_open_ts"]]
    return g, sample, len(sk), len(jr)


def emission_key(jr):
    d = jr.assign(date=jr["open_ts"].str[:10])
    d["weekday"] = pd.to_datetime(d["date"]).dt.day_name()
    all_dates = sorted(d["date"].unique())
    out = []
    for date in all_dates:
        g = d[d["date"] == date]
        per = g.groupby("instrument").size().to_dict()
        out.append({"utc_open_date": date,
                    "weekday": g["weekday"].iloc[0],
                    "journal_rows": len(g),
                    **{leg: per.get(leg, 0) for leg in LEGS},
                    "first_open_ts": g["open_ts"].min(),
                    "last_open_ts": g["open_ts"].max()})
    return out


def write(name, rows):
    if isinstance(rows, pd.DataFrame):
        rows.to_csv(os.path.join(OUT, name), index=False)
        return
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    os.makedirs(OUT, exist_ok=True)
    frames = {(leg, tf): load(leg, tf) for leg in LEGS
              for tf in ("1min", "15min")}
    jr = journal()
    fx = fixtures(frames, jr)
    write("clock_fixtures.csv", fx)
    pdv = provider_day(frames)
    write("provider_day_boundary.csv", pdv)
    tb = tod_bins()
    write("tod_bin_cash_open.csv", tb)
    g, sample, n_sk, n = label_skew(jr)
    write("session_label_skew.csv", g)
    write("session_label_skew_sample.csv", sample)
    ek = emission_key(jr)
    write("emission_clock_key.csv", ek)
    print("clock fixtures:", len(fx), "rows;",
          sum(1 for r in fx if r["mismatch"]), "with a mismatch")
    for r in fx:
        if r["mismatch"]:
            print("  ", r["leg"], "|", r["class"], "|", r["native_date"], "|",
                  r["mismatch"])
    print("provider day: spans whose OHLC equals the 1d bar:")
    for r in pdv:
        if r["ohlc_match"]:
            print("  ", r["leg"], r["daily_bar_label"], r["span"])
    print("tod bin of the cash open:")
    for leg in LEGS:
        print("  ", leg, {r["class"][:12]: r["tod_bin_minutes_since_anchor"]
                          for r in tb if r["leg"] == leg})
    print(f"session label skew: {n_sk} of {n} journal rows carry a label "
          f"different from the fill minute's")
    print(g.to_string(index=False))
    wd = pd.Series([r["weekday"] for r in ek]).value_counts().to_dict()
    print("emission clock key dates:", len(ek), wd)
    print("dates on which a leg has no journal row:",
          {leg: sum(1 for r in ek if r[leg] == 0) for leg in LEGS})


if __name__ == "__main__":
    main()
