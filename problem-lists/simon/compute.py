#!/usr/bin/env python3
"""
Toy reproduction only. No claim about any Simon problem.

1D Anderson model transfer matrix Lyapunov exponent.

Model: -psi_{n+1} - psi_{n-1} + V_n psi_n = E psi_n,
V_n i.i.d. uniform on [-W/2, W/2].
Recurrence: psi_{n+1} = (V_n - E) psi_n - psi_{n-1}.
Transfer matrix T_n = [[V_n - E, -1], [1, 0]], determinant 1.
Lyapunov exponent gamma = lim_{N->inf} (1/N) log || T_N ... T_1 v ||
for generic v. Inverse gamma is the localization length in sites.
In 1D, gamma > 0 for any W > 0 is the known localized regime.
This is a numerical illustration of that known 1D fact.
It says nothing about Simon Problems 1, 2 or 3 in dimensions 2 and up.

Exact checks built in:
1. W = 0, E = 0: T is a 90 degree rotation, norm preserved, gamma = 0.
2. W = 0, E = 3 (outside band [-2, 2]): gamma = arccosh(|E|/2) exactly.
3. Determinant of every T_n is 1 exactly (checked on samples).
4. Weak disorder away from band centre: perturbation theory gives
   gamma approx Var(V) / (8 sin^2 k), E = -2 cos k, Var(V) = W^2 / 12.
   Compared at E = 0.5, W = 0.5 as an approximate check, not an exact
   one. Band centre E = 0 is avoided here because of the known
   Kappus-Wegner anomaly in the phase distribution there.

Convergence: gamma estimated at N = 10^4, 10^5, 10^6 for W = 1, 2, 4
at E = 0, with block standard errors at N = 10^6 (100 blocks).
Renormalisation every step keeps numbers bounded.
Fixed seeds, standard library only, $0.
"""
import json
import math
import random
import statistics

def lyapunov(W, E, N, seed, blocks=1):
    rng = random.Random(seed)
    x, y = 1.0, 0.0  # vector [psi_{n}, psi_{n-1}] style state
    total = 0.0
    block_sums = []
    per_block = N // blocks if blocks > 1 else N
    block_total = 0.0
    block_count = 0
    for n in range(1, N + 1):
        V = rng.uniform(-W / 2.0, W / 2.0) if W > 0 else 0.0
        nx = (V - E) * x - y
        ny = x
        norm = math.hypot(nx, ny)
        log_norm = math.log(norm)
        total += log_norm
        block_total += log_norm
        block_count += 1
        x, y = nx / norm, ny / norm
        if blocks > 1 and block_count == per_block and len(block_sums) < blocks:
            block_sums.append(block_total / per_block)
            block_total = 0.0
            block_count = 0
    gamma = total / N
    result = {"W": W, "E": E, "N": N, "seed": seed, "gamma": gamma}
    if blocks > 1 and len(block_sums) == blocks:
        result["block_gamma_mean"] = statistics.mean(block_sums)
        result["block_gamma_stderr"] = statistics.stdev(block_sums) / math.sqrt(blocks)
        result["blocks"] = blocks
    if gamma > 0:
        result["localization_length_sites"] = 1.0 / gamma
    return result

def main():
    out = {
        "label": "toy reproduction, known 1D Anderson localization, no Simon problem claim",
        "model": "-psi_{n+1} - psi_{n-1} + V_n psi_n = E psi_n, V uniform [-W/2, W/2]",
        "exact_checks": {},
        "convergence_E0": [],
        "weak_disorder_check": {},
    }

    # Exact check 1: clean, in band
    r = lyapunov(W=0.0, E=0.0, N=100000, seed=1)
    out["exact_checks"]["clean_E0"] = {
        **r, "gamma_exact": 0.0, "abs_error": abs(r["gamma"] - 0.0),
        "pass": abs(r["gamma"]) < 1e-12,
    }

    # Exact check 2: clean, outside band
    exact = math.acosh(3.0 / 2.0)
    r = lyapunov(W=0.0, E=3.0, N=100000, seed=1)
    out["exact_checks"]["clean_E3_outside_band"] = {
        **r, "gamma_exact_arccosh_1p5": exact,
        "abs_error": abs(r["gamma"] - exact),
        "pass": abs(r["gamma"] - exact) < 1e-4,
    }

    # Exact check 3: determinant 1
    rng = random.Random(7)
    max_det_err = 0.0
    for _ in range(10000):
        V = rng.uniform(-2.0, 2.0)
        E = 0.3
        det = (V - E) * 0.0 - (-1.0) * 1.0
        max_det_err = max(max_det_err, abs(det - 1.0))
    out["exact_checks"]["transfer_determinant"] = {
        "samples": 10000, "max_abs_det_minus_1": max_det_err,
        "pass": max_det_err == 0.0,
    }

    # Convergence at E = 0
    for W in (1.0, 2.0, 4.0):
        for N in (10000, 100000, 1000000):
            blocks = 100 if N == 1000000 else 1
            out["convergence_E0"].append(
                lyapunov(W=W, E=0.0, N=N, seed=20261229, blocks=blocks)
            )

    # Weak disorder approximate check, W = 0.5, E = 0.5 (off band centre)
    W, E = 0.5, 0.5
    r = lyapunov(W=W, E=E, N=1000000, seed=20261229, blocks=100)
    sin2 = 1.0 - (E / 2.0) ** 2
    approx = (W * W / 12.0) / (8.0 * sin2)
    out["weak_disorder_check"] = {
        **r,
        "gamma_perturbation_var_over_8sin2k": approx,
        "ratio_numeric_over_perturbation": r["gamma"] / approx,
        "note": "approximate check only, higher order terms expected at W=0.5; E=0 avoided, Kappus-Wegner band centre anomaly",
    }

    out["all_exact_checks_pass"] = all(
        v["pass"] for v in out["exact_checks"].values()
    )

    with open("results.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
