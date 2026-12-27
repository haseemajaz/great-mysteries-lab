"""Round five TRGB calibrator arithmetic.

No primary CCHP tables are available through the routes here, so
this is arithmetic on published values checked 27 Dec 2026, not a
refit. Sign convention, derived in the report: if the adopted TRGB
absolute magnitude increases by delta (fainter tip), host distance
moduli fall by delta, calibrated supernova absolute magnitudes rise
by delta, and H0 scales by 10^(delta/5). Required zero-point shift
from a current H0 to a target H0 is delta = 5 log10(target/current).

Published inputs:
- CCHP TRGB HST+JWST H0 70.39 +- 1.22 stat +- 1.33 sys +- 0.70 SN,
  24 SN calibrators; JWST only TRGB 68.81, JAGB 67.80
  (Freedman et al 2025, ApJ 985, 203).
- I-band TRGB zero point M_I = -4.047 +- 0.022 stat +- 0.039 sys
  (Freedman et al 2020, LMC calibration).
- JWST F090W TRGB zero point -4.336 +- 0.020 stat +- 0.032 sys
  (CCHP NGC 4258, via 2026 distance ladder review).
- NGC 4258 maser distance uncertainty 0.032 mag (same review).
Targets from round four: Planck 67.36, SH0ES 2022 73.04,
H0DN 2026 73.50.
"""
import json
import math

CCHP = [
    ("CCHP TRGB HST+JWST", 70.39, 24),
    ("CCHP TRGB JWST only", 68.81, 11),
    ("CCHP JAGB JWST only", 67.80, 11),
]
TARGETS = [("Planck 2018", 67.36), ("SH0ES 2022", 73.04),
           ("H0DN 2026", 73.50)]
M_I, M_I_STAT, M_I_SYS = -4.047, 0.022, 0.039
M_F090W, M_F090W_STAT, M_F090W_SYS = -4.336, 0.020, 0.032
ANCHOR_SIGMA_MAG = 0.032


def shift_mag(h_from, h_to):
    return 5 * math.log10(h_to / h_from)


def main():
    m_i_total = math.hypot(M_I_STAT, M_I_SYS)
    m_f_total = math.hypot(M_F090W_STAT, M_F090W_SYS)
    rows = []
    for name, h, n_cal in CCHP:
        for tname, ht in TARGETS:
            d = shift_mag(h, ht)
            rows.append({
                "from": name, "h0_from": h, "to": tname, "h0_to": ht,
                "required_trgb_zero_point_shift_mag": round(d, 3),
                "implied_M_I_if_shifted": round(M_I + d, 3),
                "shift_in_M_I_total_sigmas": round(abs(d) / m_i_total, 2),
                "shift_in_M_I_sys_sigmas": round(abs(d) / M_I_SYS, 2),
                "single_calibrator_error_needed_mag": round(abs(d) * n_cal, 2),
                "six_calibrators_each_mag": round(abs(d) * n_cal / 6, 3),
            })
    sensitivity = []
    for d in [0.01, 0.02, 0.032, 0.04, 0.05, 0.08, 0.10, 0.11]:
        factor = 10 ** (d / 5)
        sensitivity.append({
            "zero_point_shift_mag": d,
            "h0_factor": round(factor, 4),
            "h0_pct": round(100 * (factor - 1), 2),
            "h0_units_at_70.39": round(70.39 * (factor - 1), 2)})
    # SN scatter implied by the CCHP sigma_SN term 0.70 at H0 70.39
    sn_mean_mag = 5 * math.log10(1 + 0.70 / 70.39)
    out = {
        "inputs": {
            "M_I": M_I, "M_I_stat": M_I_STAT, "M_I_sys": M_I_SYS,
            "M_I_total_sigma": round(m_i_total, 3),
            "M_F090W": M_F090W,
            "M_F090W_total_sigma": round(m_f_total, 3),
            "ngc4258_anchor_sigma_mag": ANCHOR_SIGMA_MAG,
            "anchor_sigma_h0_units_at_70.39": round(
                70.39 * (10 ** (ANCHOR_SIGMA_MAG / 5) - 1), 2)},
        "required_shifts": rows,
        "sensitivity": sensitivity,
        "sn_scatter_check": {
            "sigma_sn_h0_units": 0.70, "n_calibrators": 24,
            "mean_mag_equivalent": round(sn_mean_mag, 4),
            "implied_per_sn_scatter_mag": round(
                sn_mean_mag * math.sqrt(24), 3)},
        "verdict": "Moving CCHP TRGB HST+JWST 70.39 to SH0ES 73.04 "
                   "needs the TRGB zero point fainter by 0.080 mag, "
                   "about 1.8 total M_I sigmas; to Planck 67.36 needs "
                   "it brighter by 0.096 mag, about 2.1 sigmas. No "
                   "single calibrator can do it, that needs a 1.9 mag "
                   "error in one of 24 hosts. Arithmetic only, no "
                   "camp claim."}
    with open("hubble_round5_results.json", "w") as fh:
        json.dump(out, fh, indent=2)
    for r in rows:
        print(f"{r['from']:22s} -> {r['to']:12s} shift "
              f"{r['required_trgb_zero_point_shift_mag']:+.3f} mag "
              f"({r['shift_in_M_I_total_sigmas']:.1f} sigma) "
              f"implied M_I {r['implied_M_I_if_shifted']:.3f}")
    print(json.dumps(out["inputs"], indent=2))
    print(json.dumps(out["sn_scatter_check"], indent=2))
    print(out["verdict"])


if __name__ == "__main__":
    main()
