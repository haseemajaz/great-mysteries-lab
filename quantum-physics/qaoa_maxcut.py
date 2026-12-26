"""Exact statevector QAOA for MaxCut, NumPy only.

Great Mysteries Lab, quantum physics lane. Directed by Muhammad Haseem
Ajaz, AI assistance from Muse (Meta AI) declared.

Convention: computational basis index bits are vertex labels. The cost
operator is diagonal with eigenvalue equal to the cut size. A QAOA layer
applies exp(-i gamma C), then exp(-i beta sum_j X_j), starting from the
uniform superposition. We maximise the exact expected cut, no shot noise.
"""

from __future__ import annotations

import itertools
import json
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

SEED = 20261226
SIZES = [8, 10, 12, 14]
INSTANCES_PER_SIZE = 8
EDGE_PROBABILITY = 0.5
DEPTHS = [1, 2, 3]


def random_graph(rng: np.random.Generator, n: int, p: float):
    edges = []
    for i, j in itertools.combinations(range(n), 2):
        if rng.random() < p:
            edges.append((i, j))
    return edges


def cut_values(n: int, edges) -> np.ndarray:
    """Cut size for every assignment, enumerated in basis order."""
    assignments = np.arange(1 << n, dtype=np.int64)
    bits = ((assignments[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    cuts = np.zeros(1 << n, dtype=np.float64)
    for i, j in edges:
        cuts += bits[:, i] != bits[:, j]
    return cuts


def cut_values_direct(n: int, edges) -> np.ndarray:
    """Independent slow enumeration used only as a check."""
    out = []
    for assignment in itertools.product([0, 1], repeat=n):
        out.append(sum(assignment[i] != assignment[j] for i, j in edges))
    return np.array(out, dtype=np.float64)


def apply_mixer(state: np.ndarray, n: int, beta: float) -> np.ndarray:
    """Apply exp(-i beta X) to every qubit, butterfly form.

    Basis index bit j is vertex j, so qubit j pairs amplitudes a stride
    of 2**j apart. Slicing views avoid the copies a transpose form makes.
    """
    out = state.copy()
    c = np.cos(beta)
    s = -1j * np.sin(beta)
    for qubit in range(n):
        stride = 1 << qubit
        blocks = out.reshape(-1, 2, stride)
        zero = blocks[:, 0, :].copy()
        one = blocks[:, 1, :]
        blocks[:, 0, :] = c * zero + s * one
        blocks[:, 1, :] = s * zero + c * one
    return out


def qaoa_state(cuts: np.ndarray, n: int, angles: np.ndarray, depth: int):
    gammas = angles[:depth]
    betas = angles[depth:]
    state = np.full(1 << n, 1.0 / np.sqrt(1 << n), dtype=np.complex128)
    for gamma, beta in zip(gammas, betas):
        state = state * np.exp(-1j * gamma * cuts)
        state = apply_mixer(state, n, beta)
    return state


def expected_cut(cuts, n, angles, depth):
    state = qaoa_state(cuts, n, angles, depth)
    probs = np.abs(state) ** 2
    return float(probs @ cuts)


def optimise_qaoa(cuts, n, depth, rng):
    starts = []
    # Adiabatic-like schedule starts, plus deterministic random starts.
    for scale in (0.7, 1.0):
        gammas = scale * np.linspace(0.25, 0.85, depth)
        betas = scale * np.linspace(0.65, 0.25, depth)
        starts.append(np.concatenate([gammas, betas]))
    for _ in range(2):
        starts.append(
            np.concatenate(
                [rng.uniform(0.0, np.pi, depth), rng.uniform(0.0, np.pi / 2, depth)]
            )
        )
    best = None
    evaluations = 0
    for start in starts:
        result = minimize(
            lambda a: -expected_cut(cuts, n, a, depth),
            start,
            method="COBYLA",
            options={"maxiter": 350, "rhobeg": 0.35, "tol": 1e-7},
        )
        evaluations += int(result.nfev)
        value = -float(result.fun)
        if best is None or value > best[0]:
            best = (value, np.asarray(result.x, dtype=float))
    value, angles = best
    state = qaoa_state(cuts, n, angles, depth)
    probs = np.abs(state) ** 2
    return {
        "expected_cut": value,
        "angles": [float(x) for x in angles],
        "state_norm": float(np.linalg.norm(state)),
        "probability_sum": float(probs.sum()),
        "evaluations": evaluations,
        "probs": probs,
    }


def cut_of_assignment(edges, assignment) -> int:
    return sum(assignment[i] != assignment[j] for i, j in edges)


def local_search(n, edges, assignment):
    assignment = list(assignment)
    improved = True
    while improved:
        improved = False
        current = cut_of_assignment(edges, assignment)
        for v in range(n):
            assignment[v] ^= 1
            trial = cut_of_assignment(edges, assignment)
            if trial > current:
                current = trial
                improved = True
            else:
                assignment[v] ^= 1
    return cut_of_assignment(edges, assignment), assignment


def classical_baseline(n, edges, rng, restarts=200):
    """Greedy construction plus local search, and random-restart local search."""
    adjacency = [[] for _ in range(n)]
    for i, j in edges:
        adjacency[i].append(j)
        adjacency[j].append(i)
    greedy = [0] * n
    placed = [False] * n
    for v in range(n):
        gain0 = sum(1 for u in adjacency[v] if placed[u] and greedy[u] == 1)
        gain1 = sum(1 for u in adjacency[v] if placed[u] and greedy[u] == 0)
        greedy[v] = 1 if gain1 > gain0 else 0
        placed[v] = True
    candidates = [greedy]
    for _ in range(restarts):
        candidates.append([int(x) for x in rng.integers(0, 2, size=n)])
    best_cut = -1
    best_assignment = None
    for candidate in candidates:
        value, assignment = local_search(n, edges, candidate)
        if value > best_cut:
            best_cut = value
            best_assignment = assignment
    return best_cut, best_assignment


def self_checks():
    # One edge: optimum 1, QAOA depth 1 can reach expected cut 1.
    cuts = cut_values(2, [(0, 1)])
    direct = cut_values_direct(2, [(0, 1)])
    assert np.array_equal(cuts, direct)
    value = expected_cut(cuts, 2, np.array([np.pi / 2, np.pi / 8]), 1)
    assert abs(value - 1.0) < 1e-12, value
    # Zero angles leave the uniform state: expected cut is half the edges.
    cuts = cut_values(4, [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)])
    value = expected_cut(cuts, 4, np.zeros(2), 1)
    assert abs(value - 2.5) < 1e-12, value
    state = qaoa_state(cuts, 4, np.array([0.3, 0.7]), 1)
    assert abs(np.linalg.norm(state) - 1.0) < 1e-12
    return {"single_edge_expected_cut": 1.0, "uniform_expected_cut": 2.5}


def main():
    checks = self_checks()
    rng = np.random.default_rng(SEED)
    instances = []
    started = time.time()
    for n in SIZES:
        for index in range(INSTANCES_PER_SIZE):
            edges = random_graph(rng, n, EDGE_PROBABILITY)
            cuts = cut_values(n, edges)
            if index == 0:
                # Independent enumeration check once per size. Note the bit
                # order differs, so compare sorted cut multisets and maxima.
                direct = cut_values_direct(n, edges)
                assert np.array_equal(np.sort(cuts), np.sort(direct))
            optimum = float(cuts.max())
            classical_started = time.time()
            classical_cut, classical_assignment = classical_baseline(n, edges, rng)
            classical_seconds = time.time() - classical_started
            record = {
                "n": n,
                "index": index,
                "edges": [list(e) for e in edges],
                "edge_count": len(edges),
                "optimum": optimum,
                "optimum_assignments": int(np.sum(cuts == optimum)),
                "classical_cut": int(classical_cut),
                "classical_ratio": classical_cut / optimum,
                "classical_assignment": classical_assignment,
                "classical_seconds": classical_seconds,
                "qaoa": {},
            }
            for depth in DEPTHS:
                q_started = time.time()
                result = optimise_qaoa(cuts, n, depth, rng)
                probs = result.pop("probs")
                result["ratio"] = result["expected_cut"] / optimum
                result["probability_optimum"] = float(probs[cuts == optimum].sum())
                result["probability_at_least_classical"] = float(
                    probs[cuts >= classical_cut].sum()
                )
                result["seconds"] = time.time() - q_started
                record["qaoa"][str(depth)] = result
            instances.append(record)
            print(
                f"n={n} i={index} m={len(edges)} opt={optimum:.0f} "
                f"classical={classical_cut} "
                + " ".join(
                    f"p{d}={record['qaoa'][str(d)]['ratio']:.4f}" for d in DEPTHS
                ),
                flush=True,
            )

    summary = {}
    for n in SIZES:
        subset = [r for r in instances if r["n"] == n]
        row = {
            "instances": len(subset),
            "mean_edges": float(np.mean([r["edge_count"] for r in subset])),
            "classical_mean_ratio": float(
                np.mean([r["classical_ratio"] for r in subset])
            ),
            "classical_optimum_hits": int(
                sum(r["classical_cut"] == r["optimum"] for r in subset)
            ),
            "classical_mean_seconds": float(
                np.mean([r["classical_seconds"] for r in subset])
            ),
        }
        for depth in DEPTHS:
            ratios = [r["qaoa"][str(depth)]["ratio"] for r in subset]
            row[f"qaoa_p{depth}_mean_ratio"] = float(np.mean(ratios))
            row[f"qaoa_p{depth}_min_ratio"] = float(np.min(ratios))
            row[f"qaoa_p{depth}_max_ratio"] = float(np.max(ratios))
            row[f"qaoa_p{depth}_mean_probability_optimum"] = float(
                np.mean(
                    [r["qaoa"][str(depth)]["probability_optimum"] for r in subset]
                )
            )
            row[f"qaoa_p{depth}_mean_seconds"] = float(
                np.mean([r["qaoa"][str(depth)]["seconds"] for r in subset])
            )
            row[f"qaoa_p{depth}_wins_vs_classical_expected"] = int(
                sum(
                    r["qaoa"][str(depth)]["expected_cut"] > r["classical_cut"]
                    for r in subset
                )
            )
        summary[str(n)] = row

    output = {
        "experiment": "QAOA MaxCut exact statevector versus greedy plus local search",
        "date": "2026-12-26",
        "seed": SEED,
        "graph_model": f"Erdos-Renyi G(n, {EDGE_PROBABILITY})",
        "sizes": SIZES,
        "instances_per_size": INSTANCES_PER_SIZE,
        "depths": DEPTHS,
        "self_checks": checks,
        "max_state_norm_error": float(
            max(
                abs(r["qaoa"][str(d)]["state_norm"] - 1.0)
                for r in instances
                for d in DEPTHS
            )
        ),
        "total_seconds": time.time() - started,
        "summary": summary,
        "instances": instances,
    }
    out_path = Path(__file__).with_name("results.json")
    out_path.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print(f"wrote {out_path} in {output['total_seconds']:.1f}s")


if __name__ == "__main__":
    main()
