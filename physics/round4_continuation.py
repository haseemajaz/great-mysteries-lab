"""Round four physics: pseudo-arclength continuation through the
stability-loss point of the unequal-mass figure-eight family.

Round three bracketed stability loss between delta = 3e-5 (stable)
and delta = 1e-3 (unstable) and extrapolated a critical delta near
9.7e-5, but fixed-delta shooting stalls in between because a Floquet
multiplier pair collides at 1, making the shooting Jacobian
Phi - I nearly singular. This script treats delta as an unknown and
adds a pseudo-arclength equation, which borders the singular
Jacobian. Unknowns are the initial state (12), the period, and
s = delta / 1e-4. Equations are closure (12), centre of mass (2),
momentum (2), a fixed phase condition, and the arclength equation,
solved by damped Gauss-Newton with analytic Jacobians. The delta
sensitivity of the flow is integrated alongside the variational
equations.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-26. Local computation
only. The family is known (Doedel et al. 2003, Galan et al. 2002);
this measures where it loses linear stability, no new orbit claimed.
"""
import json
import math
import os

import numpy as np
from scipy.integrate import solve_ivp

from round2_three_body import jacobian, rhs_factory
from round3_floquet import floquet_row

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 1e-4  # s = delta / SCALE


def flow_stm_sensitivity(y0, period, delta, rtol=1e-12):
    """Flow, state transition matrix, and d(flow)/d(delta)."""
    masses = (1.0, 1.0, 1.0 + delta)
    rhs = rhs_factory(masses)

    def df_ddelta(y):
        pos = y[:6].reshape(3, 2)
        out = np.zeros(12)
        for i in (0, 1):
            d = pos[2] - pos[i]
            out[6 + 2 * i:8 + 2 * i] = d / np.linalg.norm(d) ** 3
        return out

    def augmented(t, z):
        y = z[:12]
        phi = z[12:156].reshape(12, 12)
        w = z[156:]
        jac = jacobian(y, masses)
        return np.concatenate([rhs(t, y), (jac @ phi).ravel(),
                               jac @ w + df_ddelta(y)])

    z0 = np.concatenate([y0, np.eye(12).ravel(), np.zeros(12)])
    sol = solve_ivp(augmented, (0, period), z0, method="DOP853",
                    rtol=rtol, atol=rtol)
    z = sol.y[:, -1]
    return z[:12], z[12:156].reshape(12, 12), z[156:], rhs


class Continuation:
    def __init__(self, y_ref, period_ref):
        self.y_ref = y_ref
        self.f_ref = rhs_factory((1.0, 1.0, 1.0))(0, y_ref)
        self.period_ref = period_ref

    def residual_jacobian(self, z, tangent, z_pred):
        """z = (y, period, s). Returns residual (18), Jacobian (18x14),
        closure norm, monodromy matrix."""
        y, period, s = z[:12], z[12], z[13]
        delta = s * SCALE
        masses = np.array([1.0, 1.0, 1.0 + delta])
        y_end, phi, w, rhs = flow_stm_sensitivity(y, period, delta)
        pos = y[:6].reshape(3, 2)
        vel = y[6:].reshape(3, 2)
        com = (masses[:, None] * pos).sum(0) / masses.sum()
        mom = (masses[:, None] * vel).sum(0)
        resid = np.concatenate([
            y_end - y, 10 * com, 10 * mom,
            [np.dot(y - self.y_ref, self.f_ref)],
            [np.dot(tangent, z - z_pred)]])
        mat = np.zeros((18, 14))
        mat[:12, :12] = phi - np.eye(12)
        mat[:12, 12] = rhs(0, y_end)
        mat[:12, 13] = w * SCALE
        for k in range(3):
            mat[12:14, 2 * k:2 * k + 2] = (10 * masses[k] / masses.sum()
                                           * np.eye(2))
            mat[14:16, 6 + 2 * k:8 + 2 * k] = 10 * masses[k] * np.eye(2)
        # d(com)/d(delta): numerator derivative x3, denominator 3+delta
        mat[12:14, 13] = 10 * SCALE * (
            pos[2] / masses.sum()
            - (masses[:, None] * pos).sum(0) / masses.sum() ** 2)
        mat[14:16, 13] = 10 * SCALE * vel[2]
        mat[16, :12] = self.f_ref
        mat[17, :] = tangent
        return resid, mat, float(np.linalg.norm(y_end - y)), phi

    def correct(self, z_pred, tangent, max_iter=25):
        z = z_pred.copy()
        resid, mat, closure, phi = self.residual_jacobian(
            z, tangent, z_pred)
        cost = float(np.linalg.norm(resid))
        lam = 1e-6
        for it in range(1, max_iter + 1):
            if closure < 5e-11 and cost < 1e-9:
                break
            step = np.linalg.solve(mat.T @ mat + lam * np.eye(14),
                                   mat.T @ (-resid))
            z_new = z + step
            if z_new[12] < 1.0:
                lam *= 10
                continue
            resid_new, mat_new, closure_new, phi_new = \
                self.residual_jacobian(z_new, tangent, z_pred)
            cost_new = float(np.linalg.norm(resid_new))
            if cost_new < cost:
                z, resid, mat, closure, phi, cost = (
                    z_new, resid_new, mat_new, closure_new, phi_new,
                    cost_new)
                lam = max(lam / 3, 1e-13)
            else:
                lam *= 10
                if lam > 1e7:
                    break
        return z, closure, cost, it, phi


def small_pair(phi):
    """Nontrivial multiplier pair with smallest angle, or the real
    pair after collision. Returns dict describing stability."""
    eig = np.linalg.eigvals(phi)
    nontrivial = [z for z in eig if abs(z - 1.0) > 0.01]
    # The deciding pair: smallest |angle| among nontrivial, but after
    # collision it is real with angle 0 and modulus away from 1.
    deciding = min(nontrivial, key=lambda z: abs(np.angle(z)))
    return {
        "max_modulus": float(np.max(np.abs(eig))),
        "deciding_multiplier_real": float(deciding.real),
        "deciding_multiplier_imag": float(deciding.imag),
        "deciding_modulus": float(abs(deciding)),
        "deciding_angle_deg": float(abs(np.degrees(np.angle(deciding)))),
        "stable": bool(abs(np.angle(deciding)) > math.radians(0.05)
                       and abs(deciding) < 1.001),
    }


def main():
    with open(os.path.join(HERE, "round3_floquet_results.json")) as f:
        round3 = json.load(f)
    rows3 = {r["delta_m3"]: r for r in round3["rows"]}
    y_a = np.array(rows3[1e-5]["initial_state"])
    y_b = np.array(rows3[3e-5]["initial_state"])
    t_a, t_b = rows3[1e-5]["period"], rows3[3e-5]["period"]
    z_b = np.concatenate([y_b, [t_b, 3e-5 / SCALE]])
    z_a = np.concatenate([y_a, [t_a, 1e-5 / SCALE]])
    tangent = z_b - z_a
    tangent /= np.linalg.norm(tangent)
    if tangent[13] < 0:
        tangent = -tangent
    cont = Continuation(y_b, t_b)

    points = []
    # Record the starting point with a fresh monodromy evaluation.
    resid, mat, closure, phi = cont.residual_jacobian(z_b, tangent, z_b)
    points.append({"delta": 3e-5, "period": float(t_b),
                   "closure": closure, "initial_state": y_b.tolist(),
                   **small_pair(phi)})
    print("start delta 3e-05 closure", closure,
          points[-1]["deciding_angle_deg"], flush=True)

    z_prev, ds = z_b, 0.02
    failures = []
    while z_prev[13] * SCALE < 4.0e-4 and len(points) < 400:
        z_pred = z_prev + ds * tangent
        z_new, closure, cost, iters, phi = cont.correct(z_pred, tangent)
        delta = float(z_new[13] * SCALE)
        if closure > 1e-8 or delta <= z_prev[13] * SCALE:
            failures.append({"ds": ds, "delta_attempted": delta,
                             "closure": closure, "cost": cost})
            print("reject ds", ds, "delta", delta, "closure", closure,
                  flush=True)
            ds /= 2
            if ds < 0.001:
                print("step floor reached, stopping", flush=True)
                break
            continue
        # New tangent from secant, kept pointing forward in delta.
        new_tangent = z_new - z_prev
        new_tangent /= np.linalg.norm(new_tangent)
        if new_tangent[13] < 0:
            new_tangent = -new_tangent
        tangent = new_tangent
        info = small_pair(phi)
        points.append({"delta": delta, "period": float(z_new[12]),
                       "closure": closure, "newton_iterations": iters,
                       "initial_state": z_new[:12].tolist(), **info})
        print(f"delta {delta:.6e} closure {closure:.2e} "
              f"max|lam| {info['max_modulus']:.6f} "
              f"angle {info['deciding_angle_deg']:.4f} "
              f"stable {info['stable']}", flush=True)
        z_prev = z_new
        ds = min(ds * 1.25, 0.05)
        with open(os.path.join(
                HERE, "round4_continuation_results.json"), "w") as f:
            json.dump({"points": points, "failures": failures}, f,
                      indent=2)

    # Bracket and interpolation of the critical delta.
    stable_pts = [p for p in points if p["stable"]]
    unstable_pts = [p for p in points if not p["stable"]]
    bracket = None
    estimate = None
    if stable_pts and unstable_pts:
        lo = max(stable_pts, key=lambda p: p["delta"])
        hi = min(unstable_pts, key=lambda p: p["delta"])
        bracket = {"last_stable_delta": lo["delta"],
                   "first_unstable_delta": hi["delta"],
                   "width": hi["delta"] - lo["delta"]}
        # Angle squared is linear in delta near a Hamiltonian-Hopf /
        # Krein collision; fit on stable points with angle < 3 deg.
        fit_pts = [p for p in stable_pts
                   if p["deciding_angle_deg"] < 3.0]
        if len(fit_pts) >= 2:
            x = np.array([p["delta"] for p in fit_pts])
            yv = np.array([math.radians(p["deciding_angle_deg"]) ** 2
                           for p in fit_pts])
            slope, intercept = np.polyfit(x, yv, 1)
            estimate = {
                "method": "angle^2 linear fit, stable points angle<3deg",
                "points_used": len(fit_pts),
                "critical_delta_estimate": float(-intercept / slope),
            }
    print("bracket", bracket, "estimate", estimate, flush=True)

    results = {
        "method": ("pseudo-arclength continuation, delta unknown, "
                   "analytic Jacobian incl. flow sensitivity wrt delta, "
                   "DOP853 rtol 1e-12"),
        "round3_extrapolated_estimate": 9.7e-5,
        "points": points,
        "rejected_steps": failures,
        "stability_bracket": bracket,
        "critical_delta_estimate": estimate,
    }
    with open(os.path.join(HERE, "round4_continuation_results.json"),
              "w") as f:
        json.dump(results, f, indent=2)
    print("wrote round4_continuation_results.json")


if __name__ == "__main__":
    main()
