"""Small quantum error correction decoder benchmark.

1. Repetition code under bit-flip noise, majority decoder, Monte Carlo
   checked against the exact analytic logical error rate.
2. Toric code, qubits on edges of a d by d torus, X errors, vertex
   syndromes, minimum-weight matching of defects by exact branch-and-bound
   when there are at most 22 defects and the node cap is not hit and greedy plus 2-opt pairing otherwise.
   A logical error is a residual cycle with odd winding in x or y.
   The d=3, p=0.05 point is checked by exact enumeration of all
   2^18 error patterns.

AI assistance declaration: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Local benchmark only, no new decoder
and no threshold claim beyond this small simulation.
"""
import itertools
import json
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------- repetition code ----------
def repetition_exact(d, p):
    need = (d + 1) // 2
    return sum(math.comb(d, k) * p ** k * (1 - p) ** (d - k)
               for k in range(need, d + 1))


def repetition_mc(d, p, trials, rng):
    need = (d + 1) // 2
    fails = 0
    for _ in range(trials):
        errors = sum(1 for _ in range(d) if rng.random() < p)
        if errors >= need:
            fails += 1
    return fails / trials


# ---------- toric code ----------
def edges(d):
    """Edge list: (kind, x, y). H connects (x,y)-(x+1,y), V connects (x,y)-(x,y+1), mod d."""
    return ([("H", x, y) for y in range(d) for x in range(d)] +
            [("V", x, y) for y in range(d) for x in range(d)])


def endpoints(edge, d):
    kind, x, y = edge
    if kind == "H":
        return (x, y), ((x + 1) % d, y)
    return (x, y), (x, (y + 1) % d)


def syndrome(error_set, d, edge_list):
    syn = set()
    for idx in error_set:
        for v in endpoints(edge_list[idx], d):
            syn.symmetric_difference_update({v})
    return sorted(syn)


def periodic_delta(a, b, d):
    """Signed shortest step count from a to b on a cycle of length d."""
    delta = (b - a) % d
    if delta > d // 2:
        delta -= d
    return delta


def defect_distance(u, v, d):
    return abs(periodic_delta(u[0], v[0], d)) + abs(periodic_delta(u[1], v[1], d))


def path_edges(u, v, d, edge_index):
    """Correction edges along a shortest path from defect u to defect v."""
    out = []
    x, y = u
    dx = periodic_delta(u[0], v[0], d)
    step = 1 if dx > 0 else -1
    for _ in range(abs(dx)):
        ex = x if step > 0 else (x - 1) % d
        out.append(edge_index[("H", ex, y)])
        x = (x + step) % d
    dy = periodic_delta(u[1], v[1], d)
    step = 1 if dy > 0 else -1
    for _ in range(abs(dy)):
        ey = y if step > 0 else (y - 1) % d
        out.append(edge_index[("V", x, ey)])
        y = (y + step) % d
    return out


def match_defects(defects, d):
    """Return (pairs, exact_flag). Exact DP up to 14 defects, else greedy."""
    n = len(defects)
    if n == 0:
        return [], True
    if n <= 22:
        dist = [[defect_distance(defects[i], defects[j], d) for j in range(n)]
                for i in range(n)]
        best = [None, None]
        nodes = [0]

        def search(remaining, cost, pairs):
            nodes[0] += 1
            if nodes[0] > 30000:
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
            partners = sorted(remaining[1:], key=lambda j: dist[i][j])
            for j in partners:
                search([k for k in remaining if k != i and k != j],
                       cost + dist[i][j], pairs + [(i, j)])
                if nodes[0] > 30000:
                    return

        search(list(range(n)), 0, [])
        if best[1] is not None and nodes[0] <= 30000:
            return [(defects[i], defects[j]) for i, j in best[1]], True
    remaining = list(defects)
    pairs = []
    while remaining:
        u = remaining.pop(0)
        v = min(remaining, key=lambda w: defect_distance(u, w, d))
        remaining.remove(v)
        pairs.append([u, v])
    # 2-opt improvement of the greedy pairing.
    improved = True
    while improved:
        improved = False
        for i in range(len(pairs)):
            for j in range(i + 1, len(pairs)):
                a, b = pairs[i]
                c, e = pairs[j]
                current = defect_distance(a, b, d) + defect_distance(c, e, d)
                for alt in (((a, c), (b, e)), ((a, e), (b, c))):
                    cost = (defect_distance(alt[0][0], alt[0][1], d)
                            + defect_distance(alt[1][0], alt[1][1], d))
                    if cost < current:
                        pairs[i] = list(alt[0])
                        pairs[j] = list(alt[1])
                        improved = True
                        current = cost
    return [(u, v) for u, v in pairs], False


def decode_logical(error_set, d, edge_list, edge_index):
    defects = syndrome(error_set, d, edge_list)
    pairs, exact = match_defects(defects, d)
    residual = set(error_set)
    for u, v in pairs:
        for idx in path_edges(u, v, d, edge_index):
            residual.symmetric_difference_update({idx})
    wind_x = sum(1 for idx in residual
                 if edge_list[idx][0] == "H" and edge_list[idx][1] == d - 1) % 2
    wind_y = sum(1 for idx in residual
                 if edge_list[idx][0] == "V" and edge_list[idx][2] == d - 1) % 2
    return (wind_x == 1 or wind_y == 1), exact


def toric_mc(d, p, trials, rng):
    edge_list = edges(d)
    edge_index = {e: i for i, e in enumerate(edge_list)}
    fails = 0
    greedy = 0
    for _ in range(trials):
        error_set = {i for i in range(len(edge_list)) if rng.random() < p}
        logical, exact = decode_logical(error_set, d, edge_list, edge_index)
        fails += int(logical)
        greedy += int(not exact)
    rate = fails / trials
    se = math.sqrt(max(rate * (1 - rate), 0.0) / trials)
    return rate, se, greedy / trials


def toric_exact_d3(p):
    """Exact logical rate at d=3 by enumerating all 2^18 error patterns,
    caching the decoder outcome by syndrome."""
    d = 3
    edge_list = edges(d)
    edge_index = {e: i for i, e in enumerate(edge_list)}
    endpoint_masks = []
    for e in edge_list:
        mask = 0
        for (x, y) in endpoints(e, d):
            mask |= 1 << (y * d + x)
        endpoint_masks.append(mask)
    cache = {}

    def correction_homology(syn_mask):
        if syn_mask in cache:
            return cache[syn_mask]
        defects = [(i % d, i // d) for i in range(d * d) if syn_mask >> i & 1]
        pairs, _ = match_defects(defects, d)
        corr = set()
        for u, v in pairs:
            for idx in path_edges(u, v, d, edge_index):
                corr.symmetric_difference_update({idx})
        hx = sum(1 for i in corr if edge_list[i][0] == "H" and edge_list[i][1] == d - 1) % 2
        hy = sum(1 for i in corr if edge_list[i][0] == "V" and edge_list[i][2] == d - 1) % 2
        cache[syn_mask] = (hx, hy)
        return hx, hy

    total = 0.0
    n_edges = len(edge_list)
    for pattern in range(1 << n_edges):
        weight = bin(pattern).count("1")
        prob = p ** weight * (1 - p) ** (n_edges - weight)
        syn_mask = 0
        hx = hy = 0
        m = pattern
        idx = 0
        while m:
            if m & 1:
                syn_mask ^= endpoint_masks[idx]
                kind, x, y = edge_list[idx]
                if kind == "H" and x == d - 1:
                    hx ^= 1
                if kind == "V" and y == d - 1:
                    hy ^= 1
            idx += 1
            m >>= 1
        chx, chy = correction_homology(syn_mask)
        if (hx ^ chx) or (hy ^ chy):
            total += prob
    return total


def main():
    rng = random.Random(20261226)
    results = {"noise": "independent bit flips, perfect syndrome measurement",
               "repetition_code": [], "toric_code": []}

    for d in (3, 5, 7, 9):
        for p in (0.01, 0.05, 0.10, 0.20):
            trials = 40000
            mc = repetition_mc(d, p, trials, rng)
            exact = repetition_exact(d, p)
            results["repetition_code"].append({
                "distance": d, "physical_error_rate": p, "trials": trials,
                "logical_error_rate_mc": mc, "logical_error_rate_exact": exact,
                "abs_difference": abs(mc - exact)})

    for d in (3, 5, 7):
        for p in (0.01, 0.03, 0.05, 0.08, 0.10, 0.12):
            trials = 6000 if d < 7 else 3000
            rate, se, greedy_frac = toric_mc(d, p, trials, rng)
            results["toric_code"].append({
                "distance": d, "physical_error_rate": p, "trials": trials,
                "logical_error_rate": rate, "standard_error": se,
                "greedy_fallback_fraction": greedy_frac})
            print(f"toric d={d} p={p:.2f} logical={rate:.5f} se={se:.5f} "
                  f"greedy={greedy_frac:.3f}", flush=True)

    exact_check = toric_exact_d3(0.05)
    mc_point = [r for r in results["toric_code"]
                if r["distance"] == 3 and r["physical_error_rate"] == 0.05][0]
    results["independent_checks"] = {
        "repetition_analytic_vs_mc_max_abs_difference": max(
            r["abs_difference"] for r in results["repetition_code"]),
        "toric_d3_p0.05_exact_enumeration": exact_check,
        "toric_d3_p0.05_mc": mc_point["logical_error_rate"],
        "toric_d3_p0.05_mc_standard_error": mc_point["standard_error"],
        "toric_check_within_3_standard_errors": bool(
            abs(exact_check - mc_point["logical_error_rate"])
            <= 3 * mc_point["standard_error"] + 1e-12)}

    with open(os.path.join(HERE, "qec_results.json"), "w") as f:
        json.dump(results, f, indent=2)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for d in (3, 5, 7, 9):
        rows = [r for r in results["repetition_code"] if r["distance"] == d]
        axes[0].plot([r["physical_error_rate"] for r in rows],
                     [r["logical_error_rate_exact"] for r in rows],
                     marker="o", label=f"d={d} exact")
    axes[0].set_yscale("log")
    axes[0].set_xlabel("physical error rate p")
    axes[0].set_ylabel("logical error rate")
    axes[0].set_title("Repetition code, majority decoder")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)
    for d in (3, 5, 7):
        rows = [r for r in results["toric_code"] if r["distance"] == d]
        axes[1].errorbar([r["physical_error_rate"] for r in rows],
                         [max(r["logical_error_rate"], 1e-6) for r in rows],
                         yerr=[r["standard_error"] for r in rows],
                         marker="o", capsize=3, label=f"d={d}")
    axes[1].set_yscale("log")
    axes[1].set_xlabel("physical error rate p")
    axes[1].set_ylabel("logical error rate")
    axes[1].set_title("Toric code, matching decoder")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "qec_benchmark.png"), dpi=160)

    print(json.dumps(results["independent_checks"], indent=2))
    for r in results["repetition_code"]:
        print(f"rep d={r['distance']} p={r['physical_error_rate']:.2f} "
              f"mc={r['logical_error_rate_mc']:.5f} exact={r['logical_error_rate_exact']:.5f}")


if __name__ == "__main__":
    main()
