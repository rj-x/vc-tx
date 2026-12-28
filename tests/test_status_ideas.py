"""Programme Plan C.1 (register 158): status/ideas.yaml holds one record
per idea, and the pin — an idea without a record fails the campaign's
status step."""
import copy
import os

import yaml

import backtest.status_step as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDEAS = yaml.safe_load(open(st.IDEAS))["ideas"]
BY = {r["id"]: r for r in IDEAS}


def _check(ideas, tmp_path, register_text=None):
    p = tmp_path / "ideas.yaml"
    p.write_text(yaml.safe_dump({"ideas": ideas}))
    return st.check(str(p), register_text=register_text)


def test_the_committed_file_passes_the_pin():
    assert st.check() == []


def test_an_arm_without_a_record_fails_the_step(tmp_path):
    ideas = [r for r in IDEAS if r["id"] != "R-SCALP-H6"]
    fails = _check(ideas, tmp_path)
    assert "R-SCALP-H6: no idea record" in fails


def test_a_register_entry_without_a_record_fails_the_step(tmp_path):
    reg = open(st.REGISTER).read() + "\n9999. **a new entry**\n"
    fails = _check(IDEAS, tmp_path, register_text=reg)
    assert fails == ["register 9999: no idea record cites it"]


def test_a_signal_row_or_module_without_a_record_fails(tmp_path):
    ideas = [r for r in IDEAS if r["id"] not in ("S0-H6", "M-vol_regime")]
    fails = _check(ideas, tmp_path)
    assert "S0-H6: no idea record" in fails
    assert "M-vol_regime: no idea record" in fails


def test_an_atom_needs_exactly_one_group(tmp_path):
    ideas = copy.deepcopy(IDEAS)
    next(r for r in ideas if r["id"] == "S0-H6")["group"] = "B or L"
    assert any(f.startswith("S0-H6: an atom needs exactly one group")
               for f in _check(ideas, tmp_path))
    for r in IDEAS:
        if r.get("atom"):
            assert r["group"] in st.GROUPS, r["id"]


def test_the_ordered_unbuilt_records_exist_with_their_gates():
    want = {"H22": "A9 REBASE landed", "H23": "A9 REBASE landed",
            "R-NOSTOP": "A9 landed; D3", "R-HOLD1": "A9 landed; D3",
            "R-HOLDT": "A9 landed; D3", "R-HOLD-TRAIL": "A9 landed; D3",
            "R-SCALE3": "A9 landed; D3",
            "F5": "A9 landed; co-fire census result surfaced on the "
                  "status page",
            "G0": "A9 landed; D3 values present",
            "G4": "A9 landed; D3 values present", "X-RELSTRENGTH": "F5"}
    for k, gate in want.items():
        assert BY[k]["tag"] == "UNBUILT" and BY[k]["next_gate"] == gate, k
    assert BY["XS-MOMENTUM"]["tag"] == "out-of-scope: daily/universe"
    assert BY["X-RELSTRENGTH"]["group"] == "X"
    assert BY["H22"]["provisional_number"] and BY["H23"]["provisional_number"]


def test_register_main_series_parse():
    txt = ("1. **q**\n2. **q**\n1. **a**\n13. **m**\n1. **ex**\n"
           "14. **n**\n15. **o**\n")
    assert st.register_entries(txt) == [1, 13, 14, 15]


def test_the_campaign_runs_the_status_step():
    import backtest.run as R
    assert R.STATUS in R.plan("production")
    assert R.command_for(R.STATUS, "production")[-1] == "backtest.status_step"
