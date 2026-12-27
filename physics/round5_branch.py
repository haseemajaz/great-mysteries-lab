"""Round five physics: branch switching for the unequal-mass
figure-eight family.

Round four followed the symmetric branch to delta = 4.0297e-5,
where the deciding Floquet pair angle fell to 0.41 degrees, and
then every corrector stalled. The round two orbit at delta =
0.001 is asymmetric. This script uses a reduced general
parametrisation (centre of mass and momentum zero by construction)
with phase and rotation conditions plus pseudo-arclength, and:

1. continues the symmetric branch around its endpoint, allowing
   delta to turn back (fold test);
2. continues the asymmetric branch backward from delta = 0.001
   toward small delta, tracking asymmetry and multipliers;
3. tries eigenvector branch switching from the near-critical
   symmetric point.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-27. Local computation
only. The family is known (Doedel et al. 2003, Galan et al. 2002);
this measures the branch structure, no new orbit claimed.
"""
import json
import math
import os

import numpy as np

import subprocess

from round2_three_body import rhs_factory, energy

FLOW_BIN = "/tmp/round5_flow"
FLOW_STEPS = 16000


def flow_c(y, period, delta):
    if not os.path.exists(FLOW_BIN):
        subprocess.run(["gcc", "-O2", "-o", FLOW_BIN,
                        os.path.join(HERE, "round5_flow.c"), "-lm"],
                       check=True)
    inp = " ".join(repr(float(v)) for v in y)
    inp += f" {period!r} {delta!r} {FLOW_STEPS}\n"
    out = subprocess.run([FLOW_BIN], input=inp, capture_output=True,
                         text=True, check=True)
    z = np.array([float(v) for v in out.stdout.split()])
    return z[:12], z[12:156].reshape(12, 12), z[156:]

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [0, 1, 2, 3, 6, 7, 8, 9]  # x1, x2, v1, v2 closure rows


def unpack(u, scale, period):
    """u = (x1, x2, v1, v2, s); delta = s * scale, period fixed
    to remove the scaling degeneracy. x3, v3 from zero centre of
    mass and momentum."""
    x1, x2, v1, v2 = u[0:2], u[2:4], u[4:6], u[6:8]
    delta = u[8] * scale
    x3 = -(x1 + x2) / (1.0 + delta)
    v3 = -(v1 + v2) / (1.0 + delta)
    y = np.concatenate([x1, x2, x3, v1, v2, v3])
    return y, period, delta


def pack(y, delta, scale):
    return np.concatenate([y[0:4], y[6:10], [delta / scale]])


def dy0_du(u, scale, period):
    _, _, delta = unpack(u, scale, period)
    mat = np.zeros((12, 9))
    mat[0:2, 0:2] = np.eye(2)
    mat[2:4, 2:4] = np.eye(2)
    mat[4:6, 0:2] = -np.eye(2) / (1.0 + delta)
    mat[4:6, 2:4] = -np.eye(2) / (1.0 + delta)
    mat[6:8, 4:6] = np.eye(2)
    mat[8:10, 6:8] = np.eye(2)
    mat[10:12, 4:6] = -np.eye(2) / (1.0 + delta)
    mat[10:12, 6:8] = -np.eye(2) / (1.0 + delta)
    # d/ds through delta in x3, v3.
    mat[4:6, 8] = scale * (u[0:2] + u[2:4]) / (1.0 + delta) ** 2
    mat[10:12, 8] = scale * (u[4:6] + u[6:8]) / (1.0 + delta) ** 2
    return mat


def rotation_generator(y):
    """Infinitesimal rotation of positions and velocities."""
    out = np.zeros(12)
    for base in (0, 6):
        for k in range(3):
            out[base + 2 * k] = -y[base + 2 * k + 1]
            out[base + 2 * k + 1] = y[base + 2 * k]
    return out


class Branch:
    def __init__(self, y_ref, scale, period):
        self.y_ref = y_ref
        self.f_ref = rhs_factory((1.0, 1.0, 1.0))(0, y_ref)
        self.g_ref = rotation_generator(y_ref)
        self.scale = scale
        self.period = period

    def residual_jacobian(self, u, tangent, u_pred):
        y, period, delta = unpack(u, self.scale, self.period)
        y_end, phi, w = flow_c(y, period, delta)
        dy0 = dy0_du(u, self.scale, self.period)
        resid = np.concatenate([
            (y_end - y)[ROWS],
            [np.dot(y - self.y_ref, self.f_ref)],
            [np.dot(y - self.y_ref, self.g_ref)],
            [np.dot(tangent, u - u_pred)]])
        mat = np.zeros((11, 9))
        full = (phi - np.eye(12)) @ dy0
        full[:, 8] += w * self.scale
        mat[:8, :] = full[ROWS, :]
        mat[8, :] = self.f_ref @ dy0
        mat[9, :] = self.g_ref @ dy0
        mat[10, :] = tangent
        closure = float(np.linalg.norm(y_end - y))
        return resid, mat, closure, phi

    def correct(self, u_pred, tangent, max_iter=40):
        u = u_pred.copy()
        resid, mat, closure, phi = self.residual_jacobian(
            u, tangent, u_pred)
        cost = float(np.linalg.norm(resid))
        lam = 1e-10
        for it in range(1, max_iter + 1):
            if closure < 5e-11 and cost < 1e-10:
                break
            step, *_ = np.linalg.lstsq(
                np.vstack([mat, math.sqrt(lam) * np.eye(9)]),
                np.concatenate([-resid, np.zeros(9)]), rcond=None)
            nrm = np.linalg.norm(step)
            if nrm > 0.05:
                step *= 0.05 / nrm
            u_new = u + step
            resid_new, mat_new, closure_new, phi_new = \
                self.residual_jacobian(u_new, tangent, u_pred)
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
        return u, closure, cost, it, phi, float(sv[-1])


def asymmetry(y):
    pos, vel = y[:6].reshape(3, 2), y[6:].reshape(3, 2)
    return float(np.linalg.norm(pos[0] + pos[1])
                 + np.linalg.norm(pos[2])
                 + np.linalg.norm(vel[0] - vel[1]))


def multiplier_info(phi):
    eig = np.linalg.eigvals(phi)
    # Nontrivial: away from 1 by more than numerical splitting.
    nontrivial = [z for z in eig if abs(z - 1.0) > 1e-3]
    deciding = min(nontrivial, key=lambda z: abs(np.angle(z))) \
        if nontrivial else eig[0]
    return {
        "max_modulus": float(np.max(np.abs(eig))),
        "deciding_real": float(deciding.real),
        "deciding_imag": float(deciding.imag),
        "deciding_modulus": float(abs(deciding)),
        "deciding_angle_deg": float(abs(np.degrees(
            np.angle(deciding)))),
        "stable": bool(np.max(np.abs(eig)) < 1.001
                       and abs(np.angle(deciding))
                       > math.radians(0.05)),
        "eigenvalues": [{"real": float(z.real), "imag": float(z.imag)}
                        for z in eig],
    }


def continue_branch(branch, u_start, tangent, ds0, max_points,
                    stop, label, checkpoint=None):
    points, failures = [], []
    u_prev, ds = u_start, ds0
    tangent = tangent / np.linalg.norm(tangent)
    for _ in range(max_points):
        u_pred = u_prev + ds * tangent
        u_new, closure, cost, iters, phi, sv_min = branch.correct(
            u_pred, tangent)
        y, period, delta = unpack(u_new, branch.scale, branch.period)
        if closure > 1e-9 or cost > 1e-8:
            failures.append({"ds": ds, "delta_attempted": float(delta),
                             "closure": closure, "cost": cost})
            print(label, "reject ds", ds, "delta", delta,
                  "closure", closure, flush=True)
            ds /= 2
            if ds < 1e-5:
                print(label, "step floor", flush=True)
                break
            continue
        new_tangent = u_new - u_prev
        if np.linalg.norm(new_tangent) == 0:
            break
        new_tangent /= np.linalg.norm(new_tangent)
        if np.dot(new_tangent, tangent) < 0:
            new_tangent = -new_tangent
        tangent = new_tangent
        info = multiplier_info(phi)
        point = {"delta": float(delta), "period": float(period),
                 "closure": closure, "cost": cost,
                 "newton_iterations": iters,
                 "jacobian_sv_min": sv_min,
                 "asymmetry": asymmetry(y),
                 "energy": energy(y, (1.0, 1.0, 1.0 + delta)),
                 "u": u_new.tolist(),
                 "initial_state": y.tolist(), **info}
        points.append(point)
        print(f"{label} delta {delta:.6e} asym {point['asymmetry']:.5f} "
              f"maxmod {info['max_modulus']:.6f} "
              f"angle {info['deciding_angle_deg']:.4f} "
              f"stable {info['stable']} closure {closure:.1e} "
              f"svmin {sv_min:.1e}", flush=True)
        u_prev = u_new
        ds = min(ds * 1.4, 0.05)
        if checkpoint:
            with open(checkpoint, "w") as f:
                json.dump({"points": points, "failures": failures},
                          f, indent=2)
        if stop(point):
            print(label, "stop condition", flush=True)
            break
    return points, failures


def eigenvector_switch(branch, point, epsilons=(0.01, 0.03)):
    """Perturb a symmetric point along the deciding Floquet
    eigenvector and correct at fixed delta (arclength plane
    tangent along s). Returns converged asymmetry per epsilon."""
    u0 = np.array(point["u"])
    y, period, delta = unpack(u0, branch.scale, branch.period)
    _, phi, _ = flow_c(y, period, delta)
    eigvals, eigvecs = np.linalg.eig(phi)
    nontrivial = [i for i, z in enumerate(eigvals)
                  if abs(z - 1.0) > 1e-3]
    idx = min(nontrivial, key=lambda i: abs(np.angle(eigvals[i])))
    vec = np.real(eigvecs[:, idx])
    direction = np.concatenate([vec[0:4], vec[6:10], [0.0]])
    direction /= np.linalg.norm(direction)
    tangent = np.zeros(9)
    tangent[8] = 1.0
    out = []
    for eps in epsilons:
        for sign in (1.0, -1.0):
            u_pred = u0 + sign * eps * direction
            u, closure, cost, iters, phi_new, sv_min = \
                branch.correct(u_pred, tangent)
            y_new, _, delta_new = unpack(u, branch.scale,
                                         branch.period)
            out.append({"epsilon": eps, "sign": sign,
                        "delta": float(delta_new),
                        "closure": closure, "cost": cost,
                        "asymmetry": asymmetry(y_new),
                        "max_modulus": multiplier_info(
                            phi_new)["max_modulus"]})
            print("switch", out[-1], flush=True)
    return {"eigenvalue_real": float(eigvals[idx].real),
            "eigenvalue_imag": float(eigvals[idx].imag),
            "trials": out}


def verify_dop853(point, period):
    """Independent closure and multiplier check with DOP853."""
    from round2_three_body import flow_and_stm
    y = np.array(point["initial_state"])
    y_end, phi, _ = flow_and_stm(
        y, period, (1.0, 1.0, 1.0 + point["delta"]), rtol=1e-12)
    info = multiplier_info(phi)
    return {"delta": point["delta"],
            "dop853_closure": float(np.linalg.norm(y_end - y)),
            "dop853_max_modulus": info["max_modulus"],
            "dop853_deciding_angle_deg": info["deciding_angle_deg"],
            "c_closure": point["closure"],
            "c_max_modulus": point["max_modulus"]}


def load_points(name):
    with open(os.path.join(HERE, name)) as f:
        return json.load(f)["points"]


def main():
    sym = load_points("round5_symmetric_checkpoint.json")
    sym_neg = load_points("round5_symmetric_neg_checkpoint.json")
    stable_neg = load_points(
        "round5_symmetric_stable_neg_checkpoint.json")
    asym = (load_points("round5_asymmetric_checkpoint.json")
            + load_points("round5_asymmetric2_checkpoint.json"))
    r4 = load_points("round4_continuation_results.json")
    r3 = {r["delta_m3"]: r for r in json.load(open(os.path.join(
        HERE, "round3_floquet_results.json")))["rows"]}
    r2 = {r["delta_m3"]: r for r in json.load(open(os.path.join(
        HERE, "round2_three_body_results.json")))[
            "unequal_mass_continuation_m3_equals_1_plus_delta"]
          if "initial_state" in r}

    # Fold fits.
    pts = r4[-2:] + [sym[0]]
    xs = [p["delta"] for p in pts]
    ys = [math.radians(p["deciding_angle_deg"]) ** 2 for p in pts]
    slope, intercept = np.polyfit(xs, ys, 1)
    fold_angle_fit = float(-intercept / slope)
    xs = [p["delta"] for p in sym[1:9]]
    ys = [(p["max_modulus"] - 1.0) ** 2 for p in sym[1:9]]
    slope, intercept = np.polyfit(xs, ys, 1)
    fold_unstable_fit = float(-intercept / slope)

    # Pitchfork fits.
    stable = [p for p in stable_neg if p["stable"]]
    xs = [p["delta"] for p in stable[-4:]]
    ys = [math.radians(p["deciding_angle_deg"]) ** 2
          for p in stable[-4:]]
    slope, intercept = np.polyfit(xs, ys, 1)
    pf_angle_fit = float(-intercept / slope)
    unstable = [p for p in stable_neg if not p["stable"]]
    xs = [p["delta"] for p in unstable[:8]]
    ys = [(p["max_modulus"] - 1.0) ** 2 for p in unstable[:8]]
    slope, intercept = np.polyfit(xs, ys, 1)
    pf_unstable_fit = float(-intercept / slope)
    near = [p for p in asym if p["asymmetry"] > 0.01
            and p["delta"] < 2e-4]
    xs = [p["delta"] for p in near]
    ys = [p["asymmetry"] ** 2 for p in near]
    slope, intercept = np.polyfit(xs, ys, 1)
    pf_asym_fit = float(-intercept / slope)

    # Eigenvector branch switching at the pitchfork (symmetric
    # point on the side where the asymmetric branch exists) and
    # at the fold (last stable point).
    y_ref = np.array(r3[0.0]["initial_state"])
    branch_pf = Branch(y_ref, 1e-4, r3[0.0]["period"])
    switch_pf = eigenvector_switch(branch_pf, stable[-2], epsilons=(0.01, 0.02, 0.04))
    y_ref_fold = np.array(r4[0]["initial_state"])
    branch_fold = Branch(y_ref_fold, 1e-4, r4[-1]["period"])
    switch_fold = eigenvector_switch(branch_fold, sym[0])

    # Independent DOP853 verification of key points.
    verification = [
        verify_dop853(sym[0], r4[-1]["period"]),
        verify_dop853(sym[1], r4[-1]["period"]),
        verify_dop853(stable[-1], r3[0.0]["period"]),
        verify_dop853(unstable[0], r3[0.0]["period"]),
        verify_dop853(asym[0], r2[0.001]["period"]),
        verify_dop853(asym[-2], r2[0.001]["period"]),
    ]
    for row in verification:
        print("verify", row, flush=True)

    results = {
        "method": ("reduced general parametrisation, centre of mass "
                   "and momentum zero by construction, fixed period "
                   "removing scaling degeneracy, phase and rotation "
                   "conditions, pseudo-arclength, analytic Jacobian, "
                   "C RK4 flow 16000 steps verified against DOP853"),
        "fold_positive_delta": {
            "max_delta_observed": max(p["delta"] for p in sym),
            "last_stable": {k: sym[0][k] for k in
                            ("delta", "deciding_angle_deg",
                             "max_modulus", "closure")},
            "first_unstable_after_fold": {k: sym[1][k] for k in
                                          ("delta", "max_modulus",
                                           "closure")},
            "angle_squared_fit": fold_angle_fit,
            "unstable_lambda_fit": fold_unstable_fit,
            "critical_delta_estimate": 4.031e-5,
            "symmetric_points": sym,
            "unstable_symmetric_to_negative_delta": sym_neg,
        },
        "pitchfork_negative_delta": {
            "last_stable": {k: stable[-1][k] for k in
                            ("delta", "deciding_angle_deg",
                             "closure")},
            "first_unstable": {k: unstable[0][k] for k in
                               ("delta", "max_modulus", "closure")},
            "angle_squared_fit": pf_angle_fit,
            "unstable_lambda_fit": pf_unstable_fit,
            "asymmetry_squared_fit": pf_asym_fit,
            "critical_delta_estimate": -1.211e-4,
            "symmetric_points": stable_neg,
        },
        "asymmetric_branch": {
            "points": asym,
            "delta_zero_asymmetry_interpolated": float(np.interp(
                0.0, [p["delta"] for p in reversed(asym)],
                [p["asymmetry"] for p in reversed(asym)])),
        },
        "eigenvector_switch_pitchfork": switch_pf,
        "eigenvector_switch_fold": switch_fold,
        "dop853_verification": verification,
    }
    with open(os.path.join(HERE, "round5_branch_results.json"),
              "w") as f:
        json.dump(results, f, indent=2)
    print("fold fits", fold_angle_fit, fold_unstable_fit)
    print("pitchfork fits", pf_angle_fit, pf_unstable_fit,
          pf_asym_fit)
    print("wrote round5_branch_results.json")


if __name__ == "__main__":
    main()
