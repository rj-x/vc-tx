"""Register 154 (operator ruling 2026-12-22, item 2): every journal
reader records the content hash it read; the campaign asserts all
readers saw the final hash; the five lagged modules run after the
trade layer; nobody opens the journal by a side door."""
import glob
import os
import re

import pytest

from backtest import journal_io as jio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _tree(tmp_path, body="a,b\n1,2\n"):
    (tmp_path / "reports").mkdir()
    p = tmp_path / "reports" / "trades.csv"
    p.write_text(body)
    return p, str(tmp_path / "reads.json")


def test_a_read_before_the_journal_is_rewritten_fails_the_assertion(tmp_path):
    p, reads = _tree(tmp_path)
    with jio.open_journal(str(p), "early_reader.py", reads) as f:
        f.read()
    p.write_text("a,b\n1,2\n3,4\n")             # the writer runs afterwards
    with jio.open_journal(str(p), "late_reader.py", reads) as f:
        f.read()
    stale = jio.stale_readers(reads, str(tmp_path))
    assert [(s[0].split(":")[1], s[1]) for s in stale] == [
        ("early_reader", "trades.csv")]
    with pytest.raises(SystemExit) as e:
        jio.assert_all_current(reads, str(tmp_path))
    assert "STALE JOURNAL READ" in str(e.value)
    assert "early_reader" in str(e.value)


def test_all_current_passes_and_reports_the_final_hash(tmp_path):
    p, reads = _tree(tmp_path)
    for r in ("one.py", "two.py"):
        jio.open_journal(str(p), r, reads).close()
    n, final = jio.assert_all_current(reads, str(tmp_path))
    assert n == 2 and final == {"trades.csv": jio.sha256_of(str(p))[:12]}
    jio.reset(reads)
    assert jio.assert_all_current(reads, str(tmp_path)) == (0, {})


def test_no_side_door_to_the_journal():
    """Any backtest module that names the journal reads it through
    journal_io; the only plain opens are the two writers."""
    side = re.compile(r"\bopen\((TRADES_CSV|ENRICHED|ENRICHED_CSV)\)")
    for p in glob.glob(os.path.join(ROOT, "backtest", "*.py")):
        src = open(p).read()
        assert not side.search(src), f"{os.path.basename(p)}: side door"
        if re.search(r"trades(_enriched)?\.csv\"", src) \
                and os.path.basename(p) != "journal_io.py":
            assert "journal_io" in src or "open_journal" in src \
                or os.path.basename(p) in ("trade_layer.py",), p


def test_the_five_lagged_readers_run_after_the_trade_layer():
    src = open(os.path.join(ROOT, "backtest", "campaign.py")).read()
    at = src.index('"backtest.trade_layer"')
    for m in ("stress_organ", "vol_regime", "vol_pause", "open_pause",
              "vol_floor"):
        assert src.index(f'"backtest.{m}"') > at, m
    # and the enriched journal's readers after its writer
    wf = src.index('"backtest.trade_forensics"')
    for m in ("fund_stop_census", "h6_refinement", "scalp_risk_grid"):
        assert src.index(f'"backtest.{m}"') > wf, m
    assert "_jio.assert_all_current()" in src and "_jio.reset()" in src
