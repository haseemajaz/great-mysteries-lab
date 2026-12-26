"""Round four benchmark: hybrid routing generalisation.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI) wrote this code under his direction.

Question: does the round three pure-sign router generalise to harder
families it was not built on, and does a fixed-budget mid-search
switch rescue families where routing picks the worse parent?

Families, fresh seed base 20261228, none used in earlier rounds:
- graph colouring 3 colours, n=100, average degree 4.3
- graph colouring 4 colours, n=80, average degree 8.5
- random 4-SAT n=55 at ratio 9.88
- random 5-SAT n=34 at ratio 21.117
- Tseitin grid formulas 4x4 and 5x5, odd charge, UNSAT by parity,
  mixed-sign encoding of a structured problem

Configurations: static, vsids, hybrid (route only), switch (route,
then switch branching once at 500 conflicts, keeping learnt
clauses). Switch budget 500 and conflict budget 4000 were fixed
before this run. Solved means decided within 4000 conflicts, with a
20 second wall backstop. Conflict budget is the primary metric
because wall time is shared CPU and noisy.

Verification: brute force on small instances of each generator for
all configurations, every SAT model checked, Tseitin must return
UNSAT or budget-exceeded, never SAT, configurations must not
disagree on status where both decide.
"""

import itertools
import json
import random
import statistics
import time

from benchmark import brute_force_status, graph_colouring
from solver import SolverTimeout, check_model, classify_instance, solve

TIMEOUT_S = 20.0
MAX_CONFLICTS = 4000
SWITCH_AT = 500
SEED_BASE = 20261228

CONFIGS = {
    "static": dict(improved=False),
    "vsids": dict(improved=False, use_vsids=True, use_phase=False,
                  use_restarts=False),
    "hybrid": dict(hybrid=True),
    "switch": dict(hybrid=True, switch_at_conflicts=SWITCH_AT),
}


def random_ksat(n, k, ratio, seed):
    rng = random.Random(seed)
    clauses = []
    for _ in range(round(ratio * n)):
        vs = rng.sample(range(1, n + 1), k)
        clauses.append([v if rng.random() < 0.5 else -v for v in vs])
    return clauses, n


def tseitin(g, charge_vertex=0):
    """Grid Tseitin formula. Odd total charge means UNSAT by parity."""
    edges = {}
    verts = [(i, j) for i in range(g) for j in range(g)]
    inc = {v: [] for v in verts}
    for i, j in verts:
        for di, dj in ((1, 0), (0, 1)):
            u = (i + di, j + dj)
            if u in inc:
                edges[((i, j), u)] = len(edges) + 1
                e = edges[((i, j), u)]
                inc[(i, j)].append(e)
                inc[u].append(e)
    clauses = []
    for idx, v in enumerate(verts):
        charge = 1 if idx == charge_vertex else 0
        es = inc[v]
        for bits in itertools.product([0, 1], repeat=len(es)):
            if sum(bits) % 2 != charge:
                clauses.append([e if b == 0 else -e
                                for e, b in zip(es, bits)])
    return clauses, len(edges)


def run_one(clauses, n, config):
    t0 = time.time()
    try:
        res = solve(clauses, n, timeout=TIMEOUT_S,
                    max_conflicts=MAX_CONFLICTS, **CONFIGS[config])
    except SolverTimeout:
        return {"status": "BUDGET", "time_s": time.time() - t0,
                "conflicts": None, "verified": None}
    verified = None
    if res["status"] == "SAT":
        verified = check_model(clauses, res["model"])
        assert verified, "SAT model failed independent check"
    return {"status": res["status"], "time_s": res["time_s"],
            "decisions": res["decisions"],
            "propagations": res["propagations"],
            "conflicts": res["conflicts"],
            "switched": res.get("switched"),
            "verified": verified}


def summarise(rows):
    solved = [r for r in rows if r["status"] in ("SAT", "UNSAT")]
    out = {"instances": len(rows), "solved": len(solved),
           "sat": sum(r["status"] == "SAT" for r in rows),
           "unsat": sum(r["status"] == "UNSAT" for r in rows),
           "budget_exceeded": sum(r["status"] == "BUDGET"
                                  for r in rows),
           "total_time_s": sum(r["time_s"] for r in rows)}
    if solved:
        out["median_conflicts"] = statistics.median(
            r["conflicts"] for r in solved)
        out["total_conflicts_solved"] = sum(
            r["conflicts"] for r in solved)
    return out


def save(results):
    with open("results_round4.json", "w") as f:
        json.dump(results, f, indent=2)


def run_family(results, name, instances):
    """instances: list of (label, clauses, n_vars)."""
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
               "switch_at_conflicts": SWITCH_AT,
               "seed_base": SEED_BASE, "groups": {}}

    # 1. Brute force verification, small instances, all configs
    checks = []
    small = []
    for i in range(8):
        small.append(random_ksat(16, 4, 9.88, 7100 + i))
        small.append(random_ksat(14, 5, 21.117, 7200 + i))
    for i in range(4):
        clauses, n, _ = graph_colouring(6, 0.5, 3, 7300 + i)
        small.append((clauses, n))
    small.append(tseitin(3))
    for clauses, n in small:
        truth = brute_force_status(clauses, n)
        for cfg in CONFIGS:
            res = solve(clauses, n, timeout=20, **CONFIGS[cfg])
            assert res["status"] == truth, (cfg, res, truth)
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

    # 2. Harder families, fresh seeds
    run_family(results, "colour3_n100_deg4.3", [
        (f"seed{i}", *graph_colouring(100, 4.3 / 99, 3,
                                      SEED_BASE + i)[:2])
        for i in range(8)])
    run_family(results, "colour4_n80_deg8.5", [
        (f"seed{i}", *graph_colouring(80, 8.5 / 79, 4,
                                      SEED_BASE + 100 + i)[:2])
        for i in range(8)])
    run_family(results, "random_4sat_n55", [
        (f"seed{i}", *random_ksat(55, 4, 9.88, SEED_BASE + 200 + i))
        for i in range(8)])
    run_family(results, "random_5sat_n34", [
        (f"seed{i}", *random_ksat(34, 5, 21.117, SEED_BASE + 300 + i))
        for i in range(8)])
    run_family(results, "tseitin_grid", [
        ("grid4_charge0", *tseitin(4, 0)),
        ("grid4_charge5", *tseitin(4, 5)),
        ("grid5_charge0", *tseitin(5, 0)),
        ("grid5_charge12", *tseitin(5, 12))])
    for row in results["groups"]["tseitin_grid"]["hybrid"]["rows"]:
        assert row["status"] in ("UNSAT", "BUDGET")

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
            "hybrid_meets_better_parent":
                solved["hybrid"] >= best_parent,
            "switch_meets_better_parent":
                solved["switch"] >= best_parent}
    results["verdict"] = verdict
    save(results)
    print(json.dumps(verdict, indent=2), flush=True)
    print("done")


if __name__ == "__main__":
    main()
