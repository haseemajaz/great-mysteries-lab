#!/usr/bin/env python3
"""
Great Mysteries Lab, three pillars lane: Marden tameness.
AI declared. Solved 0, claims 0, $0. Public local toy only.

Toy: hyperbolic geometry arithmetic for ideal tetrahedra.
  Lambda(theta) = - integral_0^theta log|2 sin u| du  (Lobachevsky)
  Vol(ideal tetrahedron, dihedral angles a,b,c, a+b+c=pi)
      = Lambda(a) + Lambda(b) + Lambda(c)
  Regular case a=b=c=pi/3 gives v3 = 3 Lambda(pi/3).
  Figure eight knot complement = 2 regular ideal tetrahedra, volume 2 v3.

Two independent evaluations of Lambda:
  (1) Fourier series Lambda(theta) = (1/2) sum_{n>=1} sin(2 n theta)/n^2,
      with a rigorous tail bound.
  (2) Quadrature after removing the log singularity analytically:
      log(2 sin u) = log(2u) + log(sin u / u), the second term smooth,
      the first integrated in closed form. Composite Simpson on the smooth
      remainder, with Richardson comparison at two resolutions.

Exact arithmetic in Q(sqrt(-3)) with Fractions checks the regular shape
parameter z = exp(i pi/3), its three cross ratio parameters, the edge
angle sum, and the figure eight cusp shape tau = 2 sqrt(-3) with its
slope length form p^2 + 12 q^2.

Limits: this verifies arithmetic identities and numeric values for one
finite volume cusped example. It does not prove tameness, completeness of
any gluing beyond the stated angle check, discreteness of any Kleinian
group, or anything about geometrically infinite ends, which are the
heart of Marden tameness.
"""
import json
import math
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent

KNOWN_V3 = 1.0149416064096536250
KNOWN_FIG8 = 2.0298832128193072500


def lam_series(theta, n_terms=200000):
    """Lambda via Fourier series. Tail bound: sum_{n>N} 1/(2 n^2) < 1/(2N)."""
    s = 0.0
    for n in range(1, n_terms + 1):
        s += math.sin(2.0 * n * theta) / (n * n)
    return 0.5 * s, 1.0 / (2.0 * n_terms)


def lam_quadrature(theta, intervals=20000):
    """Lambda via Simpson on the smooth remainder.

    Lambda(theta) = -theta*(log(2 theta)-1) - integral_0^theta log(sin u/u) du
    for theta in (0, pi). Integrand at u=0 is log(1)=0 by continuity.
    """
    if theta == 0.0:
        return 0.0
    assert 0.0 < theta < math.pi
    assert intervals % 2 == 0
    h = theta / intervals

    def f(u):
        if u == 0.0:
            return 0.0
        return math.log(math.sin(u) / u)

    total = f(0.0) + f(theta)
    for i in range(1, intervals):
        total += (4.0 if i % 2 == 1 else 2.0) * f(i * h)
    integral = total * h / 3.0
    return -theta * (math.log(2.0 * theta) - 1.0) - integral


# Exact arithmetic in Q(sqrt(-3)): element x + y*sqrt(-3), x,y Fractions.
def qmul(a, b):
    return (a[0] * b[0] - 3 * a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def qadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def qsub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def qinv(a):
    norm = a[0] * a[0] + 3 * a[1] * a[1]
    return (a[0] / norm, -a[1] / norm)


def qstr(a):
    return f"{a[0]} + ({a[1]})*sqrt(-3)"


def main():
    checks = {}

    # 1. Lambda(pi/3) by series and by quadrature at two resolutions.
    theta = math.pi / 3.0
    lam_s, tail = lam_series(theta)
    lam_q = lam_quadrature(theta, 20000)
    lam_q_coarse = lam_quadrature(theta, 10000)
    richardson_err = abs(lam_q - lam_q_coarse) / 15.0
    v3_series = 3.0 * lam_s
    v3_quad = 3.0 * lam_q
    fig8_series = 2.0 * v3_series
    fig8_quad = 2.0 * v3_quad

    checks["series_tail_bound"] = tail
    checks["series_vs_quadrature_abs_diff"] = abs(lam_s - lam_q)
    checks["quadrature_richardson_error_estimate"] = richardson_err
    checks["v3_series_vs_known_abs_diff"] = abs(v3_series - KNOWN_V3)
    checks["v3_quadrature_vs_known_abs_diff"] = abs(v3_quad - KNOWN_V3)
    checks["fig8_series_vs_known_abs_diff"] = abs(fig8_series - KNOWN_FIG8)
    # Series tail for v3 is 3*tail = 7.5e-6; agreement must be within it.
    assert abs(lam_s - lam_q) < tail + 1e-9
    assert abs(v3_series - KNOWN_V3) < 3.0 * tail + 1e-12
    assert abs(v3_quad - KNOWN_V3) < 1e-10
    assert abs(fig8_quad - KNOWN_FIG8) < 2e-10

    # 2. Lobachevsky identities, checked by quadrature.
    lam_half_pi = lam_quadrature(math.pi / 2.0, 20000)
    lam_two_thirds = lam_quadrature(2.0 * math.pi / 3.0, 20000)
    checks["lambda_pi_over_2"] = lam_half_pi
    checks["lambda_pi_minus_theta_plus_lambda_theta"] = lam_two_thirds + lam_q
    assert abs(lam_half_pi) < 1e-11
    assert abs(lam_two_thirds + lam_q) < 1e-10

    # 3. Regular tetrahedron maximises volume on a grid over the simplex.
    best = (-1.0, None)
    step = 0.01
    cache = {}

    def lam_cached(x):
        key = round(x, 10)
        if key not in cache:
            cache[key] = lam_quadrature(x, 400)
        return cache[key]

    a = step
    while a < math.pi:
        b = step
        while b < math.pi - a:
            c = math.pi - a - b
            if c > 0:
                vol = lam_cached(a) + lam_cached(b) + lam_cached(c)
                if vol > best[0]:
                    best = (vol, (a, b, c))
            b += step
        a += step
    checks["grid_max_volume"] = best[0]
    checks["grid_max_angles"] = list(best[1])
    checks["grid_max_not_above_v3_by_more_than_1e_6"] = best[0] <= v3_quad + 1e-6
    assert best[0] <= v3_quad + 1e-6
    # Grid point nearest pi/3 is within one step in each angle.
    assert all(abs(x - math.pi / 3.0) < 2 * step for x in best[1])

    # 4. Exact shape parameter arithmetic in Q(sqrt(-3)).
    half = Fraction(1, 2)
    z = (half, half)                      # exp(i pi/3) = 1/2 + sqrt(-3)/2
    one = (Fraction(1), Fraction(0))
    zero = (Fraction(0), Fraction(0))
    z2 = qmul(z, z)
    poly = qadd(qsub(z2, z), one)         # z^2 - z + 1
    assert poly == zero
    norm_z = z[0] * z[0] + 3 * z[1] * z[1]
    assert norm_z == 1                    # |z| = 1, argument pi/3
    # The three edge parameters of an ideal tetrahedron with shape z are
    # z, 1/(1-z), (z-1)/z. For the regular tetrahedron all three equal z.
    p2 = qinv(qsub(one, z))
    p3 = qmul(qsub(z, one), qinv(z))
    assert p2 == z and p3 == z
    # Edge angle check for the figure eight gluing: six dihedral angles
    # of pi/3 around each edge sum to 2 pi, exactly as fractions of pi.
    edge_sum_over_pi = 6 * Fraction(1, 3)
    assert edge_sum_over_pi == 2

    # 5. Cusp shape arithmetic: tau = 2 sqrt(-3), lattice Z + tau Z.
    tau = (Fraction(0), Fraction(2))
    tau2 = qmul(tau, tau)
    assert tau2 == (Fraction(-12), Fraction(0))   # tau^2 + 12 = 0
    # Slope (p,q): |p + q tau|^2 = p^2 + 12 q^2 exactly, an integer.
    slopes = []
    for p in range(-4, 5):
        for q in range(-4, 5):
            if p == 0 and q == 0:
                continue
            length_sq = p * p + 12 * q * q
            # Exact recomputation through Q(sqrt(-3)) norm.
            elt = (Fraction(p), Fraction(2 * q))
            assert elt[0] * elt[0] + 3 * elt[1] * elt[1] == length_sq
            slopes.append({"p": p, "q": q, "length_sq": length_sq})
    slopes_sorted = sorted(slopes, key=lambda s: (s["length_sq"], s["p"], s["q"]))
    shortest = slopes_sorted[0]["length_sq"]
    assert shortest == 1                  # meridian (1,0), up to sign
    meridian_sq = 1
    longitude_sq = 12                     # |tau|^2, longitude (0,1)
    cusp_area_over_sqrt3 = 2              # Im(tau) = 2 sqrt(3), area of Z+tauZ
    # Normalised squared lengths divide by cusp area 2 sqrt(3); keep exact
    # as length_sq / (2 sqrt(3)) and report floats only for display.
    checks["cusp_shortest_length_sq"] = shortest
    checks["cusp_meridian_length_sq"] = meridian_sq
    checks["cusp_longitude_length_sq"] = longitude_sq

    results = {
        "lane": "marden-tameness",
        "ai_declared": True,
        "solved": 0,
        "claims": 0,
        "dollars": 0,
        "lambda_pi_over_3_series": lam_s,
        "lambda_pi_over_3_quadrature": lam_q,
        "v3_regular_ideal_tetrahedron_series": v3_series,
        "v3_regular_ideal_tetrahedron_quadrature": v3_quad,
        "v3_known": KNOWN_V3,
        "figure_eight_volume_series": fig8_series,
        "figure_eight_volume_quadrature": fig8_quad,
        "figure_eight_volume_known": KNOWN_FIG8,
        "checks": checks,
        "exact_arithmetic": {
            "shape_z": qstr(z),
            "z_squared_minus_z_plus_1": qstr(poly),
            "norm_z": str(norm_z),
            "edge_parameters_all_equal_z": True,
            "edge_angle_sum_over_pi": str(edge_sum_over_pi),
            "cusp_tau": qstr(tau),
            "cusp_tau_squared": qstr(tau2),
            "cusp_minimal_polynomial": "tau^2 + 12 = 0",
            "cusp_area": "2*sqrt(3)",
            "slope_length_sq_form": "p^2 + 12*q^2",
            "shortest_slopes": [s for s in slopes_sorted if s["length_sq"] <= 13],
        },
        "toy_limits": [
            "Verifies volume arithmetic for one finite volume cusped example only.",
            "Does not prove tameness, discreteness, or completeness in general.",
            "Geometrically infinite ends, the heart of tameness, are not modelled.",
            "Grid maximisation is evidence at step 0.01, not a proof of maximality.",
        ],
    }
    out = HERE / "results.json"
    out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
