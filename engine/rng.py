"""The campaign's random numbers (Programme Plan B-A; docs/B_A_DESIGN.md;
register 160). THE ONLY PLACE A GENERATOR IS MADE.

One stream per (artifact, seed, leg, session):

    stream(artifact, seed, leg, session) -> numpy Generator

  artifact  the registered name of the null or book ("signal_points.B-RANDOM"),
            not a module path: a refactor must not move a stream
  seed      the registered seed (book seeds 60-79, null seeds as each
            module registers them) — values and order unchanged
  leg       the instrument slug ("" where a draw spans legs)
  session   the UTC date of the bar or of the row's open, as YYYYMMDD
            (0 where a draw is not session-local)

WHY. A draw made by choice(n, k) or permutation(n) on a whole tape depends
on n: append one session and every earlier draw changes. A stream keyed on
the session does not. So:

  * a random-entry book draws each session's entries from that session's
    stream (session_choice);
  * a permutation is built by the RANDOM-KEY method: every row gets one
    uniform number from the stream of its own (leg, session), in its fixed
    order inside the session (row_keys); the permutation of any field or
    stratum is the rank order of those numbers (permutation). A row's
    number never changes when rows are appended, dropped or split across
    workers, and strata no longer share a generator.

Kernels contain no generator: every draw is made here, in Python, and
passed in as an array (tests/test_rng.py pins that no RandomState or
default_rng call survives outside this file).
"""

import zlib

import numpy as np

__all__ = ["stream", "session_id", "row_groups", "row_keys", "permutation",
           "permute_within", "session_choice", "signs", "integers"]


def _h(name):
    """A fixed 32-bit hash of a name (crc32: stable across processes and
    Python versions, unlike hash())."""
    return zlib.crc32(str(name).encode("utf-8")) & 0xFFFFFFFF


def session_id(when):
    """YYYYMMDD as an int from a date, a Timestamp, or a string whose
    first ten characters are YYYY-MM-DD; 0 for None."""
    if when is None:
        return 0
    if isinstance(when, (int, np.integer)):
        return int(when)
    s = str(when)[:10]
    return int(s[0:4]) * 10000 + int(s[5:7]) * 100 + int(s[8:10])


def stream(artifact, seed, leg="", session=0):
    """The generator of one (artifact, seed, leg, session). A pure
    function of its key."""
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(
        [_h(artifact), int(seed), _h(leg), session_id(session)])))


def row_groups(legs, sessions):
    """(leg, session) -> the row positions holding it, in row order: the
    grouping row_keys walks. A null that draws many seeds over the same
    rows builds it once and passes it as `groups` (the keys are the
    same either way)."""
    groups = {}
    for i in range(len(legs)):
        groups.setdefault((legs[i], session_id(sessions[i])), []).append(i)
    return groups


def row_keys(artifact, seed, legs=None, sessions=None, groups=None):
    """One uniform number per row. `legs` and `sessions` are per-row
    sequences; rows of one (leg, session) take that stream's numbers in
    the order they appear. Appending rows of another session never
    changes an existing row's number. `groups` = row_groups(legs,
    sessions), built once by the caller, replaces the two sequences."""
    if groups is None:
        groups = row_groups(legs, sessions)
    n = sum(len(idx) for idx in groups.values())
    out = np.empty(n, dtype=float)
    for (leg, sess), idx in groups.items():
        out[idx] = stream(artifact, seed, leg, sess).random(len(idx))
    return out


def permutation(keys):
    """The permutation a set of row keys defines: position i takes the
    row whose key has rank i (stable on ties). Same contract as
    RandomState.permutation(n): an array of the indices 0..n-1."""
    return np.argsort(np.asarray(keys, dtype=float), kind="stable")


def permute_within(keys, strata):
    """A permutation of 0..n-1 that only moves rows inside their own
    stratum: within each stratum, the stratum's positions (in row order)
    receive its rows in key-rank order. `strata` is a per-row sequence of
    hashable labels."""
    keys = np.asarray(keys, dtype=float)
    out = np.arange(len(keys))
    groups = {}
    for i, s in enumerate(strata):
        groups.setdefault(s, []).append(i)
    for idx in groups.values():
        idx = np.asarray(idx)
        out[idx] = idx[np.argsort(keys[idx], kind="stable")]
    return out


def session_choice(artifact, seed, leg, session, n, k):
    """k distinct indices of range(n), sorted, and a direction (+1 / -1)
    for each — one session's random entries, from that session's stream
    alone."""
    g = stream(artifact, seed, leg, session)
    k = int(min(max(k, 0), n))
    idx = np.sort(g.choice(n, size=k, replace=False)) if k else \
        np.empty(0, dtype=int)
    dirs = g.choice(np.array([-1, 1]), size=k)
    return idx, dirs


def signs(artifact, seed, leg, session, n):
    """n directions (+1 / -1) from one stream."""
    return stream(artifact, seed, leg, session).choice(
        np.array([-1, 1]), size=int(n))


def integers(artifact, seed, leg, session, low, high, size):
    """Bootstrap indices (with replacement) from one stream."""
    return stream(artifact, seed, leg, session).integers(low, high,
                                                         size=size)
