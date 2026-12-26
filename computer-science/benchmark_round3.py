"""Round three benchmark: structure-aware hybrid branching.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI) wrote this code under his direction.

Success criterion, fixed in REPORT.md before this run: hybrid solves
at least as many as the better single strategy on each family, tested
prospectively on fresh seeds. Fresh seeds here use base 20261227,
round one used 20261226, so no benchmark instance repeats.

Configurations, all sharing one CDCL engine:
- static: round one baseline, static occurrence order, fixed phase.
- vsids: VSIDS activity alone, the round one ablation winner on
  random instances and loser on pigeonhole.
- hybrid: detector in solver.classify_instance picks static or vsids
  per instance from pure-sign clause fraction, threshold 0.6 fixed
  from theory before this run.

Verification: brute force on small instances for all three
configurations, every SAT model checked on the original clauses,
pigeonhole must return UNSAT or timeout, never SAT. Timeout counts
as not solved. Conflict counts are the stable metric, times are
shared CPU and noisy.
"""

import json
import statistics
import time

from benchmark import brute_force_status, pigeonhole, random_3sat
from solver import SolverTimeout, check_model, classify_instance, solve

TIMEOUT_S = 5.0
SEED_BASE = 20261227

CONFIGS = {
    "static": dict(improved=False),
    "vsids": dict(improved=False, use_vsids=True, use_phase=False,
                  use_restarts=False),
    "hybrid": dict(hybrid=True),
}


def run_one(clauses, n, config, timeout=TIMEOUT_S):
    t0 = time.time()
    try:
        res = solve(clauses, n, timeout=timeout, **CONFIGS[config])
    except SolverTimeout:
        return {"status": "TIMEOUT", "time_s": time.time() - t0,
                "decisions": None, "propagations": None,
                "conflicts": None, "verified": None}
    verified = None
    if res["status"] == "SAT":
        verified = check_model(clauses, res["model"])
        assert verified, "SAT model failed independent check"
    return {"status": res["status"], "time_s": res["time_s"],
            "decisions": res["decisions"],
            "propagations": res["propagations"],
            "conflicts": res["conflicts"],
            "restarts": res["restarts"], "verified": verified,
            "hybrid": res.get("hybrid")}


def summarise(rows):
    solved = [r for r in rows if r["status"] in ("SAT", "UNSAT")]
    out = {"instances": len(rows), "solved": len(solved),
           "sat": sum(r["status"] == "SAT" for r in rows),
           "unsat": sum(r["status"] == "UNSAT" for r in rows),
           "timeout": sum(r["status"] == "TIMEOUT" for r in rows),
           "total_time_s": sum(r["time_s"] for r in rows)}
    if solved:
        out["median_time_s"] = statistics.median(
            r["time_s"] for r in solved)
        out["median_conflicts"] = statistics.median(
            r["conflicts"] for r in solved)
        out["total_conflicts_solved"] = sum(
            r["conflicts"] for r in solved)
    return out


def save(results):
    with open("results_round3.json", "w") as f:
        json.dump(results, f, indent=2)


def main():
    results = {"timeout_s": TIMEOUT_S, "seed_base": SEED_BASE,
               "criterion": "hybrid solves at least as many as the "
                            "better single strategy on each family",
               "groups": {}}

    # 1. Brute force verification, fresh small instances, all configs
    checks = []
    for i in range(20):
        clauses = random_3sat(18, seed=9100 + i)
        truth = brute_force_status(clauses, 18)
        for config in CONFIGS:
            res = solve(clauses, 18, timeout=10, **CONFIGS[config])
            assert res["status"] == truth, (i, config, res, truth)
            if truth == "SAT":
                assert check_model(clauses, res["model"])
        checks.append(truth)
    clauses, n = pigeonhole(5)
    assert brute_force_status(clauses, n) == "UNSAT"
    for config in CONFIGS:
        assert solve(clauses, n, timeout=10,
                     **CONFIGS[config])["status"] == "UNSAT"
    results["brute_force_verification"] = {
        "random_n18_instances": 20,
        "sat": checks.count("SAT"), "unsat": checks.count("UNSAT"),
        "pigeonhole_5_brute_force": "UNSAT",
        "all_configurations_agree": True,
    }
    print("brute force verification passed", checks.count("SAT"),
          "SAT", checks.count("UNSAT"), "UNSAT", flush=True)
    save(results)

    # 2. Random 3-SAT, fresh seeds, n=150 and n=200
    for n, count in [(150, 10), (200, 8)]:
        group = {name: [] for name in CONFIGS}
        features = []
        for i in range(count):
            seed = SEED_BASE + 1000 * n + i
            clauses = random_3sat(n, seed=seed)
            features.append(classify_instance(clauses, n))
            for name in CONFIGS:
                row = run_one(clauses, n, name)
                row["seed"] = seed
                group[name].append(row)
            statuses = {group[name][-1]["status"] for name in CONFIGS}
            statuses.discard("TIMEOUT")
            assert len(statuses) <= 1, ("configurations disagree",
                                        seed, statuses)
            print(f"random n={n} {i+1}/{count} "
                  + " ".join(f"{name}={group[name][-1]['status']}"
                             for name in CONFIGS), flush=True)
            results["groups"][f"random_3sat_n{n}"] = {
                "features": features,
                **{name: {"summary": summarise(rows), "rows": rows}
                   for name, rows in group.items()}}
            save(results)

    # 3. Pigeonhole 6, 8, 10
    structured = []
    for pigeons in (6, 8, 10):
        clauses, n = pigeonhole(pigeons)
        entry = {"kind": "pigeonhole", "pigeons": pigeons, "vars": n,
                 "clauses": len(clauses), "expected": "UNSAT",
                 "features": classify_instance(clauses, n)}
        for name in CONFIGS:
            entry[name] = run_one(clauses, n, name)
            assert entry[name]["status"] in ("UNSAT", "TIMEOUT"), (
                pigeons, name, entry[name]["status"])
        structured.append(entry)
        print("pigeonhole", pigeons,
              " ".join(f"{name}={entry[name]['status']}"
                       for name in CONFIGS), flush=True)
        results["structured"] = structured
        save(results)

    # 4. Criterion check, computed from the recorded rows
    verdict = {}
    for family, group in results["groups"].items():
        best_parent = max(group["static"]["summary"]["solved"],
                          group["vsids"]["summary"]["solved"])
        verdict[family] = {
            "static_solved": group["static"]["summary"]["solved"],
            "vsids_solved": group["vsids"]["summary"]["solved"],
            "hybrid_solved": group["hybrid"]["summary"]["solved"],
            "criterion_met": (group["hybrid"]["summary"]["solved"]
                              >= best_parent),
        }
    pigeon = {name: sum(e[name]["status"] == "UNSAT"
                        for e in structured) for name in CONFIGS}
    verdict["pigeonhole"] = {
        "static_solved": pigeon["static"],
        "vsids_solved": pigeon["vsids"],
        "hybrid_solved": pigeon["hybrid"],
        "criterion_met": pigeon["hybrid"] >= max(pigeon["static"],
                                                 pigeon["vsids"]),
    }
    results["verdict"] = verdict
    save(results)
    print(json.dumps(verdict, indent=2), flush=True)
    print("done")


if __name__ == "__main__":
    main()
