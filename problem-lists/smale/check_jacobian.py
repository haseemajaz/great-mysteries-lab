#!/usr/bin/env python3
"""
Exact verification, not discovery.

Smale problem 16 is the Jacobian conjecture. Sources checked for this
report say Levent Alpoge announced an explicit three-variable
counterexample on 19 to 20 July 2026. This script independently checks
only the two finite certificates for that announced map:

1. Its Jacobian determinant is the constant polynomial -2.
2. Three distinct rational points have the same image (-1/4, 0, 0).

Arithmetic is exact. Polynomials are dictionaries from exponent triples
(x, y, z) to integer coefficients. Point evaluation uses Fraction.
No floating point is used anywhere.
"""

from fractions import Fraction
import json
from pathlib import Path


# Polynomial helpers. A polynomial is dict[(i, j, k)] -> int coefficient
# for x^i y^j z^k. Zero coefficients are removed.

def clean(p):
    return {m: c for m, c in p.items() if c != 0}


def add(p, q):
    out = dict(p)
    for m, c in q.items():
        out[m] = out.get(m, 0) + c
    return clean(out)


def scale(p, s):
    return clean({m: s * c for m, c in p.items()})


def mul(p, q):
    out = {}
    for (i1, j1, k1), c1 in p.items():
        for (i2, j2, k2), c2 in q.items():
            m = (i1 + i2, j1 + j2, k1 + k2)
            out[m] = out.get(m, 0) + c1 * c2
    return clean(out)


def power(p, n):
    out = {(0, 0, 0): 1}
    for _ in range(n):
        out = mul(out, p)
    return out


def derivative(p, var):
    """var is 0 for x, 1 for y, 2 for z."""
    out = {}
    for m, c in p.items():
        e = m[var]
        if e == 0:
            continue
        mm = list(m)
        mm[var] -= 1
        mm = tuple(mm)
        out[mm] = out.get(mm, 0) + c * e
    return clean(out)


def degree(p):
    return max(sum(m) for m in p)


def evaluate(p, point):
    x, y, z = point
    total = Fraction(0)
    for (i, j, k), c in p.items():
        total += c * (x ** i) * (y ** j) * (z ** k)
    return total


def det3(m):
    """Exact determinant of a 3 by 3 matrix of polynomials."""
    a, b, c = m[0]
    d, e, f = m[1]
    g, h, i = m[2]
    term1 = mul(a, add(mul(e, i), scale(mul(f, h), -1)))
    term2 = mul(b, add(mul(d, i), scale(mul(f, g), -1)))
    term3 = mul(c, add(mul(d, h), scale(mul(e, g), -1)))
    return add(add(term1, scale(term2, -1)), term3)


def frac_str(v):
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def main():
    x = {(1, 0, 0): 1}
    y = {(0, 1, 0): 1}
    z = {(0, 0, 1): 1}
    one = {(0, 0, 0): 1}
    xy = mul(x, y)
    u = add(one, xy)                       # u = 1 + xy
    four_plus_3xy = add(scale(one, 4), scale(xy, 3))

    # Announced map F, as recorded in the sources cited in REPORT.md:
    # f1 = u^3 z + y^2 u (4 + 3xy)
    # f2 = y + 3x u^2 z + 3x y^2 (4 + 3xy)
    # f3 = 2x - 3x^2 y - x^3 z
    f1 = add(mul(power(u, 3), z),
             mul(mul(power(y, 2), u), four_plus_3xy))
    f2 = add(add(y, scale(mul(mul(x, power(u, 2)), z), 3)),
             scale(mul(mul(x, power(y, 2)), four_plus_3xy), 3))
    f3 = add(add(scale(x, 2), scale(mul(power(x, 2), y), -3)),
             scale(mul(power(x, 3), z), -1))
    components = [f1, f2, f3]

    jacobian = [[derivative(f, var) for var in range(3)] for f in components]
    det = det3(jacobian)

    points = [
        (Fraction(0), Fraction(0), Fraction(-1, 4)),
        (Fraction(1), Fraction(-3, 2), Fraction(13, 2)),
        (Fraction(-1), Fraction(3, 2), Fraction(13, 2)),
    ]
    images = [tuple(evaluate(f, p) for f in components) for p in points]
    expected_image = (Fraction(-1, 4), Fraction(0), Fraction(0))

    checks = {
        "jacobian_determinant_is_constant_minus_2": det == {(0, 0, 0): -2},
        "three_points_are_pairwise_distinct": len(set(points)) == 3,
        "all_three_images_equal_expected": all(img == expected_image for img in images),
        "component_degrees_are_7_6_4": [degree(f) for f in components] == [7, 6, 4],
    }
    assert all(checks.values()), checks

    results = {
        "task": "Exact verification of the announced July 2026 Jacobian counterexample (Smale problem 16)",
        "label": "verification only, not discovery, not a lab claim",
        "arithmetic": "exact integer polynomial arithmetic and exact rational evaluation, no floating point",
        "map": {
            "u": "1 + xy",
            "f1": "u^3 z + y^2 u (4 + 3xy)",
            "f2": "y + 3x u^2 z + 3x y^2 (4 + 3xy)",
            "f3": "2x - 3x^2 y - x^3 z",
            "component_degrees": [degree(f) for f in components],
            "component_term_counts": [len(f) for f in components],
        },
        "jacobian_determinant_polynomial": {
            "terms": {str(m): c for m, c in sorted(det.items())},
            "is_constant_minus_2": checks["jacobian_determinant_is_constant_minus_2"],
        },
        "points": [[frac_str(v) for v in p] for p in points],
        "images": [[frac_str(v) for v in img] for img in images],
        "expected_common_image": [frac_str(v) for v in expected_image],
        "checks": checks,
        "all_checks_pass": all(checks.values()),
        "scope_note": (
            "This computation checks the two finite certificates for dimension 3 only. "
            "It says nothing about the open dimension 2 case. Extension to dimension "
            "above 3 by appending identity coordinates is a standard logical step "
            "recorded in the sources, not a separate computation here."
        ),
    }

    out_path = Path(__file__).with_name("results.json")
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
