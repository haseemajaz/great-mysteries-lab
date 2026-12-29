"""AI declared. Great Mysteries Lab, Ginzburg problem 2 seed computation.
Weak coupling BCS universal gap ratio, exact closed form plus numeric check.
No claim of solving high temperature or room temperature superconductivity.
"""
import json, math
from decimal import Decimal, getcontext

getcontext().prec = 50
# Euler-Mascheroni gamma to 50 digits (standard constant, typed for Decimal check)
gamma_str = "0.57721566490153286060651209008240243104215933593992"
gamma_d = Decimal(gamma_str)
pi_d = Decimal("3.14159265358979323846264338327950288419716939937510")
ratio_d = (2 * pi_d) / gamma_d.exp()          # 2*Delta(0)/(kB*Tc)
prefactor_d = (2 * gamma_d.exp()) / pi_d      # kB*Tc / (hbar*omegaD*exp(-1/lambda))

gamma = math.euler_gamma if hasattr(math, "euler_gamma") else float(gamma_d)
ratio = 2 * math.pi / math.exp(gamma)
prefactor = 2 * math.exp(gamma) / math.pi

# Numeric cross check: solve T=0 gap equation 1 = lambda*asinh(1/Delta)
# in units hbar*omegaD=1, and Tc equation integral form, for small lambda.
# Tc closed form used as reference; gap solved exactly via sinh.
rows = []
for lam in [0.1, 0.15, 0.2, 0.25, 0.3]:
    delta0 = 1.0 / math.sinh(1.0 / lam)       # exact inversion, units hbar omegaD
    tc = prefactor * math.exp(-1.0 / lam)     # units hbar omegaD/kB
    rows.append({"lambda_N0V": lam, "Delta0_over_hbar_omegaD": delta0,
                 "kB_Tc_over_hbar_omegaD": tc, "ratio_2Delta0_over_kB_Tc": 2*delta0/tc})

# Tin example from search source: Tc 3.72 K. kB in meV/K exact SI based.
kB_J_per_K = 1.380649e-23
eV_J = 1.602176634e-19
kB_meV_per_K = kB_J_per_K / eV_J * 1000.0
Tc_Sn = 3.72
two_delta_meV = ratio * kB_meV_per_K * Tc_Sn

out = {
    "ai_declared": True,
    "problem": "Ginzburg 2: high-temperature and room-temperature superconductivity",
    "computation": "Weak coupling BCS universal ratio 2*Delta(0)/(kB*Tc) = 2*pi/exp(gamma)",
    "gamma_euler_mascheroni": gamma_str,
    "ratio_decimal_50digit": str(ratio_d),
    "ratio_float": ratio,
    "Tc_prefactor_2exp_gamma_over_pi_decimal": str(prefactor_d),
    "Tc_prefactor_float": prefactor,
    "numeric_gap_equation_rows": rows,
    "tin_example": {"Tc_K": Tc_Sn, "kB_meV_per_K": kB_meV_per_K,
                    "predicted_2Delta0_meV": two_delta_meV,
                    "source_note": "Tc 3.72 K and 1.13 meV rounded value in search result giophysics.com, crawled 1 day before 2026-12-29 search"},
    "interpretation": "Material parameters cancel only in weak coupling s-wave BCS. Deviation in a real material does not falsify superconductivity, it falsifies weak coupling applicability for that material. Cuprate and hydride cases need separate mechanisms and data.",
    "falsifier": "If a verified weak coupling s-wave superconductor with lambda much less than 1, clean tunnelling gap and Tc measured on same sample, gives ratio outside experimental error of 3.5277..., the weak coupling BCS derivation or its assumptions fail for that case.",
    "solved": 0, "claims": 0, "spend_usd": 0,
}
print(json.dumps(out, indent=2))
with open("computation.json", "w") as f:
    json.dump(out, f, indent=2)
