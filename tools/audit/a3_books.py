"""A3 — the B-RANDOM books: construction, identical-management check,
stratified re-draws, 200-book ensemble. One leg (us30fut), full tape to
the journal's last bar, from the replay cached by a3_env.py.

    A3_CACHE=<dir> venv/bin/python tools/audit/a3_env.py --leg us30fut
    A3_CACHE=<dir> venv/bin/python tools/audit/a3_books.py

Audit only. Every simulation goes through `backtest.recipes.simulate`,
unchanged, with the recipe objects of the registered recipe set. Writes
only under review/A_fixtures/A3/. Audit seed 3003 for every re-draw;
the registered seeds 60..79 are used only through the production
`baseline_fires` (cached by a3_env.py).

Constructions of a random book compared here (labels used in the
write-up):
  CURRENT     signal_points.baseline_fires as registered
  STRAT       the same number of entries as CURRENT, allocated to
              (session, UTC clock hour) in proportion to the arm's own
              fires, uniform over the bars inside a stratum
  DAYSTRAT    the same number, allocated to (UTC date, session, hour)
              in proportion to the arm's fires: the book sits on the
              arm's days
  DAYSTRAT_N  one random bar in the same (date, session, hour) for each
              fire of the arm: the arm's own count and days
  DAYSTRAT_DIR  DAYSTRAT with the share of longs set to the arm's
"""
import csv
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import a3_env                                                # noqa: E402
from backtest.recipes import (RECIPE_SET_VERSION, RECIPE_SETS,  # noqa
                              simulate, specialize)
from backtest.sessions import sessions_of_index              # noqa: E402
from engine.store_loader import (lockbox_boundary, sealed_mask,  # noqa
                                 zones)

OUT = os.path.join(ROOT, "review", "A_fixtures", "A3")
LEG = "us30fut"
M = 60_000_000_000
AUDIT_SEED = 3003
RSET = RECIPE_SETS[RECIPE_SET_VERSION]
SEEDS = tuple(range(60, 80))
TREND_FAMILY = ("S0-H10", "S0-H14")
PLAIN_ARMS = ("R-OP2", "R-BE", "R-ARM15", "R-NOTRAIL")


def write_csv(name, rows, cols=None):
    cols = cols or list(rows[0])
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def write_json(name, obj):
    json.dump(obj, open(os.path.join(OUT, name), "w"), indent=1,
              sort_keys=True, default=str)


def mk(pairs, name="B-RANDOM"):
    return [{"ts": pd.Timestamp(int(t), tz="UTC"), "dir": int(d),
             "name": name} for t, d in pairs]


class World:
    def __init__(self):
        self.env, self.pack = a3_env.load(LEG)
        self.ts = self.env.ts
        self.n = len(self.ts)
        ix = pd.DatetimeIndex(pd.to_datetime(self.ts, utc=True))
        self.sess = np.asarray(sessions_of_index(ix))
        self.hour = np.asarray(ix.hour)
        self.date = np.asarray(ix.strftime("%Y-%m-%d"))
        b, gl = lockbox_boundary(), zones()["go_live"]
        self.lock = np.asarray((ix >= b) & (ix < gl))
        self.fwd = np.asarray(ix >= gl)
        self.sealed = np.asarray(sealed_mask(self.ts))
        self.b_ns, self.gl_ns = b.value, gl.value
        self.spread = self.pack["spread"]
        self.fires = {}
        for t, d, nm in self.pack["fires"]:
            self.fires.setdefault(nm, []).append((t, d))
        allf = sorted((t + M, d, nm) for t, d, nm in self.pack["fires"])
        self.all_fire_events = allf
        self.env.narr["opposing_signal_fire"] = [(t, d) for t, d, _ in allf]
        self.env.narr["opposing_sentence_fire"] = []
        self.s_u, self.s_id = np.unique(self.sess, return_inverse=True)
        self.strat = self.s_id * 24 + self.hour
        self.d_u, self.d_id = np.unique(self.date, return_inverse=True)
        self.daystrat = self.d_id.astype(np.int64) * 1000 + self.strat

    def bar_of(self, t_ns):
        return np.searchsorted(self.ts, t_ns, side="right") - 1

    def book_stats(self, trades):
        """Ex-lockbox member statistics, the trade layer's way: pts /
        ATR(15M) at entry, trades without an ATR dropped from the ATR
        median only."""
        rows = []
        for t in trades:
            e = pd.Timestamp(t["entry_ts"]).value
            if self.b_ns <= e < self.gl_ns:
                continue
            a = self.env.atr_at("15min", e)
            rows.append((e, t["pts"], a if a else np.nan, t["session"],
                         t["reason"], t["duration_min"], t["dir"]))
        if not rows:
            return None, rows
        pts = np.array([r[1] for r in rows])
        atr = np.array([r[2] for r in rows])
        x = pts / atr
        x = x[~np.isnan(x)]
        fw = np.array([r[0] >= self.gl_ns for r in rows])
        out = {"n": len(rows),
               "med_atr": float(np.median(x)) if len(x) else np.nan,
               "med_pts": float(np.median(pts)),
               "win": float((pts > 0).mean()),
               "n_fwd": int(fw.sum()),
               "med_pts_fwd": float(np.median(pts[fw])) if fw.any()
               else np.nan,
               "win_fwd": float((pts[fw] > 0).mean()) if fw.any()
               else np.nan,
               "sessions": len({pd.Timestamp(r[0], tz="UTC").date()
                                for r in rows})}
        by = {}
        for r in rows:
            by.setdefault(r[3], []).append(r[1])
        out["by_session"] = {k: float(np.median(v)) for k, v in by.items()}
        return out, rows

    def sim(self, pairs, arm):
        return simulate(mk(pairs), self.env, specialize(RSET[arm], LEG),
                        self.spread)

    # ---------------------------------------------------- the re-draws
    def redraw(self, kind, arm_pairs, k, rng):
        """One random book of `kind`. arm_pairs: the arm's fires."""
        ok = ~self.sealed
        ok[-1] = False
        fi = self.bar_of(np.array([t for t, _ in arm_pairs]))
        fi = fi[fi >= 0]
        key = self.strat if kind == "STRAT" else self.daystrat
        ku, kc = np.unique(key[fi], return_counts=True)
        if kind == "DAYSTRAT_N":
            alloc = kc
        else:
            alloc = rng.multinomial(k, kc / kc.sum())
        order = np.argsort(key, kind="stable")
        ks = key[order]
        lo = np.searchsorted(ks, ku, side="left")
        hi = np.searchsorted(ks, ku, side="right")
        idx = []
        for a, l, h in zip(alloc, lo, hi):
            if a == 0:
                continue
            cand = order[l:h]
            cand = cand[ok[cand]]
            if len(cand):
                idx.append(rng.choice(cand, size=min(a, len(cand)),
                                      replace=False))
        idx = np.sort(np.concatenate(idx))
        if kind == "DAYSTRAT_DIR":
            p = float(np.mean([d == 1 for _, d in arm_pairs]))
            dirs = np.where(rng.random(len(idx)) < p, 1, -1)
        else:
            dirs = rng.choice([-1, 1], size=len(idx))
        return list(zip(self.ts[idx], dirs))


def tv(a, b):
    """Total variation distance between two count vectors."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return 0.5 * float(np.abs(a / a.sum() - b / b.sum()).sum())


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--sections", default="1,2,3,4",
                    help="1 construction (always run), 2 identical "
                         "management, 3 stratified floors, 4 the 200-book "
                         "ensemble; a partial run merges into "
                         "books_summary.json")
    sections = ap.parse_args().sections.split(",")
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    W = World()
    env, pack = W.env, W.pack
    sp = os.path.join(OUT, "books_summary.json")
    S = json.load(open(sp)) if os.path.exists(sp) else {}
    S.update({"leg": LEG, "tape_to": pack["tape_to"], "bars_1m": W.n,
              "spread_constant": W.spread})

    # ---------------------------------------------- 1. construction facts
    k = max(1, W.n // 60)
    rs = np.random.RandomState(60)
    idx = np.sort(rs.choice(W.n, size=k, replace=False))
    m0 = pack["brandom"][0]
    S["construction"] = {
        "k_drawn_per_member": k,
        "member_seed60_fires_after_sealed_filter": len(m0),
        "redrawn_here_equals_cached_member": bool(
            [int(t) for t, _ in m0]
            == [int(x) for x in W.ts[idx][~W.sealed[idx]]]),
        "bars_in_lockbox_span": int(W.lock.sum()),
        "seed60_fires_in_lockbox_span": int(W.lock[idx].sum()),
        "bars_in_unspent_sealed_window": int(W.sealed.sum()),
        "bars_by_session_share": {
            s: round(float((W.sess == s).mean()), 4) for s in W.s_u},
        "seed60_fires_by_session_share": {
            s: round(float((W.sess[idx] == s).mean()), 4) for s in W.s_u},
    }
    store = pd.read_csv(os.path.join(ROOT, "clean_finsa",
                                     f"{LEG}_1min.csv"),
                        usecols=["time", "in_cash"])
    cash = dict(zip(pd.to_datetime(store["time"], utc=True).dt.as_unit(
        "ns").astype("int64").to_numpy(), store["in_cash"].to_numpy()))
    incash = np.array([bool(cash.get(int(t), False)) for t in W.ts])
    S["construction"]["bars_in_cash_hours_share"] = round(
        float(incash.mean()), 4)
    S["construction"]["seed60_fires_in_cash_hours_share"] = round(
        float(incash[idx].mean()), 4)

    # A0 fixture: seed 60 under R-SCALP-H6
    tr = W.sim(m0, "R-SCALP-H6")
    st, rows = W.book_stats(tr)
    fx = pd.read_csv(os.path.join(ROOT, "tests", "fixtures", "A0",
                                  "brandom_book_us30fut_seed60.csv"))
    mine = sorted((pd.Timestamp(r[0], tz="UTC"), round(r[1], 2))
                  for r in rows)
    theirs = sorted((pd.Timestamp(a), round(float(b), 2))
                    for a, b in zip(fx["entry_ts"], fx["pts"]))
    S["a0_fixture_reproduction"] = {
        "fixture_rows": len(theirs), "rebuilt_rows": len(mine),
        "identical_entry_and_points": mine == theirs}
    # the journal's own scalp rows
    j = pd.read_csv(os.path.join(ROOT, "reports", "trades.csv"),
                    comment="#")
    j = j[j["instrument"] == LEG]
    sig = W.sim(W.fires["S0-H6"], "R-SCALP-H6")
    jr = j[j["variant"] == "R-SCALP-H6"]
    S["journal_reproduction_scalp"] = {
        "journal_rows": len(jr), "rebuilt_rows": len(sig),
        "identical_entry_and_points": sorted(
            (pd.Timestamp(a), round(float(b), 2))
            for a, b in zip(jr["open_ts"], jr["points"])) == sorted(
            (pd.Timestamp(t["entry_ts"]), t["pts"]) for t in sig)}

    # the skip rule, per arm, seed 60
    skip = []
    for arm in ("R-SCALP-H6", "R-OP2", "R-BE", "R-ARM15", "R-NOTRAIL",
                "R-H1-OWNCURVE", "R-H1-KNIFE", "R-H1-DELAY3"):
        tr = W.sim(m0, arm)
        ei = W.bar_of(np.array([pd.Timestamp(t["entry_ts"]).value
                                for t in tr]))
        fi = W.bar_of(np.array([t for t, _ in m0]))
        row = {"arm": arm, "fires_offered": len(m0), "trades": len(tr),
               "share_skipped": round(1 - len(tr) / len(m0), 3),
               "median_hold_min": float(np.median(
                   [t["duration_min"] for t in tr])),
               "tv_offered_vs_taken_session_hour": round(tv(
                   np.bincount(W.strat[fi], minlength=120) + 1e-9,
                   np.bincount(W.strat[ei], minlength=120) + 1e-9), 3)}
        for s in W.s_u:
            row[f"offered_{s}"] = round(float((W.sess[fi] == s).mean()), 3)
            row[f"taken_{s}"] = round(float((W.sess[ei] == s).mean()), 3)
        row["exits"] = json.dumps(pd.Series(
            [t["reason"] for t in tr]).value_counts().to_dict())
        skip.append(row)
    write_csv("books_skip_rule.csv", skip)

    # ------------------------------------ 2. identical-management check
    def geometry(trades, label):
        bad, n_t, n_s = 0, 0, 0
        for t in trades:
            e = pd.Timestamp(t["entry_ts"]).value
            a = env.atr_at("15min", e)
            dist = abs(t["exit"] - t["entry"])
            if t["reason"] == "target":
                n_t += 1
                bad += abs(dist - 0.5 * a) > 1e-6
            elif t["reason"] == "stop":
                n_s += 1
                bad += abs(dist - 2.5 * a) > 1e-6
        return {"book": label, "trades": len(trades), "target_exits": n_t,
                "stop_exits": n_s,
                "exits_off_the_registered_distance": int(bad),
                "exit_reasons": pd.Series([t["reason"] for t in trades]
                                          ).value_counts().to_dict()}
    ident = {"geometry_R-SCALP-H6": [
        geometry(W.sim(m0, "R-SCALP-H6"), "B-RANDOM seed 60"),
        geometry(sig, "S0-H6 fires (the arm)")]}
    jb = json.load(open(os.path.join(ROOT, "reports", "scoreboard",
                                     "journal_baselines.json")))["floors"]
    same = {}
    for a, b in (("R-SCALP-H6", "R-SCALP-H6-REF"),
                 ("R-ARM15", "R-H1-CONFIRM"), ("R-ARM15", "R-H1-DELAY3"),
                 ("R-NEXIT-EARLY", "R-NEXIT-FULL")):
        cells = eq = 0
        for leg, fl in jb.items():
            for key, v in fl.items():
                var, bn, sess = key.split("|")
                if var == a and bn == "B-RANDOM":
                    cells += 1
                    eq += fl.get(f"{b}|{bn}|{sess}") == v
        same[f"{a} vs {b}"] = {"leg_x_session_cells": cells,
                               "byte_identical_member_medians": eq}
    ident["emitted_floors_identical_between_arms"] = same
    ident["recipe_stages_identical"] = {
        "R-SCALP-H6 == R-SCALP-H6-REF":
            RSET["R-SCALP-H6"]["stages"] == RSET["R-SCALP-H6-REF"]["stages"],
        "R-ARM15 == R-H1-CONFIRM":
            RSET["R-ARM15"]["stages"] == RSET["R-H1-CONFIRM"]["stages"]}
    # emitted session floors rebuilt (plain arms, 20 members)
    rep = {"cells": 0, "match": 0}
    member_cache = {}

    def current_members(arm):
        if arm not in member_cache:
            member_cache[arm] = [W.book_stats(W.sim(m, arm))[0]
                                 for m in pack["brandom"]]
        return member_cache[arm]
    for arm in ("R-SCALP-H6", "R-ARM15", "R-NOTRAIL", "R-OP2", "R-BE",
                "R-H1-OWNCURVE", "R-H1-KNIFE"):
        mem = current_members(arm)
        for s in W.s_u:
            pub = jb[LEG].get(f"{arm}|B-RANDOM|{s}")
            mine = [round(x["by_session"][s], 3) for x in mem
                    if s in x["by_session"]]
            rep["cells"] += 1
            rep["match"] += pub == mine
    ident["emitted_session_floors_rebuilt_us30fut"] = rep
    if "2" in sections:
        # the narrative-exit input: a signal row never sees its own
        # sentence's fires; a random book sees every fire
        t1 = time.time()
        narr_rows = []
        full = [(t, d) for t, d, _ in W.all_fire_events]
        for label, drop in (("as the floor is built (every fire)", None),
                            ("as an S1-H11 row is managed", "S1-H11"),
                            ("as an S0-H1 row is managed", "S0-H1")):
            env.narr["opposing_signal_fire"] = [
                (t, d) for t, d, nm in W.all_fire_events if nm != drop]
            st, rows = W.book_stats(W.sim(m0, "R-NEXIT-EARLY"))
            reasons = pd.Series([r[4] for r in rows]).value_counts().to_dict()
            narr_rows.append({
                "opposing_signal_fire_stream": label,
                "events_in_stream": len(env.narr["opposing_signal_fire"]),
                "trades": st["n"], "median_pts_atr": round(st["med_atr"], 4),
                "median_pts": round(st["med_pts"], 2),
                "win_rate": round(st["win"], 3),
                "narrative_exits": reasons.get("narrative", 0),
                "exits": json.dumps(reasons)})
        env.narr["opposing_signal_fire"] = full
        write_csv("mgmt_narrative_stream.csv", narr_rows)
        ident["narrative_stream_seconds"] = round(time.time() - t1)
    else:
        ident["narrative_stream_seconds"] = S.get(
            "identical_management", {}).get("narrative_stream_seconds")
    S["identical_management"] = ident
    print(f"sections 1-2 done {round(time.time() - t0)}s", flush=True)

    if "3" in sections:
        # --------------------------------------- 3. fire distributions
        pooled = np.concatenate([W.bar_of(np.array([t for t, _ in m]))
                                 for m in pack["brandom"]])
        dist_rows, tvs = [], []
        groups = {"S0-H6 (scalp pair)": W.fires["S0-H6"],
                  "S0-H1 (H1 arms)": W.fires["S0-H1"],
                  "all sentences": [p for v in W.fires.values() for p in v]}
        for nm, v in W.fires.items():
            if len(v) >= 100:
                groups.setdefault(nm, v)
        base_sh = np.bincount(W.strat[pooled], minlength=120)
        base_day = np.bincount(W.d_id[pooled], minlength=len(W.d_u))
        for nm, v in groups.items():
            fi = W.bar_of(np.array([t for t, _ in v]))
            sh = np.bincount(W.strat[fi], minlength=120)
            row = {"fires_of": nm, "fires": len(v),
                   "long_share": round(float(np.mean([d == 1 for _, d in v])),
                                       3),
                   "days_with_a_fire": int(len(set(W.d_id[fi]))),
                   "tv_session_hour_vs_brandom": round(tv(sh, base_sh), 3),
                   "tv_day_vs_brandom": round(tv(
                       np.bincount(W.d_id[fi], minlength=len(W.d_u)),
                       base_day), 3)}
            for s in W.s_u:
                row[f"share_{s}"] = round(float((W.sess[fi] == s).mean()), 3)
            tvs.append(row)
        row = {"fires_of": "B-RANDOM (20 members pooled)", "fires": len(pooled),
               "long_share": 0.5, "days_with_a_fire": int(len(set(
                   W.d_id[pooled]))), "tv_session_hour_vs_brandom": 0.0,
               "tv_day_vs_brandom": 0.0}
        for s in W.s_u:
            row[f"share_{s}"] = round(float((W.sess[pooled] == s).mean()), 3)
        tvs.insert(0, row)
        write_csv("fire_distribution_summary.csv", tvs)
        for si, s in enumerate(W.s_u):
            for h in range(24):
                c = si * 24 + h
                if base_sh[c] == 0:
                    continue
                r = {"session": s, "utc_hour": h,
                     "tape_bars_share": round(float(
                         (W.strat == c).mean()), 5),
                     "brandom_share": round(base_sh[c] / base_sh.sum(), 5)}
                for nm in ("S0-H6 (scalp pair)", "S0-H1 (H1 arms)",
                           "all sentences"):
                    fi = W.bar_of(np.array([t for t, _ in groups[nm]]))
                    r[nm] = round(float((W.strat[fi] == c).mean()), 5)
                dist_rows.append(r)
        write_csv("fire_distribution_us30fut.csv", dist_rows)

        # ------------------------------- 3b. floors: current vs stratified
        def floor_of(members):
            mem = [m for m in members if m]
            g = lambda key: np.array([m[key] for m in mem])
            return {"members": len(mem),
                    "n_median": float(np.median(g("n"))),
                    "sessions_median": float(np.median(g("sessions"))),
                    "floor_med_atr": float(np.median(g("med_atr"))),
                    "floor_min_atr": float(g("med_atr").min()),
                    "floor_max_atr": float(g("med_atr").max()),
                    "floor_med_pts": float(np.median(g("med_pts"))),
                    "floor_max_pts": float(g("med_pts").max()),
                    "floor_win_median": float(np.median(g("win"))),
                    "floor_win_min": float(g("win").min()),
                    "floor_win_max": float(g("win").max()),
                    "floor_fwd_med_pts": float(np.nanmedian(g("med_pts_fwd"))),
                    "floor_fwd_win": float(np.nanmedian(g("win_fwd")))}

        grid = [("R-SCALP-H6", "S0-H6",
                 ("STRAT", "DAYSTRAT", "DAYSTRAT_N", "DAYSTRAT_DIR"))]
        for arm in ("R-H1-OWNCURVE", "R-H1-KNIFE", "R-H1-DELAY3",
                    "R-H1-DELAY10"):
            grid.append((arm, "S0-H1", ("STRAT", "DAYSTRAT", "DAYSTRAT_N")))
        for nm, v in sorted(W.fires.items()):
            ls = float(np.mean([d == 1 for _, d in v]))
            if nm in TREND_FAMILY or ls >= 0.8 or len(v) < 100:
                continue
            for arm in PLAIN_ARMS:
                grid.append((arm, nm, ("STRAT", "DAYSTRAT")))
        out, mrows, sess_rows = [], [], []
        for gi, (arm, sent, kinds) in enumerate(grid):
            pairs = W.fires[sent]
            a_st, _ = W.book_stats(W.sim(pairs, arm))
            cur = current_members(arm)
            sets = {"CURRENT": cur}
            for ki, kind in enumerate(("STRAT", "DAYSTRAT", "DAYSTRAT_N",
                                       "DAYSTRAT_DIR")):
                if kind not in kinds:
                    continue
                mem = []
                for seed in SEEDS:
                    rng = np.random.default_rng(
                        [AUDIT_SEED, 7, ki, seed,
                         int(sent.split("-H")[1]), int(sent[1])])
                    mem.append(W.book_stats(W.sim(
                        W.redraw(kind, pairs, k, rng), arm))[0])
                sets[kind] = mem
            for kind, mem in sets.items():
                fl = floor_of(mem)
                out.append({
                    "arm": arm, "sentence": sent, "book": kind,
                    "arm_n": a_st["n"], "arm_sessions": a_st["sessions"],
                    "arm_med_atr": round(a_st["med_atr"], 4),
                    "arm_med_pts": round(a_st["med_pts"], 2),
                    "arm_win": round(a_st["win"], 3),
                    **{k_: round(v_, 4) for k_, v_ in fl.items()},
                    "clearance_atr": round(a_st["med_atr"]
                                           - fl["floor_max_atr"], 4),
                    "clears_full_range": bool(a_st["med_atr"]
                                              > fl["floor_max_atr"]),
                    "above_floor_median": bool(a_st["med_atr"]
                                               > fl["floor_med_atr"]),
                    "win_above_member_max": bool(a_st["win"]
                                                 > fl["floor_win_max"])})
                for si, m in enumerate(mem):
                    if m and arm in ("R-SCALP-H6", "R-H1-KNIFE"):
                        mrows.append({"arm": arm, "sentence": sent,
                                      "book": kind, "seed": SEEDS[si],
                                      "n": m["n"], "sessions": m["sessions"],
                                      "med_atr": round(m["med_atr"], 4),
                                      "med_pts": round(m["med_pts"], 2),
                                      "win": round(m["win"], 3)})
                if arm == "R-SCALP-H6":
                    for s in W.s_u:
                        v = [m["by_session"][s] for m in mem
                             if m and s in m["by_session"]]
                        if v:
                            sess_rows.append({
                                "arm": arm, "book": kind, "session": s,
                                "members": len(v),
                                "arm_med_pts": round(
                                    a_st["by_session"].get(s, np.nan), 2),
                                "floor_med_pts": round(float(np.median(v)), 2),
                                "floor_min_pts": round(min(v), 2),
                                "floor_max_pts": round(max(v), 2)})
            if gi % 10 == 0:
                print(f"  grid {gi + 1}/{len(grid)} "
                      f"{round(time.time() - t0)}s", flush=True)
        write_csv("stratified_floors.csv", out)
        write_csv("stratified_members.csv", mrows)
        write_csv("stratified_session_floors_scalp.csv", sess_rows)
        # emitted grades for the same cells
        gr = pd.read_csv(os.path.join(ROOT, "reports", "management_grades.csv"),
                         comment="#")
        gr = gr[gr["instrument"] == LEG].set_index(["variant", "sentence_id"])
        chk = {"cells": 0, "floor_max_matches_emitted": 0,
               "arm_median_matches_emitted": 0}
        for r in out:
            if r["book"] != "CURRENT" or (r["arm"], r["sentence"]) \
                    not in gr.index:
                continue
            e = gr.loc[(r["arm"], r["sentence"])]
            chk["cells"] += 1
            chk["floor_max_matches_emitted"] += int(abs(
                e["floor_max_atr"] - r["floor_max_atr"]) < 1e-4)
            chk["arm_median_matches_emitted"] += int(abs(
                e["median_pts_atr"] - r["arm_med_atr"]) < 1e-4)
        S["grades_reproduction_us30fut"] = chk
        flips = {}
        cur = {(r["arm"], r["sentence"]): r for r in out
               if r["book"] == "CURRENT"}
        for kind in ("STRAT", "DAYSTRAT", "DAYSTRAT_N", "DAYSTRAT_DIR"):
            rr = [r for r in out if r["book"] == kind]
            if not rr:
                continue
            c = [cur[(r["arm"], r["sentence"])] for r in rr]
            flips[kind] = {
                "cells": len(rr),
                "clear_current": sum(x["clears_full_range"] for x in c),
                "clear_this_book": sum(r["clears_full_range"] for r in rr),
                "clear_current_only": sum(
                    x["clears_full_range"] and not r["clears_full_range"]
                    for x, r in zip(c, rr)),
                "clear_this_book_only": sum(
                    r["clears_full_range"] and not x["clears_full_range"]
                    for x, r in zip(c, rr)),
                "median_shift_floor_med_atr": round(float(np.median(
                    [r["floor_med_atr"] - x["floor_med_atr"]
                     for x, r in zip(c, rr)])), 4),
                "median_shift_floor_max_atr": round(float(np.median(
                    [r["floor_max_atr"] - x["floor_max_atr"]
                     for x, r in zip(c, rr)])), 4),
                "median_range_width_ratio": round(float(np.median(
                    [(r["floor_max_atr"] - r["floor_min_atr"])
                     / max(x["floor_max_atr"] - x["floor_min_atr"], 1e-9)
                     for x, r in zip(c, rr)])), 3)}
        S["stratified_grid"] = flips
        print(f"section 3 done {round(time.time() - t0)}s", flush=True)

    if "4" in sections:
        # ------------------------------------------- 4. the 200-book ensemble
        ens = []
        for arm, sent in (("R-SCALP-H6", "S0-H6"), ("R-ARM15", None),
                          ("R-NOTRAIL", None), ("R-OP2", None),
                          ("R-H1-KNIFE", "S0-H1")):
            mem = []
            for seed in range(60, 260):
                r_ = np.random.RandomState(seed)
                ix = np.sort(r_.choice(W.n, size=k, replace=False))
                dirs = r_.choice([-1, 1], size=len(ix))
                keep = ~W.sealed[ix]
                mem.append(W.book_stats(W.sim(
                    list(zip(W.ts[ix][keep], dirs[keep])), arm))[0])
            x = np.array([m["med_atr"] for m in mem])
            w = np.array([m["win"] for m in mem])
            a_med = (W.book_stats(W.sim(W.fires[sent], arm))[0]["med_atr"]
                     if sent else None)
            ens.append({
                "arm": arm,
                "first20_equals_registered_members": bool(np.allclose(
                    x[:20], [m["med_atr"] for m in current_members(arm)])),
                "med20": round(float(np.median(x[:20])), 4),
                "min20": round(float(x[:20].min()), 4),
                "max20": round(float(x[:20].max()), 4),
                "med200": round(float(np.median(x)), 4),
                "min200": round(float(x.min()), 4),
                "max200": round(float(x.max()), 4),
                "p95_200": round(float(np.percentile(x, 95)), 4),
                "p97.5_200": round(float(np.percentile(x, 97.5)), 4),
                "sd_of_member_median": round(float(x.std(ddof=1)), 4),
                "rank_of_max20_in_200_pct": round(100 * float(
                    np.mean(x < x[:20].max())), 1),
                "blocks_of_20_max_min": round(float(min(
                    x[i:i + 20].max() for i in range(0, 200, 20))), 4),
                "blocks_of_20_max_max": round(float(max(
                    x[i:i + 20].max() for i in range(0, 200, 20))), 4),
                "win_med200": round(float(np.median(w)), 3),
                "win_max20": round(float(w[:20].max()), 3),
                "win_max200": round(float(w.max()), 3),
                "arm_sentence": sent,
                "arm_med_atr": None if a_med is None else round(a_med, 4)})
        write_csv("ensemble_200.csv", ens)
    S["seconds"] = round(time.time() - t0)
    write_json("books_summary.json", S)
    print(json.dumps(S, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main()
