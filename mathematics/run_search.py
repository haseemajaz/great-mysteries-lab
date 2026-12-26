"""Run the Erdos-Gyarfas heuristic search and verify every result.

Compiles search.c, runs n = 24, 30, 32, 40 in parallel, then recounts
each winning graph with both Python checkers in cycle_checkers.py and
compares against a random cubic baseline. Writes results.json.

AI assistance declaration: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Local use only, no public claim.
"""
import json
import random
import statistics
import subprocess
import sys
from collections import deque
from pathlib import Path

from cycle_checkers import (
    adjacency,
    degrees,
    power_cycle_counts,
    random_cubic,
    verification_suite,
)

HERE = Path(__file__).resolve().parent
BUDGETS = {24: (8, 50000), 30: (8, 50000), 32: (8, 50000), 40: (8, 50000)}
SEEDS = {24: 101, 30: 202, 32: 303, 40: 404}


def components_and_girth(n, edges):
    adj = adjacency(n, edges)
    seen = [False] * n
    comps = []
    for start in range(n):
        if seen[start]:
            continue
        comp = []
        queue = deque([start])
        seen[start] = True
        while queue:
            u = queue.popleft()
            comp.append(u)
            for w in adj[u]:
                if not seen[w]:
                    seen[w] = True
                    queue.append(w)
        comps.append(sorted(comp))
    girth = None
    for s in range(n):
        dist = {s: 0}
        parent = {s: -1}
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for w in adj[u]:
                if w not in dist:
                    dist[w] = dist[u] + 1
                    parent[w] = u
                    queue.append(w)
                elif parent[u] != w and parent[w] != u:
                    cycle = dist[u] + dist[w] + 1
                    girth = cycle if girth is None else min(girth, cycle)
    return comps, girth


def random_baseline(n, trials=20):
    rng = random.Random(9000 + n)
    all_counts = []
    for _ in range(trials):
        edges = random_cubic(n, rng)
        all_counts.append(power_cycle_counts(n, edges, "b"))
    summary = {}
    for length in ("4", "8", "16", "32"):
        vals = [c[length] for c in all_counts]
        summary[length] = {
            "mean": round(statistics.mean(vals), 1),
            "min": min(vals),
            "max": max(vals),
        }
    return summary


def main():
    subprocess.run(
        ["gcc", "-O2", "-std=c11", "-Wall", "-Wextra",
         "-o", "search", "search.c", "-lm"],
        cwd=HERE, check=True,
    )
    procs = {}
    for n, (restarts, iterations) in BUDGETS.items():
        procs[n] = subprocess.Popen(
            ["./search", str(n), str(SEEDS[n]), str(restarts), str(iterations)],
            cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
    results = {
        "date": "2026-12-26",
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0, "earned_usd": 0},
        "verification_suite": verification_suite(),
        "search": {},
    }
    assert all(r["agree"] for r in results["verification_suite"])
    for n, proc in procs.items():
        out, err = proc.communicate()
        print(err.strip(), file=sys.stderr)
        if proc.returncode != 0:
            raise RuntimeError(f"search failed for n={n}: {err}")
        rec = json.loads(out)
        edges = [tuple(e) for e in rec["edges"]]
        counts_a = power_cycle_counts(n, edges, "a")
        counts_b = power_cycle_counts(n, edges, "b")
        comps, girth = components_and_girth(n, edges)
        rec["counts_checker_a_python"] = counts_a
        rec["counts_checker_b_python"] = counts_b
        rec["all_checkers_agree"] = (
            counts_a == counts_b == rec["counts"] == rec["counts_dfs_c"]
        )
        rec["degrees"] = degrees(n, edges)
        rec["is_cubic"] = all(d == 3 for d in rec["degrees"])
        rec["component_sizes"] = [len(c) for c in comps]
        rec["girth"] = girth
        rec["random_baseline_20"] = random_baseline(n)
        rec["counterexample"] = all(v == 0 for v in counts_a.values())
        results["search"][str(n)] = rec
        print(f"n={n} counts={counts_a} agree={rec['all_checkers_agree']} "
              f"cubic={rec['is_cubic']} girth={girth} "
              f"components={rec['component_sizes']}")
        assert rec["all_checkers_agree"] and rec["is_cubic"]
    with open(HERE / "results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("wrote", HERE / "results.json")


if __name__ == "__main__":
    main()
