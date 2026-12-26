"""Round four physics, take two: pseudo-arclength continuation in the
symmetric section.

The first attempt (round4_continuation.py) used the full 12-state
shooting system with centre-of-mass, momentum and phase constraints.
Its Jacobian has smallest singular value 5e-13 at the last accepted
point: the constraints are redundant under the symmetries, so the
bordered system stays singular and Gauss-Newton stalls at closure
about 1e-5 beyond delta = 3.96e-5. That failure is recorded in the
report.

This version reduces unknowns to the symmetric ansatz used since
round two: x1 = (a, b), x2 = -(a, b), x3 = (0, 0), v3 = (c, d),
v1 = v2 = -(1 + delta) v3 / 2, plus period T and s = delta / 1e-4.
Six unknowns, twelve closure residuals plus one arclength equation,
analytic Jacobian by chain rule through the state transition matrix
and the delta sensitivity, damped Gauss-Newton steps solved by SVD
least squares rather than normal equations.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-26. Local computation
only. The family is known; this measures where it loses stability.
"""
import json
import math
import os

import numpy as np

from round2_three_body import state_from_params
from round4_continuation import SCALE, flow_stm_sensitivity, small_pair

HERE = os.path.dirname(os.path.abspath(__file__))


def params_to_state(u):
    a, b, c, d, period, s = u
    delta = s * SCALE
    return state_from_params([a, b, c, d, period],
                             (1.0, 1.0, 1.0 + delta)), delta


def state_to_params(y, period, delta):
    return np.array([y[0], y[1], y[10], y[11], period, delta / SCALE])


def residual_jacobian(u, tangent, u_pred):
    y0, delta = params_to_state(u)
    period = u[4]
    y_end, phi, w, rhs = flow_stm_sensitivity(y0, period, delta)
    resid = np.concatenate([y_end - y0,
                            [np.dot(tangent, u - u_pred)]])
    # dy0/d(a, b, c, d)
    dy0 = np.zeros((12, 4))
    dy0[0, 0] = 1.0
    dy0[2, 0] = -1.0
    dy0[1, 1] = 1.0
    dy0[3, 1] = -1.0
    half = (1.0 + delta) / 2.0
    dy0[6, 2] = dy0[8, 2] = -half
    dy0[10, 2] = 1.0
    dy0[7, 3] = dy0[9, 3] = -half
    dy0[11, 3] = 1.0
    mat = np.zeros((13, 6))
    mat[:12, :4] = (phi - np.eye(12)) @ dy0
    mat[:12, 4] = rhs(0, y_end)
    # d/ds: flow sensitivity plus dy0/d(delta) through v1, v2.
    dy0_ddelta = np.zeros(12)
    dy0_ddelta[6] = dy0_ddelta[8] = -u[2] / 2.0
    dy0_ddelta[7] = dy0_ddelta[9] = -u[3] / 2.0
    mat[:12, 5] = SCALE * (w + (phi - np.eye(12)) @ dy0_ddelta)
    mat[12, :] = tangent
    return resid, mat, float(np.linalg.norm(y_end - y0)), phi


def correct(u_pred, tangent, max_iter=30):
    u = u_pred.copy()
    resid, mat, closure, phi = residual_jacobian(u, tangent, u_pred)
    cost = float(np.linalg.norm(resid))
    lam = 1e-8
    for it in range(1, max_iter + 1):
        if closure < 5e-11 and cost < 1e-9:
            break
        augmented = np.vstack([mat, math.sqrt(lam) * np.eye(6)])
        target = np.concatenate([-resid, np.zeros(6)])
        step, *_ = np.linalg.lstsq(augmented, target, rcond=None)
        u_new = u + step
        if u_new[4] < 1.0:
            lam *= 10
            continue
        resid_new, mat_new, closure_new, phi_new = residual_jacobian(
            u_new, tangent, u_pred)
        cost_new = float(np.linalg.norm(resid_new))
        if cost_new < cost:
            u, resid, mat, closure, phi, cost = (
                u_new, resid_new, mat_new, closure_new, phi_new,
                cost_new)
            lam = max(lam / 3, 1e-14)
        else:
            lam *= 10
            if lam > 1e6:
                break
    sv = np.linalg.svd(mat, compute_uv=False)
    return u, closure, cost, it, phi, float(sv[-1]), float(sv[0])


def main():
    with open(os.path.join(HERE, "round3_floquet_results.json")) as f:
        round3 = json.load(f)
    rows3 = {r["delta_m3"]: r for r in round3["rows"]}
    u_a = state_to_params(np.array(rows3[1e-5]["initial_state"]),
                          rows3[1e-5]["period"], 1e-5)
    u_b = state_to_params(np.array(rows3[3e-5]["initial_state"]),
                          rows3[3e-5]["period"], 3e-5)
    tangent = u_b - u_a
    tangent /= np.linalg.norm(tangent)
    if tangent[5] < 0:
        tangent = -tangent

    points = []
    checkpoint = os.path.join(HERE, "round4_continuation_results.json")
    if os.path.exists(checkpoint):
        with open(checkpoint) as f:
            saved = json.load(f)
        if saved.get("points") and "params" in saved["points"][-1]:
            points = saved["points"]
            u_b = np.array(points[-1]["params"])
            u_a = np.array(points[-2]["params"])
            tangent = u_b - u_a
            tangent /= np.linalg.norm(tangent)
            print("resuming from checkpoint delta", points[-1]["delta"],
                  flush=True)
    resid, mat, closure, phi = residual_jacobian(u_b, tangent, u_b)
    y_b, _ = params_to_state(u_b)
    if not points:
        points.append({"delta": 3e-5, "period": float(u_b[4]),
                       "closure": closure, "params": u_b.tolist(),
                       "initial_state": y_b.tolist(),
                       **small_pair(phi)})
    print("start delta", points[-1]["delta"], "closure", closure,
          "angle", points[-1]["deciding_angle_deg"], flush=True)

    u_prev, ds = u_b, 0.01
    failures = []
    while len(points) < 500:
        u_pred = u_prev + ds * tangent
        u_new, closure, cost, iters, phi, sv_min, sv_max = correct(
            u_pred, tangent)
        delta = float(u_new[5] * SCALE)
        if closure > 1e-8:
            failures.append({"ds": ds, "delta_attempted": delta,
                             "closure": closure, "cost": cost})
            print("reject ds", ds, "delta", delta, "closure", closure,
                  flush=True)
            ds /= 2
            if ds < 0.0005:
                print("step floor reached, stopping", flush=True)
                break
            continue
        new_tangent = u_new - u_prev
        new_tangent /= np.linalg.norm(new_tangent)
        if np.dot(new_tangent, tangent) < 0:
            new_tangent = -new_tangent
        tangent = new_tangent
        info = small_pair(phi)
        y_new, _ = params_to_state(u_new)
        points.append({"delta": delta, "period": float(u_new[4]),
                       "closure": closure, "newton_iterations": iters,
                       "jacobian_sv_min": sv_min,
                       "jacobian_sv_max": sv_max,
                       "params": u_new.tolist(),
                       "initial_state": y_new.tolist(), **info})
        print(f"delta {delta:.6e} closure {closure:.2e} "
              f"max|lam| {info['max_modulus']:.6f} "
              f"angle {info['deciding_angle_deg']:.4f} "
              f"stable {info['stable']} svmin {sv_min:.2e}",
              flush=True)
        u_prev = u_new
        ds = min(ds * 1.3, 0.08)
        with open(os.path.join(
                HERE, "round4_continuation_results.json"), "w") as f:
            json.dump({"points": points, "rejected_steps": failures},
                      f, indent=2)
        # Stop once clearly unstable and past the collision.
        if (not info["stable"]
                and info["deciding_modulus"] > 1.02):
            print("clearly unstable, stopping", flush=True)
            break

    stable_pts = [p for p in points if p["stable"]]
    unstable_pts = [p for p in points if not p["stable"]]
    bracket = estimate = None
    if stable_pts and unstable_pts:
        lo = max(stable_pts, key=lambda p: p["delta"])
        hi = min(unstable_pts, key=lambda p: p["delta"])
        bracket = {"last_stable_delta": lo["delta"],
                   "first_unstable_delta": hi["delta"],
                   "width": hi["delta"] - lo["delta"],
                   "last_stable_angle_deg": lo["deciding_angle_deg"],
                   "first_unstable_max_modulus": hi["max_modulus"]}
        fit_pts = [p for p in stable_pts
                   if p["deciding_angle_deg"] < 2.6]
        if len(fit_pts) >= 2:
            x = np.array([p["delta"] for p in fit_pts])
            yv = np.array([math.radians(p["deciding_angle_deg"]) ** 2
                           for p in fit_pts])
            slope, intercept = np.polyfit(x, yv, 1)
            estimate = {
                "method": "angle^2 linear fit, stable angle<2.6deg",
                "points_used": len(fit_pts),
                "critical_delta_estimate": float(-intercept / slope),
            }
    print("bracket", bracket, "estimate", estimate, flush=True)
    results = {
        "method": ("pseudo-arclength continuation in symmetric "
                   "section, 6 unknowns (a,b,c,d,period,s), analytic "
                   "Jacobian, SVD Gauss-Newton, DOP853 rtol 1e-12; "
                   "full-state attempt failed, smallest singular "
                   "value 5e-13, see report"),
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
