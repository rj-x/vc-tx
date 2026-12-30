# B-A design note — random streams, the parity harness, and the per-bar engine

Programme Plan B-A; Order 02 item 8; register 160. Written before any of it is coded, as the order requires. It states what will be built, what is expected to move, and the one constraint Appendix 4 places on B-B. Nothing here changes a registered statistic until the re-base it describes is run and recorded.

## 1. Where the campaign draws random numbers today

Twenty-four sites, all in `backtest/`. Every one seeds a fresh generator from a small integer and draws over an array whose length is the whole tape or the whole journal.

| Kind | Sites | What is drawn |
|---|---|---|
| Random-entry books | `signal_points.baseline_fires` (the B-RANDOM members, seeds 60–79) | entry bar indices by `choice(n, k)` over the whole tape of a leg, then a direction per entry |
| Random directions | `underwater_census` (random-thesis controls, seeds 60–79), `cofire_reread` | a sign per campaign or per cell |
| Label permutation, whole field | `per_market_watch` (two nulls), `vol_regime`, `row_review.stratum_null`, `zone_census_v3` | one permutation of every row of a leg and window |
| Label permutation, within strata | `capture_study` (two), `journal_survey`, `underwater_census`, `h6_refinement`, `trade_forensics`, `narrative_survey` (two), `event_clock`, `row_review.day_null` | one permutation per stratum, strata visited in dictionary order |
| Day-map permutation | `open_pause`, `stress_organ` | one permutation of the leg's covered days |
| Subset draw | `zone_anatomy` | `choice` of rows inside each session stratum |
| Bootstrap | `vol_floor` (one fixed seed) | index matrix with replacement |
| Sub-sampling | `expansion` (two) | a 1,500 or 3,000 row sample |

Two properties of this arrangement matter:

- **A draw depends on the length of the array.** `choice(n, k)` and `permutation(n)` return unrelated values for `n` and `n + 1`. Appending one session to the tape therefore changes every B-RANDOM entry on every earlier day, and every permuted label of every earlier row. Nothing is wrong with any single run; but no earlier result can be kept when tape arrives, and two workers given halves of a job cannot reproduce the whole.
- **A draw depends on visit order.** Where one generator is walked across strata, the stratum visited second gets numbers that depend on the size of the first.

The append-invariance pin of A4 is expected to fail on the B-RANDOM books for the first reason. That is recorded here as a prediction, not yet as a finding.

## 2. The re-base: one stream per (artifact, seed, leg, session)

A new module, `engine/rng.py`, is the only place a generator is made.

- **Key.** `stream(artifact, seed, leg, session)` returns a NumPy `Generator` on `PCG64(SeedSequence([h(artifact), seed, h(leg), yyyymmdd]))`, where `h` is a fixed 32-bit hash of the name and `session` is the native session date of the leg. The four parts are the plan's. `artifact` is the registered name of the null or book (for example `signal_points.B-RANDOM`), not the module path, so a refactor does not move a stream.
- **Random-entry books.** Each session of a leg draws its own entries from its own stream: the number of entries is the session's bar count divided by the registered interval (60 bars), drawn without replacement inside the session, directions from the same stream. A session's entries then never change when tape is appended before or after it.
- **Permutations.** A permutation is built by the random-key method: every row gets one uniform number from the stream of its own (leg, session), in the row's fixed order inside the session; the permutation is the rank order of those numbers inside the field or stratum being permuted. A row's number never changes when rows are appended, removed or split across workers; the permutation of any stratum is uniform; strata no longer share a generator, so visit order stops mattering.
- **Day-map permutations** use one number per (leg, day) from that day's stream, ranked the same way.
- **Bootstrap and sub-sampling** take their index draws from the stream of (artifact, seed, leg, `0`), since they are not session-local; they are listed so that nothing still calls `RandomState`.
- **Kernels contain no generator.** Every draw (entry indices, directions, permutation ranks, bootstrap indices) is produced in Python by `engine/rng.py` and passed in as an array. A pin greps the kernels and the hot loops for any generator call.
- **Seeds keep their registered values and order** (book seeds 60–79; null seeds 0–99 or as each module registers). Only the mapping from seed to numbers changes.

## 3. What the re-base is expected to move

It is a **declared re-base**: a change of the random numbers behind registered nulls and floors, with no change to any rule, threshold or statistic definition.

| Expected | Artifacts |
|---|---|
| Byte-identical content | every artifact that reads no random draw: the journal's signal arms, the fires ledger, the stage-0 backtest files, the per-leg censuses without a null column |
| Moves | every statistic that reads a B-RANDOM book or a permutation null: floors, percentiles, selection nulls, bands, and every "clears / does not clear" that sits on one |
| Moves, by construction | the B-RANDOM rows of the journal: the books are stratified by session where they were uniform over the tape. The count per session becomes proportional to the session's length instead of random. This is a change of the null's construction as well as of its numbers, and A3 reads it as such |

The list of artifacts in the second and third rows is written to `tests/parity/P0/RANDOMISED.json` **before** the re-based run, from the artifact graph (every output downstream of a module that draws). The harness then holds the re-base to it: an artifact outside the list that moves fails; an artifact inside the list is reported with its delta.

The delta recorded in the register is, per randomised artifact: how many cells changed their clear/not-clear reading, the largest move of a floor or percentile, and the INSIGHTS crossed / died counts against `P0`.

## 4. The parity harness

- `python -m backtest.run parity-fixture P0 <run>` compares a run with the frozen fixture on content (register 160), class by class: deterministic artifacts must not differ; randomised ones are reported.
- A run is compared with `P0` only on `P0`'s tape. The store has moved since (the fixture is tape through 2026-12-24), so the harness run is a **fixture run**: the current source on the tape of the fixture's commit, written under `runs/fixture/<id>/`, never promoted, every file stamped with its grade and refused by the register, INSIGHTS, the status page and the dashboard exactly as a dev file is.
- Fixture runs are production-scale. They go through the start command, hold the production lock and queue one deep, like any campaign.

## 5. The constraint on B-B (Appendix 4, H1), stated before coding

**The incremental campaign is a per-bar engine with explicit state. It is not a cache in front of the batch.**

- One code path computes a bar: `step(state, bar) -> (state, events)`. The batch campaign is that function replayed over the tape; the incremental campaign is the same function resumed from a saved state; a future live path is the same function fed one bar at a time.
- **State is explicit and serialisable**: per leg, the rolling indicator windows, the session context, open positions and their stops, pending orders, the trailing-percentile buffers, and the position of every random stream consumed so far. Nothing a later bar needs may live in a module-level variable, a memoised frame or a file read behind the engine's back.
- **A checkpoint is a state at a session boundary**, keyed on (leg, session date, hash of that session's tape, hash of the state it started from, source tree, environment lock). Resuming from it and replaying the session must equal replaying from the first bar: this is the pin B-B is built against, on the dev slice first.
- **What this rules out:** content-hash caching of a module's output keyed on its inputs as the *mechanism* of incrementality. The plan's B-B text names such a cache key; under Appendix 4 it may still exist as storage for per-session outputs, but those outputs must be produced by the per-bar engine resumed from state, never by re-running a batch function on a window and trusting the edges.
- **Why the random streams come first:** a per-session stream is the only arrangement under which a resumed engine and a full replay draw the same numbers. Section 2 is therefore a precondition of this section, not a tidy-up.
- **What B-A does not do:** it does not build the per-bar engine. It freezes `P0`, re-bases the streams, measures the profile and hands B-B this note.

## 6. Order of work

1. Write `tests/parity/P0/RANDOMISED.json` from the graph.
2. Build `engine/rng.py` with its own pins (a stream is a pure function of its key; a row's key is unchanged by appending a session; a permutation built from keys is uniform; no `RandomState` or `default_rng` call survives outside `engine/rng.py`).
3. Move the twenty-four sites, one family at a time, dev-slice delta after each.
4. One fixture run on `P0`'s tape; harness result and delta into the register.
5. The profile table (per module, per leg, per null seed) from the dev slice and from the instrumented weekly run, for the machine decision (E4).
