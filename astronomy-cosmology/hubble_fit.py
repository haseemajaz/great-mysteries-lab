"""Hubble constant from the Pantheon+SH0ES distance table.

Data provenance: PantheonPlusSH0ES/DataRelease on GitHub, file
Pantheon+_Data/4_DISTANCES_AND_COVAR/Pantheon+SH0ES.dat, fetched
26 Dec 2026 through the GitHub connector (blob SHA
cce857db0c15e9ce7a0e0ce77452b6ff62af969a). The repository states no
licence, so the raw table is NOT redistributed in this lab repo.
Only derived numbers are published. Pass the local table path as
argv[1] to reproduce.

Method, two routes:
1. Calibrated moduli route: Hubble flow rows 0.023 < zHD < 0.15,
   not calibrators. Fit mu = 5*log10(z*(1+0.775*z)) + a by weighted
   least squares with diagonal errors. The 0.775 coefficient is the
   cosmographic correction for q0 = -0.55. H0 = c / 10**((a-25)/5).
   Note MU_SH0ES already carries the SH0ES calibration, so this
   route reproduces the ladder result, it is not independent.
2. Ladder route: absolute magnitude M from calibrator rows,
   M = weighted mean of (m_b_corr - CEPH_DIST), then the same fit
   on Hubble flow rows with mu = m_b_corr - M. This is the actual
   distance ladder arithmetic.
3. Synthetic systematic check, clearly labelled synthetic: a
   noiseless ladder with input H0 = 67.36 and a calibrator distance
   bias of -0.176 mag recovers H0 near 73. Exact recovery of the
   input value with zero bias is the code check.
"""
import json
import sys

import numpy as np

C_KM_S = 299792.458


def load(path):
    rows = []
    with open(path) as f:
        header = f.readline().split()
        for line in f:
            parts = line.split()
            if len(parts) != len(header):
                continue
            rows.append(dict(zip(header, parts)))
    return rows


def fit_h0(z, mu, mu_err):
    x = 5.0 * np.log10(z * (1.0 + 0.775 * z))
    w = 1.0 / mu_err**2
    a = np.sum(w * (mu - x)) / np.sum(w)
    a_err = np.sqrt(1.0 / np.sum(w))
    resid = mu - x - a
    chi2 = np.sum(w * resid**2)
    h0 = C_KM_S / 10.0 ** ((a - 25.0) / 5.0)
    h0_err = h0 * np.log(10.0) / 5.0 * a_err
    return a, a_err, h0, h0_err, chi2, len(z) - 1


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/PantheonPlusSH0ES.dat"
    rows = load(path)
    z = np.array([float(r["zHD"]) for r in rows])
    mu = np.array([float(r["MU_SH0ES"]) for r in rows])
    mu_err = np.array([float(r["MU_SH0ES_ERR_DIAG"]) for r in rows])
    mb = np.array([float(r["m_b_corr"]) for r in rows])
    mb_err = np.array([float(r["m_b_corr_err_DIAG"]) for r in rows])
    ceph = np.array([float(r["CEPH_DIST"]) for r in rows])
    is_cal = np.array([int(r["IS_CALIBRATOR"]) for r in rows], dtype=bool)

    hf = (z > 0.023) & (z < 0.15) & (~is_cal)
    a, a_err, h0, h0_err, chi2, dof = fit_h0(z[hf], mu[hf], mu_err[hf])

    cal = is_cal & (ceph > 0)
    m_vals = mb[cal] - ceph[cal]
    w = 1.0 / mb_err[cal] ** 2
    M = np.sum(w * m_vals) / np.sum(w)
    M_err = np.sqrt(1.0 / np.sum(w))
    mu_ladder = mb[hf] - M
    a2, a2_err, h0_lad, h0_lad_err, chi2_2, dof_2 = fit_h0(
        z[hf], mu_ladder, mb_err[hf]
    )
    # propagate M uncertainty into H0 ladder error
    h0_lad_err_total = h0_lad * np.log(10.0) / 5.0 * np.sqrt(a2_err**2 + M_err**2)

    # magnitude offset needed to move 73.04 down to 67.36
    delta_mu = 5.0 * np.log10(73.04 / 67.36)

    # synthetic systematic check, labelled synthetic, noiseless
    rng = np.random.default_rng(20261226)
    z_syn = np.sort(rng.uniform(0.023, 0.15, 496))
    h0_in = 67.36
    mu_syn = 5.0 * np.log10(C_KM_S * z_syn * (1.0 + 0.775 * z_syn) / h0_in) + 25.0
    err_syn = np.full_like(z_syn, 0.15)
    _, _, h0_rec0, _, _, _ = fit_h0(z_syn, mu_syn, err_syn)
    # calibrator bias: distances underestimated by delta_mu mag means
    # inferred moduli too small by delta_mu, H0 inflated
    _, _, h0_rec_bias, _, _, _ = fit_h0(z_syn, mu_syn - delta_mu, err_syn)

    out = {
        "data": "Pantheon+SH0ES.dat via GitHub connector, blob SHA cce857db0c15e9ce7a0e0ce77452b6ff62af969a, raw table not redistributed, no licence stated upstream",
        "rows_total": int(len(rows)),
        "calibrator_rows": int(cal.sum()),
        "hubble_flow_rows": int(hf.sum()),
        "z_range_hf": [float(z[hf].min()), float(z[hf].max())],
        "route1_calibrated_moduli": {
            "intercept_a": a, "a_err_diag_only": a_err,
            "H0": h0, "H0_err_diag_only": h0_err,
            "chi2": chi2, "dof": int(dof), "chi2_per_dof": chi2 / dof,
            "note": "MU_SH0ES carries SH0ES calibration, reproduction not independent measurement. Diagonal errors only, full covariance not used, error understated.",
        },
        "route2_ladder": {
            "M": M, "M_err": M_err,
            "H0": h0_lad, "H0_err_with_M": h0_lad_err_total,
            "chi2_per_dof": chi2_2 / dof_2,
        },
        "delta_mu_to_reconcile_73.04_to_67.36_mag": delta_mu,
        "synthetic_check_labelled_synthetic": {
            "H0_input": h0_in,
            "H0_recovered_no_bias": h0_rec0,
            "H0_recovered_with_minus_delta_mu_bias": h0_rec_bias,
            "bias_mag": -delta_mu,
        },
        "literature": {
            "planck_2018": "67.36 +- 0.54",
            "shoes_2022": "73.04 +- 1.04",
            "shoes_2025_jwst": "73.49 +- 0.93",
            "cchp_trgb_2025": "70.39 +- 1.22 stat +- 1.33 sys",
            "h0dn_2026": "73.50 +- 0.81",
        },
    }
    with open("hubble_results.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
