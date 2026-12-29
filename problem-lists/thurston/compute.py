#!/usr/bin/env python3
"""Exact small checks tied to Thurston themes. No new claim.

1. Hyperbolic triangle (pi/2, pi/3, pi/7): angle defect exactly pi/42
   by Fraction arithmetic; Gauss-Bonnet area for curvature -1 equals defect.
2. Trefoil Alexander polynomial from a Seifert matrix, exact integer
   polynomial determinant det(V - t V^T), normalised.
3. Figure-eight and Whitehead link complement volumes via Bloch-Wigner
   D(z) at 50 digits, ratio, and best rational approximation with
   denominator <= 10000. A bounded search only: it proves nothing about
   irrationality (Thurston Q23 remains open unconditionally).
"""
import json
from fractions import Fraction
from pathlib import Path
from mpmath import mp, mpf, pi, exp, j, polylog, arg, log, fabs, catalan

mp.dps = 50
out = {}

# 1. Exact defect
angles = [Fraction(1, 2), Fraction(1, 3), Fraction(1, 7)]  # in units of pi
defect_over_pi = Fraction(1, 1) - sum(angles)
assert defect_over_pi == Fraction(1, 42)
out["hyperbolic_triangle"] = {
    "angles_over_pi": [str(a) for a in angles],
    "defect_over_pi_exact": str(defect_over_pi),
    "area_curvature_minus_1_numeric": str(mpf(defect_over_pi.numerator) / defect_over_pi.denominator * pi),
    "check_defect_positive": defect_over_pi > 0,
}

# 2. Trefoil Alexander polynomial, exact integer arithmetic.
# V = [[-1,1],[0,-1]]; V - t V^T = [[-1+t, 1], [-t, -1+t]]
# det = (t-1)^2 + t = t^2 - t + 1. Normalised symmetric form: t - 1 + t^-1.
# Compute determinant coefficients by polynomial multiplication over integers.
def polymul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for k, y in enumerate(b):
            c[i + k] += x * y
    return c

diag = [-1, 1]          # t - 1, coefficients low to high
det = polymul(diag, diag)
det[1] += 1             # minus (1)(-t) = +t
assert det == [1, -1, 1], det
out["trefoil_alexander"] = {
    "seifert_matrix_V": [[-1, 1], [0, -1]],
    "det_V_minus_t_Vtranspose_coeffs_low_to_high": det,
    "polynomial": "t^2 - t + 1",
    "normalised_symmetric": "t - 1 + t^-1",
    "check_value_at_1_equals_1": sum(det) == 1,
    "check_reciprocal_symmetry": det == det[::-1],
}

# 3. Volumes via Bloch-Wigner D(z) = Im Li2(z) + arg(1-z) log|z|
def bloch_wigner(z):
    return polylog(2, z).imag + arg(1 - z) * log(fabs(z))

rho = exp(j * pi / 3)               # regular ideal tetrahedron shape
vol_fig8 = 2 * bloch_wigner(rho)    # figure-eight knot complement
vol_whitehead = 4 * bloch_wigner(j) # Whitehead link complement
# Exact check: D(i) = Catalan constant G, since log|i| = 0 and Im Li2(i) = G.
d_i_minus_catalan = bloch_wigner(j) - catalan
assert fabs(d_i_minus_catalan) < mpf(10) ** -45
ratio = vol_fig8 / vol_whitehead

# Best rational approximation, denominator bounded (continued fractions via Fraction).
approx = Fraction(float(ratio)).limit_denominator(10000)
err = fabs(ratio - mpf(approx.numerator) / approx.denominator)
assert err > 0  # no exact hit at this precision; proves nothing beyond the bound

out["hyperbolic_volumes_q23_context"] = {
    "vol_figure_eight_2D_exp_i_pi_over_3": str(vol_fig8),
    "vol_whitehead_4D_i": str(vol_whitehead),
    "check_D_i_minus_catalan_abs": str(fabs(d_i_minus_catalan)),
    "ratio_fig8_over_whitehead": str(ratio),
    "best_rational_denominator_le_10000": f"{approx.numerator}/{approx.denominator}",
    "approx_abs_error": str(err),
    "interpretation": "Bounded numeric search only. It does not prove irrationality and does not settle Thurston Q23.",
}

out["claims"] = {"solved_by_lab": 0, "new_claims": 0, "spend_usd": 0}
Path(__file__).with_name("results.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
