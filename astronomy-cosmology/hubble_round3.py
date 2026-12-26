"""Hubble constant round three: fuller error treatment.

Data: Pantheon+SH0ES.dat, PantheonPlusSH0ES/DataRelease on GitHub,
blob SHA cce857db0c15e9ce7a0e0ce77452b6ff62af969a, fetched 26 Dec 2026
through the GitHub connector. No licence stated upstream, raw table
not redistributed. Pass local path as argv[1].

Full covariance file Pantheon+SH0ES_STAT+SYS.cov is 33,284,960 bytes
in the same folder, too large for the connector route used here, so
this round attacks the error budget other ways, all stated plainly:
bootstrap over Hubble flow rows and calibrators, jackknife by survey,
redshift cuts, q0 sensitivity, intrinsic scatter needed for chi2 per
dof 1, residual slope audit, and the absolute magnitude each camp
implies on the same Hubble flow intercept (TRGB route arithmetic).
"""
import json
import sys

import numpy as np

C = 299792.458


def load(path):
    rows = []
    with open(path) as f:
        header = f.readline().split()
        for line in f:
            p = line.split()
            if len(p) == len(header):
                rows.append(dict(zip(header, p)))
    return rows


def fit(z, mu, err, q0=-0.55):
    # mu = 5 log10(c z (1 + (1-q0)/2 z) / H0) + 25, intercept form
    coef = (1.0 - q0) / 2.0
    x = 5.0 * np.log10(z * (1.0 + coef * z))
    w = 1.0 / err**2
    a = np.sum(w * (mu - x)) / np.sum(w)
    a_err = np.sqrt(1.0 / np.sum(w))
    resid = mu - x - a
    chi2 = float(np.sum(w * resid**2))
    h0 = C / 10.0 ** ((a - 25.0) / 5.0)
    return a, a_err, h0, chi2, resid


def h0_err(h0, a_err):
    return h0 * np.log(10.0) / 5.0 * a_err


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/PantheonPlusSH0ES.dat"
    rows = load(path)
    z = np.array([float(r["zHD"]) for r in rows])
    mb = np.array([float(r["m_b_corr"]) for r in rows])
    mb_err = np.array([float(r["m_b_corr_err_DIAG"]) for r in rows])
    ceph = np.array([float(r["CEPH_DIST"]) for r in rows])
    is_cal = np.array([int(r["IS_CALIBRATOR"]) for r in rows], dtype=bool)
    survey = np.array([int(r["IDSURVEY"]) for r in rows])
    host_mass = np.array([float(r["HOST_LOGMASS"]) for r in rows])

    cal = is_cal & (ceph > 0)
    m_vals = mb[cal] - ceph[cal]
    w = 1.0 / mb_err[cal] ** 2
    M = float(np.sum(w * m_vals) / np.sum(w))
    M_err = float(np.sqrt(1.0 / np.sum(w)))
    # calibrator scatter check
    cal_chi2 = float(np.sum(w * (m_vals - M) ** 2))
    cal_dof = int(cal.sum()) - 1

    hf = (z > 0.023) & (z < 0.15) & (~is_cal)
    a, a_err, h0, chi2, resid = fit(z[hf], mb[hf] - M, mb_err[hf])
    dof = int(hf.sum()) - 1
    base = {"n_hf": int(hf.sum()), "n_cal": int(cal.sum()),
            "M_ceph": M, "M_err_diag": M_err,
            "cal_chi2_per_dof": cal_chi2 / cal_dof,
            "H0": float(h0), "H0_err_diag_with_M": float(h0_err(h0, np.sqrt(a_err**2 + M_err**2))),
            "chi2_per_dof": chi2 / dof}

    # bootstrap rows, calibrators and Hubble flow together
    rng = np.random.default_rng(20261226)
    idx_cal = np.where(cal)[0]
    idx_hf = np.where(hf)[0]
    boots = []
    for _ in range(2000):
        bc = rng.choice(idx_cal, len(idx_cal), replace=True)
        bh = rng.choice(idx_hf, len(idx_hf), replace=True)
        wb = 1.0 / mb_err[bc] ** 2
        Mb = np.sum(wb * (mb[bc] - ceph[bc])) / np.sum(wb)
        _, _, hb, _, _ = fit(z[bh], mb[bh] - Mb, mb_err[bh])
        boots.append(hb)
    boots = np.array(boots)
    boot = {"n": 2000, "mean": float(boots.mean()), "sd": float(boots.std(ddof=1)),
            "p16": float(np.percentile(boots, 16)), "p84": float(np.percentile(boots, 84))}

    # jackknife by survey on Hubble flow
    surveys = sorted(set(survey[hf].tolist()))
    jack = {}
    for s in surveys:
        keep = hf & (survey != s)
        if keep.sum() < 50:
            continue
        _, _, hj, _, _ = fit(z[keep], mb[keep] - M, mb_err[keep])
        jack[str(s)] = {"n_removed": int((hf & (survey == s)).sum()), "H0_without": float(hj)}
    jack_vals = [v["H0_without"] for v in jack.values()]

    # redshift cuts and q0 sensitivity
    cuts = {}
    for zlo, zhi in [(0.01, 0.15), (0.023, 0.10), (0.023, 0.15), (0.05, 0.15), (0.023, 0.5), (0.023, 2.3)]:
        sel = (z > zlo) & (z < zhi) & (~is_cal)
        _, ae, hc, cc, _ = fit(z[sel], mb[sel] - M, mb_err[sel])
        cuts[f"{zlo}-{zhi}"] = {"n": int(sel.sum()), "H0": float(hc),
                                "err_diag_with_M": float(h0_err(hc, np.sqrt(ae**2 + M_err**2))),
                                "chi2_per_dof": cc / (int(sel.sum()) - 1)}
    q0s = {}
    for q0 in [-0.8, -0.55, -0.3, 0.0]:
        _, _, hq, _, _ = fit(z[hf], mb[hf] - M, mb_err[hf], q0=q0)
        q0s[str(q0)] = float(hq)

    # intrinsic scatter to force chi2/dof 1 on Hubble flow
    lo, hi = 0.0, 0.5
    for _ in range(60):
        mid = (lo + hi) / 2
        _, _, _, c_mid, _ = fit(z[hf], mb[hf] - M, np.sqrt(mb_err[hf] ** 2 + mid**2))
        if c_mid / dof > 1.0:
            lo = mid
        else:
            hi = mid
    sigma_int = (lo + hi) / 2

    # residual slope audit: weighted slope of resid vs log10 z, mb, host mass
    def slope(xv, yv, ev):
        wv = 1.0 / ev**2
        xm = np.sum(wv * xv) / np.sum(wv)
        ym = np.sum(wv * yv) / np.sum(wv)
        s = np.sum(wv * (xv - xm) * (yv - ym)) / np.sum(wv * (xv - xm) ** 2)
        s_err = np.sqrt(1.0 / np.sum(wv * (xv - xm) ** 2))
        return float(s), float(s_err)

    hm = host_mass[hf]
    ok = hm > 0
    slopes = {
        "resid_vs_log10z_mag_per_dex": slope(np.log10(z[hf]), resid, mb_err[hf]),
        "resid_vs_mb_mag_per_mag": slope(mb[hf], resid, mb_err[hf]),
        "resid_vs_host_logmass": slope(hm[ok], resid[ok], mb_err[hf][ok]),
        "n_host_mass_ok": int(ok.sum()),
    }

    # TRGB route arithmetic: M each camp implies on same HF intercept.
    # mb intercept a_mb = 5 log10(c/H0) + 25 + M
    # so M = a_mb - 5 log10(c/H0) - 25
    a_mb, _, _, _, _ = fit(z[hf], mb[hf], mb_err[hf])
    camps = {"planck_2018_67.36": 67.36, "cchp_trgb_jwst_only_68.81": 68.81,
             "cchp_trgb_2025_70.39": 70.39, "shoes_2022_73.04": 73.04,
             "h0dn_2026_73.50": 73.50}
    implied = {}
    for name, hv in camps.items():
        M_imp = a_mb - 5.0 * np.log10(C / hv) - 25.0
        implied[name] = {"H0": hv, "M_implied": float(M_imp),
                         "delta_M_vs_ceph": float(M_imp - M)}
    # tension in sigma, our bootstrap sd vs Planck error, diagonal caveat
    tension = float(abs(h0 - 67.36) / np.sqrt(boot["sd"] ** 2 + 0.54**2))

    out = {"data": "Pantheon+SH0ES.dat via GitHub connector blob cce857db, raw not redistributed, no licence upstream. Full covariance 33,284,960 bytes too large for connector route, not used.",
           "base_ladder": base, "bootstrap": boot,
           "jackknife_by_survey": jack,
           "jackknife_H0_range": [float(min(jack_vals)), float(max(jack_vals))],
           "redshift_cuts": cuts, "q0_sensitivity_H0": q0s,
           "sigma_int_mag_for_chi2dof1": float(sigma_int),
           "residual_slopes": slopes, "implied_M_by_camp": implied,
           "tension_sigma_bootstrap_vs_planck": tension,
           "note": "Reproduction of ladder arithmetic with fuller error checks. Not independent, calibration inherited. Diagonal errors throughout."}
    with open("hubble_round3_results.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
