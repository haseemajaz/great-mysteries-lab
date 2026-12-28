"""Wigner friend lane: Frauchiger-Renner exact probabilities and a
local-friendliness style (Brukner CHSH form) inequality scan over
decoherence, white noise and friend record size.

Accounting: solved 0, claims 0, spent $0, earned $0. AI help declared.
Model only. No posting. No novelty claim: theorems are known
(Frauchiger-Renner 2018, Brukner 2018, Bong et al 2020). The dent
attempted here is an exact, checkable noise and record-size threshold
map in one stated model class.

Part A, Frauchiger-Renner circuit.
  Coin sqrt(1/3)|h> + sqrt(2/3)|t>. Friend Fbar: h -> spin down,
  t -> spin (|down>+|up>)/sqrt(2). Friend F measures spin in z.
  Unitary lab state: |Psi> = (|H,D> + |T,D> + |T,U>)/sqrt(3).
  Superobservers measure ok/fail bases
    |ok_bar> = (|H>-|T>)/sqrt(2), |fail_bar> = (|H>+|T>)/sqrt(2)
    |ok>     = (|D>-|U>)/sqrt(2), |fail>     = (|D>+|U>)/sqrt(2)
  Exact ideal probabilities: ok-ok 1/12, ok-fail 1/12,
  fail-ok 1/12, fail-fail 3/4.
  Dephasing model: rho(g) = g|Psi><Psi| + (1-g) diag mixture of the
  three lab terms, g in [0,1] the surviving lab coherence.
  Then p(ok,ok) = 1/4 - g/6, so interference suppresses ok-ok
  below the fully decohered value 1/4. Ok-ok alone is no witness.

Part B, extended Wigner friend, two labs.
  Lab record states |0>,|1> per side, state |Phi+> = (|00>+|11>)/sqrt(2)
  (friends have measured halves of an entangled pair, records included).
  Alice setting A1 = Z (ask the friend, read the record),
  A2 = X (interference on the whole lab). Bob settings B1, B2 in the
  x-z plane. Inequality, Brukner observer-independent-facts CHSH form:
    S = E(A1,B1) + E(A1,B2) + E(A2,B1) - E(A2,B2) <= 2
  under absolute friend outcomes plus locality plus free choice of
  settings, in the form tested by Proietti et al 2019. Note plainly:
  this is the CHSH form, not a genuine Bong et al LF facet, whose
  assumptions are weaker and whose polytope strictly contains the
  Bell polytope. Reproducing a genuine facet is the next criterion.
  Noise model: rho(v,g) = v * rho_dephased(g) + (1-v) I/4, where
  rho_dephased(g) has off-diagonal |00><11| scaled by g, and v is
  white-noise visibility. Record size: g = eta**n, eta the coherence
  retained per record copy, n record copies that must stay coherent
  and be controlled by the superobserver. Toy model, stated as such.
  Fixed 45 degree Bob settings: S = v*sqrt(2)*(1+g).
  Bob settings optimised at each g (A1=Z, A2=X kept):
    S_max = 2*v*sqrt(1+g**2).
  Hence fixed settings need g > sqrt(2)-1 at v=1, while optimised
  settings violate for any g > 0 at v=1, with margin about g**2,
  so the run count for a fixed significance grows like g**-4,
  exponential in record size n when g = eta**n.
"""
import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SQ2 = math.sqrt(2.0)


def fr_exact():
    # Basis order for each lab: first lab (H,T), second lab (D,U).
    # |Psi> coefficients in (H,D),(H,U),(T,D),(T,U).
    psi = np.array([1, 0, 1, 1], dtype=float) / math.sqrt(3.0)
    ok_bar = np.array([1, -1]) / SQ2
    fail_bar = np.array([1, 1]) / SQ2
    ok = np.array([1, -1]) / SQ2
    fail = np.array([1, 1]) / SQ2
    probs = {}
    for name_a, va in [("ok_bar", ok_bar), ("fail_bar", fail_bar)]:
        for name_b, vb in [("ok", ok), ("fail", fail)]:
            amp = float(np.kron(va, vb) @ psi)
            probs[f"{name_a},{name_b}"] = {"amplitude": amp, "p": amp * amp}
    exact = {"ok_bar,ok": Fraction(1, 12), "ok_bar,fail": Fraction(1, 12),
             "fail_bar,ok": Fraction(1, 12), "fail_bar,fail": Fraction(3, 4)}
    for k, frac in exact.items():
        probs[k]["p_exact_fraction"] = f"{frac.numerator}/{frac.denominator}"
        assert abs(probs[k]["p"] - float(frac)) < 1e-12, k
    assert abs(sum(v["p"] for v in probs.values()) - 1.0) < 1e-12
    # Dephased scan, analytic formula checked against density matrix.
    rows = []
    for g in [0.0, 0.25, 0.5, 0.75, 1.0]:
        rho = g * np.outer(psi, psi) + (1 - g) * np.diag(psi ** 2)
        assert abs(np.trace(rho) - 1) < 1e-12
        assert np.min(np.linalg.eigvalsh(rho)) > -1e-12
        p_okok = float(np.kron(ok_bar, ok) @ rho @ np.kron(ok_bar, ok))
        p_ff = float(np.kron(fail_bar, fail) @ rho @ np.kron(fail_bar, fail))
        assert abs(p_okok - (0.25 - g / 6.0)) < 1e-12
        assert abs(p_ff - (0.25 + g / 2.0)) < 1e-12
        rows.append({"coherence_g": g, "p_ok_ok": p_okok, "p_fail_fail": p_ff,
                     "p_ok_bar_marginal": 0.5 - g / 3.0,
                     "p_ok_given_ok_bar": 0.5})
    return {"state": "(|H,D>+|T,D>+|T,U>)/sqrt(3)",
            "ideal_probabilities": probs, "dephasing_scan": rows,
            "note": "p(ok,ok)=1/4-g/6; decoherence raises ok-ok, "
                    "so ok-ok alone does not witness coherence."}


def rho_labs(v, g):
    rho = np.zeros((4, 4))
    rho[0, 0] = rho[3, 3] = 0.5
    rho[0, 3] = rho[3, 0] = 0.5 * g
    return v * rho + (1 - v) * np.eye(4) / 4.0


def obs(theta):
    # Unit vector in x-z plane, theta from z axis. Returns 2x2 observable.
    return np.array([[math.cos(theta), math.sin(theta)],
                     [math.sin(theta), -math.cos(theta)]])


def correlator(rho, ta, tb):
    return float(np.trace(rho @ np.kron(obs(ta), obs(tb))))


def s_value(v, g, optimised):
    rho = rho_labs(v, g)
    a1, a2 = 0.0, math.pi / 2  # Z ask friend, X interference
    if optimised:
        # B1 along (g,1) in (x,z), B2 along (-g,1); theta from z axis.
        b1 = math.atan2(g, 1.0)
        b2 = math.atan2(-g, 1.0)
    else:
        b1, b2 = math.pi / 4, -math.pi / 4
    e = [[correlator(rho, a, b) for b in (b1, b2)] for a in (a1, a2)]
    s = e[0][0] + e[0][1] + e[1][0] - e[1][1]
    return s, e, (b1, b2)


def bisect_threshold(fn, lo, hi, target=2.0):
    # fn increasing, fn(lo) < target < fn(hi)
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if fn(mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def lf_scan():
    checks = []
    s_ideal, e_ideal, _ = s_value(1.0, 1.0, optimised=False)
    assert abs(s_ideal - 2 * SQ2) < 1e-12
    checks.append("ideal S = 2*sqrt(2) at fixed and optimised settings")
    for v, g in [(1, 0), (1, 0.3), (0.9, 0.7), (0.5, 1), (1, 1)]:
        rho = rho_labs(v, g)
        assert abs(np.trace(rho) - 1) < 1e-12
        assert np.min(np.linalg.eigvalsh(rho)) > -1e-12
        sf, _, _ = s_value(v, g, optimised=False)
        so, _, _ = s_value(v, g, optimised=True)
        assert abs(sf - v * SQ2 * (1 + g)) < 1e-12, (v, g, sf)
        assert abs(so - 2 * v * math.sqrt(1 + g * g)) < 1e-12, (v, g, so)
    checks.append("numeric S matches v*sqrt(2)*(1+g) fixed and "
                  "2*v*sqrt(1+g^2) optimised on test grid; rho PSD, trace 1")
    # No-signalling: marginals zero, p(a,b) = (1 + a*b*E)/4.
    rho = rho_labs(0.9, 0.6)
    for ta in (0.0, math.pi / 2):
        assert abs(float(np.trace(rho @ np.kron(obs(ta), np.eye(2))))) < 1e-12
    checks.append("single-side marginals zero, no signalling in model")

    g_fixed = bisect_threshold(lambda g: s_value(1.0, g, False)[0], 0.0, 1.0)
    assert abs(g_fixed - (SQ2 - 1)) < 1e-9
    v_white = bisect_threshold(lambda v: s_value(v, 1.0, True)[0], 0.0, 1.0)
    assert abs(v_white - 1 / SQ2) < 1e-9

    gamma_rows = []
    for g in [0.0, 0.1, 0.2, SQ2 - 1, 0.5, 0.75, 1.0]:
        sf, _, _ = s_value(1.0, g, False)
        so, _, b_angles = s_value(1.0, g, True)
        margin = so - 2.0
        # Conservative run count: sigma_S <= 4/sqrt(N_total), 5 sigma.
        n_runs = None if margin <= 0 else math.ceil((20.0 / margin) ** 2)
        gamma_rows.append({
            "coherence_g": g, "S_fixed_45deg": sf, "S_optimised": so,
            "bob_angle_deg_optimised": math.degrees(b_angles[0]),
            "margin_optimised": margin,
            "runs_for_5sigma_conservative": n_runs})

    record_rows = []
    for eta in [0.9, 0.95, 0.99, 0.999, 0.9999]:
        n_max_fixed = math.log(SQ2 - 1) / math.log(eta)
        row = {"eta_per_record_copy": eta,
               "n_max_fixed_settings": n_max_fixed}
        for n in [1, 10, 100, 1000]:
            g = eta ** n
            so, _, _ = s_value(1.0, g, True)
            margin = so - 2.0
            row[f"n={n}"] = {
                "g": g, "S_optimised": so, "margin": margin,
                "runs_for_5sigma_conservative":
                    None if margin <= 0 else math.ceil((20.0 / margin) ** 2)}
        record_rows.append(row)

    noise_rows = []
    for g in [0.2, 0.4142135623730951, 0.6, 0.8, 1.0]:
        noise_rows.append({
            "coherence_g": g,
            "v_min_fixed": 2.0 / (SQ2 * (1 + g)),
            "v_min_optimised": 1.0 / math.sqrt(1 + g * g),
            "white_noise_max_optimised": 1.0 - 1.0 / math.sqrt(1 + g * g)})

    # Exact ideal joint probabilities, fixed settings: p=(1+ab E)/4.
    ideal_probs = {}
    labels = [("A1_ask", "B1"), ("A1_ask", "B2"),
              ("A2_interfere", "B1"), ("A2_interfere", "B2")]
    flat_e = [e_ideal[0][0], e_ideal[0][1], e_ideal[1][0], e_ideal[1][1]]
    for (la, lb), e in zip(labels, flat_e):
        ideal_probs[f"{la},{lb}"] = {
            "E": e, "p_same": (1 + e) / 4, "p_different": (1 - e) / 4}

    return {
        "inequality": "S=E(A1,B1)+E(A1,B2)+E(A2,B1)-E(A2,B2) <= 2, "
                      "A1=Z ask friend, A2=X interference, Brukner "
                      "CHSH form, not a genuine Bong LF facet",
        "ideal_S": s_ideal, "ideal_joint_probabilities": ideal_probs,
        "thresholds": {
            "g_min_fixed_settings_v1": g_fixed,
            "g_min_fixed_exact": "sqrt(2)-1 = 0.41421356",
            "g_min_optimised_settings_v1": 0.0,
            "g_min_optimised_note": "any g>0 violates at v=1, margin "
                                    "2*(sqrt(1+g^2)-1) about g^2",
            "v_min_white_noise_g1": v_white,
            "white_noise_max_g1": 1 - 1 / SQ2},
        "gamma_scan_v1": gamma_rows,
        "record_size_scan": record_rows,
        "white_noise_thresholds": noise_rows,
        "checks": checks}


def main():
    results = {
        "lane": "mind-bending 15 Wigner friend (IDEAS.md item 4)",
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                       "earned_usd": 0, "posted": False},
        "ai_declared": True,
        "frauchiger_renner": fr_exact(),
        "local_friendliness_style_scan": lf_scan(),
        "falsifier": "Inequality never violated in this model class. "
                     "Not triggered: ideal S=2.828>2. Violation is lost "
                     "past the stated noise thresholds, which is the "
                     "quantitative content, not a refutation of the "
                     "theorems.",
        "verdict": "Reproduction plus exact threshold map in a stated "
                   "toy noise model. No paradox solved, no novelty "
                   "claimed, no observer claim about photons or people.",
        "next_criterion": "Reproduce one genuine Bong et al LF facet "
                          "from its published coefficients with LP "
                          "vertex enumeration of the LF polytope, then "
                          "repeat the eta**n record-size scan on that "
                          "facet. Pre-fixed pass: facet bound and "
                          "quantum maximum match published values to "
                          "1e-6 before any threshold is quoted. "
                          "Failure published either way.",
    }
    out = HERE / "results.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    fr = results["frauchiger_renner"]["ideal_probabilities"]
    lf = results["local_friendliness_style_scan"]
    print("FR p(ok_bar,ok) =", fr["ok_bar,ok"]["p"], "(exact 1/12)")
    print("FR p(fail_bar,fail) =", fr["fail_bar,fail"]["p"], "(exact 3/4)")
    print("Ideal S =", lf["ideal_S"], " bound 2")
    print("g threshold fixed settings =", lf["thresholds"]["g_min_fixed_settings_v1"])
    print("white noise max at g=1 =", lf["thresholds"]["white_noise_max_g1"])
    for row in lf["record_size_scan"]:
        print(f"eta={row['eta_per_record_copy']}: n_max fixed = "
              f"{row['n_max_fixed_settings']:.1f}, "
              f"n=100 margin = {row['n=100']['margin']:.3e}, "
              f"runs5sigma = {row['n=100']['runs_for_5sigma_conservative']}")
    print("wrote", out)


if __name__ == "__main__":
    main()
