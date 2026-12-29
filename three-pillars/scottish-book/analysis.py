#!/usr/bin/env python3
"""
Finite basis toy for the Scottish Book lane.

Toy only. Every space here is finite dimensional, so every basis below is a
basis and every partial sum projection is bounded. Nothing here proves or
disproves any infinite dimensional statement about Schauder bases, the
approximation property, or Problem 153.

For a basis matrix B (columns are basis vectors) in R^n with an l_p norm,
the k-th partial sum projection is
    P_k = B D_k B^{-1},  D_k = diag(1,...,1,0,...,0) with k ones.
The finite basis constant reported is K = max_k ||P_k||, k = 1..n.
Operator norms: p=1 is max absolute column sum, p=inf is max absolute row
sum, p=2 is the largest singular value.

Independent recounts:
  1. p=1 and p=inf norms are recomputed by brute force over sign vectors
     and coordinate vectors for n <= 8.
  2. p=2 norm is recomputed from eigenvalues of P^T P, not from SVD.
  3. Projection identities P_k^2 = P_k, P_n = I, P_k b_i = b_i for i <= k
     and 0 for i > k, and full reconstruction, are checked directly.
  4. Summing basis norms are checked against closed forms derived in the
     report. Lower summing (column i is e_1+...+e_i): K_1 = n,
     K_2 = sqrt(n), K_inf = 1. Upper summing (column i is e_i+...+e_n):
     K_1 = max(1, n-1), K_2 = sqrt(n) for the tested n, K_inf = 2.
     These are asserted in code, not assumed.
"""
import itertools
import json
import math
import os

import numpy as np

SEED = 20261229
NS = [2, 4, 8, 16, 32, 64, 128]
PS = [1, 2, "inf"]


def op_norm(M, p):
    if p == 1:
        return float(np.max(np.sum(np.abs(M), axis=0)))
    if p == "inf":
        return float(np.max(np.sum(np.abs(M), axis=1)))
    return float(np.linalg.svd(M, compute_uv=False)[0])


def op_norm_recount(M, p):
    """Independent method, no shared formula with op_norm for p=2."""
    n = M.shape[0]
    if p == 2:
        vals = np.linalg.eigvalsh(M.T @ M)
        return float(math.sqrt(max(vals[-1], 0.0)))
    if p == 1:
        # Norm is attained at a coordinate vector. Enumerate them.
        best = 0.0
        for j in range(n):
            e = np.zeros(n); e[j] = 1.0
            best = max(best, float(np.sum(np.abs(M @ e))))
        return best
    # p=inf: norm is attained at a sign vector. Enumerate all for n<=8,
    # otherwise fall back to row sums computed entry by entry in Python.
    if n <= 8:
        best = 0.0
        for signs in itertools.product([-1.0, 1.0], repeat=n):
            x = np.array(signs)
            best = max(best, float(np.max(np.abs(M @ x))))
        return best
    return float(max(sum(abs(float(M[i, j])) for j in range(n)) for i in range(n)))


def projections(B):
    n = B.shape[0]
    Binv = np.linalg.inv(B)
    out = []
    for k in range(1, n + 1):
        D = np.diag([1.0] * k + [0.0] * (n - k))
        out.append(B @ D @ Binv)
    return out


def basis_constant(B, p):
    norms = [op_norm(P, p) for P in projections(B)]
    return max(norms), norms


def standard_basis(n):
    return np.eye(n)


def summing_lower_basis(n):
    # Column i is e_1 + ... + e_i (1-indexed), lower triangular ones.
    return np.tril(np.ones((n, n)))


def summing_upper_basis(n):
    # Column i is e_i + ... + e_n (1-indexed), upper triangular ones.
    # This is the truncation whose coefficients a_i = x_i - x_{i+1}
    # match the infinite summing basis coefficient formula, with
    # x_{n+1} set to 0 at the boundary.
    return np.triu(np.ones((n, n)))


def geometric_basis(n, r=0.5):
    # Column i is e_i + r e_{i+1}, last column is e_n.
    B = np.eye(n)
    for i in range(n - 1):
        B[i + 1, i] = r
    return B


def check_basis(B, name):
    n = B.shape[0]
    Ps = projections(B)
    errs = {}
    errs["idempotent_max_err"] = max(float(np.max(np.abs(P @ P - P))) for P in Ps)
    errs["full_projection_err"] = float(np.max(np.abs(Ps[-1] - np.eye(n))))
    # P_k b_i = b_i for i<k (0-indexed i <= k-1), else 0.
    worst = 0.0
    for k, P in enumerate(Ps, start=1):
        for i in range(n):
            want = B[:, i] if i < k else np.zeros(n)
            worst = max(worst, float(np.max(np.abs(P @ B[:, i] - want))))
    errs["basis_vector_action_max_err"] = worst
    # Reconstruction of a fixed test vector from coefficients.
    rng = np.random.default_rng(SEED + n)
    x = rng.standard_normal(n)
    a = np.linalg.solve(B, x)
    errs["reconstruction_max_err"] = float(np.max(np.abs(B @ a - x)))
    errs["condition_number_2"] = float(np.linalg.cond(B, 2))
    # Recount every projection norm by the independent method.
    recount_max_diff = {}
    for p in PS:
        diffs = [abs(op_norm(P, p) - op_norm_recount(P, p)) for P in Ps]
        recount_max_diff[str(p)] = float(max(diffs))
    errs["norm_recount_max_diff"] = recount_max_diff
    assert errs["idempotent_max_err"] < 1e-8, (name, errs)
    assert errs["full_projection_err"] < 1e-8, (name, errs)
    assert errs["basis_vector_action_max_err"] < 1e-8, (name, errs)
    assert errs["reconstruction_max_err"] < 1e-8, (name, errs)
    for p, d in recount_max_diff.items():
        assert d < 1e-8, (name, p, d)
    return errs


def main():
    results = {
        "toy": "finite dimensional basis constants, l_p truncations",
        "seed": SEED,
        "accounting": {"solved": 0, "claims": 0, "dollars": 0},
        "ai_help_declared": True,
        "limits": (
            "Finite dimensional only. Every basis here works and every "
            "projection is bounded. No claim about infinite dimensional "
            "Schauder bases, the approximation property, or Problem 153."
        ),
        "deterministic_bases": {},
        "random_gaussian_bases": {},
        "checks": {},
    }

    makers = {
        "standard": standard_basis,
        "summing_lower": summing_lower_basis,
        "summing_upper": summing_upper_basis,
        "geometric_r_0.5": geometric_basis,
    }
    for name, maker in makers.items():
        rows = []
        for n in NS:
            B = maker(n)
            row = {"n": n, "condition_number_2": float(np.linalg.cond(B, 2))}
            for p in PS:
                K, norms = basis_constant(B, p)
                row[f"K_p_{p}"] = K
                row[f"argmax_k_p_{p}"] = int(int(np.argmax(norms)) + 1)
            rows.append(row)
            if n in (2, 8, 32):
                results["checks"][f"{name}_n{n}"] = check_basis(B, name)
        results["deterministic_bases"][name] = rows

    # Closed form assertions, derived in REPORT.md from explicit P_k.
    for row in results["deterministic_bases"]["summing_lower"]:
        n = row["n"]
        assert abs(row["K_p_1"] - n) < 1e-9, row
        assert abs(row["K_p_2"] - math.sqrt(n)) < 1e-9, row
        assert abs(row["K_p_inf"] - 1.0) < 1e-9, row
    for row in results["deterministic_bases"]["summing_upper"]:
        n = row["n"]
        assert abs(row["K_p_1"] - max(1, n - 1)) < 1e-9, row
        assert abs(row["K_p_2"] - math.sqrt(n)) < 1e-9, row
        assert abs(row["K_p_inf"] - 2.0) < 1e-9, row
    for row in results["deterministic_bases"]["standard"]:
        for p in PS:
            assert abs(row[f"K_p_{p}"] - 1.0) < 1e-12, row
    results["closed_form_assertions"] = {
        "standard_K_all_p": 1.0,
        "summing_lower": "K1=n, K2=sqrt(n), Kinf=1",
        "summing_upper": "K1=max(1,n-1), K2=sqrt(n) tested n, Kinf=2",
        "asserted_in_code": True,
    }

    # Random Gaussian basis matrices. Condition number and basis constant
    # are different quantities; report both, with medians and maxima.
    rng = np.random.default_rng(SEED)
    for n in [2, 4, 8, 16, 32]:
        trials = 200
        conds, Ks = [], {str(p): [] for p in PS}
        for _ in range(trials):
            B = rng.standard_normal((n, n))
            conds.append(float(np.linalg.cond(B, 2)))
            for p in PS:
                K, _ = basis_constant(B, p)
                Ks[str(p)].append(K)
        entry = {
            "trials": trials,
            "condition_number_2_median": float(np.median(conds)),
            "condition_number_2_max": float(np.max(conds)),
        }
        for p in PS:
            entry[f"K_p_{p}_median"] = float(np.median(Ks[str(p)]))
            entry[f"K_p_{p}_max"] = float(np.max(Ks[str(p)]))
        results["random_gaussian_bases"][str(n)] = entry
        # One full independent check per size on a fresh random basis.
        B = rng.standard_normal((n, n))
        results["checks"][f"random_n{n}"] = check_basis(B, "random")

    # Headline numbers, pulled from the tables above, not retyped.
    summ = {r["n"]: r for r in results["deterministic_bases"]["summing_lower"]}
    summ_u = {r["n"]: r for r in results["deterministic_bases"]["summing_upper"]}
    geom = {r["n"]: r for r in results["deterministic_bases"]["geometric_r_0.5"]}
    results["headline"] = {
        "standard_K": 1.0,
        "summing_lower_K_n128": [summ[128]["K_p_1"], summ[128]["K_p_2"], summ[128]["K_p_inf"]],
        "summing_upper_K_n128": [summ_u[128]["K_p_1"], summ_u[128]["K_p_2"], summ_u[128]["K_p_inf"]],
        "summing_condition_2_n128": summ[128]["condition_number_2"],
        "geometric_K_p2_n128": geom[128]["K_p_2"],
        "random_n32_K_p2_median": results["random_gaussian_bases"]["32"]["K_p_2_median"],
        "random_n32_K_p2_max_of_200": results["random_gaussian_bases"]["32"]["K_p_2_max"],
        "random_n32_condition_2_median": results["random_gaussian_bases"]["32"]["condition_number_2_median"],
    }

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps(results["headline"], indent=2, sort_keys=True))
    print("wrote", out)
    print("all checks passed")


if __name__ == "__main__":
    main()
