#!/usr/bin/env python3
"""
Great Mysteries Lab, three pillars lane: cosmological constant.
AI declared. Solved 0. Claims 0. Cost 0 USD. No posting, submission, or spend.

Exact arithmetic for naive vacuum energy density estimates.

Definitions used, stated plainly so every number can be checked:
  Observed reference: rho_obs = (2.3 meV)^4 in natural units (hbar = c = 1),
  i.e. rho_obs = (2.3e-3 eV)^4, quoted as an energy density in eV^4.
  Naive cutoff estimate, raw order of magnitude: rho_raw = E_cut^4.
  One bosonic degree of freedom, hard momentum cutoff, zero point integral:
      rho_zp = integral_{k<E_cut} d^3k/(2 pi)^3 * (1/2) k
             = E_cut^4 / (16 pi^2)
  Ratio_raw = (E_cut / 2.3 meV)^4
  Ratio_zp  = Ratio_raw / (16 pi^2)

Cutoffs:
  Planck mass: 1.220890e19 GeV (CODATA style value, rounded here)
  Reduced Planck mass: 2.435323e18 GeV, shown for comparison
  TeV scale: 1 TeV exactly, as a benchmark
  QCD scale: 200 MeV exactly, as a benchmark (sensitivity to 300 MeV shown)
  Electron mass: 0.51099895 MeV

Independent unit conversion check:
  Route A, natural to SI: rho_SI [J/m^3] = E^4 / (hbar c)^3, E in joules.
  Route B, cosmology: rho_crit = 3 H0^2 / (8 pi G), rho_Lambda = Omega_Lambda * rho_crit,
  with Planck 2018 H0 = 67.36 km/s/Mpc and Omega_Lambda = 0.6847.
  Then convert Route B back to a fourth root in meV and compare with 2.3 meV.
  The small difference is expected: 2.3 meV is a rounded reference value.
"""

import json
import math
import os

# Constants, SI exact or CODATA rounded, stated for reproducibility
EV_J = 1.602176634e-19          # joule per eV, exact by SI definition of e
HBAR = 1.054571817e-34          # J s
C = 299792458.0                 # m/s, exact
G = 6.67430e-11                 # m^3 kg^-1 s^-2
MPC_M = 3.0856775814913673e22   # m per Mpc

E_OBS_EV = 2.3e-3               # 2.3 meV in eV
RHO_OBS_EV4 = E_OBS_EV ** 4

CUTOFFS = [
    ("Planck mass", 1.220890e19 * 1e9),          # GeV to eV
    ("Reduced Planck mass", 2.435323e18 * 1e9),  # GeV to eV
    ("TeV scale (1 TeV)", 1.0e12),
    ("QCD scale (200 MeV)", 200.0e6),
    ("QCD scale alt (300 MeV)", 300.0e6),
    ("Electron mass", 0.51099895e6),
]

def cutoff_row(name, e_cut_ev):
    ratio_raw = (e_cut_ev / E_OBS_EV) ** 4
    ratio_zp = ratio_raw / (16.0 * math.pi ** 2)
    return {
        "name": name,
        "E_cut_eV": e_cut_ev,
        "E_cut_over_E_obs": e_cut_ev / E_OBS_EV,
        "rho_raw_eV4": e_cut_ev ** 4,
        "rho_zp_one_boson_eV4": (e_cut_ev ** 4) / (16.0 * math.pi ** 2),
        "ratio_raw_to_observed": ratio_raw,
        "log10_ratio_raw": math.log10(ratio_raw),
        "ratio_zp_one_boson_to_observed": ratio_zp,
        "log10_ratio_zp_one_boson": math.log10(ratio_zp),
    }

rows = [cutoff_row(n, e) for n, e in CUTOFFS]

# Sensitivity to cutoff, fourth power
sensitivity = {
    "d_log10_ratio_per_d_log10_cutoff": 4.0,
    "factor_for_cutoff_times_2": 2.0 ** 4,
    "dex_for_cutoff_times_2": 4.0 * math.log10(2.0),
    "factor_for_cutoff_plus_10_percent": 1.10 ** 4,
    "dex_for_cutoff_plus_10_percent": 4.0 * math.log10(1.10),
    "factor_for_cutoff_times_10": 10.0 ** 4,
    "dex_for_cutoff_times_10": 4.0,
    "note": "Ratio scales as E_cut^4, so log10 ratio moves 4 dex per decade in cutoff.",
}

# Route A: natural units to SI
e_obs_j = E_OBS_EV * EV_J
rho_obs_j_m3_route_a = (e_obs_j ** 4) / ((HBAR * C) ** 3)
rho_obs_kg_m3_route_a = rho_obs_j_m3_route_a / (C ** 2)
lambda_m_minus2_route_a = 8.0 * math.pi * G * rho_obs_j_m3_route_a / (C ** 4)

# Route B: Planck 2018 cosmology parameters to SI, then back to meV
H0_KM_S_MPC = 67.36
OMEGA_LAMBDA = 0.6847
h0_si = H0_KM_S_MPC * 1000.0 / MPC_M
rho_crit_kg_m3 = 3.0 * h0_si ** 2 / (8.0 * math.pi * G)
rho_lambda_kg_m3_route_b = OMEGA_LAMBDA * rho_crit_kg_m3
rho_lambda_j_m3_route_b = rho_lambda_kg_m3_route_b * (C ** 2)
# Invert rho = E^4/(hbar c)^3 to get E
e_route_b_j = (rho_lambda_j_m3_route_b * ((HBAR * C) ** 3)) ** 0.25
e_route_b_mev = (e_route_b_j / EV_J) * 1000.0
lambda_m_minus2_route_b = 3.0 * OMEGA_LAMBDA * (h0_si / C) ** 2

# Cross check: convert Route A SI back to eV^4, must recover input exactly
rho_back_ev4 = rho_obs_j_m3_route_a * ((HBAR * C) ** 3) / (EV_J ** 4)

results = {
    "lane": "Great Mysteries Lab three pillars: cosmological constant",
    "ai_declared": True,
    "solved": 0,
    "claims": 0,
    "cost_usd": 0,
    "observed_reference": {
        "E_obs_meV": 2.3,
        "E_obs_eV": E_OBS_EV,
        "rho_obs_eV4": RHO_OBS_EV4,
        "rho_obs_GeV4": RHO_OBS_EV4 / (1e9 ** 4),
        "definition": "rho_obs = (2.3 meV)^4 in natural units, rounded reference value",
    },
    "cutoffs": rows,
    "sensitivity": sensitivity,
    "unit_conversion_check": {
        "route_a_natural_to_si": {
            "rho_J_per_m3": rho_obs_j_m3_route_a,
            "rho_kg_per_m3_mass_equivalent": rho_obs_kg_m3_route_a,
            "Lambda_per_m2": lambda_m_minus2_route_a,
            "round_trip_back_to_eV4": rho_back_ev4,
            "round_trip_relative_error": abs(rho_back_ev4 - RHO_OBS_EV4) / RHO_OBS_EV4,
        },
        "route_b_planck2018_cosmology": {
            "H0_km_s_Mpc": H0_KM_S_MPC,
            "Omega_Lambda": OMEGA_LAMBDA,
            "H0_per_s": h0_si,
            "rho_crit_kg_per_m3": rho_crit_kg_m3,
            "rho_Lambda_kg_per_m3": rho_lambda_kg_m3_route_b,
            "rho_Lambda_J_per_m3": rho_lambda_j_m3_route_b,
            "fourth_root_meV": e_route_b_mev,
            "Lambda_per_m2": lambda_m_minus2_route_b,
        },
        "comparison": {
            "route_a_over_route_b_energy_density": rho_obs_j_m3_route_a / rho_lambda_j_m3_route_b,
            "note": "Route A uses rounded 2.3 meV. Route B gives about 2.24 meV, so Route A density is higher by the fourth power of 2.3/2.24. Agreement at this level confirms the unit conversion.",
        },
    },
    "headline": {
        "planck_raw_log10_ratio": rows[0]["log10_ratio_raw"],
        "reduced_planck_raw_log10_ratio": rows[1]["log10_ratio_raw"],
        "tev_raw_log10_ratio": rows[2]["log10_ratio_raw"],
        "qcd_200mev_raw_log10_ratio": rows[3]["log10_ratio_raw"],
        "electron_raw_log10_ratio": rows[5]["log10_ratio_raw"],
    },
}

if __name__ == "__main__":
    print("Observed reference: (2.3 meV)^4 =", RHO_OBS_EV4, "eV^4")
    print()
    print(f"{'Cutoff':28s} {'E_cut (eV)':>14s} {'log10 raw':>10s} {'log10 zp':>10s}")
    for r in rows:
        print(f"{r['name']:28s} {r['E_cut_eV']:14.6e} {r['log10_ratio_raw']:10.3f} {r['log10_ratio_zp_one_boson']:10.3f}")
    print()
    print("Sensitivity: ratio scales as E_cut^4; doubling cutoff multiplies ratio by 16 (1.204 dex).")
    print("Route A rho =", rho_obs_j_m3_route_a, "J/m^3,", rho_obs_kg_m3_route_a, "kg/m^3")
    print("Route B rho =", rho_lambda_j_m3_route_b, "J/m^3, fourth root =", e_route_b_mev, "meV")
    print("Route A / Route B =", rho_obs_j_m3_route_a / rho_lambda_j_m3_route_b)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
        f.write("\n")
    print("Wrote", out)
