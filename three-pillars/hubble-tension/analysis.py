#!/usr/bin/env python3
"""Hubble tension exact arithmetic on published values.
AI declared. Solved 0, claims 0, $0. No new measurement.
Formulas:
 sigma_tension = |H1-H2| / sqrt(s1^2+s2^2)   (independent, Gaussian approx)
 delta_mu = 5*log10(H_high/H_low)  mag needed to reconcile
 rd shift: H0 proportional 1/rd at fixed theta_* and Omega_m (approx),
   rd_new/rd_old = H_early/H_local, reduction_pct = (1-ratio)*100
Independent recomputation via natural log and inverse checks.
"""
import json, math, pathlib

# Sourced inputs: value, sigma (total, quadrature where split), source note
MEAS = {
 "planck2018": dict(H=67.36, s=0.54, src="Planck Collaboration 2020 A&A 641 A6, via lab REPORT.md; search 29 Dec 2026 rounds to 67.4+-0.5"),
 "cmb_combined": dict(H=67.24, s=0.35, src="Planck+ACT+SPT combined quoted by H0DN 2026, via search summaries 29 Dec 2026, provisional secondary"),
 "spt3g": dict(H=66.66, s=0.60, src="Camphuis et al 2025/2026 via lab REPORT.md"),
 "act_planck_desi": dict(H=68.43, s=0.27, src="Louis et al 2025 ACT DR6+Planck+DESI DR2 BAO via lab REPORT.md"),
 "desi_dr2_bbn": dict(H=68.51, s=0.58, src="DESI DR2 BAO+BBN, no CMB anisotropy, via search 29 Dec 2026 and lab REPORT.md"),
 "desi_dr1_cmb": dict(H=67.97, s=0.38, src="DESI 2024 BAO+CMB JCAP 2025, via search 29 Dec 2026"),
 "shoes2022": dict(H=73.04, s=1.04, src="Riess et al 2022 ApJL 934 L7 SH0ES Cepheid+SN Ia"),
 "shoes_4anchor": dict(H=73.17, s=0.86, src="Breuval et al 2024 fourth anchor via lab REPORT.md"),
 "shoes_jwst_cepheid": dict(H=73.49, s=0.93, src="Riess et al 2025 Perfect Host, JWST Cepheids 19 hosts + HST, arXiv:2509.01667 via search"),
 "shoes_jwst_trgb": dict(H=73.18, s=0.88, src="Riess et al 2025 with 35 TRGB calibrations added, via search"),
 "h0dn2026": dict(H=73.50, s=0.81, src="H0 Distance Network 2026 community combination, via search summaries, provisional secondary"),
 "cchp_trgb": dict(H=70.39, s=math.sqrt(1.22**2+1.33**2+0.70**2),
   src="Freedman et al 2025 ApJ 985 203 CCHP TRGB HST+JWST 24 calibrators, 1.22 stat 1.33 sys 0.70 SN, quadrature total"),
 "cchp_jwst_trgb": dict(H=68.81, s=math.sqrt(1.79**2+1.32**2),
   src="Freedman et al 2025 JWST only TRGB, 1.79 stat 1.32 sys, quadrature total"),
 "cchp_jagb": dict(H=67.80, s=math.sqrt(2.17**2+1.64**2),
   src="Freedman et al 2025 JWST only JAGB, 2.17 stat 1.64 sys, quadrature total"),
 "gw170817": dict(H=70.0, s=10.0,
   src="LIGO/Virgo 2017 Nature 551 85, 70.0 +12.0/-8.0 asymmetric; s=10 is crude symmetric approx only, flagged"),
 "lab_fit": dict(H=73.31, s=1.38, src="Lab REPORT.md route 2 Pantheon+SH0ES reproduction, M=-19.252+-0.040, not independent"),
}

PAIRS = [
 ("planck2018","shoes2022"),
 ("cmb_combined","h0dn2026"),
 ("desi_dr2_bbn","h0dn2026"),
 ("desi_dr2_bbn","shoes2022"),
 ("act_planck_desi","shoes_jwst_cepheid"),
 ("act_planck_desi","shoes_jwst_trgb"),
 ("desi_dr1_cmb","shoes2022"),
 ("spt3g","shoes2022"),
 ("planck2018","cchp_trgb"),
 ("cchp_trgb","shoes2022"),
 ("planck2018","cchp_jwst_trgb"),
 ("cchp_jwst_trgb","shoes2022"),
 ("planck2018","cchp_jagb"),
 ("cchp_jagb","shoes2022"),
 ("planck2018","gw170817"),
 ("gw170817","shoes2022"),
 ("planck2018","lab_fit"),
]

RD_ILLUSTRATIVE_MPC = 147.0  # approx sound horizon quoted in search summaries, illustrative only

def pair(a,b):
    A,B = MEAS[a],MEAS[b]
    lo,hi = (A,B) if A["H"]<B["H"] else (B,A)
    diff = hi["H"]-lo["H"]
    sig = diff/math.sqrt(A["s"]**2+B["s"]**2)
    dmu = 5*math.log10(hi["H"]/lo["H"])
    dmu2 = 5*math.log(hi["H"]/lo["H"])/math.log(10)  # independent recomputation
    assert abs(dmu-dmu2) < 1e-12
    # inverse check: applying dmu to lo recovers hi
    assert abs(lo["H"]*10**(dmu/5)-hi["H"]) < 1e-9
    rd_ratio = lo["H"]/hi["H"]
    return dict(low=a if A["H"]<B["H"] else b, high=b if A["H"]<B["H"] else a,
        H_low=lo["H"], H_high=hi["H"], diff=diff,
        sigma_tension=sig, delta_mu_mag=dmu,
        pct_H_gap_vs_low=100*diff/lo["H"],
        rd_reduction_pct_to_raise_low_to_high=100*(1-rd_ratio),
        rd_new_illustrative_Mpc_if_old_147=RD_ILLUSTRATIVE_MPC*rd_ratio,
        rd_delta_illustrative_Mpc=RD_ILLUSTRATIVE_MPC*(rd_ratio-1))

results = dict(
  accounting=dict(solved=0,claims=0,spent_usd=0,earned_usd=0,ai_declared=True),
  measurements=MEAS,
  pairs=[pair(a,b) for a,b in PAIRS],
  checks=dict(
    lab_bridge_73p04_to_67p36_mag=5*math.log10(73.04/67.36),
    note="Matches lab REPORT.md 0.176 mag. TRGB shifts in REPORT_ROUND5.md: 70.39 to 67.36 needs -0.096 mag, to 73.04 needs +0.080 mag, recomputed below.",
    trgb_70p39_to_67p36_mag=5*math.log10(67.36/70.39),
    trgb_70p39_to_73p04_mag=5*math.log10(73.04/70.39),
    jwst_crowding_mean_mag=-0.01, jwst_crowding_sigma_mag=0.03,
    crowding_vs_bridge_ratio=0.176/0.03,
  ),
)
out = pathlib.Path(__file__).with_name("results.json")
out.write_text(json.dumps(results,indent=2)+"\n")
for p in results["pairs"]:
    print(f"{p['low']:18s} vs {p['high']:18s} diff={p['diff']:.2f} sigma={p['sigma_tension']:.2f} dmu={p['delta_mu_mag']:.4f} rd_red={p['rd_reduction_pct_to_raise_low_to_high']:.2f}%")
print(results["checks"])
