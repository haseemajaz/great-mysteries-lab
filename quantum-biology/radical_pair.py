"""Radical-pair singlet yield toy model. Great Mysteries Lab, quantum biology lane.

AI assistance declared: Muse (Meta AI) wrote this code under the direction of
Muhammad Haseem Ajaz. Solved 0, claims 0, spent $0, earned $0. Nothing posted.

Model (dimensionless, hbar = 1, all rates in units of A_par):
  Two electron spins S1, S2 and one nuclear spin I = 1/2 coupled only to S1.
  H = omega_B * n.(S1 + S2) + S1 . A . I,   A = diag(A_perp, A_perp, A_par),
  n = field direction at angle theta from the molecular z axis (xz plane).
  Initial state: electron singlet, nucleus maximally mixed.
  Recombination: Haberkorn form with k_S = k_T = k, so the decay term is
  simply -k*rho and Phi_S + Phi_T = 1 exactly.
  Singlet yield Phi_S = k * integral_0^inf Tr(P_S rho(t)) dt, computed exactly
  (no time stepping) from the Liouvillian resolvent: Phi_S = k*Tr(P_S (-L)^-1 rho0),
  L rho = -i[H, rho] - k rho (+ optional dephasing for the control model).

This is a toy model. It makes no claim about any organism, protein, or
biological compass. B/A_par = 0.05 is labelled Earth-like only in the sense
that it matches the ratio if A_par corresponded to a 1 mT hyperfine scale and
the field were 0.05 mT; that correspondence is illustrative, not measured.

Analytic limits checked in code:
  1. A = 0, any B, theta: singlet is a Zeeman eigenstate, Phi_S = 1.
  2. B = 0: Phi_S independent of theta (no field direction exists).
  3. B = 0, isotropic A_perp = A_par = A: Phi_S = 5/8 + (3/8) k^2/(k^2 + A^2).
     (S1.I eigenvalues A/4 and -3A/4 give one beat frequency A; the singlet
     probability is 5/8 + (3/8) cos(A t), and k*int exp(-kt) cos(At) dt
     = k^2/(k^2 + A^2).)
  4. Isotropic A, any B: rotational symmetry, Phi_S independent of theta.
     Anisotropy is therefore necessary for any angle signal in this toy.
  5. Strong field B >> A: only S-T0 mixing survives (secular approximation).
     With a = A n, |a|^2 = A_perp^2 sin^2(theta) + A_par^2 cos^2(theta),
     Phi_S -> (1/2) [1 + k^2 / (k^2 + |a|^2/4)].
  6. k -> 0: Phi_S -> Tr(P_S rho_bar), rho_bar = rho0 dephased in the energy
     eigenbasis (degenerate blocks kept). Independent code path.
  7. Maximally mixed electrons: Phi_S = 1/4 for any B, theta.
  8. Phi_S + Phi_T = 1; 0 <= Phi_S <= 1; Phi_S(theta) = Phi_S(180 - theta).

No-coherence control: identical H, k, initial state, plus Lindblad dephasing
in the singlet/triplet basis at rate gamma (projectors P_S, P_T+, P_T0, P_T-,
each tensored with nuclear identity). This removes S-T coherence and nothing
else. It is a control for the role of coherence in the toy, not a classical
model of any biological system. Note it also shifts the mean yield toward 1
(quantum Zeno suppression of mixing), so contrast, not mean, is the comparison.
"""
import json
import os

import numpy as np

SX = np.array([[0, 0.5], [0.5, 0]], complex)
SY = np.array([[0, -0.5j], [0.5j, 0]], complex)
SZ = np.diag([0.5, -0.5]).astype(complex)
I2 = np.eye(2, dtype=complex)
I8 = np.eye(8, dtype=complex)
SPIN = (SX, SY, SZ)
S1 = [np.kron(np.kron(s, I2), I2) for s in SPIN]
S2 = [np.kron(np.kron(I2, s), I2) for s in SPIN]
NUC = [np.kron(np.kron(I2, I2), s) for s in SPIN]

_singlet = np.array([0, 1, -1, 0], complex) / np.sqrt(2)
P_S = np.kron(np.outer(_singlet, _singlet.conj()), I2)
P_T = I8 - P_S
RHO0 = P_S / 2.0  # electron singlet x maximally mixed nucleus, trace 1
_TRIPLET_VECS = ([1, 0, 0, 0], np.array([0, 1, 1, 0]) / np.sqrt(2), [0, 0, 0, 1])
DEPHASE_PROJECTORS = [P_S] + [
    np.kron(np.outer(np.array(v, complex), np.array(v, complex).conj()), I2)
    for v in _TRIPLET_VECS
]

A_PAR, A_PERP, K = 1.0, 0.2, 0.1  # toy parameters, dimensionless


def hamiltonian(B, theta_deg, a_par=A_PAR, a_perp=A_PERP):
    th = np.deg2rad(theta_deg)
    n = np.array([np.sin(th), 0.0, np.cos(th)])
    H = sum(B * n[i] * (S1[i] + S2[i]) for i in range(3))
    A = np.diag([a_perp, a_perp, a_par])
    for i in range(3):
        for j in range(3):
            H = H + A[i, j] * (S1[i] @ NUC[j])
    return H


def yield_singlet(B, theta_deg, a_par=A_PAR, a_perp=A_PERP, k=K,
                  gamma_phi=0.0, rho0=RHO0, projector=P_S):
    H = hamiltonian(B, theta_deg, a_par, a_perp)
    # Column-stacking vec: vec(H rho - rho H) = (I kron H - H^T kron I) vec(rho)
    L = -1j * (np.kron(I8, H) - np.kron(H.T, I8)) - k * np.eye(64)
    if gamma_phi > 0:
        for P in DEPHASE_PROJECTORS:
            L = L + gamma_phi * np.kron(P.T, P)
        L = L - gamma_phi * np.eye(64)
    x = np.linalg.solve(-L, rho0.reshape(-1, order="F"))
    rho_int = x.reshape((8, 8), order="F")
    return float(np.real(k * np.trace(projector @ rho_int)))


def strong_field_limit(theta_deg, a_par=A_PAR, a_perp=A_PERP, k=K):
    th = np.deg2rad(theta_deg)
    a2 = a_perp**2 * np.sin(th) ** 2 + a_par**2 * np.cos(th) ** 2
    return 0.5 * (1.0 + k**2 / (k**2 + a2 / 4.0))


def zero_k_limit(B, theta_deg):
    """Phi_S as k -> 0 via eigenbasis dephasing. Independent of the resolvent."""
    H = hamiltonian(B, theta_deg)
    evals, evecs = np.linalg.eigh(H)
    rho_bar = np.zeros((8, 8), complex)
    used = np.zeros(8, bool)
    for i in range(8):
        if used[i]:
            continue
        block = [j for j in range(8) if abs(evals[j] - evals[i]) < 1e-10]
        used[block] = True
        P = evecs[:, block] @ evecs[:, block].conj().T
        rho_bar += P @ RHO0 @ P
    return float(np.real(np.trace(P_S @ rho_bar)))


def main():
    checks = {}

    # 1. No hyperfine: Phi_S = 1 exactly.
    checks["no_hyperfine_max_err"] = max(
        abs(yield_singlet(B, t, a_par=0.0, a_perp=0.0) - 1.0)
        for B in (0.0, 0.05, 1.0, 10.0) for t in (0, 37, 90))
    # 2. Zero field: theta invariance.
    vals = [yield_singlet(0.0, t) for t in range(0, 91, 15)]
    checks["zero_field_theta_spread"] = max(vals) - min(vals)
    checks["zero_field_yield"] = vals[0]
    # 3. Zero field, isotropic: closed form.
    checks["zero_field_isotropic_max_err"] = max(
        abs(yield_singlet(0.0, 0, a_par=1.0, a_perp=1.0, k=k)
            - (5 / 8 + 3 / 8 * k**2 / (k**2 + 1.0)))
        for k in (3.0, 1.0, 0.3, 0.1, 0.03, 0.01))
    # 4. Isotropic, any B: no angle signal.
    checks["isotropic_theta_spread_max"] = max(
        max(yield_singlet(B, t, a_par=1.0, a_perp=1.0) for t in (0, 45, 90))
        - min(yield_singlet(B, t, a_par=1.0, a_perp=1.0) for t in (0, 45, 90))
        for B in (0.05, 0.5, 1.0, 5.0))
    # 5. Strong field analytic limit, convergence in B.
    checks["strong_field_max_err"] = {
        str(B): max(abs(yield_singlet(B, t) - strong_field_limit(t))
                    for t in range(0, 91, 15))
        for B in (10.0, 50.0, 100.0)}
    # 6. k -> 0 eigenbasis limit vs resolvent at small k.
    lim = zero_k_limit(0.05, 0)
    checks["zero_k_limit_B0.05_theta0"] = lim
    checks["zero_k_abs_diff"] = {
        str(k): abs(yield_singlet(0.05, 0, k=k) - lim) for k in (1e-3, 1e-4)}
    # 7. Maximally mixed electrons: 1/4.
    checks["mixed_initial_max_err"] = max(
        abs(yield_singlet(B, t, rho0=I8 / 8.0) - 0.25)
        for B in (0.0, 0.05, 1.0) for t in (0, 90))
    # 8. Sum rule, bounds, theta symmetry.
    checks["sum_rule_max_err"] = max(
        abs(yield_singlet(B, t) + yield_singlet(B, t, projector=P_T) - 1.0)
        for B in (0.0, 0.05, 1.0) for t in (0, 45, 90))
    checks["theta_symmetry_max_err"] = max(
        abs(yield_singlet(B, t) - yield_singlet(B, 180 - t))
        for B in (0.05, 1.0) for t in (15, 30, 60))

    thetas = list(range(0, 91, 15))
    scan_B = [0.0, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0]
    grid = {str(B): [yield_singlet(B, t) for t in thetas] for B in scan_B}
    all_vals = [v for row in grid.values() for v in row]
    checks["grid_min"], checks["grid_max"] = min(all_vals), max(all_vals)

    def contrast(B, **kw):
        return yield_singlet(B, 0, **kw) - yield_singlet(B, 90, **kw)

    control = {}
    for gamma in (0.0, 0.1, 1.0, 10.0, 100.0):
        control[str(gamma)] = {
            "B0.05_yield_theta0": yield_singlet(0.05, 0, gamma_phi=gamma),
            "B0.05_yield_theta90": yield_singlet(0.05, 90, gamma_phi=gamma),
            "B0.05_contrast": contrast(0.05, gamma_phi=gamma),
            "B1_contrast": contrast(1.0, gamma_phi=gamma),
        }

    sensitivity = {
        "contrast_B0.05_vs_k": {str(k): contrast(0.05, k=k)
                                for k in (0.01, 0.03, 0.1, 0.3, 1.0, 3.0)},
        "contrast_B0.05_vs_a_perp": {str(a): contrast(0.05, a_perp=a)
                                     for a in (0.0, 0.2, 0.5, 0.8, 1.0)},
    }

    results = {
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0, "earned_usd": 0,
                       "posted": False, "ai_declared": True},
        "model": {"a_par": A_PAR, "a_perp": A_PERP, "k": K,
                  "units": "dimensionless, hbar=1, rates in units of a_par",
                  "initial_state": "electron singlet x maximally mixed nucleus",
                  "recombination": "k_S = k_T = k"},
        "thetas_deg": thetas,
        "yield_grid_by_B": grid,
        "contrast_theta0_minus_theta90": {str(B): contrast(B) for B in scan_B},
        "exact_checks": checks,
        "no_coherence_control_by_gamma": control,
        "sensitivity": sensitivity,
        "strong_field_analytic": {str(t): strong_field_limit(t) for t in thetas},
    }

    # Assertions: exact checks must hold at numerical precision.
    assert checks["no_hyperfine_max_err"] < 1e-12
    assert checks["zero_field_theta_spread"] < 1e-12
    assert checks["zero_field_isotropic_max_err"] < 1e-12
    assert checks["isotropic_theta_spread_max"] < 1e-12
    assert checks["mixed_initial_max_err"] < 1e-12
    assert checks["sum_rule_max_err"] < 1e-12
    assert checks["theta_symmetry_max_err"] < 1e-12
    sf = checks["strong_field_max_err"]
    assert sf["100.0"] < sf["50.0"] < sf["10.0"] and sf["100.0"] < 5e-5
    zk = checks["zero_k_abs_diff"]
    assert zk["0.0001"] < zk["0.001"] < 2e-3
    assert 0.0 <= checks["grid_min"] and checks["grid_max"] <= 1.0
    # Control: strong dephasing collapses the angle contrast.
    assert abs(control["100.0"]["B0.05_contrast"]) < 1e-4
    assert abs(control["0.0"]["B0.05_contrast"]) > 0.02

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps({"exact_checks": checks,
                      "contrast_B0.05": results["contrast_theta0_minus_theta90"]["0.05"],
                      "contrast_B1": results["contrast_theta0_minus_theta90"]["1.0"],
                      "control_gamma10_contrast_B0.05": control["10.0"]["B0.05_contrast"]},
                     indent=2))
    print("All assertions passed. Wrote", out)


if __name__ == "__main__":
    main()
