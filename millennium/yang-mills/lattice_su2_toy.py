#!/usr/bin/env python3
"""
Toy SU(2) Wilson lattice gauge theory check.
AI help declared. Public local $0 work for Haseem Ajaz, Great Mysteries Lab.
Solved 0, claims 0. This is a finite lattice toy only. It makes no continuum
claim and no Clay claim.

Conventions
- Lattice L = (4, 4, 4, 8), periodic in every direction. Direction 3 is time.
- Link U_mu(x) in SU(2), stored as a unit quaternion (a0, a1, a2, a3),
  U = a0 I + i a_k sigma_k. Then (1/2) Tr U = a0.
- Wilson action S = beta * sum_p (1 - (1/2) Tr U_p), beta = 4 / g^2 for SU(2).
- Metropolis proposal: left multiply one link by a random SU(2) element
  q = (cos eps, sin eps * n), eps ~ Normal(0, step), n uniform on S^2.
  The proposal density depends on eps through an even function, so
  q and q inverse have equal density. With the Metropolis accept rule this
  satisfies detailed balance for exp(-S).
- Updates are vectorised over independent subsets: fixed direction mu and
  fixed site parity. Links in one subset never appear in each other's
  staples, so simultaneous updating of a subset is exact, not an approximation.
- Deterministic seed. numpy only.
"""
import json
import math
import os

import numpy as np

SEED = 20261229
L = (4, 4, 4, 8)
STEP = 0.9


def qmul(a, b):
    """Quaternion product, arrays with last axis 4."""
    a0, a1, a2, a3 = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    b0, b1, b2, b3 = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([
        a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
        a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
        a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1,
        a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0,
    ], axis=-1)


def qconj(a):
    out = a.copy()
    out[..., 1:] *= -1.0
    return out


def shift(a, mu, amount):
    """Return array b with b(x) = a(x + amount * e_mu)."""
    return np.roll(a, shift=-amount, axis=mu)


def random_su2(rng, shape):
    x = rng.standard_normal(shape + (4,))
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def plaquette_scalar(links, mu, nu):
    """(1/2) Tr U_p for plaquettes in the mu-nu plane, at every site."""
    up = qmul(qmul(qmul(links[mu], shift(links[nu], mu, 1)),
                   qconj(shift(links[mu], nu, 1))),
              qconj(links[nu]))
    return up[..., 0]


def total_action(links, beta):
    s = 0.0
    for mu in range(4):
        for nu in range(mu + 1, 4):
            s += float(np.sum(1.0 - plaquette_scalar(links, mu, nu)))
    return beta * s


def staple_dot_vector(links, mu):
    """
    Return A(x) such that sum of (1/2) Tr U_p over all plaquettes containing
    link (mu, x) equals dot(links[mu](x), A(x)).
    Forward plaquette (mu, nu) at x:
        scalar(U_mu(x) B), B = U_nu(x+mu) U_mu(x+nu)^dag U_nu(x)^dag,
        and scalar(a B) = dot(a, conj(B)).
    Backward plaquette (mu, nu) at x - nu:
        scalar(U_mu(x)^dag C) with
        C = U_nu(x-nu)^dag U_mu(x-nu) U_nu(x-nu+mu)   (cyclic move),
        and scalar(conj(a) C) = dot(a, C).
    """
    A = np.zeros_like(links[mu])
    for nu in range(4):
        if nu == mu:
            continue
        B = qmul(qmul(shift(links[nu], mu, 1),
                      qconj(shift(links[mu], nu, 1))),
                 qconj(links[nu]))
        A += qconj(B)
        C = qmul(qmul(qconj(shift(links[nu], nu, -1)),
                      shift(links[mu], nu, -1)),
                 shift(shift(links[nu], nu, -1), mu, 1))
        A += C
    return A


def check_action_delta(rng):
    """Exact check: staple delta S equals full action recomputation."""
    links = random_su2(rng, (4,) + L)
    beta = 1.7
    max_err = 0.0
    for trial in range(30):
        mu = int(rng.integers(0, 4))
        site = tuple(int(rng.integers(0, L[i])) for i in range(4))
        A = staple_dot_vector(links, mu)
        old = links[mu][site].copy()
        prop = random_su2(rng, ())
        new = qmul(prop, old)
        # S contains -beta * dot(link, A) for this link, rest constant.
        ds_staple = -beta * float(np.dot(new - old, A[site]))
        s_old = total_action(links, beta)
        links[mu][site] = new
        s_new = total_action(links, beta)
        links[mu][site] = old
        max_err = max(max_err, abs(ds_staple - (s_new - s_old)))
    return max_err


def parity_mask(parity):
    grids = np.indices(L)
    return (np.sum(grids, axis=0) % 2) == parity


MASKS = [parity_mask(0), parity_mask(1)]


def sweep(links, beta, rng):
    accepted = 0
    proposed = 0
    for mu in range(4):
        for parity in range(2):
            mask = MASKS[parity]
            A = staple_dot_vector(links, mu)
            n = int(np.sum(mask))
            eps = rng.standard_normal(n) * STEP
            axis = rng.standard_normal((n, 3))
            axis /= np.linalg.norm(axis, axis=-1, keepdims=True)
            q = np.empty((n, 4))
            q[:, 0] = np.cos(eps)
            q[:, 1:] = np.sin(eps)[:, None] * axis
            old = links[mu][mask]
            new = qmul(q, old)
            ds = -beta * np.sum((new - old) * A[mask], axis=-1)
            accept = rng.random(n) < np.exp(-np.minimum(ds, 700.0))
            # For ds <= 0, exp(-ds) >= 1 so accept is always True above only
            # if we cap correctly: exp(-min(ds,700)) >= 1 when ds <= 0. Good.
            chosen = np.where(accept[:, None], new, old)
            links[mu][mask] = chosen / np.linalg.norm(chosen, axis=-1, keepdims=True)
            accepted += int(np.sum(accept))
            proposed += n
    return accepted / proposed


def wilson_loop(links, mu, nu, R, T):
    """Mean (1/2) Tr of R by T rectangular loop in mu-nu plane, all origins."""
    # Path: R steps mu, T steps nu, R steps back, T steps back.
    prod = np.zeros(L + (4,))
    prod[..., 0] = 1.0
    # current position offset tracked by shifting link arrays
    # step +mu from offset o: link U_mu(x+o)
    offset = [0, 0, 0, 0]

    def shifted_link(direction, off):
        arr = links[direction]
        for ax in range(4):
            if off[ax] % L[ax] != 0:
                arr = shift(arr, ax, off[ax])
        return arr

    for _ in range(R):
        prod = qmul(prod, shifted_link(mu, offset))
        offset[mu] += 1
    for _ in range(T):
        prod = qmul(prod, shifted_link(nu, offset))
        offset[nu] += 1
    for _ in range(R):
        offset[mu] -= 1
        prod = qmul(prod, qconj(shifted_link(mu, offset)))
    for _ in range(T):
        offset[nu] -= 1
        prod = qmul(prod, qconj(shifted_link(nu, offset)))
    return float(np.mean(prod[..., 0]))


def slice_operator(links):
    """Spatial plaquette average per time slice, shape (Lt,)."""
    vals = []
    for mu in range(3):
        for nu in range(mu + 1, 3):
            vals.append(plaquette_scalar(links, mu, nu))
    p = np.mean(np.stack(vals, axis=0), axis=0)  # shape L
    return np.mean(p, axis=(0, 1, 2))  # average over space, keep time


def block_stats(x, nblocks=20):
    x = np.asarray(x, dtype=float)
    blocks = np.array_split(x, nblocks)
    means = np.array([np.mean(b) for b in blocks if len(b) > 0])
    return float(np.mean(x)), float(np.std(means, ddof=1) / math.sqrt(len(means)))


def run_beta(beta, rng, n_therm=200, n_meas=1500, meas_every=3):
    links = random_su2(rng, (4,) + L)
    acc = []
    for _ in range(n_therm):
        acc.append(sweep(links, beta, rng))
    plaq = []
    loops = {(R, T): [] for R in (1, 2) for T in (1, 2, 3)}
    slice_ops = []
    for i in range(n_meas):
        acc.append(sweep(links, beta, rng))
        if i % meas_every == 0:
            ps = [np.mean(plaquette_scalar(links, mu, nu))
                  for mu in range(4) for nu in range(mu + 1, 4)]
            plaq.append(float(np.mean(ps)))
            for (R, T) in loops:
                # average over the 3 spatial-temporal planes (mu spatial, nu time)
                vals = [wilson_loop(links, mu, 3, R, T) for mu in range(3)]
                loops[(R, T)].append(float(np.mean(vals)))
            slice_ops.append(slice_operator(links))
    slice_ops = np.array(slice_ops)
    # Connected correlator of slice operator, averaged over time origins.
    o = slice_ops - np.mean(slice_ops)
    Lt = L[3]
    corr = []
    for dt in range(Lt // 2 + 1):
        corr.append(float(np.mean(o * np.roll(o, -dt, axis=1))))
    corr = np.array(corr)
    # Effective mass from cosh form C(dt) ~ A cosh(m (dt - Lt/2)):
    # fit m by least squares on log C(dt), dt = 1..3, scanning m.
    best = None
    for m in np.linspace(0.01, 4.0, 4000):
        model = np.log(np.cosh(m * (np.arange(1, 4) - Lt / 2.0)))
        y = np.log(np.maximum(corr[1:4], 1e-300))
        resid = y - model
        resid = resid - np.mean(resid)
        cost = float(np.sum(resid ** 2))
        if best is None or cost < best[1]:
            best = (float(m), cost)
    m_fit = best[0] if corr[1] > 0 else float("nan")
    m_eff_01 = float(-math.log(corr[1] / corr[0])) if corr[0] > 0 and corr[1] > 0 else float("nan")

    plaq_mean, plaq_err = block_stats(plaq)
    loop_out = {}
    for (R, T), vals in loops.items():
        mean, err = block_stats(vals)
        loop_out[f"{R}x{T}"] = {"mean": mean, "block_se": err, "area": R * T}
    # Area law fit: log W = c - sigma * area, using areas 1,2,3,4,6.
    # R is at most 2, half the spatial extent, so finite volume effects are
    # expected and this fit is a toy diagnostic only.
    pts = []
    for key in ("1x1", "1x2", "2x1", "1x3", "2x2", "2x3"):
        d = loop_out[key]
        if d["mean"] > 0:
            pts.append((d["area"], math.log(d["mean"])))
    areas = np.array([p[0] for p in pts], dtype=float)
    logw = np.array([p[1] for p in pts], dtype=float)
    slope, intercept = np.polyfit(areas, logw, 1)
    pred = slope * areas + intercept
    ss_res = float(np.sum((logw - pred) ** 2))
    ss_tot = float(np.sum((logw - np.mean(logw)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")

    return {
        "beta": beta,
        "g_squared": 4.0 / beta if beta > 0 else None,
        "acceptance_rate_mean": float(np.mean(acc)),
        "plaquette_mean": plaq_mean,
        "plaquette_block_se": plaq_err,
        "n_measurements": len(plaq),
        "wilson_loops": loop_out,
        "area_law_fit": {
            "sigma_lattice_units": float(-slope),
            "intercept": float(intercept),
            "r_squared": float(r2),
            "points_used": [list(p) for p in pts],
        },
        "slice_correlator": [float(c) for c in corr],
        "correlator_ratio_c1_c0": float(corr[1] / corr[0]) if corr[0] != 0 else None,
        "m_eff_from_c0_c1": m_eff_01,
        "m_cosh_fit_dt1_to_3": m_fit,
        "link_norm_max_deviation": float(np.max(np.abs(
            np.linalg.norm(links, axis=-1) - 1.0))),
    }


def main():
    rng = np.random.default_rng(SEED)
    delta_err = check_action_delta(rng)
    results = {
        "title": "Toy SU(2) Wilson lattice gauge theory check",
        "ai_help_declared": True,
        "solved": 0,
        "claims": 0,
        "cost_usd": 0,
        "seed": SEED,
        "lattice": list(L),
        "proposal_step_radians_sd": STEP,
        "exact_checks": {
            "staple_delta_S_vs_full_action_max_abs_error": delta_err,
            "detailed_balance": (
                "Proposal angle eps is Normal(0, step), an even density, so q "
                "and q inverse are proposed with equal density. Metropolis "
                "acceptance min(1, exp(-dS)) then satisfies detailed balance "
                "for exp(-S). Independent parity subsets make the vectorised "
                "update exact."
            ),
            "beta_zero_plaquette_exact": 0.0,
        },
        "strong_coupling_reference": {
            "formula": "P(beta) = beta/4 - beta^3/96 + higher order lattice terms",
            "note": (
                "Leading term is exact: at beta 0, dP/dbeta = Var((1/2) Tr U_p) "
                "= 1/4 for SU(2). The beta^3 term matches the single plaquette "
                "Bessel ratio I2(beta)/I1(beta) expansion. Remaining lattice "
                "corrections are higher order in beta and are not included, so "
                "agreement is expected only up to that truncation."
            ),
        },
        "runs": [],
    }
    for beta in (0.0, 0.8, 2.2):
        run = run_beta(beta, rng,
                       n_therm=100 if beta == 0.0 else 200,
                       n_meas=600 if beta == 0.0 else 1500)
        if beta > 0:
            series = beta / 4.0 - beta ** 3 / 96.0
            run["strong_coupling_series_to_beta3"] = series
            run["plaquette_minus_series"] = run["plaquette_mean"] - series
            run["plaquette_minus_series_in_block_se"] = (
                (run["plaquette_mean"] - series) / run["plaquette_block_se"]
                if run["plaquette_block_se"] > 0 else None)
        results["runs"].append(run)
        print(f"beta={beta} plaq={run['plaquette_mean']:.6f} "
              f"+/- {run['plaquette_block_se']:.6f} "
              f"acc={run['acceptance_rate_mean']:.3f} "
              f"sigma={run['area_law_fit']['sigma_lattice_units']:.4f} "
              f"R2={run['area_law_fit']['r_squared']:.4f} "
              f"m_cosh={run['m_cosh_fit_dt1_to_3']:.4f}")
    print(f"staple delta S max error: {delta_err:.3e}")
    def clean(obj):
        if isinstance(obj, float) and not math.isfinite(obj):
            return None
        if isinstance(obj, dict):
            return {k: clean(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [clean(v) for v in obj]
        return obj
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(clean(results), f, indent=2, allow_nan=False)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
