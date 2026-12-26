"""Exact k=4 swap local optimality for OEIS A352178 odd 22-set.

S = odds -17..25, score 44. Round two proved no improving swap of
k = 1, 2, 3 elements over all integers; the crude gain bound failed
at k = 4 (mixed bound 13 against min removal cost 10). This script
closes k = 4 with a sharper finite reduction, all steps verified:

- Every outside integer has at most 2 neighbours in S (finite
  candidate argument from round two, rechecked here), and exactly
  12 outside integers have 2 neighbours; call them D2.
- Removing U, |U| = 4, loses cost(U) >= 10 (exhaustive).
- Adding X, |X| = 4, gains at most sum of degrees into S plus
  internal edges e(X). An improving swap needs gain >= 11.
- Case split on e(X): e <= 2 gives gain <= 8 + 2 = 10, impossible.
  e = 3 needs degree sum >= 8, so X is entirely inside D2.
  e = 4 needs degree sum >= 7, so at least three elements of X are
  in D2, the fourth has degree at least 1 into S, and it is adjacent
  (pair sum a power of two) to a D2 element, since the three D2
  elements span at most 3 internal edges.
  e = 5 needs degree sum >= 6, so at least two elements are in D2,
  and each non-D2 element has internal degree at least 2 in X
  (only one of six pairs is a non-edge), hence is adjacent to a
  D2 element, and has degree at least 1 into S (otherwise degree
  sum at most 2+2+1+0 = 5).
  e = 6 needs degree sum >= 5, so at least one element is in D2 and
  every other element is adjacent to it, with degree at least 1
  into S, except possibly one degree-0 element when at least two
  elements are in D2; that element is adjacent to at least two D2
  elements, and the same power-difference bound with the two D2
  elements in place of v and a makes it finite too. Both kinds of
  pool element are enumerated.
- So every element of an improving X is either in D2 or adjacent to
  a D2 element v with degree at least 1 into S. Such an element y
  satisfies y = P - v and y = Q - a for powers of two P, Q and
  a in S, so P - Q = v - a, bounded by max |v - a| over D2 and S.
  Distinct powers of two above twice that bound differ by more
  than the bound, so P is bounded; the script computes the bound
  and enumerates the finite candidate pool exactly.
- All 4-subsets X of D2 union pool containing at least one D2
  element are then checked against all U with the exact delta
  formula. If the best delta is at most 0, no improving 4-swap
  exists over all integers. This is local optimality at k = 4
  only; it does not prove a(22) = 44.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-26. No public claim.
"""
import itertools
import json
from pathlib import Path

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
    # Finite candidate argument: outside degree >= 2 implies x = P - a
    # for a power P <= 64 and a in S (round two docstring).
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
    for U in itertools.combinations(S, 4):
        cost = sum(degrees[u] for u in U) - sum(
            1 for a, b in itertools.combinations(U, 2) if pw(a + b))
        removal.append((U, cost))
    min_cost = min(c for _, c in removal)

    # Bound for pool elements y adjacent to v in D2 with degree >= 1
    # into S: y = P - v = Q - a, so |P - Q| = |v - a| <= bound_diff.
    # If P > 2*bound_diff and Q != P then |P - Q| >= P/2 > bound_diff,
    # contradiction; if Q == P then y = a in S, contradiction.
    # Hence P <= 2*bound_diff.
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
    # Degree-0 pool elements adjacent to at least two D2 elements:
    # y = P - v1 = Q - v2 gives |P - Q| = |v1 - v2| <= bound_diff,
    # so the same P bound applies.
    for v1, v2 in itertools.combinations(deg2, 2):
        p = 1
        while p <= p_max:
            y = p - v1
            if y not in S and y not in deg2 and pw(y + v2):
                pool.add(y)
            p *= 2
    pool = sorted(pool)
    universe = sorted(set(deg2) | set(pool))

    best_delta = None
    best_example = None
    ties = 0
    checked_x = 0
    s_index = {a: i for i, a in enumerate(S)}
    # Precompute per-X gain0 and overlap row, then exact delta over U.
    import numpy as np
    u_indicator = np.zeros((len(removal), len(S)), dtype=np.int32)
    for i, (U, _) in enumerate(removal):
        for u in U:
            u_indicator[i, s_index[u]] = 1
    costs = np.array([c for _, c in removal], dtype=np.int32)
    x_subsets = [X for X in itertools.combinations(universe, 4)
                 if any(x in deg2 for x in X)]
    for lo in range(0, len(x_subsets), 256):
        chunk = x_subsets[lo:lo + 256]
        gains = []
        rows = []
        for X in chunk:
            gain0 = sum(len(neighbours_in_s(x)) for x in X) + sum(
                1 for a, b in itertools.combinations(X, 2) if pw(a + b))
            gains.append(gain0)
            row = [0] * len(S)
            for x in X:
                for a in neighbours_in_s(x):
                    row[s_index[a]] += 1
            rows.append(row)
        delta_mat = (np.array(gains, dtype=np.int32)[:, None]
                     - np.array(rows, dtype=np.int32) @ u_indicator.T
                     - costs[None, :])
        checked_x += len(chunk)
        chunk_best = int(delta_mat.max())
        if best_delta is None or chunk_best > best_delta:
            best_delta = chunk_best
            ties = int((delta_mat == chunk_best).sum())
            xi, ui = np.unravel_index(int(delta_mat.argmax()), delta_mat.shape)
            best_example = [list(removal[ui][0]), list(chunk[xi])]
        elif chunk_best == best_delta:
            ties += int((delta_mat == chunk_best).sum())

    # Independent recount of the best example by direct scoring.
    U, X = best_example
    new_set = sorted((set(S) - set(U)) | set(X))
    direct_delta = score(new_set) - 44
    assert direct_delta == best_delta, (direct_delta, best_delta)

    result = {
        "set": S, "score": 44, "k": 4,
        "min_removal_cost": min_cost,
        "degree_2_outside_candidates": deg2,
        "pool_bound_diff": bound_diff,
        "pool_power_max": p_max,
        "pool_adjacent_to_deg2_with_degree_at_least_1": pool,
        "universe_size": len(universe),
        "x_subsets_checked": checked_x,
        "u_subsets_checked": len(removal),
        "best_delta": best_delta,
        "best_example_remove_add": best_example,
        "ties_at_best_delta": ties,
        "direct_recount_delta": direct_delta,
        "proved_no_improving_4_swap": best_delta <= 0,
        "scope": ("Exact over all integers by the finite reduction in "
                  "the module docstring. Local optimality at k=4 only; "
                  "a(22)=44 is not proved, a better set differing in "
                  "5 or more elements is not ruled out."),
    }
    (HERE / "a352178_k4.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
