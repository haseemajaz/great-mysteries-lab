"""Round two QEC: toric code with phenomenological measurement errors.

Model: R = d noisy syndrome rounds. Each round every data qubit flips
with probability p and every syndrome bit is misreported with
probability q = p. One final perfect syndrome round ends the experiment.
Defects are syndrome changes between consecutive rounds, matched in
space-time (x, y, t) by minimum-weight matching, exact branch-and-bound
for small defect counts and greedy plus 2-opt otherwise. A logical error
is a residual cycle with odd winding, as in round one.

Independent check: d = 3, R = 1, p = q = 0.03 by exact enumeration over
all data-error and measurement-error distributions, compared with Monte
Carlo at the same setting.

AI assistance declaration: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Local benchmark only, no new decoder
and no threshold claim beyond this small simulation. Literature
phenomenological threshold is near p = 0.03 for MWPM, so crossing
behaviour near there is expected, not a discovery.
"""
import json
import math
import os
import random

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

from qec_benchmark import edges, endpoints, path_edges, periodic_delta, syndrome

HERE = os.path.dirname(os.path.abspath(__file__))


def defect_distance_3d(u, v, d):
    return (abs(periodic_delta(u[0], v[0], d))
            + abs(periodic_delta(u[1], v[1], d))
            + abs(u[2] - v[2]))


def match_defects_milp(defects, d):
    """Exact minimum-weight perfect matching via integer programming
    (scipy HiGHS). Each defect matched exactly once."""
    n = len(defects)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    costs = np.array([defect_distance_3d(defects[i], defects[j], d)
                      for i, j in pairs], dtype=float)
    incidence = lil_matrix((n, len(pairs)))
    for k, (i, j) in enumerate(pairs):
        incidence[i, k] = 1
        incidence[j, k] = 1
    result = milp(costs, integrality=np.ones(len(pairs)),
                  bounds=Bounds(0, 1),
                  constraints=LinearConstraint(incidence.tocsr(), 1, 1))
    if not result.success:
        return None, False
    chosen = [pairs[k] for k in range(len(pairs)) if result.x[k] > 0.5]
    if len(chosen) != n // 2:
        return None, False
    return [(defects[i], defects[j]) for i, j in chosen], True


def match_defects_3d(defects, d, exact_cap=24, node_cap=20000):
    n = len(defects)
    if n == 0:
        return [], True
    if n % 2 == 1:
        raise ValueError("odd defect count, construction bug")
    if exact_cap >= 999 and n > 16:
        pairs, ok = match_defects_milp(defects, d)
        if ok:
            return pairs, True
    if n <= exact_cap:
        dist = [[defect_distance_3d(defects[i], defects[j], d)
                 for j in range(n)] for i in range(n)]
        best = [None, None]
        nodes = [0]

        def search(remaining, cost, pairs):
            nodes[0] += 1
            if nodes[0] > node_cap:
                return
            if not remaining:
                if best[0] is None or cost < best[0]:
                    best[0] = cost
                    best[1] = list(pairs)
                return
            if best[0] is not None:
                lower = cost + sum(min(dist[i][j] for j in remaining if j != i)
                                   for i in remaining) / 2.0
                if lower >= best[0]:
                    return
            i = remaining[0]
            for j in sorted(remaining[1:], key=lambda j: dist[i][j]):
                search([k for k in remaining if k != i and k != j],
                       cost + dist[i][j], pairs + [(i, j)])
                if nodes[0] > node_cap:
                    return

        search(list(range(n)), 0, [])
        if best[1] is not None and nodes[0] <= node_cap:
            return [(defects[i], defects[j]) for i, j in best[1]], True
    remaining = list(defects)
    pairs = []
    while remaining:
        u = remaining.pop(0)
        v = min(remaining, key=lambda w: defect_distance_3d(u, w, d))
        remaining.remove(v)
        pairs.append([u, v])
    improved = True
    while improved:
        improved = False
        for i in range(len(pairs)):
            for j in range(i + 1, len(pairs)):
                a, b = pairs[i]
                c, e = pairs[j]
                current = (defect_distance_3d(a, b, d)
                           + defect_distance_3d(c, e, d))
                for alt in (((a, c), (b, e)), ((a, e), (b, c))):
                    cost = (defect_distance_3d(alt[0][0], alt[0][1], d)
                            + defect_distance_3d(alt[1][0], alt[1][1], d))
                    if cost < current:
                        pairs[i] = list(alt[0])
                        pairs[j] = list(alt[1])
                        improved = True
                        current = cost
    return [(u, v) for u, v in pairs], False


def logical_from_defects(defects, cumulative_error, d, edge_list, edge_index,
                         exact_cap=24):
    pairs, exact = match_defects_3d(defects, d, exact_cap=exact_cap)
    residual = set(cumulative_error)
    for u, v in pairs:
        for idx in path_edges((u[0], u[1]), (v[0], v[1]), d, edge_index):
            residual.symmetric_difference_update({idx})
    wind_x = sum(1 for idx in residual
                 if edge_list[idx][0] == "H" and edge_list[idx][1] == d - 1) % 2
    wind_y = sum(1 for idx in residual
                 if edge_list[idx][0] == "V" and edge_list[idx][2] == d - 1) % 2
    return (wind_x == 1 or wind_y == 1), exact


def trial(d, p, q, rounds, rng, edge_list, edge_index, exact_cap=24):
    cumulative = set()
    prev_syn = set()
    defects = []
    for t in range(1, rounds + 2):
        if t <= rounds:
            for i in range(len(edge_list)):
                if rng.random() < p:
                    cumulative.symmetric_difference_update({i})
            syn = set(syndrome(cumulative, d, edge_list))
            for x in range(d):
                for y in range(d):
                    if rng.random() < q:
                        syn.symmetric_difference_update({(x, y)})
        else:
            syn = set(syndrome(cumulative, d, edge_list))
        for v in syn.symmetric_difference(prev_syn):
            defects.append((v[0], v[1], t))
        prev_syn = syn
    return logical_from_defects(defects, cumulative, d, edge_list,
                                edge_index, exact_cap=exact_cap), len(defects)


def mc(d, p, trials, rng, rounds=None, q=None, exact_cap=24):
    rounds = d if rounds is None else rounds
    q = p if q is None else q
    edge_list = edges(d)
    edge_index = {e: i for i, e in enumerate(edge_list)}
    fails = greedy = defect_total = 0
    for _ in range(trials):
        (logical, exact), n_def = trial(d, p, q, rounds, rng,
                                        edge_list, edge_index,
                                        exact_cap=exact_cap)
        fails += int(logical)
        greedy += int(not exact)
        defect_total += n_def
    rate = fails / trials
    return {"distance": d, "rounds": rounds, "physical_error_rate_p": p,
            "measurement_error_rate_q": q, "trials": trials,
            "logical_error_rate": rate,
            "standard_error": math.sqrt(max(rate * (1 - rate), 0.0) / trials),
            "greedy_fallback_fraction": greedy / trials,
            "mean_defects_per_trial": defect_total / trials}


def exact_d3_r1(p, q):
    """Exact logical rate, d=3, one noisy round plus final perfect round,
    by convolving data-error and measurement-error distributions."""
    d = 3
    edge_list = edges(d)
    edge_index = {e: i for i, e in enumerate(edge_list)}
    # data distribution over (syndrome mask, homology x, homology y),
    # keeping one representative error set per key for residual winding.
    data_dist = {}
    for pattern in range(1 << len(edge_list)):
        weight = bin(pattern).count("1")
        prob = p ** weight * (1 - p) ** (len(edge_list) - weight)
        error_set = {i for i in range(len(edge_list)) if pattern >> i & 1}
        syn = syndrome(error_set, d, edge_list)
        mask = sum(1 << (y * d + x) for x, y in syn)
        hx = sum(1 for i in error_set
                 if edge_list[i][0] == "H" and edge_list[i][1] == d - 1) % 2
        hy = sum(1 for i in error_set
                 if edge_list[i][0] == "V" and edge_list[i][2] == d - 1) % 2
        key = (mask, hx, hy)
        if key not in data_dist:
            data_dist[key] = [0.0, error_set]
        data_dist[key][0] += prob
    meas_dist = {}
    for pattern in range(1 << (d * d)):
        weight = bin(pattern).count("1")
        meas_dist[pattern] = q ** weight * (1 - q) ** (d * d - weight)
    total = 0.0
    cache = {}
    for (mask, hx, hy), (prob_data, error_set) in data_dist.items():
        for meas_mask, prob_meas in meas_dist.items():
            observed = mask ^ meas_mask
            cache_key = (observed, mask, hx, hy)
            if cache_key not in cache:
                defects = ([(i % d, i // d, 1) for i in range(d * d)
                            if observed >> i & 1]
                           + [(i % d, i // d, 2) for i in range(d * d)
                              if meas_mask >> i & 1])
                logical, _ = logical_from_defects(
                    defects, error_set, d, edge_list, edge_index)
                cache[cache_key] = logical
            if cache[cache_key]:
                total += prob_data * prob_meas
    return total


def main():
    rng = random.Random(20261226)
    results = {"model": "phenomenological, R=d noisy rounds plus final perfect round, q=p",
               "toric_phenomenological": []}
    for d, trials in ((3, 8000), (5, 4000), (7, 2000)):
        for p in (0.01, 0.02, 0.03, 0.05):
            row = mc(d, p, trials, rng, exact_cap=999)
            results["toric_phenomenological"].append(row)
            print(f"d={d} p={p:.2f} logical={row['logical_error_rate']:.5f} "
                  f"se={row['standard_error']:.5f} "
                  f"greedy={row['greedy_fallback_fraction']:.3f} "
                  f"defects={row['mean_defects_per_trial']:.1f}", flush=True)
    # Decoder-limit comparison, same seed stream, exact MILP matching
    # against greedy-only matching.
    results["decoder_comparisons"] = {}
    for label, d, p, trials in (("d5_p0.03", 5, 0.03, 4000),
                                ("d7_p0.02", 7, 0.02, 2000)):
        exactish = mc(d, p, trials, random.Random(777), exact_cap=999)
        greedy_only = mc(d, p, trials, random.Random(777), exact_cap=0)
        results["decoder_comparisons"][label] = {
            "exact_milp": exactish, "greedy_only": greedy_only}
        print("decoder comparison", label, exactish["logical_error_rate"],
              greedy_only["logical_error_rate"], flush=True)
    exact_check = exact_d3_r1(0.03, 0.03)
    mc_check = mc(3, 0.03, 20000, random.Random(4242), rounds=1)
    results["independent_check_d3_r1_p_q_0.03"] = {
        "exact_enumeration": exact_check, "monte_carlo": mc_check,
        "within_3_standard_errors": bool(
            abs(exact_check - mc_check["logical_error_rate"])
            <= 3 * mc_check["standard_error"] + 1e-12)}
    print("exact check", exact_check, mc_check, flush=True)
    with open(os.path.join(HERE, "round2_qec_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("wrote round2_qec_results.json")


if __name__ == "__main__":
    main()
