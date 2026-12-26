"""Round three physics: Floquet multipliers of the unequal-mass
figure-eight family.

Monodromy matrix is the state transition matrix over one period,
integrated with analytic variational equations (round2_three_body).
Eigenvalues are the Floquet multipliers. For this autonomous
Hamiltonian system most multipliers are trivially 1 (symmetries and
conserved quantities); the nontrivial ones decide linear stability:
all on the unit circle means linearly stable, any with modulus
above 1 means unstable with growth factor |lambda| per period.

Checks: determinant 1, symplecticity in (position, momentum)
coordinates, reciprocal pairing of multipliers, and a finite
difference state transition matrix at delta = 0.01 as an independent
implementation.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-26. Local computation
only. The unequal-mass family is known (Doedel et al. 2003, Galan
et al. 2002); this measures its stability, it claims no new orbit.
"""
import json
import math
import os

import numpy as np
from scipy.integrate import solve_ivp

from round2_three_body import (flow_and_stm, rhs_factory, shoot,
                               state_from_params)

HERE = os.path.dirname(os.path.abspath(__file__))


def symplectic_error(phi, masses):
    """Norm of Phi^T J Phi - J in canonical (q, p) coordinates."""
    m = np.asarray(masses, dtype=float)
    mass_diag = np.repeat(m, 2)
    scale = np.diag(np.concatenate([np.ones(6), mass_diag]))
    phi_qp = scale @ phi @ np.linalg.inv(scale)
    jac = np.zeros((12, 12))
    jac[:6, 6:] = np.eye(6)
    jac[6:, :6] = -np.eye(6)
    return float(np.linalg.norm(phi_qp.T @ jac @ phi_qp - jac))


def pairing_error(eigenvalues):
    """Worst mismatch when each multiplier is paired with the
    eigenvalue closest to its reciprocal."""
    worst = 0.0
    for lam in eigenvalues:
        target = 1.0 / lam
        worst = max(worst, min(abs(other - target)
                               for other in eigenvalues))
    return float(worst)


def floquet_row(delta, y0, period):
    masses = (1.0, 1.0, 1.0 + delta)
    y_end, phi, _ = flow_and_stm(y0, period, masses, rtol=1e-12)
    eigenvalues = np.linalg.eigvals(phi)
    order = np.argsort(-np.abs(eigenvalues))
    eigenvalues = eigenvalues[order]
    lam_max = float(np.max(np.abs(eigenvalues)))
    nontrivial = [z for z in eigenvalues if abs(abs(z) - 1.0) > 1e-4
                  or abs(z - 1.0) > 0.01]
    return {
        "delta_m3": delta,
        "masses": list(masses),
        "period": float(period),
        "closure_error_state_norm": float(np.linalg.norm(y_end - y0)),
        "initial_state": [float(v) for v in y0],
        "multipliers": [{"real": float(z.real), "imag": float(z.imag),
                         "modulus": float(abs(z)),
                         "angle_deg": float(np.degrees(np.angle(z)))}
                        for z in eigenvalues],
        "max_modulus": lam_max,
        "growth_rate_per_period_ln_lambda_max": float(math.log(lam_max)),
        "efolding_periods": (float(1.0 / math.log(lam_max))
                             if lam_max > 1.0 + 1e-9 else None),
        "nontrivial_multipliers": [
            {"real": float(z.real), "imag": float(z.imag),
             "modulus": float(abs(z)),
             "angle_deg": float(np.degrees(np.angle(z)))}
            for z in nontrivial],
        "determinant_monodromy": float(np.linalg.det(phi)),
        "symplectic_error_qp_coordinates": symplectic_error(phi, masses),
        "reciprocal_pairing_error": pairing_error(eigenvalues),
        "linearly_stable": bool(lam_max <= 1.0 + 1e-6),
    }


def finite_difference_stm(y0, period, masses, eps=1e-6):
    rhs = rhs_factory(masses)
    columns = []
    for k in range(12):
        step = np.zeros(12)
        step[k] = eps
        plus = solve_ivp(rhs, (0, period), y0 + step, method="DOP853",
                         rtol=1e-11, atol=1e-11).y[:, -1]
        minus = solve_ivp(rhs, (0, period), y0 - step, method="DOP853",
                          rtol=1e-11, atol=1e-11).y[:, -1]
        columns.append((plus - minus) / (2 * eps))
    return np.array(columns).T


def main():
    with open(os.path.join(HERE, "round2_three_body_results.json")) as f:
        round2 = json.load(f)
    refined = np.array(
        round2["equal_mass_refinement"]["params_a_b_c_d_period"])
    y_equal = state_from_params(refined, (1.0, 1.0, 1.0))
    period = float(refined[4])

    rows = [floquet_row(0.0, y_equal, period)]
    print("delta 0 max|lambda|", rows[0]["max_modulus"], flush=True)

    # Small deltas by fresh continuation from the equal-mass orbit,
    # to locate where stability is lost between 0 and 0.001.
    y_guess, period_guess = y_equal, period
    for delta in (1e-5, 3e-5, 1e-4, 3e-4):
        masses = (1.0, 1.0, 1.0 + delta)
        y_sol, period_sol, closure, iters, _ = shoot(
            y_guess, period_guess, masses)
        row = floquet_row(delta, y_sol, period_sol)
        row["shooting_closure_error"] = closure
        row["newton_iterations"] = iters
        rows.append(row)
        print("delta", delta, "closure", closure,
              "max|lambda|", row["max_modulus"], flush=True)
        y_guess, period_guess = y_sol, period_sol

    # Larger deltas reuse the round two initial states exactly.
    for entry in round2["unequal_mass_continuation_m3_equals_1_plus_delta"]:
        delta = entry["delta_m3"]
        row = floquet_row(delta, np.array(entry["initial_state"]),
                          entry["period"])
        rows.append(row)
        print("delta", delta, "max|lambda|", row["max_modulus"],
              flush=True)

    # Independent check: finite difference STM at delta = 0.01.
    entry = [e for e in
             round2["unequal_mass_continuation_m3_equals_1_plus_delta"]
             if e["delta_m3"] == 0.01][0]
    y0 = np.array(entry["initial_state"])
    _, phi_var, _ = flow_and_stm(y0, entry["period"], (1.0, 1.0, 1.01),
                                 rtol=1e-12)
    phi_fd = finite_difference_stm(y0, entry["period"], (1.0, 1.0, 1.01))
    fd_check = {
        "delta_m3": 0.01,
        "eps": 1e-6,
        "max_abs_entry_difference": float(np.max(np.abs(phi_var - phi_fd))),
        "frobenius_difference": float(np.linalg.norm(phi_var - phi_fd)),
        "max_modulus_variational": float(
            np.max(np.abs(np.linalg.eigvals(phi_var)))),
        "max_modulus_finite_difference": float(
            np.max(np.abs(np.linalg.eigvals(phi_fd)))),
    }
    print("finite difference check", fd_check, flush=True)

    results = {
        "method": ("monodromy matrix from analytic variational "
                   "equations, DOP853 rtol 1e-12, eigenvalues are "
                   "Floquet multipliers"),
        "trivial_multipliers_note": (
            "autonomous Hamiltonian symmetries force most multipliers "
            "to 1; nontrivial ones are listed per row"),
        "rows": rows,
        "finite_difference_check": fd_check,
    }
    with open(os.path.join(HERE, "round3_floquet_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("wrote round3_floquet_results.json")


if __name__ == "__main__":
    main()
