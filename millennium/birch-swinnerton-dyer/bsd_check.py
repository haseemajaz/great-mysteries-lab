#!/usr/bin/env python3
"""
Birch and Swinnerton-Dyer numerical dent, Great Mysteries Lab.
AI help declared. Accounting: solved 0, claims 0. This is a check of
known curves, not a proof of the conjecture in general.

Deterministic Python, no Sage. Exact integer point counts by two
independent methods, then L(E,1) or L'(E,1) by the approximate
functional equation (Dokchitser style, incomplete gamma sums),
compared with the BSD leading coefficient formula using sourced
period, regulator, Tamagawa product, torsion order and rank.

Curves (Cremona labels). Sourced invariants:
- 11a1, 37a1: a_invariants, conductor, rank, torsion, root number,
  bad a_p, real period, regulator, Tamagawa product, Sha order as
  listed in the bundled LMFDB/Cremona table reproduced at
  https://raw.githubusercontent.com/owenpkent/birch-swinnerton-dyer/main/experiments/_shared/curve_data.py
  (attribution there: LMFDB Collaboration 2024; Cremona ecdata).
- 14a1: real period, regulator, Tamagawa product, torsion order,
  Sha order and L(E,1) as listed at
  https://qourat.com/research/bsd-rank-tests/laboratory/
  a_invariants [1,0,1,4,-6], conductor 14, rank 0, root number +1
  are the standard Cremona 14a1 data; the code verifies conductor
  divisibility only through bad primes 2 and 7 having singular
  reduction, and verifies a torsion point of order 6 exactly.
- Cross-check values L(11a1,1) and L'(37a1,1) also appear at
  https://www.inuslabs.com/research/points-and-zeros/conjecture.html
"""
import json
import math
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

CURVES = [
    dict(label="11a1", a=[0, -1, 1, -10, -20], conductor=11, rank=0,
         torsion_order=5, root_number=1, real_period="1.2692093042796",
         regulator="1", tamagawa_product=5, sha_order=1),
    dict(label="14a1", a=[1, 0, 1, 4, -6], conductor=14, rank=0,
         torsion_order=6, root_number=1, real_period="1.9813419560669",
         regulator="1", tamagawa_product=6, sha_order=1),
    dict(label="37a1", a=[0, 0, 1, -1, 0], conductor=37, rank=1,
         torsion_order=1, root_number=-1, real_period="5.9869172924639",
         regulator="0.051111408239969", tamagawa_product=1, sha_order=1),
]

M_MAX = 240          # Dirichlet coefficients a_n for n <= M_MAX
P_COUNT_MAX = 199    # exact two-way point counts for primes p <= this


def primes_upto(n):
    sieve = [True] * (n + 1)
    out = []
    for i in range(2, n + 1):
        if sieve[i]:
            out.append(i)
            step = i
            start = i * i
            sieve[start:n + 1:step] = [False] * ((n - start) // step + 1)
    return out


def rhs_x(a, x):
    a1, a2, a3, a4, a6 = a
    return x**3 + a2 * x**2 + a4 * x + a6


def lhs_y(a, x, y):
    a1, a2, a3, a4, a6 = a
    return y**2 + a1 * x * y + a3 * y


def count_affine_brute(a, p):
    """Method 1: enumerate every (x, y) in F_p^2 and test the equation."""
    cnt = 0
    for x in range(p):
        r = rhs_x(a, x) % p
        for y in range(p):
            if lhs_y(a, x, y) % p == r:
                cnt += 1
    return cnt


def count_affine_frequency(a, p):
    """Method 2: value-frequency convolution. For each x the equation is
    y^2 + (a1 x + a3) y = rhs(x). Count y solutions from the frequency
    table of the quadratic polynomial in y, a different algorithm from
    pair enumeration."""
    cnt = 0
    a1, a2, a3, a4, a6 = a
    for x in range(p):
        b = (a1 * x + a3) % p
        freq = {}
        for y in range(p):
            v = (y * y + b * y) % p
            freq[v] = freq.get(v, 0) + 1
        cnt += freq.get(rhs_x(a, x) % p, 0)
    return cnt


def count_affine_legendre(a, p):
    """Method 3 (odd p only): complete the square,
    (2y + a1 x + a3)^2 = 4x^3 + b2 x^2 + 2 b4 x + b6 = g(x),
    and count 1 + Legendre(g(x)) values of y for each x."""
    assert p % 2 == 1
    a1, a2, a3, a4, a6 = a
    b2 = a1 * a1 + 4 * a2
    b4 = 2 * a4 + a1 * a3
    b6 = a3 * a3 + 4 * a6
    squares = {(y * y) % p for y in range(p)}
    cnt = 0
    for x in range(p):
        g = (4 * x**3 + b2 * x * x + 2 * b4 * x + b6) % p
        if g == 0:
            cnt += 1
        elif g in squares:
            cnt += 2
    return cnt


def discriminant(a):
    a1, a2, a3, a4, a6 = a
    b2 = a1 * a1 + 4 * a2
    b4 = 2 * a4 + a1 * a3
    b6 = a3 * a3 + 4 * a6
    b8 = a1 * a1 * a6 + 4 * a2 * a6 - a1 * a3 * a4 + a2 * a3 * a3 - a4 * a4
    return -b2 * b2 * b8 - 8 * b4**3 - 27 * b6 * b6 + 9 * b2 * b4 * b6


def a_p_from_count(affine_count, p):
    # Good reduction: #E(F_p) = affine + 1 (point at infinity) = p + 1 - a_p.
    # Multiplicative reduction: affine count includes the singular point,
    # and a_p = +1 (split) or -1 (nonsplit) also equals p - affine_count.
    return p - affine_count


def dirichlet_coefficients(a, conductor, m_max):
    """a_n for n <= m_max from a_p by multiplicativity.
    Good p: a_{p^k} = a_p a_{p^{k-1}} - p a_{p^{k-2}}.
    Bad p (multiplicative here): a_{p^k} = a_p^k."""
    ps = primes_upto(m_max)
    ap = {}
    for p in ps:
        ap[p] = a_p_from_count(count_affine_frequency(a, p), p)
    an = [0] * (m_max + 1)
    an[1] = 1
    spf = [0] * (m_max + 1)
    for p in ps:
        for multiple in range(p, m_max + 1, p):
            if spf[multiple] == 0:
                spf[multiple] = p
    for n in range(2, m_max + 1):
        p = spf[n]
        m = n // p
        if m % p != 0:
            an[n] = an[m] * ap[p]
        elif conductor % p == 0:
            an[n] = an[m] * ap[p]
        else:
            an[n] = ap[p] * an[m] - p * an[m // p]
    return ap, an


def make_L(an, conductor, root_number, m_use):
    """Approximate functional equation. Completed L-function
    Lambda(s) = N^{s/2} (2 pi)^{-s} Gamma(s) L(E, s) satisfies
    Lambda(s) = w Lambda(2 - s), and
    Lambda(s) = sum_n a_n [ c_n^s Gamma(s, alpha n)
                            + w c_n^{2-s} Gamma(2-s, alpha n) ]
    with alpha = 2 pi / sqrt(N), c_n = sqrt(N) / (2 pi n),
    Gamma(s, x) the upper incomplete gamma function.
    Terms decay like exp(-alpha n), so m_use = 240 is far beyond
    40-digit needs for these conductors; stability is checked."""
    alpha = 2 * mp.pi / mp.sqrt(conductor)
    coeffs = [(n, an[n]) for n in range(1, m_use + 1) if an[n] != 0]

    def Lambda(s):
        total = mp.mpc(0)
        for n, a_n in coeffs:
            c = mp.sqrt(conductor) / (2 * mp.pi * n)
            x = alpha * n
            total += a_n * (c**s * mp.gammainc(s, x, mp.inf)
                            + root_number * c**(2 - s)
                            * mp.gammainc(2 - s, x, mp.inf))
        return total

    def L(s):
        return Lambda(s) / (mp.mpf(conductor)**(s / 2)
                            * (2 * mp.pi)**(-s) * mp.gamma(s))

    return L


# Exact rational group law, for torsion orders and the canonical
# height approximation of the rank 1 generator.
def point_add(a, P, Q):
    if P is None:
        return Q
    if Q is None:
        return P
    a1, a2, a3, a4, a6 = [Fraction(v) for v in a]
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and y1 + y2 + a1 * x1 + a3 == 0:
        return None
    if P == Q:
        lam = (3 * x1 * x1 + 2 * a2 * x1 + a4 - a1 * y1) / (2 * y1 + a1 * x1 + a3)
        nu = (-x1**3 + a4 * x1 + 2 * a6 - a3 * y1) / (2 * y1 + a1 * x1 + a3)
    else:
        lam = (y2 - y1) / (x2 - x1)
        nu = (y1 * x2 - y2 * x1) / (x2 - x1)
    x3 = lam * lam + a1 * lam - a2 - x1 - x2
    y3 = -(lam + a1) * x3 - nu - a3
    return (x3, y3)


def point_mul(a, P, k):
    R = None
    Q = P
    while k:
        if k & 1:
            R = point_add(a, R, Q)
        Q = point_add(a, Q, Q)
        k >>= 1
    return R


def on_curve(a, P):
    if P is None:
        return True
    x, y = P
    a1, a2, a3, a4, a6 = [Fraction(v) for v in a]
    return y * y + a1 * x * y + a3 * y == x**3 + a2 * x * x + a4 * x + a6


def small_integer_points(a, bound=30):
    pts = []
    for x in range(-bound, bound + 1):
        for y in range(-bound, bound + 1):
            P = (Fraction(x), Fraction(y))
            if on_curve(a, P):
                pts.append(P)
    return pts


def point_order(a, P, limit=30):
    R = None
    for k in range(1, limit + 1):
        R = point_add(a, R, P)
        if R is None:
            return k
    return None


def canonical_height_approx(a, P, doublings=8):
    """h_hat(P) = limit h(2^n P) / 4^n, h naive log height of x.
    Returns the sequence of approximations."""
    seq = []
    Q = P
    for n in range(doublings + 1):
        x = Q[0]
        h = math.log(max(abs(x.numerator), x.denominator))
        seq.append(h / (4**n))
        Q = point_add(a, Q, Q)
    return seq


def main():
    results = {"accounting": {"solved": 0, "claims": 0},
               "ai_help_declared": True, "curves": []}
    for curve in CURVES:
        a = curve["a"]
        N = curve["conductor"]
        disc = discriminant(a)
        bad_primes = [p for p in primes_upto(1000) if disc % p == 0]

        # Exact two-way (three-way for odd p) point counts.
        counts = {}
        for p in primes_upto(P_COUNT_MAX):
            c1 = count_affine_brute(a, p)
            c2 = count_affine_frequency(a, p)
            assert c1 == c2, (curve["label"], p, c1, c2)
            if p % 2 == 1:
                c3 = count_affine_legendre(a, p)
                assert c1 == c3, (curve["label"], p, c1, c3)
            counts[p] = c1
            if disc % p != 0:
                ap_val = a_p_from_count(c1, p)
                assert abs(ap_val) <= 2 * math.sqrt(p) + 1e-9  # Hasse bound

        ap, an = dirichlet_coefficients(a, N, M_MAX)
        for p in primes_upto(P_COUNT_MAX):
            assert ap[p] == a_p_from_count(counts[p], p)

        # L values by AFE, with truncation stability.
        leading_by_m = {}
        for m_use in (80, 160, 240):
            L = make_L(an, N, curve["root_number"], m_use)
            if curve["rank"] == 0:
                val = L(mp.mpf(1))
            else:
                val = mp.diff(L, mp.mpf(1))
            leading_by_m[m_use] = val
        L_full = make_L(an, N, curve["root_number"], M_MAX)
        L_at_1 = L_full(mp.mpf(1))
        Lprime_at_1 = mp.diff(L_full, mp.mpf(1))
        leading = leading_by_m[240]
        stability = max(abs(leading_by_m[80] - leading),
                        abs(leading_by_m[160] - leading))

        # Partial Euler product at s = 3 as an independent sanity check
        # on the a_p data and the AFE normalisation.
        euler3 = mp.mpf(1)
        for p in primes_upto(P_COUNT_MAX):
            if disc % p == 0:
                euler3 *= 1 / (1 - ap[p] * mp.mpf(p)**(-3))
            else:
                euler3 *= 1 / (1 - ap[p] * mp.mpf(p)**(-3) + mp.mpf(p)**(-5))
        afe3 = L_full(mp.mpf(3))

        # BSD leading coefficient, sourced invariants.
        omega = mp.mpf(curve["real_period"])
        reg = mp.mpf(curve["regulator"])
        rhs = (curve["sha_order"] * omega * reg
               * curve["tamagawa_product"] / curve["torsion_order"]**2)
        sha_implied = (leading * curve["torsion_order"]**2
                       / (omega * reg * curve["tamagawa_product"]))

        # Exact torsion / generator exhibits.
        pts = small_integer_points(a)
        orders = {str(P): point_order(a, P) for P in pts}
        max_finite_order = max([o for o in orders.values() if o] or [0])
        entry = {
            "label": curve["label"],
            "a_invariants": a,
            "conductor": N,
            "discriminant": disc,
            "bad_primes_from_discriminant": bad_primes,
            "rank_sourced": curve["rank"],
            "root_number_sourced": curve["root_number"],
            "torsion_order_sourced": curve["torsion_order"],
            "tamagawa_product_sourced": curve["tamagawa_product"],
            "real_period_sourced": curve["real_period"],
            "regulator_sourced": curve["regulator"],
            "sha_order_sourced": curve["sha_order"],
            "point_counts_checked_primes_upto": P_COUNT_MAX,
            "a_p_first_15_primes": {str(p): ap[p]
                                    for p in primes_upto(50)},
            "L_at_1_afe": mp.nstr(mp.re(L_at_1), 25),
            "Lprime_at_1_afe": mp.nstr(mp.re(Lprime_at_1), 25),
            "leading_coefficient_afe": mp.nstr(mp.re(leading), 25),
            "leading_coefficient_truncation_stability": mp.nstr(stability, 5),
            "bsd_rhs": mp.nstr(rhs, 25),
            "abs_diff_leading_vs_bsd_rhs": mp.nstr(abs(mp.re(leading) - rhs), 5),
            "sha_implied_by_formula": mp.nstr(mp.re(sha_implied), 25),
            "euler_product_s3_primes_upto_199": mp.nstr(euler3, 20),
            "L_at_3_afe": mp.nstr(mp.re(afe3), 20),
            "small_integer_points": [str(P) for P in pts],
            "small_point_orders": orders,
            "max_finite_order_found": max_finite_order,
        }
        if curve["label"] == "37a1":
            gen = (Fraction(0), Fraction(0))
            assert on_curve(a, gen)
            seq = canonical_height_approx(a, gen, doublings=8)
            entry["generator"] = "(0, 0)"
            entry["canonical_height_approx_sequence"] = seq
            entry["canonical_height_approx_final"] = seq[-1]
            entry["regulator_sourced_float"] = float(reg)
        results["curves"].append(entry)
        print(curve["label"],
              "rank", curve["rank"],
              "leading", mp.nstr(mp.re(leading), 18),
              "BSD rhs", mp.nstr(rhs, 18),
              "diff", mp.nstr(abs(mp.re(leading) - rhs), 3),
              "Sha implied", mp.nstr(mp.re(sha_implied), 18),
              "max torsion order found", max_finite_order)

    out = Path(__file__).with_name("results.json")
    out.write_text(json.dumps(results, indent=2) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
