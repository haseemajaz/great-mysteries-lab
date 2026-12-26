"""Round four physics: general-state pseudo-arclength step across
the symmetric-branch endpoint near delta = 4.03e-5.

The symmetric-section continuation (round4_continuation2.py) reaches
delta = 4.0297e-5 with deciding multiplier angle 0.41 degrees and
then stalls: the symmetric branch ends or bifurcates there, and the
family at delta = 0.001 from round two is asymmetric. This script
uses the full state (12) plus period and s = delta / 1e-4, with
equations closure (12), one phase condition and one arclength
equation: a square 14 by 14 system, analytic Jacobian, SVD
Gauss-Newton. Centre of mass and momentum are not separate
equations; they are conserved and start at zero.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-26. Local computation only.
"""
import json
import math
import os

import numpy as np

from round4_continuation import SCALE, flow_stm_sensitivity

HERE = os.path.dirname(os.path.abspath(__file__))


def deciding(phi):
    eig = np.linalg.eigvals(phi)
    nontrivial = [z for z in eig
                  if abs(abs(z) - 1.0) > 1e-3
                  or abs(np.angle(z)) > 0.001]
    pair = min(nontrivial, key=lambda z: abs(np.angle(z)))
    return {
        "max_modulus": float(np.max(np.abs(eig))),
        "deciding_angle_deg": float(abs(np.degrees(np.angle(pair)))),
        "deciding_modulus": float(abs(pair)),
        "stable": bool(abs(np.angle(pair)) > math.radians(0.05)
                       and abs(pair) < 1.001),
    }


def residual_jacobian(z, tangent, z_pred, y_ref, f_ref):
    y, period, s = z[:12], z[12], z[13]
    delta = s * SCALE
    y_end, phi, w, rhs = flow_stm_sensitivity(y, period, delta)
    resid = np.concatenate([y_end - y,
                            [np.dot(y - y_ref, f_ref)],
                            [np.dot(tangent, z - z_pred)]])
    mat = np.zeros((14, 14))
    mat[:12, :12] = phi - np.eye(12)
    mat[:12, 12] = rhs(0, y_end)
    mat[:12, 13] = w * SCALE
    mat[12, :12] = f_ref
    mat[13, :] = tangent
    return resid, mat, float(np.linalg.norm(y_end - y)), phi


def correct(z_pred, tangent, y_ref, f_ref, max_iter=40):
    z = z_pred.copy()
    resid, mat, closure, phi = residual_jacobian(
        z, tangent, z_pred, y_ref, f_ref)
    cost = float(np.linalg.norm(resid))
    lam = 1e-10
    for it in range(1, max_iter + 1):
        if closure < 5e-11 and cost < 1e-9:
            break
        step, *_ = np.linalg.lstsq(
            np.vstack([mat, math.sqrt(lam) * np.eye(14)]),
            np.concatenate([-resid, np.zeros(14)]), rcond=None)
        if np.linalg.norm(step) > 0.05:
            step *= 0.05 / np.linalg.norm(step)
        z_new = z + step
        resid_new, mat_new, closure_new, phi_new = residual_jacobian(
            z_new, tangent, z_pred, y_ref, f_ref)
        cost_new = float(np.linalg.norm(resid_new))
        if cost_new < cost:
            z, resid, mat, closure, phi, cost = (
                z_new, resid_new, mat_new, closure_new, phi_new,
                cost_new)
            lam = max(lam / 3, 1e-14)
        else:
            lam *= 10
            if lam > 1e4:
                break
    return z, closure, cost, it, phi


def main():
    with open(os.path.join(HERE,
                           "round4_continuation_results.json")) as f:
        saved = json.load(f)
    points = saved["points"]
    # Correct the last point deciding angle, hidden by an earlier
    # nontrivial-multiplier threshold in small_pair.
    from round2_three_body import flow_and_stm, rhs_factory
    for p in points:
        y = np.array(p["initial_state"])
        _, phi, _ = flow_and_stm(y, p["period"],
                                 (1.0, 1.0, 1.0 + p["delta"]),
                                 rtol=1e-12)
        p.update(deciding(phi))
        print("point", p["delta"], p["deciding_angle_deg"],
              p["stable"], flush=True)
    y_ref = np.array(points[0]["initial_state"])
    f_ref = rhs_factory((1.0, 1.0, 1.0))(0, y_ref)
    z_prev = np.concatenate([points[-1]["initial_state"],
                             [points[-1]["period"],
                              points[-1]["delta"] / SCALE]])
    z_prev2 = np.concatenate([points[-2]["initial_state"],
                              [points[-2]["period"],
                               points[-2]["delta"] / SCALE]])
    tangent = z_prev - z_prev2
    tangent /= np.linalg.norm(tangent)
    failures = []
    ds = 0.005
    while len(points) < 60:
        z_pred = z_prev + ds * tangent
        z_new, closure, cost, iters, phi = correct(
            z_pred, tangent, y_ref, f_ref)
        delta = float(z_new[13] * SCALE)
        print("try ds", ds, "delta", delta, "closure", closure,
              flush=True)
        if closure > 1e-8:
            failures.append({"ds": ds, "delta_attempted": delta,
                             "closure": closure, "cost": cost})
            ds /= 2
            if ds < 0.0002:
                break
            continue
        new_tangent = z_new - z_prev
        new_tangent /= np.linalg.norm(new_tangent)
        if np.dot(new_tangent, tangent) < 0:
            new_tangent = -new_tangent
        tangent = new_tangent
        info = deciding(phi)
        points.append({"delta": delta, "period": float(z_new[12]),
                       "closure": closure, "newton_iterations": iters,
                       "initial_state": z_new[:12].tolist(),
                       "branch": "general", **info})
        print("accepted", delta, info, flush=True)
        z_prev = z_new
        ds = min(ds * 1.3, 0.02)
        with open(os.path.join(
                HERE, "round4_continuation_results.json"), "w") as f:
            json.dump({"points": points, "rejected_steps": failures},
                      f, indent=2)
        if not info["stable"] and info["deciding_modulus"] > 1.01:
            break
    stable = [p for p in points if p["stable"]]
    unstable = [p for p in points if not p["stable"]]
    bracket = estimate = None
    if stable:
        lo = max(stable, key=lambda p: p["delta"])
        bracket = {"last_stable_delta": lo["delta"],
                   "last_stable_angle_deg": lo["deciding_angle_deg"]}
        if unstable:
            hi = min(unstable, key=lambda p: p["delta"])
            bracket["first_unstable_delta"] = hi["delta"]
            bracket["width"] = hi["delta"] - lo["delta"]
        fit = [p for p in stable if p["deciding_angle_deg"] < 2.6]
        x = np.array([p["delta"] for p in fit])
        yv = np.array([math.radians(p["deciding_angle_deg"]) ** 2
                       for p in fit])
        slope, intercept = np.polyfit(x, yv, 1)
        estimate = {"method": "angle^2 linear fit, stable angle<2.6deg",
                    "points_used": len(fit),
                    "critical_delta_estimate":
                        float(-intercept / slope)}
        # Last-three-points fit, steepening near the endpoint.
        x3, y3 = x[-3:], yv[-3:]
        slope3, intercept3 = np.polyfit(x3, y3, 1)
        estimate["last_three_points_estimate"] = float(
            -intercept3 / slope3)
    print("bracket", bracket, "estimate", estimate, flush=True)
    results = {
        "method": ("symmetric-section pseudo-arclength to delta "
                   "4.0297e-5, then general-state pseudo-arclength; "
                   "analytic Jacobians, DOP853 rtol 1e-12"),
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
