"""Benchmark and verification for the Great Mysteries Lab SAT solver.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI) wrote this code under his direction.

Verification rules, fixed before running:
- Every SAT answer is checked by evaluating the assignment on the
  original clauses.
- Small instances are also decided by brute force enumeration with
  NumPy over all assignments, and both solver configurations must
  agree with brute force.
- Structured UNSAT instances with a known theorem, pigeonhole, must
  return UNSAT from both configurations.
- Timeout counts as not solved, never as UNSAT.
"""

import itertools
import json
import random
import statistics
import time

import numpy as np

from solver import SolverTimeout, check_model, solve

TIMEOUT_S = 5.0


def random_3sat(n, seed, ratio=4.26):
    rng = random.Random(seed)
    clauses = []
    for _ in range(round(ratio * n)):
        vs = rng.sample(range(1, n + 1), 3)
        clauses.append([v if rng.random() < 0.5 else -v for v in vs])
    return clauses


def pigeonhole(pigeons):
    """pigeons into pigeons-1 holes. UNSAT by the pigeonhole principle."""
    holes = pigeons - 1

    def var(p, h):
        return p * holes + h + 1

    clauses = []
    for p in range(pigeons):
        clauses.append([var(p, h) for h in range(holes)])
    for h in range(holes):
        for p1, p2 in itertools.combinations(range(pigeons), 2):
            clauses.append([-var(p1, h), -var(p2, h)])
    return clauses, pigeons * holes


def graph_colouring(nodes, edge_p, colours, seed):
    rng = random.Random(seed)
    edges = [(i, j) for i, j in itertools.combinations(range(nodes), 2)
             if rng.random() < edge_p]

    def var(node, c):
        return node * colours + c + 1

    clauses = []
    for node in range(nodes):
        clauses.append([var(node, c) for c in range(colours)])
        for c1, c2 in itertools.combinations(range(colours), 2):
            clauses.append([-var(node, c1), -var(node, c2)])
    for i, j in edges:
        for c in range(colours):
            clauses.append([-var(i, c), -var(j, c)])
    return clauses, nodes * colours, len(edges)


def brute_force_status(clauses, n):
    """Enumerate all 2^n assignments with NumPy. Small n only."""
    assignments = ((np.arange(1 << n, dtype=np.uint64)[:, None]
                    >> np.arange(n, dtype=np.uint64)) & 1).astype(bool)
    alive = np.ones(1 << n, dtype=bool)
    for clause in clauses:
        sat = np.zeros(1 << n, dtype=bool)
        for lit in clause:
            col = assignments[:, abs(lit) - 1]
            sat |= col if lit > 0 else ~col
        alive &= sat
        if not alive.any():
            return "UNSAT"
    return "SAT"


def run_one(clauses, n, improved, timeout=TIMEOUT_S):
    t0 = time.time()
    try:
        res = solve(clauses, n, improved=improved, timeout=timeout)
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
            "restarts": res["restarts"], "verified": verified}


def summarise(rows):
    solved = [r for r in rows if r["status"] in ("SAT", "UNSAT")]
    out = {"instances": len(rows), "solved": len(solved),
           "sat": sum(r["status"] == "SAT" for r in rows),
           "unsat": sum(r["status"] == "UNSAT" for r in rows),
           "timeout": sum(r["status"] == "TIMEOUT" for r in rows)}
    if solved:
        out["median_time_s"] = statistics.median(r["time_s"] for r in solved)
        out["mean_time_s"] = statistics.mean(r["time_s"] for r in solved)
        out["median_decisions"] = statistics.median(
            r["decisions"] for r in solved)
        out["median_propagations"] = statistics.median(
            r["propagations"] for r in solved)
        out["median_conflicts"] = statistics.median(
            r["conflicts"] for r in solved)
        out["total_time_s"] = sum(r["time_s"] for r in rows)
    return out


def main():
    results = {"timeout_s": TIMEOUT_S, "ratio": 4.26, "groups": {}}

    # 1. Brute force verification on small random instances
    checks = []
    for i in range(30):
        clauses = random_3sat(18, seed=9000 + i)
        truth = brute_force_status(clauses, 18)
        for improved in (False, True):
            res = solve(clauses, 18, improved=improved, timeout=10)
            assert res["status"] == truth, (i, improved, res, truth)
            if truth == "SAT":
                assert check_model(clauses, res["model"])
        checks.append(truth)
    # pigeonhole small, brute forced: 5 pigeons, 20 vars
    clauses, n = pigeonhole(5)
    assert brute_force_status(clauses, n) == "UNSAT"
    for improved in (False, True):
        assert solve(clauses, n, improved=improved)["status"] == "UNSAT"
    results["brute_force_verification"] = {
        "random_n18_instances": 30,
        "sat": checks.count("SAT"), "unsat": checks.count("UNSAT"),
        "pigeonhole_5_brute_force": "UNSAT",
        "both_configurations_agree": True,
    }
    print("brute force verification passed", checks.count("SAT"), "SAT",
          checks.count("UNSAT"), "UNSAT", flush=True)

    # 2. Random 3-SAT at the phase transition
    plan = [(50, 20), (100, 10), (150, 6), (200, 4), (250, 3)]
    for n, count in plan:
        group = {"baseline": [], "improved": []}
        for i in range(count):
            clauses = random_3sat(n, seed=20261226 + 1000 * n + i)
            for name, improved in (("baseline", False), ("improved", True)):
                row = run_one(clauses, n, improved)
                row["seed"] = 20261226 + 1000 * n + i
                group[name].append(row)
            print(f"random n={n} {i+1}/{count} "
                  f"base={group['baseline'][-1]['status']} "
                  f"imp={group['improved'][-1]['status']}", flush=True)
        results["groups"][f"random_3sat_n{n}"] = {
            name: {"summary": summarise(rows), "rows": rows}
            for name, rows in group.items()}
        with open("results.json", "w") as f:
            json.dump(results, f, indent=2)

    # 3. Structured instances
    structured = []
    for pigeons in (6, 8, 10, 12):
        clauses, n = pigeonhole(pigeons)
        entry = {"kind": "pigeonhole", "pigeons": pigeons, "vars": n,
                 "clauses": len(clauses), "expected": "UNSAT"}
        for name, improved in (("baseline", False), ("improved", True)):
            entry[name] = run_one(clauses, n, improved)
            if entry[name]["status"] not in ("TIMEOUT",):
                assert entry[name]["status"] == "UNSAT"
        structured.append(entry)
        print("pigeonhole", pigeons, entry["baseline"]["status"],
              entry["improved"]["status"], flush=True)
    for nodes, edge_p, colours, seed in [
            (30, 0.15, 3, 11), (40, 0.12, 3, 12), (40, 0.18, 3, 13),
            (50, 0.10, 3, 14), (30, 0.30, 4, 15), (60, 0.08, 3, 16)]:
        clauses, n, edges = graph_colouring(nodes, edge_p, colours, seed)
        entry = {"kind": "graph_colouring", "nodes": nodes,
                 "edge_p": edge_p, "colours": colours, "edges": edges,
                 "vars": n, "clauses": len(clauses)}
        for name, improved in (("baseline", False), ("improved", True)):
            entry[name] = run_one(clauses, n, improved)
        statuses = {entry[name]["status"]
                    for name in ("baseline", "improved")} - {"TIMEOUT"}
        assert len(statuses) <= 1, "configurations disagree"
        structured.append(entry)
        print("colouring", nodes, edge_p, colours,
              entry["baseline"]["status"], entry["improved"]["status"],
              flush=True)
    results["structured"] = structured

    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("done")


if __name__ == "__main__":
    main()
