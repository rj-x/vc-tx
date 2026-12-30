"""Register 104 pins: news tagging by currency and window, coverage
exclusion vs the verified-empty exception, auction-slot tagging per
instrument, the hit definition per variant class, and twin-run of the
luck budget on a synthetic field."""
import json

import pandas as pd

from backtest.event_clock import (auction_slot, auction_tag, cells,
                                  hit_of, in_coverage,
                                  legacy_auction_tag, luck, news_tag,
                                  relabel_audit, tag_row)


def _rel():
    return sorted([(pd.Timestamp("2026-08-05 12:30:00+00:00").value, "USD",
                    "High", "x"),
                   (pd.Timestamp("2026-08-05 06:00:00+00:00").value, "GBP",
                    "High", "y")])


def test_news_tag_currency_and_window():
    rel = _rel()
    t = pd.Timestamp("2026-08-05 12:40:00+00:00").value
    assert news_tag(t, "USD", rel, 15) and not news_tag(t, "USD", rel, 5)
    assert not news_tag(t, "GBP", rel, 30)


def test_coverage_and_verified_empty():
    span = ("2026-07-14", "2026-08-19")
    assert in_coverage("2026-08-01", span)
    assert not in_coverage("2026-08-25", span)          # uncovered gap
    assert in_coverage("2026-08-21", span)               # verified-empty
    r = {"instrument": "ger40fut", "open_ts": "2026-08-25 10:00:00+00:00"}
    tags, covered = tag_row(r, _rel(), span)
    assert not covered and tags["news15:native"] is None \
        and tags["news15:cross"] is None
    r2 = {"instrument": "ger40fut", "open_ts": "2026-08-05 12:35:00+00:00"}
    tags2, cov2 = tag_row(r2, _rel(), span)
    assert cov2 and tags2["news15:native"] is None       # no native ccy
    assert tags2["news15:cross"] is True                  # USD cross


def test_auction_tags():
    t = pd.Timestamp("2026-08-05 13:40:00+00:00")
    assert auction_tag(t, "nas100fut", "open", 15)
    assert not auction_tag(t, "uk100fut", "open", 30)
    # register 140: the ger40fut close is the Xetra closing auction
    # (17:35 Berlin = 15:35Z in summer), no longer the 21:00Z main pause
    assert auction_tag(pd.Timestamp("2026-08-05 15:40:00+00:00"),
                       "ger40fut", "close", 15)
    assert not auction_tag(pd.Timestamp("2026-08-05 21:10:00+00:00"),
                           "ger40fut", "close", 15)


def _utc(s):
    return pd.Timestamp(s + "+00:00")


def test_slots_are_native_across_both_2026_clock_changes():
    """THE INCIDENT IS THE PIN (register 140): UK/DE clocks changed
    2026-10-25, US clocks 2026-11-01. Slot assignment on either side
    of each change, and in the divergence week between them."""
    hm = lambda t: t.strftime("%Y-%m-%d %H:%M")
    # LSE 08:00 / 16:35 London
    assert hm(auction_slot(_utc("2026-10-23 12:00"), "uk100fut",
                           "open")) == "2026-10-23 07:00"
    assert hm(auction_slot(_utc("2026-10-26 12:00"), "uk100fut",
                           "open")) == "2026-10-26 08:00"
    assert hm(auction_slot(_utc("2026-10-23 12:00"), "uk100fut",
                           "close")) == "2026-10-23 15:35"
    assert hm(auction_slot(_utc("2026-10-26 12:00"), "uk100fut",
                           "close")) == "2026-10-26 16:35"
    # Xetra 09:00 / 17:35 Berlin
    assert hm(auction_slot(_utc("2026-10-23 12:00"), "ger40fut",
                           "open")) == "2026-10-23 07:00"
    assert hm(auction_slot(_utc("2026-10-26 12:00"), "ger40fut",
                           "open")) == "2026-10-26 08:00"
    assert hm(auction_slot(_utc("2026-10-26 12:00"), "ger40fut",
                           "close")) == "2026-10-26 16:35"
    # NYSE 09:30 / 16:00 New York: unchanged through the divergence
    # week (Oct 26-30), an hour later in UTC from Nov 2
    for leg in ("nas100fut", "us30fut"):
        for day in ("2026-10-23", "2026-10-26", "2026-10-30"):
            assert hm(auction_slot(_utc(day + " 15:00"), leg,
                                   "open")) == day + " 13:30"
            assert hm(auction_slot(_utc(day + " 15:00"), leg,
                                   "close")) == day + " 20:00"
        assert hm(auction_slot(_utc("2026-11-02 15:00"), leg,
                               "open")) == "2026-11-02 14:30"
        assert hm(auction_slot(_utc("2026-11-02 15:00"), leg,
                               "close")) == "2026-11-02 21:00"
        # the exact mislabel of the 2026-11-09 emission: a 13:35Z row
        # on Nov 3 was tagged in the open window; it is an hour early
        t = _utc("2026-11-03 13:35")
        assert legacy_auction_tag(t, leg, "open", 15)
        assert not auction_tag(t, leg, "open", 15)
        assert auction_tag(_utc("2026-11-03 14:35"), leg, "open", 15)
    # the summer-long UK mislabel (register 139 correction ii)
    t = _utc("2026-08-05 07:05")
    assert auction_tag(t, "uk100fut", "open", 15)
    assert not legacy_auction_tag(t, "uk100fut", "open", 15)


def test_relabel_audit_lists_only_moved_rows():
    rows = [{"instrument": "us30fut", "variant": "R-BE",
             "open_ts": "2026-11-03 13:35:00+00:00"},      # moved
            {"instrument": "us30fut", "variant": "R-BE",
             "open_ts": "2026-10-27 13:35:00+00:00"},      # unmoved
            {"instrument": "us30fut", "variant": "R-BE",
             "open_ts": "2026-11-03 17:00:00+00:00"}]      # never in
    summ, moved = relabel_audit(rows)
    assert {(m["open_ts"][:10], m["tag"]) for m in moved} == {
        ("2026-11-03", "open15"), ("2026-11-03", "open30")}
    assert all(m["slot_relabelled"] and m["legacy_utc"]
               and not m["native"] for m in moved)
    assert summ["us30fut|open15|from_2026-10-25"]["relabelled"] == 1


def test_hit_definition_and_luck_twin_run():
    assert hit_of({"variant": "R-SCALP-H" + "6", "reason": "target",
                   "pts": -0.5})
    assert not hit_of({"variant": "R-NOTRAIL", "reason": "eod", "pts": -1.0})
    rows, tags = [], []
    for i in range(40):
        inw = i % 2 == 0
        rows.append({"instrument": "uk100fut", "variant": "R-NOTRAIL",
                     "window": "forward", "pts": 2.0 if inw else -2.0,
                     # the row's random-stream key (with instrument)
                     "open_ts": f"2026-08-{10 + i % 5} 09:00:00+00:00",
                     "reason": "eod"})
        tags.append({"open15": inw})
    res = cells(rows, tags)
    k = ("uk100fut", "R-NOTRAIL", "forward", "open15")
    assert res[k]["measurable"] and res[k]["hit_gap_pp"] == 100.0
    a = json.dumps(luck(rows, tags, res), sort_keys=True)
    b = json.dumps(luck(rows, tags, cells(rows, tags)), sort_keys=True)
    assert a == b
