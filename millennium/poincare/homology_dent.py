#!/usr/bin/env python3
"""Exact topology dent for the Poincare conjecture lane.

Great Mysteries Lab, Millennium Prize lane, Poincare conjecture (settled).
AI help declared: this code was written with AI assistance for Haseem Ajaz.
Accounting: solved 0, claims 0 for our lab. We solved nothing here.

Two exact, deterministic computations, Python standard library only.

Part A. Simplicial homology over the integers.
  Boundary matrices for four triangulated closed spaces: the 2-sphere
  (octahedron), the torus (3 by 3 periodic grid), the real projective
  plane (6 vertices, 10 triangles), and the 3-sphere (boundary of the
  4-simplex). Checks: d squared equals 0 exactly as integer matrices,
  Euler characteristic, Betti numbers over Q, torsion in integral
  homology from Smith normal form invariant factors, and Betti numbers
  modulo 2 and modulo 3 by exact Gaussian elimination over finite fields.

  Method note. For a free chain complex, the torsion of H_k equals the
  torsion of coker(d_{k+1}), because C_k / ker(d_k) embeds in the free
  group C_{k-1} and is therefore free. So invariant factors greater
  than 1 in the Smith normal form of d_{k+1} give the torsion of H_k,
  and betti_k = n_k - rank(d_k) - rank(d_{k+1}).

Part B. The Poincare homology sphere group.
  The Poincare homology sphere is S^3 / 2I, where 2I is the binary
  icosahedral group of order 120, acting freely on S^3 by quaternion
  multiplication. Its fundamental group is 2I, so it is not simply
  connected and is not S^3, yet H_1 equals the abelianisation of 2I,
  which is trivial because 2I is perfect. That is why homology alone
  cannot recognise S^3, the point that forced the simply connected
  hypothesis in the conjecture.
  Here 2I is built exactly as the 120 vertices of the 600-cell, unit
  quaternions with coordinates in Q(sqrt(5)), represented exactly as
  pairs of fractions. Checks: 120 distinct elements, unit norm,
  closure under quaternion multiplication (all 14400 products),
  centre of size 2, and the commutator subgroup equals the whole
  group, which proves perfectness and hence H_1 = 0.
  Cross-check: the presentation <s, t | (st)^2 = s^3 = t^5> abelianises
  to relations -s + 2t = 0 and 3s - 5t = 0, determinant -1, so the
  abelianisation is trivial by exact integer arithmetic too.

This verifies known values. It is a checkable dent, not a new result,
and it does not reprove the Poincare conjecture.
"""

import itertools
import json
from fractions import Fraction
from math import gcd

# ---------------------------------------------------------------- Part A

def all_faces(facets):
    """All nonempty faces of the facets, grouped by dimension."""
    by_dim = {}
    for facet in facets:
        facet = tuple(sorted(facet))
        for r in range(1, len(facet) + 1):
            for face in itertools.combinations(facet, r):
                by_dim.setdefault(r - 1, set()).add(face)
    return {k: sorted(v) for k, v in sorted(by_dim.items())}


def boundary_matrix(faces_k, faces_km1):
    """Integer boundary matrix d_k, rows indexed by (k-1)-faces."""
    index = {f: i for i, f in enumerate(faces_km1)}
    mat = [[0] * len(faces_k) for _ in range(len(faces_km1))]
    for j, face in enumerate(faces_k):
        for i in range(len(face)):
            sub = face[:i] + face[i + 1:]
            mat[index[sub]][j] += (-1) ** i
    return mat


def matmul(a, b):
    if not a or not b:
        return []
    rows, inner, cols = len(a), len(b), len(b[0])
    return [[sum(a[i][t] * b[t][j] for t in range(inner))
             for j in range(cols)] for i in range(rows)]


def smith_diagonal(mat):
    """Smith normal form diagonal of a small integer matrix, exact.

    Returns the list of nonzero invariant factors d_1 | d_2 | ... .
    Standard algorithm: repeatedly move the smallest nonzero entry of
    the remaining submatrix to the pivot, clear its row and column by
    Euclidean division, and if the pivot does not divide some entry of
    the remaining submatrix, add that row to the pivot row and repeat.
    """
    a = [row[:] for row in mat]
    m = len(a)
    n = len(a[0]) if m else 0
    diag = []
    r = 0
    while r < m and r < n:
        # Find a nonzero entry in the submatrix.
        if all(a[i][j] == 0 for i in range(r, m) for j in range(r, n)):
            break
        while True:
            # Move smallest nonzero absolute entry to (r, r).
            piv = min(((abs(a[i][j]), i, j)
                       for i in range(r, m) for j in range(r, n)
                       if a[i][j] != 0))
            _, pi, pj = piv
            a[r], a[pi] = a[pi], a[r]
            for row in a:
                row[r], row[pj] = row[pj], row[r]
            # Clear column r below and above within rows >= r, and row r.
            changed = True
            while changed:
                changed = False
                for i in range(r, m):
                    if i != r and a[i][r] != 0:
                        q = a[i][r] // a[r][r]
                        if q != 0:
                            a[i] = [x - q * y for x, y in zip(a[i], a[r])]
                            changed = True
                        if a[i][r] != 0:
                            a[r], a[i] = a[i], a[r]
                            changed = True
                for j in range(r, n):
                    if j != r and a[r][j] != 0:
                        q = a[r][j] // a[r][r]
                        if q != 0:
                            for row in a:
                                row[j] -= q * row[r]
                            changed = True
                        if a[r][j] != 0:
                            for row in a:
                                row[r], row[j] = row[j], row[r]
                            changed = True
            # Pivot must divide every entry of the remaining submatrix.
            bad = None
            for i in range(r + 1, m):
                for j in range(r + 1, n):
                    if a[i][j] % a[r][r] != 0:
                        bad = i
                        break
                if bad is not None:
                    break
            if bad is None:
                break
            a[r] = [x + y for x, y in zip(a[r], a[bad])]
        if a[r][r] < 0:
            a[r] = [-x for x in a[r]]
        diag.append(a[r][r])
        r += 1
    return diag


def rank_mod_p(mat, p):
    a = [[x % p for x in row] for row in mat]
    m = len(a)
    n = len(a[0]) if m else 0
    rank = 0
    for col in range(n):
        piv = next((i for i in range(rank, m) if a[i][col] % p != 0), None)
        if piv is None:
            continue
        a[rank], a[piv] = a[piv], a[rank]
        inv = pow(a[rank][col], -1, p)
        a[rank] = [(x * inv) % p for x in a[rank]]
        for i in range(m):
            if i != rank and a[i][col] != 0:
                f = a[i][col]
                a[i] = [(x - f * y) % p for x, y in zip(a[i], a[rank])]
        rank += 1
        if rank == m:
            break
    return rank


def homology(facets):
    faces = all_faces(facets)
    dims = sorted(faces)
    top = max(dims)
    bounds = {}
    for k in range(1, top + 1):
        bounds[k] = boundary_matrix(faces[k], faces[k - 1])
    # Exact check: d_k composed with d_{k+1} is the zero matrix.
    d_squared_zero = True
    for k in range(1, top):
        prod = matmul(bounds[k], bounds[k + 1])
        if any(x != 0 for row in prod for x in row):
            d_squared_zero = False
    smith = {k: smith_diagonal(bounds[k]) for k in bounds}
    ranks = {k: len(smith[k]) for k in bounds}
    betti = []
    torsion = []
    for k in range(top + 1):
        b = len(faces[k]) - ranks.get(k, 0) - ranks.get(k + 1, 0)
        betti.append(b)
        torsion.append([d for d in smith.get(k + 1, []) if d > 1])
    betti_mod = {}
    for p in (2, 3):
        rm = {k: rank_mod_p(bounds[k], p) for k in bounds}
        betti_mod[str(p)] = [
            len(faces[k]) - rm.get(k, 0) - rm.get(k + 1, 0)
            for k in range(top + 1)
        ]
    chi = sum(((-1) ** k) * len(faces[k]) for k in dims)
    # Each (top-1)-face in exactly 2 facets: closed pseudomanifold check.
    edge_count = {}
    for facet in facets:
        facet = tuple(sorted(facet))
        for sub in itertools.combinations(facet, len(facet) - 1):
            edge_count[sub] = edge_count.get(sub, 0) + 1
    closed = all(v == 2 for v in edge_count.values())
    return {
        "f_vector": [len(faces[k]) for k in dims],
        "euler_characteristic": chi,
        "d_squared_zero_exact": d_squared_zero,
        "closed_each_codim1_face_in_2_facets": closed,
        "boundary_smith_diagonals": {str(k): smith[k] for k in sorted(smith)},
        "betti_over_Q": betti,
        "integral_torsion_invariant_factors": torsion,
        "betti_mod_p": betti_mod,
    }


def octahedron_s2():
    # Vertices: 0,1 = plus/minus x; 2,3 = plus/minus y; 4,5 = plus/minus z.
    facets = []
    for a in (0, 1):
        for b in (2, 3):
            for c in (4, 5):
                facets.append((a, b, c))
    return facets


def torus_grid(n=3):
    def v(i, j):
        return (i % n) * n + (j % n)
    facets = []
    for i in range(n):
        for j in range(n):
            facets.append((v(i, j), v(i + 1, j), v(i, j + 1)))
            facets.append((v(i + 1, j + 1), v(i + 1, j), v(i, j + 1)))
    return facets


def projective_plane():
    # Minimal 6-vertex triangulation, 10 triangles, each of the 15 edges
    # in exactly 2 triangles. Euler characteristic 6 - 15 + 10 = 1.
    return [(0, 1, 2), (0, 1, 3), (0, 2, 4), (0, 3, 5), (0, 4, 5),
            (1, 2, 5), (1, 3, 4), (1, 4, 5), (2, 3, 4), (2, 3, 5)]


def sphere_s3():
    # Boundary of the 4-simplex on vertices 0..4: five tetrahedra.
    return [tuple(v for v in range(5) if v != omit) for omit in range(5)]


# ---------------------------------------------------------------- Part B
# Exact arithmetic in Q(sqrt(5)): element (a, b) means a + b*sqrt(5),
# with a, b fractions.

def qadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qneg(x):
    return (-x[0], -x[1])


def qmul(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


ZERO = (Fraction(0), Fraction(0))
ONE = (Fraction(1), Fraction(0))
HALF = (Fraction(1, 2), Fraction(0))
PHI_HALF = (Fraction(1, 4), Fraction(1, 4))        # phi/2, phi = (1+sqrt5)/2
INV_PHI_HALF = (Fraction(-1, 4), Fraction(1, 4))   # 1/(2 phi)


def quat_mul(p, q):
    a, b, c, d = p
    e, f, g, h = q
    return (
        qadd(qadd(qmul(a, e), qneg(qmul(b, f))),
             qadd(qneg(qmul(c, g)), qneg(qmul(d, h)))),
        qadd(qadd(qmul(a, f), qmul(b, e)),
             qadd(qmul(c, h), qneg(qmul(d, g)))),
        qadd(qadd(qmul(a, g), qneg(qmul(b, h))),
             qadd(qmul(c, e), qmul(d, f))),
        qadd(qadd(qmul(a, h), qmul(b, g)),
             qadd(qneg(qmul(c, f)), qmul(d, e))),
    )


def quat_conj(p):
    return (p[0], qneg(p[1]), qneg(p[2]), qneg(p[3]))


def binary_icosahedral():
    elems = set()
    # 8 elements: permutations of (+-1, 0, 0, 0).
    for pos in range(4):
        for s in (1, -1):
            coords = [ZERO] * 4
            coords[pos] = (Fraction(s), Fraction(0))
            elems.add(tuple(coords))
    # 16 elements: (+-1/2, +-1/2, +-1/2, +-1/2).
    for signs in itertools.product((1, -1), repeat=4):
        elems.add(tuple((Fraction(s, 2), Fraction(0)) for s in signs))
    # 96 elements: even permutations of (+-phi/2, +-1/2, +-1/(2phi), 0).
    base = [PHI_HALF, HALF, INV_PHI_HALF, ZERO]
    even_perms = []
    for perm in itertools.permutations(range(4)):
        inversions = sum(1 for i in range(4) for j in range(i + 1, 4)
                         if perm[i] > perm[j])
        if inversions % 2 == 0:
            even_perms.append(perm)
    for perm in even_perms:
        for signs in itertools.product((1, -1), repeat=3):
            coords = [ZERO] * 4
            sign_iter = iter(signs)
            for slot, src in enumerate(perm):
                val = base[src]
                if src != 3:
                    s = next(sign_iter)
                    val = (s * val[0], s * val[1])
                coords[slot] = val
            elems.add(tuple(coords))
    return elems


def check_binary_icosahedral():
    group = binary_icosahedral()
    identity = (ONE, ZERO, ZERO, ZERO)
    # Unit norm, exact: sum of squares of coordinates equals 1.
    unit = all(
        qadd(qadd(qmul(p[0], p[0]), qmul(p[1], p[1])),
             qadd(qmul(p[2], p[2]), qmul(p[3], p[3]))) == ONE
        for p in group)
    # Closure: every product of two elements is again in the set.
    products_checked = 0
    closed = True
    for p in group:
        for q in group:
            products_checked += 1
            if quat_mul(p, q) not in group:
                closed = False
    # Inverses are conjugates for unit quaternions.
    inverses = all(quat_mul(p, quat_conj(p)) == identity for p in group)
    # Centre.
    centre = [p for p in group
              if all(quat_mul(p, q) == quat_mul(q, p) for q in group)]
    # Commutator subgroup by breadth-first closure.
    commutators = set()
    for p in group:
        for q in group:
            comm = quat_mul(quat_mul(p, q),
                            quat_mul(quat_conj(p), quat_conj(q)))
            commutators.add(comm)
    subgroup = {identity}
    frontier = [identity]
    gens = list(commutators)
    while frontier:
        nxt = []
        for x in frontier:
            for g in gens:
                y = quat_mul(x, g)
                if y not in subgroup:
                    subgroup.add(y)
                    nxt.append(y)
        frontier = nxt
    # Element order distribution.
    orders = {}
    for p in group:
        x, order = p, 1
        while x != identity:
            x = quat_mul(x, p)
            order += 1
        orders[order] = orders.get(order, 0) + 1
    # Presentation abelianisation cross-check, exact determinant.
    # Relations from (st)^2 = s^3 and s^3 = t^5 in additive notation:
    # -s + 2t = 0 and 3s - 5t = 0. Matrix [[-1, 2], [3, -5]].
    det = (-1) * (-5) - 2 * 3
    return {
        "group": "binary icosahedral group 2I, unit quaternions, 600-cell vertices",
        "order": len(group),
        "all_unit_norm_exact": unit,
        "closed_under_multiplication": closed,
        "products_checked": products_checked,
        "conjugate_is_inverse_for_all": inverses,
        "centre_size": len(centre),
        "distinct_commutators": len(commutators),
        "commutator_subgroup_size": len(subgroup),
        "perfect_group": len(subgroup) == len(group),
        "abelianisation_trivial_so_H1_of_poincare_sphere_is_0":
            len(subgroup) == len(group),
        "element_order_distribution": {str(k): orders[k] for k in sorted(orders)},
        "presentation_abelianisation_determinant": det,
        "presentation_abelianisation_trivial": abs(det) == 1,
    }


# ------------------------------------------------------------------ main

EXPECTED = {
    "S2_octahedron": {"betti": [1, 0, 1], "chi": 2, "torsion": [[], [], []]},
    "T2_torus_grid_3x3": {"betti": [1, 2, 1], "chi": 0,
                           "torsion": [[], [], []]},
    "RP2_projective_plane": {"betti": [1, 0, 0], "chi": 1,
                             "torsion": [[], [2], []]},
    "S3_boundary_4_simplex": {"betti": [1, 0, 0, 1], "chi": 0,
                              "torsion": [[], [], [], []]},
}


def main():
    spaces = {
        "S2_octahedron": octahedron_s2(),
        "T2_torus_grid_3x3": torus_grid(3),
        "RP2_projective_plane": projective_plane(),
        "S3_boundary_4_simplex": sphere_s3(),
    }
    results = {
        "lane": "Great Mysteries Lab, Millennium Prize, Poincare conjecture",
        "accounting": {"solved_by_lab": 0, "claims_by_lab": 0, "cost_usd": 0},
        "ai_help_declared": True,
        "part_A_simplicial_homology_over_Z": {},
        "part_B_poincare_homology_sphere_group": check_binary_icosahedral(),
    }
    all_ok = True
    for name, facets in spaces.items():
        h = homology(facets)
        exp = EXPECTED[name]
        ok = (h["betti_over_Q"] == exp["betti"]
              and h["euler_characteristic"] == exp["chi"]
              and h["integral_torsion_invariant_factors"] == exp["torsion"]
              and h["d_squared_zero_exact"]
              and h["closed_each_codim1_face_in_2_facets"])
        h["matches_known_values"] = ok
        all_ok = all_ok and ok
        results["part_A_simplicial_homology_over_Z"][name] = h
    b = results["part_B_poincare_homology_sphere_group"]
    b_ok = (b["order"] == 120 and b["all_unit_norm_exact"]
            and b["closed_under_multiplication"]
            and b["conjugate_is_inverse_for_all"]
            and b["centre_size"] == 2 and b["perfect_group"]
            and b["presentation_abelianisation_trivial"])
    b["matches_known_values"] = b_ok
    all_ok = all_ok and b_ok
    results["all_checks_pass"] = all_ok
    with open("results.json", "w") as fh:
        json.dump(results, fh, indent=2)
        fh.write("\n")
    for name, h in results["part_A_simplicial_homology_over_Z"].items():
        print(name, "f =", h["f_vector"], "chi =", h["euler_characteristic"],
              "betti_Q =", h["betti_over_Q"],
              "torsion =", h["integral_torsion_invariant_factors"],
              "betti_mod2 =", h["betti_mod_p"]["2"],
              "d2=0:", h["d_squared_zero_exact"],
              "ok:", h["matches_known_values"])
    print("2I order =", b["order"], "centre =", b["centre_size"],
          "commutator subgroup =", b["commutator_subgroup_size"],
          "perfect:", b["perfect_group"],
          "orders:", b["element_order_distribution"], "ok:", b_ok)
    print("ALL CHECKS PASS:", all_ok)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
