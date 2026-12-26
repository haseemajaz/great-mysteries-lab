"""Figure-eight three-body orbit reproduction and stability scan.

Equal masses, G = 1, Chenciner-Montgomery initial conditions.
AI assistance declaration: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Local computation only, no claim of a
new orbit. This is a reproduction and calibration exercise.
"""
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
PERIOD = 6.32591398


def initial_state():
    x1 = np.array([0.97000436, -0.24308753])
    x2 = -x1
    x3 = np.array([0.0, 0.0])
    v3 = np.array([-0.93240737, -0.86473146])
    v1 = -v3 / 2.0
    v2 = -v3 / 2.0
    return np.concatenate([x1, x2, x3, v1, v2, v3])


def rhs(t, y):
    x0, y0, x1, y1, x2, y2 = y[:6]
    ax0 = ay0 = ax1 = ay1 = ax2 = ay2 = 0.0
    for (xi, yi, xj, yj, pair) in ((x0, y0, x1, y1, 0), (x0, y0, x2, y2, 1), (x1, y1, x2, y2, 2)):
        dx = xj - xi
        dy = yj - yi
        inv = 1.0 / (dx * dx + dy * dy) ** 1.5
        fx = dx * inv
        fy = dy * inv
        if pair == 0:
            ax0 += fx; ay0 += fy; ax1 -= fx; ay1 -= fy
        elif pair == 1:
            ax0 += fx; ay0 += fy; ax2 -= fx; ay2 -= fy
        else:
            ax1 += fx; ay1 += fy; ax2 -= fx; ay2 -= fy
    return np.array([y[6], y[7], y[8], y[9], y[10], y[11],
                     ax0, ay0, ax1, ay1, ax2, ay2])


def energy(y):
    pos = y[:6].reshape(3, 2)
    vel = y[6:].reshape(3, 2)
    kinetic = 0.5 * float(np.sum(vel ** 2))
    potential = 0.0
    for i in range(3):
        for j in range(i + 1, 3):
            potential -= 1.0 / np.linalg.norm(pos[i] - pos[j])
    return kinetic + potential


def angular_momentum(y):
    pos = y[:6].reshape(3, 2)
    vel = y[6:].reshape(3, 2)
    return float(np.sum(pos[:, 0] * vel[:, 1] - pos[:, 1] * vel[:, 0]))


def integrate(y0, t_end, rtol=1e-12, atol=1e-12, n_eval=None):
    t_eval = np.linspace(0, t_end, n_eval) if n_eval else None
    return solve_ivp(rhs, (0, t_end), y0, method="DOP853",
                     rtol=rtol, atol=atol, t_eval=t_eval)


def classify_scan():
    """Antisymmetric velocity kicks to bodies 1 and 2, total momentum kept."""
    magnitudes = np.logspace(-4, -0.3, 10)
    directions = np.linspace(0, 2 * math.pi, 6, endpoint=False)
    rows = []
    grid = np.zeros((len(magnitudes), len(directions)))
    for a, mag in enumerate(magnitudes):
        for b, theta in enumerate(directions):
            kick = mag * np.array([math.cos(theta), math.sin(theta)])
            y0 = initial_state()
            y0[6:8] += kick
            y0[8:10] -= kick
            t_eval = np.unique(np.concatenate([np.linspace(0, 5 * PERIOD, 1001), [PERIOD]]))
            sol = solve_ivp(rhs, (0, 5 * PERIOD), y0, method="DOP853",
                            rtol=1e-9, atol=1e-9, t_eval=t_eval)
            pos = sol.y[:6].T.reshape(-1, 3, 2)
            max_radius = float(np.max(np.linalg.norm(pos, axis=2)))
            min_pair = float(min(
                np.min(np.linalg.norm(pos[:, i] - pos[:, j], axis=1))
                for i in range(3) for j in range(i + 1, 3)))
            idx1 = int(np.argmin(np.abs(sol.t - PERIOD)))
            closure1 = float(np.linalg.norm(sol.y[:, idx1] - y0))
            if max_radius > 5.0:
                label = "escaped"
                code = 2
            elif min_pair < 0.02:
                label = "close_encounter"
                code = 1
            elif max_radius < 2.0:
                label = "bounded_near_periodic"
                code = 0
            else:
                label = "bounded_wide"
                code = 1
            grid[a, b] = code
            rows.append({
                "kick_magnitude": float(mag),
                "direction_deg": float(np.degrees(theta)),
                "closure_after_1_period": closure1,
                "max_radius_5_periods": max_radius,
                "min_pair_distance_5_periods": min_pair,
                "classification": label,
                "integrator_success": bool(sol.success),
            })
    return rows, magnitudes, directions, grid


def main():
    y0 = initial_state()
    sol = integrate(y0, PERIOD, rtol=1e-13, atol=1e-13, n_eval=2001)
    y_end = sol.y[:, -1]
    closure = float(np.linalg.norm(y_end - y0))
    pos_closure = float(np.linalg.norm(y_end[:6] - y0[:6]))
    vel_closure = float(np.linalg.norm(y_end[6:] - y0[6:]))
    energies = [energy(sol.y[:, i]) for i in range(sol.y.shape[1])]
    angmoms = [angular_momentum(sol.y[:, i]) for i in range(sol.y.shape[1])]
    # Second check at looser tolerance, independent step sequence.
    sol2 = integrate(y0, PERIOD, rtol=1e-10, atol=1e-10)
    closure_loose = float(np.linalg.norm(sol2.y[:, -1] - y0))

    rows, magnitudes, directions, grid = classify_scan()
    summary_by_mag = []
    for mag in magnitudes:
        subset = [r for r in rows if r["kick_magnitude"] == float(mag)]
        counts = {}
        for r in subset:
            counts[r["classification"]] = counts.get(r["classification"], 0) + 1
        summary_by_mag.append({"kick_magnitude": float(mag), "counts": counts,
                               "median_closure_1_period": float(np.median(
                                   [r["closure_after_1_period"] for r in subset]))})

    results = {
        "orbit": "figure-eight, equal masses, G=1",
        "initial_conditions": {
            "x1": [0.97000436, -0.24308753], "x2": [-0.97000436, 0.24308753],
            "x3": [0.0, 0.0], "v3": [-0.93240737, -0.86473146],
            "v1_equals_v2": [0.466203685, 0.43236573]},
        "period_used": PERIOD,
        "integrator": "scipy DOP853, rtol=1e-13, atol=1e-13",
        "closure_error_state_norm": closure,
        "closure_error_position_norm": pos_closure,
        "closure_error_velocity_norm": vel_closure,
        "closure_error_looser_tolerance_check": closure_loose,
        "energy_initial": energies[0],
        "energy_final": energies[-1],
        "energy_max_abs_drift": float(np.max(np.abs(np.array(energies) - energies[0]))),
        "angular_momentum_initial": angmoms[0],
        "angular_momentum_max_abs": float(np.max(np.abs(angmoms))),
        "stability_scan": {
            "perturbation": "antisymmetric velocity kick to bodies 1 and 2, momentum preserved",
            "horizon_periods": 5,
            "summary_by_magnitude": summary_by_mag,
            "rows": rows},
    }
    with open(os.path.join(HERE, "three_body_results.json"), "w") as f:
        json.dump(results, f, indent=2)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    pos = sol.y[:6].T.reshape(-1, 3, 2)
    for i in range(3):
        axes[0].plot(pos[:, i, 0], pos[:, i, 1], lw=1.2, label=f"body {i+1}")
    axes[0].set_aspect("equal")
    axes[0].set_xlabel("x")
    axes[0].set_ylabel("y")
    axes[0].set_title("Figure-eight orbit, one period")
    axes[0].legend(fontsize=8)
    im = axes[1].imshow(grid, aspect="auto", origin="lower",
                        cmap=matplotlib.colors.ListedColormap(
                            ["#2e7d32", "#f9a825", "#c62828"]),
                        vmin=0, vmax=2)
    axes[1].set_yticks(range(len(magnitudes)))
    axes[1].set_yticklabels([f"{m:.1e}" for m in magnitudes], fontsize=7)
    axes[1].set_xticks(range(len(directions)))
    axes[1].set_xticklabels([f"{int(np.degrees(d))}" for d in directions], fontsize=7)
    axes[1].set_xlabel("kick direction, degrees")
    axes[1].set_ylabel("kick magnitude")
    axes[1].set_title("Stability map, 5 periods\ngreen bounded, amber wide or close, red escaped")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "three_body.png"), dpi=160)

    print(json.dumps({k: results[k] for k in [
        "period_used", "closure_error_state_norm", "closure_error_position_norm",
        "closure_error_velocity_norm", "closure_error_looser_tolerance_check",
        "energy_initial", "energy_max_abs_drift",
        "angular_momentum_initial", "angular_momentum_max_abs"]}, indent=2))
    for s in summary_by_mag:
        print(f"kick {s['kick_magnitude']:.2e} counts {s['counts']} "
              f"median closure {s['median_closure_1_period']:.3e}")


if __name__ == "__main__":
    main()
