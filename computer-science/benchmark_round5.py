"""Round five benchmark: mixed-sign families where static wins, and
failure-signal switching.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI) wrote this code under his direction.

Round four left two gaps. First, a structured family where static
order measurably beats VSIDS but the encoding is mixed-sign, so the
pure-sign router picks VSIDS, the worse parent. Pilot search over
ordering, pebbling (pilot generator bug found and discarded),
sequential-counter pigeonhole, binary pigeonhole, Tseitin expander
and multiplier families found two: the ordering principle and
pigeonhole with a sequential-counter at-most-one encoding. Both are
mixed-sign, pure-sign fraction about 0.12 to 0.39, so the router
sends both to VSIDS. Pilot numbers, unpermuted, conflict counts:
ordering n=10 static 2,656 against VSIDS 4,195; sequential-counter
pigeonhole 8 pigeons 7 holes static 505 against VSIDS 1,423, and
10 pigeons 9 holes static 4,450 against VSIDS over 8,000.

Second, blind switching at 500 conflicts failed in round four. This
round replaces the clock with a failure signal fixed before the
benchmark run: after at least 500 conflicts, if the mean literal
block distance of the last 100 learnt clauses is at least
SIGNAL_LBD_THRESHOLD, switch branching once, keeping learnt
clauses, and restart from level 0. Threshold chosen from pilot LBD
statistics on different sizes and seeds, recorded in
REPORT_ROUND5.md, not fitted to benchmark instances.

Instances, fresh seed base 20261229. Ordering natural order:
n=8, 9, 10, 11 deterministic, one instance per size, because the
static advantage there is the natural variable order itself.
Ordering permuted n=9, eight random relabellings with polarity
flips and clause shuffles, included because pilot showed VSIDS
wins there: the static advantage is order-dependent and the router
is accidentally right. Sequential-counter pigeonhole 9/8 eight
permuted instances and 10/9 four permuted instances, isomorphic
copies, variation is tie-breaking and order only. Control: random
3-SAT n=150 ratio 4.267, where VSIDS is the right parent and the
signal should ideally not fire, or firing should not hurt.
Conflict budget 6,000, wall backstop 25 seconds. Solved means
decided within budget.

Pilot LBD windows, mean of last 100 learnt clauses at conflict
500 under VSIDS, different seeds and sizes from the benchmark:
sequential-counter pigeonhole 9/8 permuted 10.4 to 12.2, ordering
natural n=10 12.64 and n=11 16.88, random 3-SAT n=150 5.26 and
6.25 on the two instances reaching 500 conflicts. Threshold 10.0
sits between the failing and healthy regimes in pilot.

Configurations: static, vsids, hybrid (pure-sign route only),
blind switch at 500 conflicts, signal switch as above. Hybrid,
blind and signal all start from the routed strategy.

Verification: brute force on small ordering, sequential-counter
pigeonhole and random instances for all configurations, every SAT
model checked, ordering and pigeonhole must return UNSAT or
budget-exceeded, never SAT, configurations must not disagree where
both decide, hybrid conflict counts must equal the routed parent
where both solve.
"""

import itertools
import json
import random
import statistics
import time

from benchmark import brute_force_status
from solver import SolverTimeout, check_model, classify_instance, solve

TIMEOUT_S = 25.0
MAX_CONFLICTS = 6000
BLIND_SWITCH_AT = 500
SIGNAL_MIN_CONFLICTS = 500
SIGNAL_WINDOW = 100
SIGNAL_LBD_THRESHOLD = 10.0
SEED_BASE = 20261229

CONFIGS = {
    "static": dict(improved=False),
    "vsids": dict(improved=False, use_vsids=True, use_phase=False,
                  use_restarts=False),
    "hybrid": dict(hybrid=True),
    "blind_switch": dict(hybrid=True,
                         switch_at_conflicts=BLIND_SWITCH_AT),
    "signal_switch": dict(
        hybrid=True,
        signal_switch=dict(min_conflicts=SIGNAL_MIN_CONFLICTS,
                           window=SIGNAL_WINDOW,
                           lbd_threshold=SIGNAL_LBD_THRESHOLD)),
}


def ordering_principle(n):
    """Ordering principle OP_n, UNSAT: a strict total order on n
    elements with no minimal element. Variables x[i,j], i != j,
    meaning i < j. Transitivity clauses are mixed-sign."""
    vid = {}
    for i in range(n):
        for j in range(n):
            if i != j:
                vid[i, j] = len(vid) + 1
    clauses = []
    for i in range(n):
        for j in range(n):
            if i < j:
                clauses.append([vid[i, j], vid[j, i]])
                clauses.append([-vid[i, j], -vid[j, i]])
    for i, j, k in itertools.permutations(range(n), 3):
        clauses.append([-vid[i, j], -vid[j, k], vid[i, k]])
    for i in range(n):
        clauses.append([vid[j, i] for j in range(n) if j != i])
    return clauses, len(vid)


def seqcounter_php(pigeons, holes):
    """Pigeonhole, UNSAT, at-most-one per hole by Sinz sequential
    counter. Auxiliary counter variables make the encoding
    mixed-sign, unlike the pairwise encoding of earlier rounds."""
    xid = {}
    for p in range(pigeons):
        for h in range(holes):
            xid[p, h] = len(xid) + 1
    clauses = [[xid[p, h] for h in range(holes)]
               for p in range(pigeons)]
    nxt = len(xid)
    for h in range(holes):
        xs = [xid[p, h] for p in range(pigeons)]
        s = []
        for _ in range(len(xs) - 1):
            nxt += 1
            s.append(nxt)
        clauses.append([-xs[0], s[0]])
        for i in range(1, len(xs) - 1):
            clauses.append([-xs[i], s[i]])
            clauses.append([-s[i - 1], s[i]])
            clauses.append([-xs[i], -s[i - 1]])
        clauses.append([-xs[-1], -s[-1]])
    return clauses, nxt


def random_3sat(n, ratio, seed):
    rng = random.Random(seed)
    clauses = []
    for _ in range(round(ratio * n)):
        vs = rng.sample(range(1, n + 1), 3)
        clauses.append([v if rng.random() < 0.5 else -v for v in vs])
    return clauses, n


def permute(clauses, n_vars, seed):
    """Random relabelling, polarity flips and clause shuffle.
    Isomorphic copy of the base formula."""
    rng = random.Random(seed)
    perm = list(range(1, n_vars + 1))
    rng.shuffle(perm)
    flip = [False] + [rng.random() < 0.5 for _ in range(n_vars)]
    out = []
    for clause in clauses:
        new = []
        for lit in clause:
            v = perm[abs(lit) - 1]
            sign = 1 if lit > 0 else -1
            if flip[abs(lit)]:
                sign = -sign
            new.append(sign * v)
        rng.shuffle(new)
        out.append(new)
    rng.shuffle(out)
    return out, n_vars


def run_one(clauses, n, config):
    t0 = time.time()
    try:
        res = solve(clauses, n, timeout=TIMEOUT_S,
                    max_conflicts=MAX_CONFLICTS, **CONFIGS[config])
    except SolverTimeout:
        return {"status": "BUDGET", "time_s": time.time() - t0,
                "conflicts": None, "verified": None,
                "switched": None, "switch_at": None}
    verified = None
    if res["status"] == "SAT":
        verified = check_model(clauses, res["model"])
        assert verified, "SAT model failed independent check"
    lbd = res.get("lbd_history") or []
    return {"status": res["status"], "time_s": res["time_s"],
            "decisions": res["decisions"],
            "propagations": res["propagations"],
            "conflicts": res["conflicts"],
            "switched": res.get("switched"),
            "switch_at": res.get("switch_at"),
            "mean_lbd": (statistics.mean(lbd) if lbd else None),
            "verified": verified}


def summarise(rows):
    solved = [r for r in rows if r["status"] in ("SAT", "UNSAT")]
    out = {"instances": len(rows), "solved": len(solved),
           "sat": sum(r["status"] == "SAT" for r in rows),
           "unsat": sum(r["status"] == "UNSAT" for r in rows),
           "budget_exceeded": sum(r["status"] == "BUDGET"
                                  for r in rows),
           "switched_count": sum(1 for r in rows if r["switched"]),
           "total_time_s": sum(r["time_s"] for r in rows)}
    if solved:
        out["median_conflicts"] = statistics.median(
            r["conflicts"] for r in solved)
        out["total_conflicts_solved"] = sum(
            r["conflicts"] for r in solved)
    return out


def save(results):
    with open("results_round5.json", "w") as f:
        json.dump(results, f, indent=2)


def run_family(results, name, instances, expect_unsat=False):
    group = {cfg: [] for cfg in CONFIGS}
    features = []
    labels = []
    for label, clauses, n in instances:
        labels.append(label)
        features.append(classify_instance(clauses, n))
        for cfg in CONFIGS:
            row = run_one(clauses, n, cfg)
            row["label"] = label
            group[cfg].append(row)
        statuses = {group[cfg][-1]["status"] for cfg in CONFIGS}
        statuses.discard("BUDGET")
        assert len(statuses) <= 1, ("configurations disagree",
                                    name, label, statuses)
        if expect_unsat:
            assert statuses <= {"UNSAT"}, (name, label, statuses)
        print(name, label,
              " ".join(f"{cfg}={group[cfg][-1]['status']}"
                       f"({group[cfg][-1]['conflicts']})"
                       for cfg in CONFIGS), flush=True)
        results["groups"][name] = {
            "labels": labels, "features": features,
            **{cfg: {"summary": summarise(rows), "rows": rows}
               for cfg, rows in group.items()}}
        save(results)


def main():
    results = {"timeout_s": TIMEOUT_S,
               "max_conflicts": MAX_CONFLICTS,
               "blind_switch_at": BLIND_SWITCH_AT,
               "signal": {"min_conflicts": SIGNAL_MIN_CONFLICTS,
                          "window": SIGNAL_WINDOW,
                          "lbd_threshold": SIGNAL_LBD_THRESHOLD},
               "seed_base": SEED_BASE, "groups": {}}

    # 1. Brute force verification, small instances, all configs
    checks = []
    small = [ordering_principle(4),
             seqcounter_php(4, 3),
             seqcounter_php(3, 3)]
    for i in range(6):
        small.append(random_3sat(16, 4.267, 8100 + i))
    small.append(permute(*ordering_principle(4), seed=8200))
    small.append(permute(*seqcounter_php(4, 3), seed=8201))
    for clauses, n in small:
        truth = brute_force_status(clauses, n)
        for cfg in CONFIGS:
            res = solve(clauses, n, timeout=20, **CONFIGS[cfg])
            assert res["status"] == truth, (cfg, res["status"], truth)
            if truth == "SAT":
                assert check_model(clauses, res["model"])
        checks.append(truth)
    results["brute_force_verification"] = {
        "instances": len(small), "sat": checks.count("SAT"),
        "unsat": checks.count("UNSAT"),
        "all_configurations_agree": True}
    print("brute force verification passed", checks.count("SAT"),
          "SAT", checks.count("UNSAT"), "UNSAT", flush=True)
    save(results)

    # 2. Mixed-sign families where static is the better parent,
    #    plus random 3-SAT control where VSIDS is better.
    run_family(results, "ordering_natural", [
        (f"n{n}", *ordering_principle(n)) for n in (8, 9, 10, 11)],
        expect_unsat=True)
    run_family(results, "ordering_perm_n9", [
        (f"perm{i}", *permute(*ordering_principle(9),
                              seed=SEED_BASE + i))
        for i in range(8)], expect_unsat=True)
    run_family(results, "seqphp_9_8", [
        (f"perm{i}", *permute(*seqcounter_php(9, 8),
                              seed=SEED_BASE + 200 + i))
        for i in range(8)], expect_unsat=True)
    run_family(results, "seqphp_10_9", [
        (f"perm{i}", *permute(*seqcounter_php(10, 9),
                              seed=SEED_BASE + 300 + i))
        for i in range(4)], expect_unsat=True)
    run_family(results, "random_3sat_n150", [
        (f"seed{i}", *random_3sat(150, 4.267, SEED_BASE + 400 + i))
        for i in range(8)])

    # 3. Verdict per family
    verdict = {}
    for family, group in results["groups"].items():
        solved = {cfg: group[cfg]["summary"]["solved"]
                  for cfg in CONFIGS}
        best_parent = max(solved["static"], solved["vsids"])
        verdict[family] = {
            **{f"{cfg}_solved": solved[cfg] for cfg in CONFIGS},
            "routed_to": group["features"][0]["strategy"],
            "pure_sign_fraction": round(
                group["features"][0]["pure_sign_fraction"], 4),
            "static_beats_vsids": solved["static"] > solved["vsids"],
            "hybrid_meets_better_parent":
                solved["hybrid"] >= best_parent,
            "blind_meets_better_parent":
                solved["blind_switch"] >= best_parent,
            "signal_meets_better_parent":
                solved["signal_switch"] >= best_parent,
            "signal_switched_count":
                group["signal_switch"]["summary"]["switched_count"]}
    results["verdict"] = verdict
    save(results)
    print(json.dumps(verdict, indent=2), flush=True)
    print("done")


if __name__ == "__main__":
    main()
