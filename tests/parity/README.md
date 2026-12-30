# Parity fixtures

A fixture is a promoted run, frozen: its tape snapshot hash, its commit, and for every artifact the byte hash, the content digest and the provenance values (Programme Plan rule 4; register 160 for what "content" means).

| Fixture | Run | Tape through | Run commit | Bytes held at | Frozen |
|---|---|---|---|---|---|
| `P0` | `20261228T214002Z-40758b0` | 2026-12-24 | `8d465be` (artifacts computed at `7cc2a86` in run `20261228T092001Z-044e314`, same source tree) | commit `7f0a760` | 2026-12-30 |

`P0` is the engine before any Stream A fix. It contains the unmasked December roll; nothing is corrected in it, and that is its purpose.

- Compare a run with a fixture: `venv/bin/python -m backtest.run parity-fixture P0 <run id>`
- A fixture is never re-frozen. A new engine state is a new fixture (`P1` after the re-base).
- `RANDOMISED.json`, when present beside a fixture, lists the artifacts a declared RNG re-base is expected to move; they are reported, not failed.
