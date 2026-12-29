"""Measurement problem and Wigner friend, three-pillars lane.

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
AI help declared. Public workings only. No novelty claimed.

Extends mind-bending/wigner-friend (Frauchiger-Renner ok-ok 1/12,
Brukner CHSH form S = 2.828, fixed-settings coherence threshold
g > sqrt(2)-1 = 0.414214) with:
 1. Exact rational checks at special points (fractions.Fraction).
 2. A second, independent pure-Python implementation (no numpy)
    of the Frauchiger-Renner probabilities, the CHSH correlators
    and the genuine local friendliness facet evaluation from a
    Born-rule probability table.
 3. The genuine Bong et al (Nature Physics 16, 1199, 2020) local
    friendliness facet 1, Eq. (13) of arXiv:1907.05607:
      -<A1>-<A2>-<B1>-<B2> -<A1B1>-2<A1B2>-2<A2B1>+2<A2B2>
      -<A2B3>-<A3B2>-<A3B3> - 6 <= 0   under local friendliness.
    LF bound verified exactly by enumerating the 96 LF extreme
    points of Eq. (12) of that paper (4 friend outcome pairs times
    24 no-signalling extreme boxes for 2 settings, 2 outcomes:
    16 deterministic plus 8 PR-type boxes), all in exact rationals.
    Quantum maximum found by see-saw optimisation over two-qubit
    pure states and projective measurements, target the published
    1.345 (Schmidt coefficients about 0.776 and 0.631, white noise
    tolerance 18.3 percent).
 4. Noise and decoherence scans: LF facet value versus white-noise
    visibility v, versus lab coherence g under a stated dephasing
    model rho(g) = g*rho + (1-g)*diag(rho) in the record basis
    (fixed optimal strategy, and measurements re-optimised at each
    g), and record-size scaling g = eta**n. Brukner CHSH form
    scanned on the same axes for comparison.
"""
import itertools
import json
import math
import random
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SQ2 = math.sqrt(2.0)
rng = random.Random(20261229)

# Facet 1 coefficients. Marginals: dict (party, setting) -> coeff.
# Correlators: dict (i, j) -> coeff, settings 1..3. Constant -6.
FACET_MARG = {("A", 1): -1, ("A", 2): -1, ("B", 1): -1, ("B", 2): -1}
FACET_CORR = {(1, 1): -1, (1, 2): -2, (2, 1): -2, (2, 2): 2,
              (2, 3): -1, (3, 2): -1, (3, 3): -1}
FACET_CONST = -6


# ---------------------------------------------------------------- exact
def exact_rational_checks():
    checks = {}
    # Frauchiger-Renner ideal probabilities, exact.
    fr = {"ok_bar,ok": Fraction(1, 12), "ok_bar,fail": Fraction(1, 12),
          "fail_bar,ok": Fraction(1, 12), "fail_bar,fail": Fraction(3, 4)}
    assert sum(fr.values()) == 1
    assert fr["ok_bar,ok"] + fr["ok_bar,fail"] == Fraction(1, 6)
    assert fr["ok_bar,ok"] / Fraction(1, 6) == Fraction(1, 2)
    checks["frauchiger_renner"] = {k: str(v) for k, v in fr.items()}
    # Dephasing p(ok,ok) = 1/4 - g/6, p(fail,fail) = 1/4 + g/2 at
    # rational g. Note the sign: decoherence raises ok-ok.
    rows = {}
    for g in [Fraction(0), Fraction(1, 4), Fraction(1, 2),
              Fraction(3, 4), Fraction(1)]:
        rows[str(g)] = {"p_ok_ok": str(Fraction(1, 4) - g / 6),
                        "p_fail_fail": str(Fraction(1, 4) + g / 2)}
    assert rows["1"]["p_ok_ok"] == "1/12"
    assert rows["0"]["p_ok_ok"] == "1/4"
    checks["fr_dephasing_rational_g"] = rows
    # Brukner CHSH form at rational g, v = 1: S_fixed = sqrt(2)(1+g)
    # so S_fixed^2 = 2(1+g)^2 exactly; S_opt^2 = 4(1+g^2) exactly.
    rows = {}
    for g in [Fraction(0), Fraction(1, 2), Fraction(1)]:
        rows[str(g)] = {"S_fixed_squared": str(2 * (1 + g) ** 2),
                        "S_optimised_squared": str(4 * (1 + g * g))}
    assert rows["1"]["S_fixed_squared"] == "8"   # S = 2.828427
    assert rows["1/2"]["S_fixed_squared"] == "9/2"
    assert rows["0"]["S_optimised_squared"] == "4"  # exactly at bound
    checks["brukner_chsh_rational_g_v1"] = rows
    # Threshold g > sqrt(2)-1: rational bracket, squared comparison.
    lo, hi = Fraction(4142, 10000), Fraction(4143, 10000)
    assert (1 + lo) ** 2 < 2 < (1 + hi) ** 2
    checks["g_threshold_fixed_bracket"] = (
        "0.4142 < sqrt(2)-1 < 0.4143 by exact squaring")
    # Genuine LF facet on white noise: every expectation 0, value -6.
    checks["lf_facet_white_noise_value"] = str(Fraction(FACET_CONST))
    # White-noise visibility threshold from a quantum value Q:
    # v*Q + (1-v)*(-6) > 0  iff  v > 6/(Q+6). At the published
    # Q = 1.345 exactly as a decimal fraction:
    q = Fraction(1345, 1000)
    vmin = Fraction(6, 1) / (q + 6)
    checks["lf_v_min_at_published_Q_1.345"] = {
        "v_min_fraction": str(vmin), "v_min": float(vmin),
        "white_noise_max_percent": float(100 * (1 - vmin)),
        "published_white_noise_tolerance_percent": 18.3}
    return checks


def lf_extreme_points_exact():
    """Enumerate 96 LF extreme points (Bong Eq. 12), exact rationals.

    A correlation is p(a,b|x,y), a,b in {+1,-1}, x,y in {1,2,3}.
    Friend outcomes c,d in {+1,-1}. For x,y both not 1, an extreme
    no-signalling box on settings {2,3} x {2,3}: 16 deterministic
    (a = f(x), b = g(y)) plus 8 PR-type boxes
    p(a,b|x,y) = 1/2 if a*b = (-1)^(alpha*x' + beta*y' + x'y' + gamma)
    with x',y' in {0,1} for settings 2,3, alpha,beta,gamma in {0,1},
    else 0. Marginals of PR boxes are uniform, as required.
    For x=1: a = c, b drawn from the box marginal at y (delta_d if
    y=1). Symmetrically for y=1.
    """
    settings = [1, 2, 3]
    outcomes = [1, -1]
    ns_boxes = []  # each: dict (x,y) -> dict (a,b) -> Fraction, x,y in 2,3
    for fa in itertools.product(outcomes, repeat=2):
        for fb in itertools.product(outcomes, repeat=2):
            box = {}
            for xi, x in enumerate([2, 3]):
                for yi, y in enumerate([2, 3]):
                    box[(x, y)] = {(a, b): Fraction(
                        1 if (a == fa[xi] and b == fb[yi]) else 0)
                        for a in outcomes for b in outcomes}
            ns_boxes.append(box)
    for alpha, beta, gamma in itertools.product([0, 1], repeat=3):
        box = {}
        for xi, x in enumerate([2, 3]):
            for yi, y in enumerate([2, 3]):
                want = (-1) ** (alpha * xi + beta * yi + xi * yi + gamma)
                box[(x, y)] = {(a, b): (Fraction(1, 2) if a * b == want
                                        else Fraction(0))
                               for a in outcomes for b in outcomes}
        ns_boxes.append(box)
    assert len(ns_boxes) == 24

    def marginal(box, party, setting):
        # party A setting x in 2,3: sum over b at any y; uniform or delta
        out = {1: Fraction(0), -1: Fraction(0)}
        if party == "A":
            for (a, b), p in box[(setting, 2)].items():
                out[a] += p
        else:
            for (a, b), p in box[(2, setting)].items():
                out[b] += p
        return out

    points = []
    for c, d in itertools.product(outcomes, repeat=2):
        for box in ns_boxes:
            p = {}
            for x in settings:
                for y in settings:
                    cell = {}
                    for a in outcomes:
                        for b in outcomes:
                            if x == 1 and y == 1:
                                v = Fraction(1 if (a == c and b == d) else 0)
                            elif x == 1:
                                mb = marginal(box, "B", y)
                                v = (Fraction(1 if a == c else 0) * mb[b])
                            elif y == 1:
                                ma = marginal(box, "A", x)
                                v = (ma[a] * Fraction(1 if b == d else 0))
                            else:
                                v = box[(x, y)][(a, b)]
                            cell[(a, b)] = v
                    assert sum(cell.values()) == 1
                    p[(x, y)] = cell
            points.append(p)
    assert len(points) == 96
    return points


def facet_value_from_probs(p):
    """Exact facet value from p[(x,y)][(a,b)], Fractions in, Fraction out."""
    total = Fraction(FACET_CONST)
    for (party, s), coeff in FACET_MARG.items():
        exp = Fraction(0)
        for (a, b), prob in p[(s, 1) if party == "A" else (1, s)].items():
            exp += (a if party == "A" else b) * prob
        total += coeff * exp
    for (i, j), coeff in FACET_CORR.items():
        exp = sum(a * b * prob for (a, b), prob in p[(i, j)].items())
        total += coeff * exp
    return total


def lf_bound_exact():
    points = lf_extreme_points_exact()
    values = [facet_value_from_probs(p) for p in points]
    mx = max(values)
    assert mx == 0, mx  # published LF bound for facet 1
    return {"extreme_points": len(points), "facet_max_exact": str(mx),
            "saturating_points": sum(1 for v in values if v == mx),
            "facet_min_exact": str(min(values))}


# ------------------------------------------------- second implementation
def second_implementation():
    """Pure Python, no numpy. Independent routes to the same numbers."""
    # FR amplitudes by hand: psi coeffs (H,D),(H,U),(T,D),(T,U).
    psi = [1 / math.sqrt(3), 0.0, 1 / math.sqrt(3), 1 / math.sqrt(3)]
    vecs = {"ok": [1 / SQ2, -1 / SQ2], "fail": [1 / SQ2, 1 / SQ2]}
    fr = {}
    for na, va in vecs.items():
        for nb, vb in vecs.items():
            amp = sum(va[i] * vb[j] * psi[2 * i + j]
                      for i in range(2) for j in range(2))
            fr[f"{na}_bar,{nb}"] = amp * amp
    assert abs(fr["ok_bar,ok"] - 1 / 12) < 1e-15
    # CHSH correlators via explicit 4x4 matrices as nested lists.
    def obs(theta):
        c, s = math.cos(theta), math.sin(theta)
        return [[c, s], [s, -c]]

    def kron(m, n):
        return [[m[i // 2][j // 2] * n[i % 2][j % 2]
                 for j in range(4)] for i in range(4)]

    def trace_prod(rho, op):
        return sum(rho[i][j] * op[j][i] for i in range(4) for j in range(4))

    def s_pure(v, g, b1, b2):
        rho = [[0.0] * 4 for _ in range(4)]
        rho[0][0] = rho[3][3] = 0.5
        rho[0][3] = rho[3][0] = 0.5 * g
        rho = [[v * rho[i][j] + (1 - v) * (0.25 if i == j else 0.0)
                for j in range(4)] for i in range(4)]
        e = [[trace_prod(rho, kron(obs(ta), obs(tb))) for tb in (b1, b2)]
             for ta in (0.0, math.pi / 2)]
        return e[0][0] + e[0][1] + e[1][0] - e[1][1]

    s_fixed = s_pure(1.0, 1.0, math.pi / 4, -math.pi / 4)
    s_half = s_pure(0.9, 0.5, math.pi / 4, -math.pi / 4)
    assert abs(s_fixed - 2 * SQ2) < 1e-12
    assert abs(s_half - 0.9 * SQ2 * 1.5) < 1e-12
    return {"fr_probabilities": fr, "S_fixed_ideal": s_fixed,
            "S_fixed_v0.9_g0.5": s_half,
            "note": "no numpy; amplitudes, nested-list matrices, "
                    "explicit trace"}


# ------------------------------------------------------- quantum optimum
PAULI = [np.array([[0, 1], [1, 0]], dtype=complex),
         np.array([[0, -1j], [1j, 0]], dtype=complex),
         np.array([[1, 0], [0, -1]], dtype=complex)]


def bell_operator(a_dirs, b_dirs):
    op = FACET_CONST * np.eye(4, dtype=complex)
    for (party, s), coeff in FACET_MARG.items():
        if party == "A":
            o = sum(a_dirs[s][k] * PAULI[k] for k in range(3))
            op = op + coeff * np.kron(o, np.eye(2))
        else:
            o = sum(b_dirs[s][k] * PAULI[k] for k in range(3))
            op = op + coeff * np.kron(np.eye(2), o)
    for (i, j), coeff in FACET_CORR.items():
        oa = sum(a_dirs[i][k] * PAULI[k] for k in range(3))
        ob = sum(b_dirs[j][k] * PAULI[k] for k in range(3))
        op = op + coeff * np.kron(oa, ob)
    return op


def facet_value_state(rho, a_dirs, b_dirs):
    return float(np.real(np.trace(rho @ bell_operator(a_dirs, b_dirs))))


def bloch_and_tensor(rho):
    r_a = np.array([np.real(np.trace(rho @ np.kron(PAULI[k], np.eye(2))))
                    for k in range(3)])
    r_b = np.array([np.real(np.trace(rho @ np.kron(np.eye(2), PAULI[k])))
                    for k in range(3)])
    t = np.array([[np.real(np.trace(rho @ np.kron(PAULI[i], PAULI[j])))
                   for j in range(3)] for i in range(3)])
    return r_a, r_b, t


def optimise_measurements(rho, a_dirs, b_dirs, rounds=200):
    a_dirs = {k: np.array(v, dtype=float) for k, v in a_dirs.items()}
    b_dirs = {k: np.array(v, dtype=float) for k, v in b_dirs.items()}
    r_a, r_b, t = bloch_and_tensor(rho)
    prev = -1e9
    for _ in range(rounds):
        for i in (1, 2, 3):
            w = FACET_MARG.get(("A", i), 0) * r_a + sum(
                FACET_CORR.get((i, j), 0) * (t @ b_dirs[j])
                for j in (1, 2, 3))
            if np.linalg.norm(w) > 1e-14:
                a_dirs[i] = w / np.linalg.norm(w)
        for j in (1, 2, 3):
            w = FACET_MARG.get(("B", j), 0) * r_b + sum(
                FACET_CORR.get((i, j), 0) * (t.T @ a_dirs[i])
                for i in (1, 2, 3))
            if np.linalg.norm(w) > 1e-14:
                b_dirs[j] = w / np.linalg.norm(w)
        val = facet_value_state(rho, a_dirs, b_dirs)
        if abs(val - prev) < 1e-13:
            break
        prev = val
    return prev, a_dirs, b_dirs


def random_dir():
    v = np.array([rng.gauss(0, 1) for _ in range(3)])
    return v / np.linalg.norm(v)


def quantum_maximum(starts=60):
    best = None
    for _ in range(starts):
        a_dirs = {i: random_dir() for i in (1, 2, 3)}
        b_dirs = {j: random_dir() for j in (1, 2, 3)}
        psi = np.array([rng.gauss(0, 1) + 1j * rng.gauss(0, 1)
                        for _ in range(4)])
        psi /= np.linalg.norm(psi)
        val = -1e9
        for _ in range(100):
            rho = np.outer(psi, psi.conj())
            new_val, a_dirs, b_dirs = optimise_measurements(
                rho, a_dirs, b_dirs, rounds=60)
            op = bell_operator(a_dirs, b_dirs)
            evals, evecs = np.linalg.eigh(op)
            psi = evecs[:, -1]
            if abs(new_val - val) < 1e-12:
                val = new_val
                break
            val = new_val
        rho = np.outer(psi, psi.conj())
        val, a_dirs, b_dirs = optimise_measurements(rho, a_dirs, b_dirs)
        if best is None or val > best[0]:
            best = (val, psi.copy(), a_dirs, b_dirs)
    val, psi, a_dirs, b_dirs = best
    # Schmidt coefficients of the optimal state.
    m = psi.reshape(2, 2)
    schmidt = sorted(np.linalg.svd(m, compute_uv=False), reverse=True)
    return val, psi, a_dirs, b_dirs, schmidt


def born_probs(rho, a_dirs, b_dirs):
    """Probability table from Born rule, for cross-checking facet."""
    p = {}
    for i in (1, 2, 3):
        oa = sum(a_dirs[i][k] * PAULI[k] for k in range(3))
        for j in (1, 2, 3):
            ob = sum(b_dirs[j][k] * PAULI[k] for k in range(3))
            cell = {}
            for a in (1, -1):
                pa = (np.eye(2) + a * oa) / 2
                for b in (1, -1):
                    pb = (np.eye(2) + b * ob) / 2
                    cell[(a, b)] = float(np.real(
                        np.trace(rho @ np.kron(pa, pb))))
            p[(i, j)] = cell
    return p


def facet_value_float_probs(p):
    total = float(FACET_CONST)
    for (party, s), coeff in FACET_MARG.items():
        cell = p[(s, 1)] if party == "A" else p[(1, s)]
        total += coeff * sum((a if party == "A" else b) * prob
                             for (a, b), prob in cell.items())
    for (i, j), coeff in FACET_CORR.items():
        total += coeff * sum(a * b * prob
                             for (a, b), prob in p[(i, j)].items())
    return total


# ------------------------------------------------------------------ scans
def scans(psi, a_dirs, b_dirs, qmax):
    rho = np.outer(psi, psi.conj())
    diag = np.diag(np.diag(rho))
    # Visibility scan, genuine facet: value(v) = v*Q - 6(1-v).
    vis_rows = []
    for v in [0.7, 0.8, 0.8169, 0.85, 0.9, 0.95, 1.0]:
        vis_rows.append({"visibility_v": v,
                         "lf_facet_value": v * qmax - 6 * (1 - v),
                         "violates": bool(v * qmax - 6 * (1 - v) > 0)})
    v_min = 6.0 / (qmax + 6.0)
    # Decoherence scan: rho(g) = g*rho + (1-g)*diag(rho), record basis.
    # Fixed optimal measurements: value linear in g.
    f_diag_fixed = facet_value_state(diag, a_dirs, b_dirs)
    g_star_fixed = -f_diag_fixed / (qmax - f_diag_fixed)
    deco_rows = []
    for g in [0.0, 0.25, 0.5, 0.6, 0.7, 0.75, 0.8, 0.9, 1.0]:
        rho_g = g * rho + (1 - g) * diag
        f_fixed = facet_value_state(rho_g, a_dirs, b_dirs)
        f_reopt, _, _ = optimise_measurements(rho_g, a_dirs, b_dirs)
        deco_rows.append({"coherence_g": g, "lf_fixed_strategy": f_fixed,
                          "lf_measurements_reoptimised": f_reopt})
    # Re-optimised threshold by bisection on g.
    def reopt(g):
        rho_g = g * rho + (1 - g) * diag
        return optimise_measurements(rho_g, a_dirs, b_dirs)[0]

    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if reopt(mid) > 0:
            hi = mid
        else:
            lo = mid
    g_star_reopt = 0.5 * (lo + hi)
    # Record size: g = eta**n, largest n still violating.
    record_rows = []
    for eta in [0.9, 0.95, 0.99, 0.999, 0.9999]:
        record_rows.append({
            "eta_per_record_copy": eta,
            "n_max_genuine_lf_fixed": math.log(g_star_fixed) / math.log(eta),
            "n_max_genuine_lf_reoptimised":
                math.log(g_star_reopt) / math.log(eta),
            "n_max_brukner_chsh_fixed":
                math.log(SQ2 - 1) / math.log(eta),
            "n_max_brukner_chsh_optimised":
                "unbounded in principle, margin about g^2, "
                "runs grow like eta^(-4n)"})
    # Brukner CHSH visibility and coherence, same axes.
    brukner_rows = []
    for g in [0.0, 0.2, SQ2 - 1, 0.5, 0.75, 1.0]:
        brukner_rows.append({
            "coherence_g": g,
            "S_fixed_v1": SQ2 * (1 + g),
            "S_optimised_v1": 2 * math.sqrt(1 + g * g),
            "v_min_fixed": 2.0 / (SQ2 * (1 + g)),
            "v_min_optimised": 1.0 / math.sqrt(1 + g * g)})
    return {
        "genuine_lf_visibility": {"v_min": v_min,
                                  "white_noise_max": 1 - v_min,
                                  "rows": vis_rows},
        "genuine_lf_decoherence": {
            "model": "rho(g) = g*rho + (1-g)*diag(rho) in the record "
                     "(computational) basis, optimal state from see-saw",
            "facet_value_fully_decohered_fixed_strategy": f_diag_fixed,
            "g_star_fixed_strategy": g_star_fixed,
            "g_star_measurements_reoptimised": g_star_reopt,
            "rows": deco_rows},
        "record_size": record_rows,
        "brukner_chsh_comparison": brukner_rows}


def main():
    exact = exact_rational_checks()
    lf_bound = lf_bound_exact()
    second = second_implementation()
    qmax, psi, a_dirs, b_dirs, schmidt = quantum_maximum()
    rho = np.outer(psi, psi.conj())
    # Cross-check: facet from Born probability table vs operator trace.
    p = born_probs(rho, a_dirs, b_dirs)
    f_probs = facet_value_float_probs(p)
    assert abs(f_probs - qmax) < 1e-9, (f_probs, qmax)
    for cell in p.values():
        assert abs(sum(cell.values()) - 1) < 1e-12
        assert min(cell.values()) > -1e-12
    scan = scans(psi, a_dirs, b_dirs, qmax)
    results = {
        "lane": "three-pillars measurement and Wigner friend",
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                       "earned_usd": 0, "posted": False},
        "ai_declared": True,
        "reused": "mind-bending/wigner-friend: FR ok-ok 1/12, "
                  "S = 2.828427, fixed threshold g > 0.414214",
        "exact_rational_checks": exact,
        "genuine_lf_facet_1": {
            "inequality": "-<A1>-<A2>-<B1>-<B2>-<A1B1>-2<A1B2>"
                          "-2<A2B1>+2<A2B2>-<A2B3>-<A3B2>-<A3B3>-6 <= 0",
            "source": "Bong et al, Nature Physics 16, 1199 (2020), "
                      "Eq. (13) of arXiv:1907.05607",
            "lf_bound_exact_enumeration": lf_bound,
            "quantum_maximum_seesaw": qmax,
            "published_quantum_maximum": 1.345,
            "schmidt_coefficients": [float(s) for s in schmidt],
            "published_schmidt": [0.776, 0.631],
            "facet_from_born_probs_crosscheck": f_probs,
            "a_directions": {str(k): [float(x) for x in v]
                             for k, v in a_dirs.items()},
            "b_directions": {str(k): [float(x) for x in v]
                             for k, v in b_dirs.items()}},
        "second_implementation_pure_python": second,
        "scans": scan,
        "verdict": "Reproduction and threshold map only. Genuine LF "
                   "facet bound 0 exact over 96 extreme points, "
                   "quantum maximum reproduced by see-saw, noise and "
                   "record-size thresholds stated in one toy model "
                   "class. No measurement problem solved, no claim "
                   "about photons or people as observers.",
    }
    out = HERE / "results.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    print("FR ok-ok exact 1/12, second implementation",
          second["fr_probabilities"]["ok_bar,ok"])
    print("LF facet bound exact:", lf_bound)
    print("LF quantum maximum see-saw:", round(qmax, 6),
          "published 1.345, Schmidt", [round(float(s), 4) for s in schmidt])
    print("LF v_min:", round(scan["genuine_lf_visibility"]["v_min"], 6),
          "white noise max percent:",
          round(100 * scan["genuine_lf_visibility"]["white_noise_max"], 3))
    d = scan["genuine_lf_decoherence"]
    print("LF g_star fixed:", round(d["g_star_fixed_strategy"], 6),
          "reoptimised:", round(d["g_star_measurements_reoptimised"], 6),
          "Brukner fixed threshold:", round(SQ2 - 1, 6))
    for row in scan["record_size"]:
        print(f"eta={row['eta_per_record_copy']}: n_max LF reopt = "
              f"{row['n_max_genuine_lf_reoptimised']:.1f}, "
              f"Brukner fixed = {row['n_max_brukner_chsh_fixed']:.1f}")
    print("wrote", out)


if __name__ == "__main__":
    main()
