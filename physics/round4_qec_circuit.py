"""Round four QEC: circuit-level noise on the toric code, d = 3, 5.

One Pauli sector only, stated plainly. We track Z errors on edge
qubits of the d by d torus, detected by X-type vertex stabilisers,
the same combinatorics as rounds one to three with the error type
renamed. Each syndrome round is an explicit extraction circuit:
ancilla prepared in |+>, four CNOTs ancilla to the incident data
qubits in the fixed order east, north, west, south, ancilla measured
in the X basis. Noise locations, each with probability p:

- idle: each data qubit takes a Z flip once per round;
- preparation: ancilla Z flip, which flips the measurement outcome;
- each CNOT: a fault with probability p, split equally among
  ancilla Z only, data Z only, and both. An ancilla Z fault after a
  CNOT propagates through the remaining CNOTs of that stabiliser
  onto the remaining data qubits. That is the hook error, and it is
  the main way circuit noise differs from phenomenological noise;
- measurement: outcome flip.

R = d noisy rounds, then one final perfect round. Defects are
syndrome changes between rounds, decoded by exact minimum-weight
matching (MILP, as round three) with unweighted Manhattan space-time
distance. Hook correlations make that weighting suboptimal; the
decoder is not reweighted here, and that limit is stated.

Independent check: d = 3, R = 1, exact logical rate by dynamic
programming over all fault locations, aggregating probability over
(cumulative error syndrome, homology, observed syndrome). No Monte
Carlo in that number. Compared with Monte Carlo at the same setting.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-26. Local benchmark only.
Simplified one-sector circuit noise, not a full depolarising model
and no threshold claim beyond this small simulation.
"""
import json
import math
import os
import random
import time

from qec_benchmark import edges, syndrome
from round2_qec import logical_from_defects

HERE = os.path.dirname(os.path.abspath(__file__))


def incident_order(x, y, d, edge_index):
    """CNOT order for vertex (x, y): east, north, west, south."""
    return [edge_index[("H", x, y)],
            edge_index[("V", x, y)],
            edge_index[("H", (x - 1) % d, y)],
            edge_index[("V", x, (y - 1) % d)]]


def fault_locations(d, edge_list, edge_index):
    """All fault locations of one round. Each location is a list of
    (probability factor, error edges toggled, syndrome bit toggled or
    None) outcomes, the first being the no-fault outcome handled by
    the caller through the complement probability."""
    locations = []
    # Idle data flips.
    for i in range(len(edge_list)):
        locations.append([(p_factor(1.0), {i}, None)])
    for x in range(d):
        for y in range(d):
            order = incident_order(x, y, d, edge_index)
            # Preparation flip: outcome flip only.
            locations.append([(p_factor(1.0), set(), (x, y))])
            for k, edge_idx in enumerate(order):
                remaining = set(order[k + 1:])
                # Ancilla Z only: hooks onto remaining data, flips
                # the measurement outcome.
                # Data Z only: toggles this edge.
                # Both.
                locations.append([
                    (p_factor(1.0 / 3.0), set(remaining), (x, y)),
                    (p_factor(1.0 / 3.0), {edge_idx}, None),
                    (p_factor(1.0 / 3.0), remaining | {edge_idx}, (x, y)),
                ])
            # Measurement flip.
            locations.append([(p_factor(1.0), set(), (x, y))])
    return locations


def p_factor(f):
    return f


def trial(d, p, rounds, rng, edge_list, edge_index, locations):
    cumulative = set()
    prev_syn = set()
    defects = []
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
    logical, exact = logical_from_defects(
        defects, cumulative, d, edge_list, edge_index, exact_cap=999)
    return logical, exact, len(defects)


def mc(d, p, trials, rng, rounds=None):
    rounds = d if rounds is None else rounds
    edge_list = edges(d)
    edge_index = {e: i for i, e in enumerate(edge_list)}
    locations = fault_locations(d, edge_list, edge_index)
    fails = greedy = defect_total = 0
    start = time.time()
    for _ in range(trials):
        logical, exact, n_def = trial(
            d, p, rounds, rng, edge_list, edge_index, locations)
        fails += int(logical)
        greedy += int(not exact)
        defect_total += n_def
    rate = fails / trials
    return {"distance": d, "rounds": rounds, "physical_error_rate_p": p,
            "trials": trials, "logical_error_rate": rate,
            "standard_error": math.sqrt(
                max(rate * (1 - rate), 0.0) / trials),
            "greedy_fallback_fraction": greedy / trials,
            "mean_defects_per_trial": defect_total / trials,
            "fault_locations_per_round": len(locations),
            "seconds_per_trial": (time.time() - start) / trials}


def exact_d3_r1(p):
    """Exact logical rate, d = 3, one noisy circuit round plus final
    perfect round, by DP over fault locations. Probability array over
    (cumulative syndrome mask, homology index, observed flip mask),
    transitions are XOR permutations applied with NumPy. States below
    1e-14 probability are dropped at the end and their total mass is
    returned in the module-level EXACT_TRUNCATED_MASS for reporting;
    at p = 0.005 that mass is far below Monte Carlo error."""
    import numpy as np
    d = 3
    edge_list = edges(d)
    edge_index = {e: i for i, e in enumerate(edge_list)}
    locations = fault_locations(d, edge_list, edge_index)

    def edge_effect(err_edges):
        mask = 0
        hx = hy = 0
        for i in err_edges:
            for (x, y) in _endpoints(edge_list[i], d):
                mask ^= 1 << (y * d + x)
            if edge_list[i][0] == "H" and edge_list[i][1] == d - 1:
                hx ^= 1
            if edge_list[i][0] == "V" and edge_list[i][2] == d - 1:
                hy ^= 1
        return mask, hx + 2 * hy

    dist = np.zeros((512, 4, 512))
    dist[0, 0, 0] = 1.0
    idx = np.arange(512)
    for outcomes in locations:
        new = dist * (1.0 - p)
        for factor, err_edges, syn_bit in outcomes:
            em, eh = edge_effect(err_edges)
            ob = 0
            if syn_bit is not None:
                ob = 1 << (syn_bit[1] * d + syn_bit[0])
            shifted = dist[np.ix_(idx ^ em, np.arange(4) ^ eh,
                                  idx ^ ob)]
            new = new + p * factor * shifted
        dist = new
    # Representative cumulative error per (mask, homology).
    reps = {}
    for pattern in range(1 << len(edge_list)):
        err_set = {i for i in range(len(edge_list))
                   if pattern >> i & 1}
        em, eh = edge_effect(err_set)
        if (em, eh) not in reps:
            reps[(em, eh)] = err_set
        if len(reps) == 512 * 4:
            break
    total = 0.0
    truncated = 0.0
    cache = {}
    masks, hs, obss = np.nonzero(dist > 0)
    for mask, h, obs in zip(masks.tolist(), hs.tolist(),
                            obss.tolist()):
        prob = float(dist[mask, h, obs])
        if prob < 1e-14:
            truncated += prob
            continue
        observed = mask ^ obs
        key = (observed, obs, h)
        if key not in cache:
            defects = ([(i % d, i // d, 1) for i in range(d * d)
                        if observed >> i & 1]
                       + [(i % d, i // d, 2) for i in range(d * d)
                          if obs >> i & 1])
            logical, _ = logical_from_defects(
                defects, reps[(mask, h)], d, edge_list, edge_index,
                exact_cap=999)
            cache[key] = logical
        if cache[key]:
            total += prob
    exact_d3_r1.truncated_mass = truncated
    exact_d3_r1.decoder_cache_size = len(cache)
    exact_d3_r1.total_probability = float(dist.sum())
    return total


def _endpoints(edge, d):
    kind, x, y = edge
    if kind == "H":
        return (x, y), ((x + 1) % d, y)
    return (x, y), (x, (y + 1) % d)


def _add(dist, key, prob, err_set):
    if key in dist:
        dist[key][0] += prob
    else:
        dist[key] = [prob, set(err_set)]


def main():
    rng = random.Random(20261226)
    results = {
        "model": ("circuit-level one-sector noise, explicit syndrome "
                  "extraction circuit with hook errors, R=d noisy "
                  "rounds plus final perfect round, exact MILP "
                  "matching, unweighted Manhattan distance"),
        "toric_circuit": [],
    }
    plan = [(3, 4000), (5, 2000)]
    for d, trials in plan:
        for p in (0.0005, 0.001, 0.0015, 0.002, 0.003, 0.005):
            row = mc(d, p, trials, rng)
            results["toric_circuit"].append(row)
            print(f"d={d} p={p:.4f} logical="
                  f"{row['logical_error_rate']:.5f} "
                  f"se={row['standard_error']:.5f} "
                  f"greedy={row['greedy_fallback_fraction']:.3f} "
                  f"defects={row['mean_defects_per_trial']:.1f} "
                  f"sec/trial={row['seconds_per_trial']:.3f}",
                  flush=True)
            with open(os.path.join(HERE,
                                   "round4_qec_results.json"), "w") as f:
                json.dump(results, f, indent=2)
    exact = exact_d3_r1(0.005)
    mc_check = mc(3, 0.005, 20000, random.Random(4242), rounds=1)
    results["independent_check_d3_r1_p_0.005"] = {
        "exact_dp_over_fault_locations": exact,
        "exact_truncated_mass_below_1e-14": exact_d3_r1.truncated_mass,
        "exact_total_probability": exact_d3_r1.total_probability,
        "monte_carlo": mc_check,
        "within_3_standard_errors": bool(
            abs(exact - mc_check["logical_error_rate"])
            <= 3 * mc_check["standard_error"] + 1e-12),
    }
    print("exact check", exact, mc_check, flush=True)
    with open(os.path.join(HERE, "round4_qec_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("wrote round4_qec_results.json")


if __name__ == "__main__":
    main()
