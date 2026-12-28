"""Programme Plan A0 (register 158): the fixture pack is committed and
is exactly what its manifest says."""
import csv
import hashlib
import json
import os

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures",
                    "A0")
MAN = json.load(open(os.path.join(HERE, "MANIFEST.json")))


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def test_every_fixture_matches_its_manifest_hash():
    assert set(MAN["fixtures"]) == {
        "stop_trades_forward.csv", "brandom_book_us30fut_seed60.csv",
        "row_export_us30fut_2026W50.csv", "conditioning_matrix_rows.csv.gz"}
    for name, rec in MAN["fixtures"].items():
        assert _sha(os.path.join(HERE, name)) == rec["sha256"], name


def test_the_stop_trades_are_the_604_with_their_stop_bars():
    rows = list(csv.DictReader(open(os.path.join(
        HERE, "stop_trades_forward.csv"))))
    assert len(rows) == 604 == MAN["fixtures"]["stop_trades_forward.csv"][
        "rows"]
    for r in rows:
        assert r["exit_reason"] in ("stop", "stop_gap")
        hi, lo, cl = (float(r["bar_high"]), float(r["bar_low"]),
                      float(r["bar_close"]))
        assert lo <= cl <= hi
        # the side columns are the bar's own close and adverse extreme
        assert float(r["stop_fill_barclose"]) == cl
        assert float(r["stop_fill_worst"]) == (lo if r["direction"] in
                                               ("1", "1.0") else hi)
