"""Round two three-body: finer stability scan plus unequal-mass continuation.

AI assistance declaration: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Local computation only. Unequal-mass
figure-eight continuations are known in the literature (Doedel et al.
2003, Galan et al. 2002), so a converged orbit here is a reproduction of
a known family, never a novelty claim.
"""
import json
import math
import os

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
PERIOD0 = 6.32591398


def rhs_factory(masses):
    m = np.asarray(masses, dtype=float)

    def rhs(t, y):
        pos = y[:6].reshape(3, 2)
        vel = y[6:].reshape(3, 2)
        acc = np.zeros((3, 2))
        for i in range(3):
            for j in range(3):
                if i == j:
                    continue
                d = pos[j] - pos[i]
                acc[i] += m[j] * d / np.linalg.norm(d) ** 3
        return np.concatenate([vel.ravel(), acc.ravel()])

    return rhs


def energy(y, masses):
    m = np.asarray(masses, dtype=float)
    pos = y[:6].reshape(3, 2)
    vel = y[6:].reshape(3, 2)
    kinetic = 0.5 * float(np.sum(m[:, None] * vel ** 2))
    potential = 0.0
    for i in range(3):
        for j in range(i + 1, 3):
            potential -= m[i] * m[j] / np.linalg.norm(pos[i] - pos[j])
    return kinetic + potential


def state_from_params(params, masses):
    """Symmetric ansatz: x1=(a,b), x2=-(a,b), x3=(0,0), v3=(c,d),
    v1=v2=-m3*v3/(m1+m2) so total momentum is zero when m1=m2."""
    a, b, c, d, _period = params
    m1, m2, m3 = masses
    v3 = np.array([c, d])
    v1 = -m3 * v3 / (m1 + m2)
    return np.array([a, b, -a, -b, 0.0, 0.0,
                     v1[0], v1[1], v1[0], v1[1], c, d])


def closure_residual(params, masses, rtol=1e-12):
    y0 = state_from_params(params, masses)
    sol = solve_ivp(rhs_factory(masses), (0, params[4]), y0,
                    method="DOP853", rtol=rtol, atol=rtol)
    if not sol.success:
        return np.full(12, 1e3)
    return sol.y[:, -1] - y0


def refine(params0, masses):
    sol = least_squares(closure_residual, params0, args=(masses,),
                        method="lm", xtol=1e-15, ftol=1e-15, gtol=1e-15,
                        max_nfev=200)
    resid = closure_residual(sol.x, masses, rtol=1e-13)
    return sol.x, float(np.linalg.norm(resid)), resid


def jacobian(y, masses):
    m = np.asarray(masses, dtype=float)
    pos = y[:6].reshape(3, 2)
    jac = np.zeros((12, 12))
    jac[:6, 6:] = np.eye(6)
    for i in range(3):
        for j in range(3):
            if i == j:
                continue
            d = pos[j] - pos[i]
            r = np.linalg.norm(d)
            block = m[j] * (np.eye(2) / r ** 3
                            - 3.0 * np.outer(d, d) / r ** 5)
            jac[6 + 2 * i:8 + 2 * i, 2 * j:2 * j + 2] += block
            jac[6 + 2 * i:8 + 2 * i, 2 * i:2 * i + 2] -= block
    return jac


def flow_and_stm(y0, period, masses, rtol=1e-10):
    rhs = rhs_factory(masses)

    def augmented(t, z):
        y = z[:12]
        phi = z[12:].reshape(12, 12)
        return np.concatenate([rhs(t, y),
                               (jacobian(y, masses) @ phi).ravel()])

    sol = solve_ivp(augmented, (0, period),
                    np.concatenate([y0, np.eye(12).ravel()]),
                    method="DOP853", rtol=rtol, atol=rtol)
    return sol.y[:12, -1], sol.y[12:, -1].reshape(12, 12), rhs


def shoot(y_guess, period_guess, masses, max_iter=30):
    """Levenberg-damped Newton shooting with analytic variational
    equations. Constraints: centre of mass and momentum zero, phase
    condition against the guess, weak period anchor."""
    m = np.asarray(masses, dtype=float)
    y, period = y_guess.copy(), float(period_guess)

    def build(y, period):
        y_end, phi, rhs = flow_and_stm(y, period, masses)
        pos = y[:6].reshape(3, 2)
        vel = y[6:].reshape(3, 2)
        com = (m[:, None] * pos).sum(0) / m.sum()
        mom = (m[:, None] * vel).sum(0)
        f_ref = rhs_factory(masses)(0, y_guess)
        resid = np.concatenate([y_end - y, 10 * com, 10 * mom,
                                [np.dot(y - y_guess, f_ref)],
                                [0.1 * (period - period_guess)]])
        mat = np.zeros((18, 13))
        mat[:12, :12] = phi - np.eye(12)
        mat[:12, 12] = rhs(0, y_end)
        for k in range(3):
            mat[12:14, 2 * k:2 * k + 2] = 10 * m[k] / m.sum() * np.eye(2)
            mat[14:16, 6 + 2 * k:8 + 2 * k] = 10 * m[k] * np.eye(2)
        mat[16, :12] = f_ref
        mat[17, 12] = 0.1
        return resid, mat, float(np.linalg.norm(y_end - y))

    resid, mat, closure = build(y, period)
    cost = float(np.linalg.norm(resid))
    lam = 1e-3
    iterations = 0
    for iterations in range(1, max_iter + 1):
        if closure < 1e-11:
            break
        step = np.linalg.solve(mat.T @ mat + lam * np.eye(13),
                               mat.T @ (-resid))
        y_new, period_new = y + step[:12], period + step[12]
        if period_new < 1.0:
            lam *= 10
            continue
        resid_new, mat_new, closure_new = build(y_new, period_new)
        cost_new = float(np.linalg.norm(resid_new))
        if cost_new < cost:
            y, period = y_new, period_new
            resid, mat, closure, cost = resid_new, mat_new, closure_new, cost_new
            lam = max(lam / 3, 1e-12)
        else:
            lam *= 10
            if lam > 1e8:
                break
    # Final closure at tighter tolerance, plain integration.
    sol = solve_ivp(rhs_factory(masses), (0, period), y, method="DOP853",
                    rtol=1e-12, atol=1e-12, t_eval=np.linspace(0, period, 801))
    final_closure = float(np.linalg.norm(sol.y[:12, -1] - y))
    pos = sol.y[:6].T.reshape(-1, 3, 2)
    diagnostics = {
        "max_radius": float(np.max(np.linalg.norm(pos, axis=2))),
        "min_pair_distance": float(min(
            np.min(np.linalg.norm(pos[:, i] - pos[:, j], axis=1))
            for i in range(3) for j in range(i + 1, 3))),
        "angular_momentum": float(np.sum(
            m * (y[:6].reshape(3, 2)[:, 0] * y[6:].reshape(3, 2)[:, 1]
                 - y[:6].reshape(3, 2)[:, 1] * y[6:].reshape(3, 2)[:, 0]))),
    }
    return y, period, final_closure, iterations, diagnostics


def fine_scan():
    rhs = rhs_factory((1.0, 1.0, 1.0))
    x1 = np.array([0.97000436, -0.24308753])
    v3 = np.array([-0.93240737, -0.86473146])
    base = np.concatenate([x1, -x1, [0.0, 0.0], -v3 / 2, -v3 / 2, v3])
    magnitudes = [0.075, 0.09, 0.10, 0.11, 0.12, 0.13, 0.14, 0.15,
                  0.165, 0.19]
    directions = np.linspace(0, 2 * math.pi, 8, endpoint=False)
    rows = []
    for mag in magnitudes:
        for theta in directions:
            kick = mag * np.array([math.cos(theta), math.sin(theta)])
            y0 = base.copy()
            y0[6:8] += kick
            y0[8:10] -= kick
            t_eval = np.linspace(0, 5 * PERIOD0, 501)
            sol = solve_ivp(rhs, (0, 5 * PERIOD0), y0, method="DOP853",
                            rtol=1e-8, atol=1e-8, t_eval=t_eval)
            pos = sol.y[:6].T.reshape(-1, 3, 2)
            max_radius = float(np.max(np.linalg.norm(pos, axis=2)))
            min_pair = float(min(
                np.min(np.linalg.norm(pos[:, i] - pos[:, j], axis=1))
                for i in range(3) for j in range(i + 1, 3)))
            if max_radius > 5.0:
                label = "escaped"
            elif min_pair < 0.02:
                label = "close_encounter"
            elif max_radius < 2.0:
                label = "bounded_near_periodic"
            else:
                label = "bounded_wide"
            rows.append({"kick_magnitude": mag,
                         "direction_deg": float(np.degrees(theta)),
                         "max_radius_5_periods": max_radius,
                         "min_pair_distance_5_periods": min_pair,
                         "classification": label})
    summary = []
    for mag in magnitudes:
        subset = [r for r in rows if r["kick_magnitude"] == mag]
        counts = {}
        for r in subset:
            counts[r["classification"]] = counts.get(r["classification"], 0) + 1
        summary.append({"kick_magnitude": mag, "counts": counts,
                        "median_max_radius": float(np.median(
                            [r["max_radius_5_periods"] for r in subset]))})
    return rows, summary


def main():
    params0 = np.array([0.97000436, -0.24308753,
                        -0.93240737, -0.86473146, PERIOD0])
    refined, closure, _ = refine(params0, (1.0, 1.0, 1.0))
    print("equal mass refined params", refined, "closure", closure, flush=True)

    continuation = []
    y_guess = state_from_params(refined, (1.0, 1.0, 1.0))
    period_guess = float(refined[4])
    for delta in (0.001, 0.005, 0.01, 0.02, 0.03, 0.04, 0.05):
        masses = (1.0, 1.0, 1.0 + delta)
        try:
            y_sol, period_sol, closure_sol, iters, diag = shoot(
                y_guess, period_guess, masses)
        except Exception as exc:  # keep going, record failure honestly
            continuation.append({"delta_m3": delta, "converged": False,
                                 "error": str(exc)})
            print("delta", delta, "failed", exc, flush=True)
            continue
        row = {"delta_m3": delta, "masses": list(masses),
               "initial_state": [float(v) for v in y_sol],
               "period": float(period_sol),
               "closure_error_state_norm": closure_sol,
               "energy": energy(y_sol, masses),
               "newton_iterations": iters,
               "diagnostics": diag,
               "converged": bool(closure_sol < 1e-9)}
        continuation.append(row)
        print("delta", delta, "period", period_sol,
              "closure", closure_sol, "iters", iters, flush=True)
        if closure_sol < 1e-7:
            y_guess, period_guess = y_sol, period_sol

    rows, summary = fine_scan()
    for s in summary:
        print("kick", s["kick_magnitude"], s["counts"],
              "median_max_radius", round(s["median_max_radius"], 3), flush=True)

    results = {
        "equal_mass_refinement": {
            "params_a_b_c_d_period": [float(v) for v in refined],
            "period": float(refined[4]),
            "closure_error_state_norm": closure,
            "energy": energy(state_from_params(refined, (1, 1, 1)), (1, 1, 1))},
        "unequal_mass_continuation_m3_equals_1_plus_delta": continuation,
        "fine_stability_scan": {
            "perturbation": "antisymmetric velocity kick, 8 directions, 5 periods, same classification as round one",
            "summary_by_magnitude": summary,
            "rows": rows},
    }
    with open(os.path.join(HERE, "round2_three_body_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("wrote round2_three_body_results.json")


if __name__ == "__main__":
    main()
