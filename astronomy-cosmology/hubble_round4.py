"""Round four Hubble systematics budget table.

Arithmetic only, on the round one and three ladder intercept:
M = -19.252 at H0 = 73.31 from 496 Hubble flow and 77 calibrator
Pantheon+SH0ES rows. For any camp value H, the implied supernova
absolute magnitude on the same intercept is
M(H) = -19.252 + 5 log10(H / 73.31).
Each camp shift is quantified in magnitudes, percent in H0 and
distance, and sigma against Planck and against H0DN where errors
are published. Camp values checked 26 Dec 2026, see report.
No new fit, no tension resolution claim.
"""
import json
import math

M0, H0_REF = -19.252, 73.31
CAMPS = [
    # name, H0, total error or None, note
    ("Planck 2018 CMB LCDM", 67.36, 0.54, "early universe"),
    ("Combined CMB Planck SPT ACT", 67.24, 0.35, "early universe, via H0DN 2026"),
    ("DESI DR2 BBN BAO LCDM", 68.51, 0.58, "early plus BAO, via H0DN 2026"),
    ("CCHP JAGB JWST only", 67.80, 2.17, "Freedman et al 2025"),
    ("CCHP TRGB JWST only", 68.81, math.hypot(1.79, 1.32), "Freedman et al 2025"),
    ("CCHP TRGB HST plus JWST", 70.39, math.hypot(1.22, 1.33, 0.70), "Freedman et al 2025"),
    ("SH0ES 2022 Cepheid", 73.04, 1.04, "Riess et al 2022"),
    ("SH0ES JWST Cepheid", 73.49, 0.93, "Riess et al 2025"),
    ("H0 Distance Network 2026", 73.50, 0.81, "community consensus, A and A 708 A166"),
    ("This lab ladder reproduction", 73.31, 1.38, "diagonal errors, rounds one and three"),
]


def implied_m(h):
    return M0 + 5 * math.log10(h / H0_REF)


def main():
    rows = []
    planck = CAMPS[0]
    h0dn = CAMPS[8]
    for name, h, err, note in CAMPS:
        rows.append({
            "camp": name, "h0": h, "h0_err": round(err, 3),
            "implied_M": round(implied_m(h), 3),
            "delta_mag_vs_cepheid_M": round(implied_m(h) - M0, 3),
            "pct_h0_vs_planck": round(100 * (h / planck[1] - 1), 2),
            "sigma_vs_planck": round(abs(h - planck[1]) / math.hypot(err, planck[2]), 2),
            "sigma_vs_h0dn": round(abs(h - h0dn[1]) / math.hypot(err, h0dn[2]), 2),
            "note": note})
    budget = {
        "calibration_shift_needed_planck_to_shoes_mag":
            round(abs(implied_m(73.04) - implied_m(67.36)), 3),
        "calibration_shift_needed_planck_to_h0dn_mag":
            round(abs(implied_m(73.50) - implied_m(67.36)), 3),
        "distance_shift_pct_planck_to_h0dn":
            round(100 * (73.50 / 67.36 - 1), 2),
        "round3_internal_systematics_h0_units": {
            "survey_jackknife_range": [73.25, 73.48],
            "redshift_cuts_range": [73.17, 73.36],
            "q0_pm_0.25_moves_h0_about": 0.5,
            "bootstrap_sd": 0.60,
            "diagonal_error": 1.38,
            "residual_slopes": "all consistent with zero, no trend hides 0.176 mag"},
        "verdict": "Internal sample systematics measured in round three move H0 by at most about 0.5, an order below the 6.1 gap. The fight is 0.09 to 0.19 mag of absolute calibration between camps, not sample selection inside the ladder."}
    out = {"intercept": {"M": M0, "H0": H0_REF},
           "camps": rows, "budget": budget}
    with open("hubble_round4_results.json", "w") as fh:
        json.dump(out, fh, indent=2)
    for r in rows:
        print(f"{r['camp']:34s} H0 {r['h0']:6.2f} +- {r['h0_err']:.2f}  "
              f"M {r['implied_M']:.3f}  dmag {r['delta_mag_vs_cepheid_M']:+.3f}  "
              f"vsPlanck {r['sigma_vs_planck']:.1f}sig  vsH0DN {r['sigma_vs_h0dn']:.1f}sig")
    print(json.dumps(budget, indent=2))


if __name__ == "__main__":
    main()
