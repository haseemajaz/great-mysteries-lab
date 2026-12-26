"""Exact k=5 swap local optimality for OEIS A352178 odd 22-set.

S = odds -17..25, score 44. Rounds two and three proved no improving
swap of k = 1, 2, 3, 4 elements over all integers. This script closes
k = 5 with the same finite universe plus one new lemma.

Lemma (common neighbour): in the graph on integers where adjacency
means the pair sum is a power of two, any two distinct vertices a, b
have at most one common neighbour. Proof: a common neighbour c
satisfies c = 2^p - a = 2^q - b, so 2^p - 2^q = a - b. For a fixed
nonzero difference there is at most one pair of powers of two with
that difference: if p > q then 2^q (2^(p-q) - 1) = a - b determines
q as the 2-adic valuation and then p; the case p < q is symmetric,
and p = q would give a = b. So the graph has no 4-cycle.

Corollary: a set of 5 integers spans at most 6 power-sum pairs, and
a set of 4 spans at most 4. Proof: sum over vertices of C(deg, 2)
counts, for each pair of vertices, their common neighbours, so it
is at most C(5, 2) = 10 (respectively C(4, 2) = 6). Seven edges on
5 vertices give degree sum 14, minimising sum C(deg, 2) at degrees
3,3,3,3,2 gives 13 > 10, impossible. Five edges on 4 vertices give
degree sum 10, minimised at 3,3,2,2 giving 8 > 6, impossible.

Finite reduction for k = 5, reusing round three facts, all rechecked
here: every outside integer has at most 2 neighbours in S, exactly
12 have 2 (call them D2), removing 5 elements costs at least 13
(exhaustive), so an improving added 5-set X needs gain at least 14,
where gain is at most degree sum into S plus internal edges e(X),
and e(X) <= 6 by the corollary.

- e <= 3: gain <= 10 + 3 = 13, impossible.
- e = 4: degree sum 10, X entirely inside D2.
- e = 5: degree sum at least 9, so at least four elements in D2 and
  the fifth has degree at least 1 into S. Its internal degree is at
  least 1, else the other four span 5 edges, impossible; so it is
  adjacent to a D2 element. Degree at least 1 plus adjacency to D2
  puts it in the finite pool below.
- e = 6: degree sum at least 8, so at least three elements in D2.
  With 4 in D2, the fifth has internal degree at least 2 (the four
  span at most 4 edges), so it is adjacent to at least two D2
  elements; it is in the pool whether its degree into S is 0 or at
  least 1. With exactly 3 in D2, both others have degree exactly 1
  into S, and each is adjacent to a D2 element, else removing it
  leaves 4 vertices spanning at least 5 edges, impossible; so both
  are in the pool. With 5 in D2 there is nothing to show.

Pool finiteness is the round three power-difference bound: an
element adjacent to a D2 element v with degree at least 1 into S
satisfies y = P - v = Q - a, so |P - Q| = |v - a| is bounded and P
is bounded; a degree-0 element adjacent to two D2 elements is
bounded the same way. The enumerated universe D2 plus pool has 32
integers. All 5-subsets X of the universe with at least three D2
elements (the case analysis shows an improving X must have them)
are checked against all 26,334 removal sets with the exact delta
formula, and the best example is recounted by direct scoring.

Scope: exact local optimality at k = 5 only. Combined with earlier
rounds the odd 22-set is k-swap locally optimal for k = 1 to 5 over
all integers. This does not prove a(22) = 44; a better set differing
in 6 or more elements is not ruled out.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-26. No public claim.
"""
import itertools
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S = list(range(-17, 26, 2))


def pw(v):
    return v > 0 and (v & (v - 1)) == 0


def score(s):
    return sum(1 for a, b in itertools.combinations(s, 2) if pw(a + b))


def neighbours_in_s(x):
    return [a for a in S if pw(x + a)]


def main():
    assert score(S) == 44
    degrees = {x: sum(1 for a in S if a != x and pw(x + a)) for x in S}

    candidates = set()
    p = 1
    while p <= 64:
        for a in S:
            candidates.add(p - a)
        p *= 2
    candidates -= set(S)
    deg2 = sorted(x for x in candidates if len(neighbours_in_s(x)) == 2)
    assert max(len(neighbours_in_s(x)) for x in candidates) == 2
    assert len(deg2) == 12, deg2

    removal = []
    for U in itertools.combinations(S, 5):
        cost = sum(degrees[u] for u in U) - sum(
            1 for a, b in itertools.combinations(U, 2) if pw(a + b))
        removal.append((U, cost))
    min_cost = min(c for _, c in removal)
    assert min_cost == 13, min_cost

    bound_diff = max(abs(v - a) for v in deg2 for a in S)
    p_max = 2 * bound_diff
    pool = set()
    for v in deg2:
        p = 1
        while p <= p_max:
            y = p - v
            if y not in S and y not in deg2 and len(neighbours_in_s(y)) >= 1:
                pool.add(y)
            p *= 2
    for v1, v2 in itertools.combinations(deg2, 2):
        p = 1
        while p <= p_max:
            y = p - v1
            if y not in S and y not in deg2 and pw(y + v2):
                pool.add(y)
            p *= 2
    pool = sorted(pool)
    universe = sorted(set(deg2) | set(pool))
    assert len(universe) == 32, universe

    # Precompute per-element data once; enumerate with numpy.
    u_index = {x: i for i, x in enumerate(universe)}
    adj_u = np.zeros((len(universe), len(universe)), dtype=np.int32)
    for i, a in enumerate(universe):
        for j, b in enumerate(universe):
            if i < j and pw(a + b):
                adj_u[i, j] = adj_u[j, i] = 1
    deg_s = np.array([len(neighbours_in_s(x)) for x in universe],
                     dtype=np.int32)
    s_index = {a: i for i, a in enumerate(S)}
    neigh_row = np.zeros((len(universe), len(S)), dtype=np.int32)
    for i, x in enumerate(universe):
        for a in neighbours_in_s(x):
            neigh_row[i, s_index[a]] = 1
    is_deg2 = np.array([x in deg2 for x in universe])
    combos = np.array(list(itertools.combinations(range(len(universe)), 5)),
                      dtype=np.int32)
    pairs = list(itertools.combinations(range(5), 2))
    e_all = sum(adj_u[combos[:, i], combos[:, j]] for i, j in pairs)
    max_e_universe = int(e_all.max())
    assert max_e_universe <= 6, max_e_universe
    keep = is_deg2[combos].sum(axis=1) >= 3
    combos = combos[keep]
    e_all = e_all[keep]
    gains_all = deg_s[combos].sum(axis=1) + e_all
    # Exact delta is at most gain - min_cost, so only gain >= 14 can
    # improve. Filtering to those X is exact for the proof and avoids
    # a large matrix product under shared CPU.
    n_x_at_least_3_deg2 = int(len(combos))
    max_gain = int(gains_all.max())
    gain_keep = gains_all >= min_cost + 1
    combos = combos[gain_keep]
    gains_all = gains_all[gain_keep]

    u_indicator = np.zeros((len(removal), len(S)), dtype=np.int32)
    for i, (U, _) in enumerate(removal):
        for u in U:
            u_indicator[i, s_index[u]] = 1
    costs = np.array([c for _, c in removal], dtype=np.int32)

    best_delta = None
    best_example = None
    ties = 0
    checked_x = 0
    for lo in range(0, len(combos), 256):
        chunk = combos[lo:lo + 256]
        rows = neigh_row[chunk].sum(axis=1)
        delta_mat = (gains_all[lo:lo + 256].astype(np.int32)[:, None]
                     - rows @ u_indicator.T
                     - costs[None, :])
        checked_x += len(chunk)
        chunk_best = int(delta_mat.max())
        if best_delta is None or chunk_best > best_delta:
            best_delta = chunk_best
            ties = int((delta_mat == chunk_best).sum())
            xi, ui = np.unravel_index(int(delta_mat.argmax()), delta_mat.shape)
            best_example = [list(removal[ui][0]),
                            [universe[i] for i in chunk[xi]]]
        elif chunk_best == best_delta:
            ties += int((delta_mat == chunk_best).sum())

    if best_example is None:
        # No X reached gain 14, so every delta is at most
        # max_gain - min_cost <= 0 by the gain bound alone.
        best_delta_upper_bound = max_gain - min_cost
        assert best_delta_upper_bound <= 0
        direct_delta = None
    else:
        U, X = best_example
        new_set = sorted((set(S) - set(U)) | set(X))
        direct_delta = score(new_set) - 44
        assert direct_delta == best_delta, (direct_delta, best_delta)
        best_delta_upper_bound = best_delta

    result = {
        "set": S, "score": 44, "k": 5,
        "min_removal_cost": min_cost,
        "degree_2_outside_candidates": deg2,
        "pool_bound_diff": bound_diff,
        "pool_power_max": p_max,
        "pool": pool,
        "universe_size": len(universe),
        "max_internal_edges_universe_5_subsets": max_e_universe,
        "lemma": ("Any two integers have at most one common neighbour "
                  "in the power-sum graph, so 5 integers span at most "
                  "6 power-sum pairs and 4 span at most 4."),
        "x_subsets_at_least_3_deg2": n_x_at_least_3_deg2,
        "max_gain_at_least_3_deg2": max_gain,
        "x_subsets_gain_at_least_14_checked_exactly": checked_x,
        "u_subsets_checked": len(removal),
        "best_delta_exact_if_gain_at_least_14_else_null": best_delta,
        "best_delta_upper_bound": best_delta_upper_bound,
        "best_example_remove_add": best_example,
        "ties_at_best_delta": ties,
        "direct_recount_delta": direct_delta,
        "proved_no_improving_5_swap": best_delta_upper_bound <= 0,
        "scope": ("Exact over all integers by the finite reduction in "
                  "the module docstring. Local optimality at k=5 only; "
                  "a(22)=44 is not proved, a better set differing in "
                  "6 or more elements is not ruled out."),
    }
    (HERE / "a352178_k5.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
