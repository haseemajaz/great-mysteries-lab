#!/usr/bin/env python3
"""Great Mysteries Lab, network science lane 6.

Watts threshold contagion benchmark across synthetic network topologies.
All data are synthetic and generated in this file. No public network data,
no posting, no spend. AI assistance declared in REPORT.md.

Model: a node activates irreversibly when at least a fraction phi of its
neighbours are active. Seeds are a random initial active fraction.
Final active set is the monotone closure, computed with a queue and
checked exactly against synchronous brute force on small graphs.

Theory: Watts (2002) vulnerable node condition. A node is vulnerable if
one active neighbour suffices, degree k <= 1/phi. A giant vulnerable
component exists in the configuration model when the branching factor
S(phi) = sum_k k(k-1) p_k rho_k / <k> exceeds 1, where rho_k = 1 for
vulnerable degrees and 0 otherwise.
"""
import json
import math
import platform
import random
import statistics
import time
from collections import Counter, deque
from pathlib import Path

MASTER_SEED = 20261229
N = 1600
GRID_SIDE = 40  # 40 x 40 torus, degree 4, n = 1600
MEAN_DEGREE = 4.0
PHI_GRID = [round(0.05 + 0.025 * i, 4) for i in range(19)]  # 0.05..0.50
REPS = 25
SEED_FRACTION = 0.01
DEGREE_SWEEP_Z = [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 12.0]
DEGREE_SWEEP_PHI = 0.18
DEGREE_SWEEP_REPS = 40
DEGREE_SWEEP_SEED_FRACTION = 0.005
GLOBAL_CASCADE_FRACTION = 0.5


def adjacency_from_edges(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def er_graph(rng, n, mean_degree):
    """Erdos-Renyi G(n, m) with m = mean_degree * n / 2 unique random pairs."""
    m = int(round(mean_degree * n / 2))
    edges = set()
    while len(edges) < m:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u == v:
            continue
        if u > v:
            u, v = v, u
        edges.add((u, v))
    return adjacency_from_edges(n, edges)


def ba_graph(rng, n, m_attach=2):
    """Barabasi-Albert preferential attachment, mean degree about 2*m_attach."""
    edges = set()
    # Start from a clique of m_attach + 1 nodes.
    start = m_attach + 1
    repeated = []
    for u in range(start):
        for v in range(u + 1, start):
            edges.add((u, v))
            repeated.extend([u, v])
    for new in range(start, n):
        targets = set()
        while len(targets) < m_attach:
            targets.add(repeated[rng.randrange(len(repeated))])
        for t in targets:
            edges.add((t, new) if t < new else (new, t))
            repeated.extend([t, new])
    return adjacency_from_edges(n, edges)


def ws_graph(rng, n, k=4, beta=0.1):
    """Watts-Strogatz ring lattice, each node joined to k nearest, rewired."""
    edges = set()
    half = k // 2
    for u in range(n):
        for d in range(1, half + 1):
            v = (u + d) % n
            if rng.random() < beta:
                # Rewire the far end to a uniform node, avoiding self loops.
                for _ in range(20):
                    w = rng.randrange(n)
                    if w != u:
                        v = w
                        break
            a, b = (u, v) if u < v else (v, u)
            if a != b:
                edges.add((a, b))
    return adjacency_from_edges(n, edges)


def grid_graph(side=GRID_SIDE):
    """2D torus grid, degree 4 for every node."""
    n = side * side
    edges = []
    for r in range(side):
        for c in range(side):
            u = r * side + c
            right = r * side + (c + 1) % side
            down = ((r + 1) % side) * side + c
            edges.append((u, right))
            edges.append((u, down))
    return adjacency_from_edges(n, edges)


GENERATORS = {
    "ER": lambda rng: er_graph(rng, N, MEAN_DEGREE),
    "BA": lambda rng: ba_graph(rng, N, m_attach=2),
    "WS": lambda rng: ws_graph(rng, N, k=4, beta=0.1),
    "grid": lambda rng: grid_graph(),
}


def needed_count(phi, degree):
    if degree == 0:
        return None
    return max(1, math.ceil(phi * degree - 1e-9))


def cascade(adj, phi, seeds):
    """Queue closure. Returns (final_fraction, duration_rounds, active bytearray)."""
    n = len(adj)
    active = bytearray(n)
    counts = [0] * n
    need = [needed_count(phi, len(adj[i])) for i in range(n)]
    queue = deque()
    rounds = [0] * n
    for s in seeds:
        if not active[s]:
            active[s] = 1
            queue.append(s)
    total = len(queue)
    duration = 0
    while queue:
        u = queue.popleft()
        duration = max(duration, rounds[u])
        for v in adj[u]:
            if active[v]:
                continue
            counts[v] += 1
            if need[v] is not None and counts[v] >= need[v]:
                active[v] = 1
                rounds[v] = rounds[u] + 1
                total += 1
                queue.append(v)
    return total / n, duration, active


def seeded_vulnerable_component(adj, phi, seeds):
    """Fraction in the component of vulnerable-or-seed nodes touching a seed.

    Vulnerable means one active neighbour suffices. This is the Watts
    mechanism in isolation; final cascade can exceed it when stable nodes
    are triggered by two or more active neighbours.
    """
    n = len(adj)
    vulnerable = bytearray(n)
    for i in range(n):
        deg = len(adj[i])
        if deg > 0 and 1.0 / deg >= phi - 1e-12:
            vulnerable[i] = 1
    seen = bytearray(n)
    queue = deque()
    for s in seeds:
        if not seen[s]:
            seen[s] = 1
            queue.append(s)
    total = 0
    while queue:
        u = queue.popleft()
        total += 1
        for v in adj[u]:
            if not seen[v] and vulnerable[v]:
                seen[v] = 1
                queue.append(v)
    return total / n


def synchronous_brute(adj_masks, phi, seed_mask):
    """Synchronous threshold update on bitmasks, the exact reference."""
    n = len(adj_masks)
    active = seed_mask
    while True:
        new = active
        for i in range(n):
            if active >> i & 1:
                continue
            deg = adj_masks[i].bit_count()
            if deg == 0:
                continue
            infected = (adj_masks[i] & active).bit_count()
            if infected / deg >= phi - 1e-12:
                new |= 1 << i
        if new == active:
            return active
        active = new


def exact_small_graph_checks():
    """Enumerate every seed subset on small graphs, queue versus brute force."""
    rng = random.Random(MASTER_SEED + 1)
    graphs = {}
    n = 12
    graphs["path12"] = adjacency_from_edges(n, [(i, i + 1) for i in range(n - 1)])
    graphs["cycle12"] = adjacency_from_edges(n, [(i, (i + 1) % n) for i in range(n)])
    graphs["star12"] = adjacency_from_edges(n, [(0, i) for i in range(1, n)])
    graphs["complete12"] = adjacency_from_edges(
        n, [(i, j) for i in range(n) for j in range(i + 1, n)])
    side = 3
    graphs["grid3x3_torus"] = grid_graph(side)
    graphs["er12"] = er_graph(rng, n, 3.0)
    graphs["ba12"] = ba_graph(rng, n, m_attach=2)
    graphs["ws12"] = ws_graph(rng, n, k=4, beta=0.25)
    phis = [0.18, 0.25, 0.34, 0.5]
    cases = 0
    mismatches = 0
    fixed_point_failures = 0
    monotonicity_failures = 0
    for name, adj in graphs.items():
        gn = len(adj)
        masks = []
        for i in range(gn):
            mask = 0
            for v in adj[i]:
                mask |= 1 << v
            masks.append(mask)
        for phi in phis:
            finals = {}
            for seed_mask in range(1 << gn):
                seeds = [i for i in range(gn) if seed_mask >> i & 1]
                _, _, active = cascade(adj, phi, seeds)
                queue_mask = 0
                for i in range(gn):
                    if active[i]:
                        queue_mask |= 1 << i
                brute_mask = synchronous_brute(masks, phi, seed_mask)
                cases += 1
                if queue_mask != brute_mask:
                    mismatches += 1
                finals[seed_mask] = queue_mask
                # Fixed point: no inactive node meets the threshold.
                for i in range(gn):
                    if queue_mask >> i & 1:
                        continue
                    deg = masks[i].bit_count()
                    if deg and (masks[i] & queue_mask).bit_count() / deg >= phi - 1e-12:
                        fixed_point_failures += 1
                # Seeds are contained in the final set.
                if queue_mask & seed_mask != seed_mask:
                    fixed_point_failures += 1
            # Monotonicity: adding one seed never shrinks the final set.
            for seed_mask in range(1 << gn):
                for i in range(gn):
                    if not (seed_mask >> i & 1):
                        if finals[seed_mask] & ~finals[seed_mask | (1 << i)]:
                            monotonicity_failures += 1
    return {
        "graphs": sorted(graphs.keys()),
        "phis": phis,
        "seed_subsets_enumerated_per_graph_phi": "all 2^n",
        "cases": cases,
        "queue_vs_synchronous_brute_mismatches": mismatches,
        "fixed_point_or_seed_containment_failures": fixed_point_failures,
        "monotonicity_failures": monotonicity_failures,
    }


def branching_factor(degree_counter, phi):
    """Watts S(phi) from an empirical degree distribution."""
    total = sum(degree_counter.values())
    mean_k = sum(k * c for k, c in degree_counter.items()) / total
    if mean_k == 0:
        return 0.0
    s = 0.0
    for k, c in degree_counter.items():
        if k > 0 and 1.0 / k >= phi - 1e-12:
            s += k * (k - 1) * (c / total)
    return s / mean_k


def poisson_branching_factor(z, phi):
    """Watts S for Poisson degree with mean z, summed to k = 200."""
    if z == 0:
        return 0.0
    s = 0.0
    for k in range(1, 201):
        if 1.0 / k >= phi - 1e-12:
            p_k = math.exp(-z) * z ** k / math.factorial(k)
            s += k * (k - 1) * p_k
    return s / z


def crossing(xs, ys, level=0.5, direction="down"):
    """First linear-interpolated crossing of level, or None."""
    for i in range(1, len(xs)):
        y0, y1 = ys[i - 1], ys[i]
        if direction == "down" and y0 >= level >= y1 and y0 != y1:
            return xs[i - 1] + (xs[i] - xs[i - 1]) * (y0 - level) / (y0 - y1)
        if direction == "up" and y0 <= level <= y1 and y0 != y1:
            return xs[i - 1] + (xs[i] - xs[i - 1]) * (level - y0) / (y1 - y0)
    return None


def mean_sd(values):
    if len(values) < 2:
        return statistics.fmean(values), 0.0
    return statistics.fmean(values), statistics.stdev(values)


def phi_sweep():
    results = {}
    topo_seeds = {"ER": 11, "BA": 22, "WS": 33, "grid": 44}
    for topo, gen in GENERATORS.items():
        rng = random.Random(MASTER_SEED + topo_seeds[topo])
        degree_counter = Counter()
        rows = []
        for phi in PHI_GRID:
            finals, durations, vuln, globals_ = [], [], [], []
            for _ in range(REPS):
                adj = gen(rng)
                if phi == PHI_GRID[0]:
                    degree_counter.update(len(a) for a in adj)
                n_seeds = max(1, int(round(SEED_FRACTION * N)))
                seeds = rng.sample(range(N), n_seeds)
                final, duration, _ = cascade(adj, phi, seeds)
                finals.append(final)
                durations.append(duration)
                vuln.append(seeded_vulnerable_component(adj, phi, seeds))
                globals_.append(1.0 if final >= GLOBAL_CASCADE_FRACTION else 0.0)
            f_mean, f_sd = mean_sd(finals)
            rows.append({
                "phi": phi,
                "mean_final_fraction": round(f_mean, 4),
                "sd_final_fraction": round(f_sd, 4),
                "p_global_cascade": round(statistics.fmean(globals_), 4),
                "mean_duration_rounds": round(statistics.fmean(durations), 2),
                "mean_seeded_vulnerable_component": round(statistics.fmean(vuln), 4),
                "mean_excess_over_vulnerable": round(f_mean - statistics.fmean(vuln), 4),
            })
        total = sum(degree_counter.values())
        mean_k = sum(k * c for k, c in degree_counter.items()) / total
        s_curve = [branching_factor(degree_counter, phi) for phi in PHI_GRID]
        # Theory crossing on a fine phi scan, S is a step function of phi.
        fine = [round(0.01 + 0.001 * i, 4) for i in range(641)]
        s_fine = [branching_factor(degree_counter, p) for p in fine]
        theory_phi_c = None
        for p, s in zip(fine, s_fine):
            if s > 1.0:
                theory_phi_c = p  # keep the largest phi still above 1
        p_global = [r["p_global_cascade"] for r in rows]
        results[topo] = {
            "mean_degree_sampled": round(mean_k, 4),
            "degree_histogram_sampled": {str(k): degree_counter[k]
                                          for k in sorted(degree_counter)},
            "rows": rows,
            "empirical_phi_c_p_global_half": (
                round(crossing(PHI_GRID, p_global), 4)
                if crossing(PHI_GRID, p_global) is not None else None),
            "theory_S_by_phi": [round(s, 4) for s in s_curve],
            "theory_phi_c_S_equals_1": theory_phi_c,
        }
        print(topo, "done", flush=True)
    return results


def degree_sweep():
    rng = random.Random(MASTER_SEED + 777)
    rows = []
    for z in DEGREE_SWEEP_Z:
        finals, globals_ = [], []
        for _ in range(DEGREE_SWEEP_REPS):
            adj = er_graph(rng, N, z)
            n_seeds = max(1, int(round(DEGREE_SWEEP_SEED_FRACTION * N)))
            seeds = rng.sample(range(N), n_seeds)
            final, _, _ = cascade(adj, DEGREE_SWEEP_PHI, seeds)
            finals.append(final)
            globals_.append(1.0 if final >= GLOBAL_CASCADE_FRACTION else 0.0)
        f_mean, f_sd = mean_sd(finals)
        rows.append({
            "mean_degree_z": z,
            "mean_final_fraction": round(f_mean, 4),
            "sd_final_fraction": round(f_sd, 4),
            "p_global_cascade": round(statistics.fmean(globals_), 4),
            "theory_S_poisson": round(poisson_branching_factor(z, DEGREE_SWEEP_PHI), 4),
        })
        print("z", z, "done", flush=True)
    # Theory window from a fine scan of S(z).
    fine_z = [round(0.1 + 0.01 * i, 3) for i in range(1491)]
    s_fine = [poisson_branching_factor(z, DEGREE_SWEEP_PHI) for z in fine_z]
    above = [z for z, s in zip(fine_z, s_fine) if s > 1.0]
    p_global = [r["p_global_cascade"] for r in rows]
    return {
        "phi": DEGREE_SWEEP_PHI,
        "seed_fraction": DEGREE_SWEEP_SEED_FRACTION,
        "reps": DEGREE_SWEEP_REPS,
        "rows": rows,
        "theory_cascade_window_z": [min(above), max(above)] if above else None,
        "empirical_lower_crossing_p_half": crossing(DEGREE_SWEEP_Z, p_global, direction="up"),
        "empirical_upper_crossing_p_half": crossing(
            DEGREE_SWEEP_Z[DEGREE_SWEEP_Z.index(max(DEGREE_SWEEP_Z, key=lambda z: p_global[DEGREE_SWEEP_Z.index(z)])):],
            p_global[DEGREE_SWEEP_Z.index(max(DEGREE_SWEEP_Z, key=lambda z: p_global[DEGREE_SWEEP_Z.index(z)])):],
            direction="down"),
    }


def main():
    start = time.time()
    exact = exact_small_graph_checks()
    print("exact checks", exact["cases"], "cases", exact["queue_vs_synchronous_brute_mismatches"], "mismatches", flush=True)
    sweep = phi_sweep()
    deg = degree_sweep()
    out = {
        "lane": "network-science",
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0, "earned_usd": 0, "posted": False},
        "ai_assistance_declared": True,
        "data": "synthetic only, generated in benchmark.py, no public network data used",
        "model": "Watts threshold contagion, activate when active neighbour fraction >= phi, irreversible",
        "parameters": {
            "n": N,
            "mean_degree_target": MEAN_DEGREE,
            "topologies": {
                "ER": "G(n,m), m = 2n edges, mean degree 4",
                "BA": "preferential attachment, 2 edges per new node, mean degree about 4",
                "WS": "ring lattice k=4, rewiring beta=0.1",
                "grid": "40x40 torus, degree 4",
            },
            "phi_grid": PHI_GRID,
            "reps_per_point": REPS,
            "seed_fraction": SEED_FRACTION,
            "global_cascade_definition": f"final active fraction >= {GLOBAL_CASCADE_FRACTION}",
            "master_seed": MASTER_SEED,
            "python": platform.python_version(),
        },
        "exact_small_graph_checks": exact,
        "phi_sweep": sweep,
        "er_degree_sweep": deg,
        "runtime_seconds": round(time.time() - start, 2),
    }
    path = Path(__file__).with_name("results.json")
    path.write_text(json.dumps(out, indent=2) + "\n")
    print("wrote", path, "in", out["runtime_seconds"], "s")


if __name__ == "__main__":
    main()
