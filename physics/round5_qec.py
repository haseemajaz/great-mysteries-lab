"""Round five QEC: circuit-level noise at d = 5 and 7 with
hook-aware reweighted matching, paired against round four
unweighted matching on identical fault realisations.

Same one-sector circuit model as round four. The reweighted
decoder builds a space-time decoding graph whose edge weights are
minus log probabilities of the single-fault mechanisms that
produce exactly that defect pair, enumerated from the fault
locations: spatial pairs (idle and CNOT data faults), temporal
pairs (preparation, measurement and late ancilla faults), and
diagonal pairs (hook faults whose remaining error is one edge,
which only occur in the south direction for the east, north,
west, south CNOT order). Pair cost is the Dijkstra shortest path
in that graph and the correction is the xor of the mechanism
error sets along the path. Four and six defect hook hyperedges
are not represented directly; their total probability mass is
reported. Matching is exact MILP in both decoders.

Success criterion fixed before the run: pooled over d = 7,
p = 0.002 and 0.003 paired trials, reweighted failures fewer
than unweighted failures; and d = 7 reweighted rate below d = 5
at p = 0.002 and 0.003. Discordant paired counts reported either
way. No threshold claim: one sector, small distances.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-27. Local benchmark
only, simplified one-sector circuit noise.
"""
import heapq
import json
import math
import os
import random
import time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

from qec_benchmark import edges, syndrome
from round2_qec import logical_from_defects
from round4_qec_circuit import fault_locations, incident_order

HERE = os.path.dirname(os.path.abspath(__file__))


def mechanism_signatures(d):
    """Enumerate single-fault outcomes of one round. Returns list
    of (probability factor, error edge set, defect signature) with
    defects as (x, y, dt), dt 0 for the fault round, 1 for the
    next round. Signature: syn(E) xor O at dt 0, O at dt 1."""
    edge_list = edges(d)
    edge_index = {e: i for i, e in enumerate(edge_list)}
    out = []
    for outcomes in fault_locations(d, edge_list, edge_index):
        for factor, err_edges, syn_bit in outcomes:
            observed = set(syndrome(err_edges, d, edge_list))
            if syn_bit is not None:
                observed.symmetric_difference_update({syn_bit})
            defects = [(x, y, 0) for (x, y) in observed]
            if syn_bit is not None:
                defects.append((syn_bit[0], syn_bit[1], 1))
            out.append((factor, set(err_edges), tuple(sorted(defects))))
    return out


def mechanism_weights(d, p):
    """Aggregate probability by two-defect signature type.
    Types: spatial (same round, adjacent), temporal (same vertex,
    consecutive rounds), diagonal (adjacent vertex, consecutive
    rounds). Also total mass of 4 and 6 defect hyperedges."""
    totals = {"spatial": 0.0, "temporal": 0.0, "diagonal": 0.0,
              "other_pair": 0.0, "hyperedge_4": 0.0,
              "hyperedge_6": 0.0, "zero_defect": 0.0}
    counts = {k: 0 for k in totals}
    for factor, err_edges, defects in mechanism_signatures(d):
        prob = p * factor
        if len(defects) == 0:
            kind = "zero_defect"
        elif len(defects) == 4:
            kind = "hyperedge_4"
        elif len(defects) == 6:
            kind = "hyperedge_6"
        elif len(defects) == 2:
            (x1, y1, t1), (x2, y2, t2) = defects
            dx = min((x1 - x2) % d, (x2 - x1) % d)
            dy = min((y1 - y2) % d, (y2 - y1) % d)
            if t1 == t2 and dx + dy == 1:
                kind = "spatial"
            elif t1 != t2 and dx + dy == 0:
                kind = "temporal"
            elif t1 != t2 and dx + dy == 1:
                kind = "diagonal"
            else:
                kind = "other_pair"
        else:
            kind = "other_pair"
        totals[kind] += prob
        counts[kind] += 1
    # Per-edge probabilities: divide by number of distinct graph
    # edges of that type in one round.
    per_edge = {
        "spatial": totals["spatial"] / (2 * d * d),
        "temporal": totals["temporal"] / (d * d),
        "diagonal": totals["diagonal"] / (d * d),
    }
    return {"p": p, "total_probability_mass": totals,
            "mechanism_counts": counts,
            "per_edge_probability": per_edge,
            "weights_minus_log": {k: -math.log(v)
                                  for k, v in per_edge.items()}}


def build_graph(d, rounds, weights, edge_index):
    """Decoding graph nodes (x, y, t), t = 1..rounds+1.
    Edge list entries (neighbour, weight, correction frozenset)."""
    w_s = weights["spatial"]
    w_t = weights["temporal"]
    w_d = weights["diagonal"]
    graph = {}
    for t in range(1, rounds + 2):
        for x in range(d):
            for y in range(d):
                nbrs = []
                # Spatial east and north (undirected, add both ways
                # by construction at each node).
                nbrs.append(((x + 1) % d, y, t, w_s,
                             frozenset([edge_index[("H", x, y)]])))
                nbrs.append(((x - 1) % d, y, t, w_s,
                             frozenset([edge_index[
                                 ("H", (x - 1) % d, y)]])))
                nbrs.append((x, (y + 1) % d, t, w_s,
                             frozenset([edge_index[("V", x, y)]])))
                nbrs.append((x, (y - 1) % d, t, w_s,
                             frozenset([edge_index[
                                 ("V", x, (y - 1) % d)]])))
                if t <= rounds:
                    nbrs.append((x, y, t + 1, w_t, frozenset()))
                    # Diagonal hook: (x, y, t) to (x, y+1, t+1),
                    # correction the V edge between them.
                    nbrs.append((x, (y + 1) % d, t + 1, w_d,
                                 frozenset([edge_index[("V", x, y)]])))
                if t > 1:
                    nbrs.append((x, y, t - 1, w_t, frozenset()))
                    nbrs.append((x, (y - 1) % d, t - 1, w_d,
                                 frozenset([edge_index[
                                     ("V", x, (y - 1) % d)]])))
                graph[(x, y, t)] = nbrs
    return graph


def dijkstra(graph, source, targets):
    """Shortest paths from source to each target node.
    Returns {target: (cost, correction set)}."""
    dist = {source: 0.0}
    corr = {source: frozenset()}
    heap = [(0.0, source)]
    remaining = set(targets)
    found = {}
    while heap and remaining:
        cost, node = heapq.heappop(heap)
        if cost > dist.get(node, math.inf):
            continue
        if node in remaining:
            found[node] = (cost, corr[node])
            remaining.discard(node)
            if not remaining:
                break
        for (x, y, t, w, c) in graph[node]:
            nxt = (x, y, t)
            new_cost = cost + w
            if new_cost < dist.get(nxt, math.inf) - 1e-12:
                dist[nxt] = new_cost
                corr[nxt] = corr[node] ^ c
                heapq.heappush(heap, (new_cost, nxt))
    return found


def match_weighted(defects, pair_costs):
    n = len(defects)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    costs = np.array([pair_costs[(i, j)] for i, j in pairs])
    incidence = lil_matrix((n, len(pairs)))
    for k, (i, j) in enumerate(pairs):
        incidence[i, k] = 1
        incidence[j, k] = 1
    result = milp(costs, integrality=np.ones(len(pairs)),
                  bounds=Bounds(0, 1),
                  constraints=LinearConstraint(incidence.tocsr(), 1, 1))
    if not result.success:
        return None
    return [pairs[k] for k in range(len(pairs)) if result.x[k] > 0.5]


def logical_reweighted(defects, cumulative, d, edge_list, graph):
    if not defects:
        pairs = []
        pair_corr = {}
    else:
        pair_costs, pair_corr = {}, {}
        for i, src in enumerate(defects):
            targets = defects[i + 1:]
            found = dijkstra(graph, src, targets)
            for j, tgt in enumerate(targets, start=i + 1):
                cost, correction = found[tgt]
                pair_costs[(i, j)] = cost
                pair_corr[(i, j)] = correction
        pairs = match_weighted(defects, pair_costs)
        if pairs is None:
            return None
    residual = set(cumulative)
    for pair in pairs:
        residual.symmetric_difference_update(pair_corr[pair])
    wind_x = sum(1 for idx in residual
                 if edge_list[idx][0] == "H"
                 and edge_list[idx][1] == d - 1) % 2
    wind_y = sum(1 for idx in residual
                 if edge_list[idx][0] == "V"
                 and edge_list[idx][2] == d - 1) % 2
    return wind_x == 1 or wind_y == 1


def realise(d, p, rounds, rng, edge_list, edge_index, locations):
    """One fault realisation: cumulative error and defect list,
    same construction as round four trial()."""
    cumulative, prev_syn, defects = set(), set(), []
    for t in range(1, rounds + 2):
        if t <= rounds:
            observed = set()
            for outcomes in locations:
                if rng.random() < p:
                    total = sum(f for f, _, _ in outcomes)
                    pick = rng.random() * total
                    for factor, err_edges, syn_bit in outcomes:
                        pick -= factor
                        if pick <= 0:
                            cumulative.symmetric_difference_update(
                                err_edges)
                            if syn_bit is not None:
                                observed.symmetric_difference_update(
                                    {syn_bit})
                            break
            syn = set(syndrome(cumulative, d, edge_list))
            syn.symmetric_difference_update(observed)
        else:
            syn = set(syndrome(cumulative, d, edge_list))
        for v in syn.symmetric_difference(prev_syn):
            defects.append((v[0], v[1], t))
        prev_syn = syn
    return cumulative, defects


def paired_mc(d, p, trials, seed):
    rounds = d
    edge_list = edges(d)
    edge_index = {e: i for i, e in enumerate(edge_list)}
    locations = fault_locations(d, edge_list, edge_index)
    weights = mechanism_weights(d, p)["weights_minus_log"]
    graph = build_graph(d, rounds, weights, edge_index)
    rng = random.Random(seed)
    both = unweighted_only = reweighted_only = neither = 0
    defect_total = 0
    start = time.time()
    for _ in range(trials):
        cumulative, defects = realise(
            d, p, rounds, rng, edge_list, edge_index, locations)
        defect_total += len(defects)
        logical_u, _ = logical_from_defects(
            defects, cumulative, d, edge_list, edge_index,
            exact_cap=999)
        logical_r = logical_reweighted(
            defects, cumulative, d, edge_list, graph)
        if logical_u and logical_r:
            both += 1
        elif logical_u:
            unweighted_only += 1
        elif logical_r:
            reweighted_only += 1
        else:
            neither += 1
    rate_u = (both + unweighted_only) / trials
    rate_r = (both + reweighted_only) / trials
    return {"distance": d, "rounds": rounds, "p": p,
            "trials": trials, "seed": seed,
            "unweighted_rate": rate_u,
            "unweighted_se": math.sqrt(rate_u * (1 - rate_u) / trials),
            "reweighted_rate": rate_r,
            "reweighted_se": math.sqrt(rate_r * (1 - rate_r) / trials),
            "both_fail": both,
            "unweighted_only_fail": unweighted_only,
            "reweighted_only_fail": reweighted_only,
            "neither_fail": neither,
            "mean_defects": defect_total / trials,
            "seconds": time.time() - start}


def single_fault_check(d, p=0.003):
    """Deterministic: every single fault in round 1 (R = d rounds,
    no other faults) decoded by both decoders. Count logical
    failures weighted by mechanism probability factor."""
    rounds = d
    edge_list = edges(d)
    edge_index = {e: i for i, e in enumerate(edge_list)}
    weights = mechanism_weights(d, p)["weights_minus_log"]
    graph = build_graph(d, rounds, weights, edge_index)
    fail_u = fail_r = total = 0.0
    count_u = count_r = count = 0
    for factor, err_edges, signature in mechanism_signatures(d):
        defects = [(x, y, 1 + dt) for (x, y, dt) in signature]
        logical_u, _ = logical_from_defects(
            defects, set(err_edges), d, edge_list, edge_index,
            exact_cap=999)
        logical_r = logical_reweighted(
            defects, set(err_edges), d, edge_list, graph)
        total += factor
        count += 1
        if logical_u:
            fail_u += factor
            count_u += 1
        if logical_r:
            fail_r += factor
            count_r += 1
    return {"distance": d, "mechanisms": count,
            "unweighted_logical_mechanisms": count_u,
            "reweighted_logical_mechanisms": count_r,
            "unweighted_weighted_factor": fail_u,
            "reweighted_weighted_factor": fail_r,
            "total_factor": total}


def main():
    results = {
        "model": ("round four one-sector circuit noise; paired "
                  "unweighted Manhattan matching against hook-aware "
                  "reweighted matching, weights minus log single "
                  "fault mechanism probabilities, exact MILP both"),
        "criterion_fixed_before_run": (
            "pooled d=7 p=0.002,0.003 reweighted failures fewer "
            "than unweighted; d=7 reweighted below d=5 at both p"),
        "weights": {},
        "single_fault_check": [],
        "paired": [],
    }
    for d in (3, 5, 7):
        row = single_fault_check(d)
        results["single_fault_check"].append(row)
        print("single fault", row, flush=True)
    plan = [(5, 0.002, 2000), (5, 0.003, 2000),
            (7, 0.001, 2000), (7, 0.002, 2000),
            (7, 0.003, 2000), (7, 0.005, 1000)]
    for d, p, trials in plan:
        results["weights"][f"d{d}_p{p}"] = mechanism_weights(d, p)
        row = paired_mc(d, p, trials, seed=20261227 + d)
        results["paired"].append(row)
        print(f"d={d} p={p} unweighted {row['unweighted_rate']:.5f} "
              f"reweighted {row['reweighted_rate']:.5f} "
              f"discordant u-only {row['unweighted_only_fail']} "
              f"r-only {row['reweighted_only_fail']} "
              f"defects {row['mean_defects']:.1f} "
              f"{row['seconds']:.0f}s", flush=True)
        with open(os.path.join(HERE, "round5_qec_results.json"),
                  "w") as f:
            json.dump(results, f, indent=2)
    pooled_u = sum(r["both_fail"] + r["unweighted_only_fail"]
                   for r in results["paired"]
                   if r["distance"] == 7 and r["p"] in (0.002, 0.003))
    pooled_r = sum(r["both_fail"] + r["reweighted_only_fail"]
                   for r in results["paired"]
                   if r["distance"] == 7 and r["p"] in (0.002, 0.003))
    results["criterion"] = {
        "pooled_d7_failures_unweighted": pooled_u,
        "pooled_d7_failures_reweighted": pooled_r,
        "reweighted_fewer": bool(pooled_r < pooled_u),
    }
    print("criterion", results["criterion"], flush=True)
    with open(os.path.join(HERE, "round5_qec_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("wrote round5_qec_results.json")


if __name__ == "__main__":
    main()
