#!/usr/bin/env python3
"""Exact rational toy for DARPA Challenge 7 (Occam's Razor in Many Dimensions).

Question in miniature: when can a k-sparse vector x in Q^n be recovered
exactly and uniquely from m linear measurements y = A x?
Uniform exact recovery of all k-sparse vectors requires every set of 2k
columns of A to be linearly independent (spark > 2k), hence m >= 2k.
Here n=12, m=5, k=2, A is the integer Vandermonde matrix A[i][j]=(j+1)^i.
All arithmetic is exact (fractions.Fraction). No floating point is used.

Checks:
1. Every 4-column subset (C(12,4)=495) has exact rank 4.
2. A planted 2-sparse x is recovered by exhaustive support search:
   exactly one support of size <=2 solves A x = y exactly.
3. Sharpness at this size: for k=3, 2k=6 > m=5, and an explicit pair of
   distinct 3-sparse vectors with identical measurements is exhibited
   from an exact null vector supported on 6 coordinates.
This verifies a textbook threshold in one small instance. It is not
progress on Challenge 7 as stated.
"""
import itertools
import json
from fractions import Fraction
from pathlib import Path

N, M, K = 12, 5, 2
A = [[Fraction(j + 1) ** i for j in range(N)] for i in range(M)]


def rank_exact(cols):
    rows = [[A[i][j] for j in cols] for i in range(M)]
    r = 0
    for c in range(len(cols)):
        piv = next((i for i in range(r, M) if rows[i][c] != 0), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        pv = rows[r][c]
        rows[r] = [v / pv for v in rows[r]]
        for i in range(M):
            if i != r and rows[i][c] != 0:
                f = rows[i][c]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[r])]
        r += 1
    return r


def solve_on_support(support, y):
    """Exact solution of A[:,support] z = y, or None if inconsistent.
    Uses the first len(support) rows if square-nonsingular, then verifies
    all rows exactly."""
    s = len(support)
    rows = [[A[i][j] for j in support] + [y[i]] for i in range(s)]
    for c in range(s):
        piv = next((i for i in range(c, s) if rows[i][c] != 0), None)
        if piv is None:
            return None
        rows[c], rows[piv] = rows[piv], rows[c]
        pv = rows[c][c]
        rows[c] = [v / pv for v in rows[c]]
        for i in range(s):
            if i != c and rows[i][c] != 0:
                f = rows[i][c]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[c])]
    z = [rows[i][s] for i in range(s)]
    for i in range(M):
        if sum(A[i][support[t]] * z[t] for t in range(s)) != y[i]:
            return None
    return z


def main():
    subsets = list(itertools.combinations(range(N), 2 * K))
    ranks = [rank_exact(c) for c in subsets]
    assert all(r == 2 * K for r in ranks)

    planted = {2: Fraction(3, 2), 9: Fraction(-5, 1)}  # 0-based coords 2 and 9
    y = [sum(A[i][j] * v for j, v in planted.items()) for i in range(M)]
    solutions = []
    for size in (1, 2):
        for support in itertools.combinations(range(N), size):
            z = solve_on_support(list(support), y)
            if z is not None and all(v != 0 for v in z):
                solutions.append((support, z))
    assert len(solutions) == 1
    assert solutions[0][0] == tuple(sorted(planted))
    assert solutions[0][1] == [planted[j] for j in sorted(planted)]

    # Sharpness: exact null vector on first 6 coordinates.
    # Solve A[:,0:5] z = -A[:,5], set coordinate 5 to 1.
    z = solve_on_support(list(range(5)), [-A[i][5] for i in range(M)])
    assert z is not None and all(v != 0 for v in z)
    null = z + [Fraction(1)]
    assert all(sum(A[i][j] * null[j] for j in range(6)) == 0 for i in range(M))
    left = {j: null[j] for j in range(3)}          # 3-sparse
    right = {j: -null[j] for j in range(3, 6)}     # 3-sparse, distinct
    y_left = [sum(A[i][j] * v for j, v in left.items()) for i in range(M)]
    y_right = [sum(A[i][j] * v for j, v in right.items()) for i in range(M)]
    assert y_left == y_right and left != right

    results = {
        "challenge": "DARPA 7, Occam's Razor in Many Dimensions (toy instance only)",
        "n": N, "m_measurements": M, "k_sparsity": K,
        "matrix": "A[i][j] = (j+1)^i, i=0..4, j=0..11, exact integers",
        "arithmetic": "exact rational (fractions.Fraction), no floating point",
        "four_column_subsets_checked": len(subsets),
        "all_four_column_subsets_rank_4": True,
        "planted_x_0based": {str(j): str(v) for j, v in sorted(planted.items())},
        "measurements_y": [str(v) for v in y],
        "supports_size_le_2_searched": sum(
            len(list(itertools.combinations(range(N), s))) for s in (1, 2)),
        "exact_solutions_found": 1,
        "recovered_support_0based": list(solutions[0][0]),
        "recovered_values": [str(v) for v in solutions[0][1]],
        "sharpness_k3": {
            "claim": "m=5 cannot uniformly recover all 3-sparse vectors (2k=6>m)",
            "null_vector_first_6_coords": [str(v) for v in null],
            "left_3sparse": {str(j): str(v) for j, v in left.items()},
            "right_3sparse": {str(j): str(v) for j, v in right.items()},
            "identical_measurements": [str(v) for v in y_left],
            "verified_exactly": True,
        },
        "conclusion": (
            "In this instance m=5 measurements uniquely and exactly recover "
            "every 2-sparse vector (spark condition verified on all 495 "
            "4-column subsets), and m=5 provably fails for 3-sparse vectors. "
            "Textbook threshold, small instance. No claim about Challenge 7 "
            "in general, noisy sensing, or efficient algorithms."
        ),
        "cost_usd": 0,
        "solved_claims": 0,
    }
    out = Path(__file__).with_name("results.json")
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
