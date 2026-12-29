#!/usr/bin/env python3
"""Exact finite field point counts checking Weil conjectures for curves.

AI declared. Solved 0, claims 0, $0. Public local computation only.
Curves: elliptic y^2 = x^3 + A x + B (genus 1) and hyperelliptic
y^2 = f(x), deg f = 5 separable (genus 2), over F_p and F_{p^n}.
Method 1: brute force enumeration (square table over the field).
Method 2 (independent recount): quadratic character sum,
  N = q + 1 + sum_x chi(f(x)), chi(a) = a^((q-1)/2) in {-1,0,1}.
Checks: Hasse-Weil bound, zeta numerator from N_1 (and N_2 for genus 2),
prediction of N_n for n >= 2 (genus 1) and n >= 3 (genus 2) against
brute force over extension fields, reciprocal roots |alpha| = sqrt(p),
functional equation coefficient symmetry and exact rational values.
Stdlib only. All counts are exact integers.
"""
import cmath
import json
import math
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


# ---------- polynomials over F_p (coeff lists, low to high) ----------
def trim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def poly_mod(a, mod, p):
    a = [c % p for c in a]
    dm = len(mod) - 1
    while len(a) - 1 >= dm and any(a):
        k = len(a) - 1 - dm
        c = a[-1]  # mod is monic
        for i in range(dm + 1):
            a[k + i] = (a[k + i] - c * mod[i]) % p
        a = trim(a)
        if len(a) == 1 and a[0] == 0:
            break
    return trim(a + [0] * (dm - len(a))) if dm else [0]


def poly_divides(d, f, p):
    return all(c == 0 for c in poly_mod(f, d, p))


def find_irreducible(p, n):
    if n == 1:
        return [0, 1]
    for coeffs in product(range(p), repeat=n):
        cand = list(coeffs) + [1]
        ok = True
        for deg in range(1, n // 2 + 1):
            for dc in product(range(p), repeat=deg):
                if poly_divides(list(dc) + [1], cand, p):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return cand
    raise ValueError("no irreducible found")


class GF:
    """F_{p^n} as F_p[t] / (irreducible), elements are tuples length n."""

    def __init__(self, p, n):
        self.p, self.n, self.q = p, n, p ** n
        self.mod = find_irreducible(p, n)
        self.zero = tuple([0] * n)
        self.one = tuple([1] + [0] * (n - 1))
        self.elems = list(product(range(p), repeat=n))

    def add(self, a, b):
        return tuple((x + y) % self.p for x, y in zip(a, b))

    def mul(self, a, b):
        if a == self.zero or b == self.zero:
            return self.zero
        raw = [0] * (2 * self.n - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                raw[i + j] = (raw[i + j] + x * y) % self.p
        r = poly_mod(raw, self.mod, self.p)
        return tuple((r + [0] * self.n)[: self.n])

    def pow(self, a, e):
        r = self.one
        while e:
            if e & 1:
                r = self.mul(r, a)
            a = self.mul(a, a)
            e >>= 1
        return r

    def const(self, c):
        return tuple([c % self.p] + [0] * (self.n - 1))

    def eval_poly(self, coeffs, x):
        r = self.zero
        for c in reversed(coeffs):
            r = self.add(self.mul(r, x), self.const(c))
        return r

    def chi(self, a):
        if a == self.zero:
            return 0
        v = self.pow(a, (self.q - 1) // 2)
        assert v in (self.one, self.const(-1)), "chi not plus or minus 1"
        return 1 if v == self.one else -1


def count_brute(gf, coeffs):
    """Method 1: square table, count y for each x, plus point at infinity."""
    sq = {}
    for y in gf.elems:
        s = gf.mul(y, y)
        sq[s] = sq.get(s, 0) + 1
    return 1 + sum(sq.get(gf.eval_poly(coeffs, x), 0) for x in gf.elems)


def count_character(gf, coeffs):
    """Method 2: independent recount by quadratic character sum."""
    return gf.q + 1 + sum(gf.chi(gf.eval_poly(coeffs, x)) for x in gf.elems)


def poly_gcd_deg(a, b, p):
    a, b = trim([c % p for c in a]), trim([c % p for c in b])
    while any(b):
        if len(a) < len(b):
            a, b = b, a
            continue
        inv = pow(b[-1], -1, p)
        r = list(a)
        while len(r) >= len(b) and any(r):
            k = len(r) - 1 - (len(b) - 1)
            c = r[-1] * inv % p
            for i in range(len(b)):
                r[k + i] = (r[k + i] - c * b[i]) % p
            r = trim(r)
        a, b = b, r
    return len(a) - 1


def separable(coeffs, p):
    deriv = [(i * coeffs[i]) % p for i in range(1, len(coeffs))]
    return poly_gcd_deg(coeffs, deriv, p) == 0


def durand_kerner(coeffs, iters=400):
    """Complex roots of polynomial with coeffs low to high (float check only)."""
    d = len(coeffs) - 1
    lead = coeffs[-1]
    c = [complex(x / lead) for x in coeffs]
    roots = [cmath.exp(2j * math.pi * k / d + 0.3j) * 1.7 for k in range(d)]
    for _ in range(iters):
        new = []
        for i, r in enumerate(roots):
            val = sum(c[k] * r ** k for k in range(d + 1))
            den = 1 + 0j
            for j, s in enumerate(roots):
                if j != i:
                    den *= r - s
            new.append(r - val / den)
        if max(abs(a - b) for a, b in zip(new, roots)) < 1e-14:
            roots = new
            break
        roots = new
    return roots


def power_sums_from_coeffs(coeffs, upto):
    """s_n = sum alpha_i^n where P(T) = prod(1 - alpha_i T), Newton identities."""
    d = len(coeffs) - 1
    e = [(-1) ** k * coeffs[k] for k in range(d + 1)]  # elementary symmetric
    s = [0] * (upto + 1)
    for n in range(1, upto + 1):
        # Newton: s_n - e1 s_{n-1} + ... + (-1)^n n e_n = 0 (n<=d)
        # recurrence s_n = e1 s_{n-1} - e2 s_{n-2} + ... (n>d)
        if n <= d:
            acc = (-1) ** (n - 1) * n * e[n]
            for k in range(1, n):
                acc += (-1) ** (k - 1) * e[k] * s[n - k]
            s[n] = acc
        else:
            s[n] = sum((-1) ** (k - 1) * e[k] * s[n - k] for k in range(1, d + 1))
    return s


def zeta_value(coeffs_num, p, t):
    """Z(T) = P(T) / ((1-T)(1-pT)) as exact Fraction at rational t."""
    num = sum(Fraction(c) * t ** k for k, c in enumerate(coeffs_num))
    return num / ((1 - t) * (1 - p * t))


def functional_equation_ok(coeffs_num, p, genus):
    """Coefficient symmetry c_{2g-k} = p^{g-k} c_k, plus exact values:
    Z(1/(pT)) = Z(T) for genus 1 (chi=0); genus 2 chi=-2 gives
    Z(1/(pT)) = p^{-1} T^{-2} Z(T) with sign +1. Checked at rationals."""
    d = 2 * genus
    sym = all(coeffs_num[d - k] == p ** (genus - k) * coeffs_num[k]
              for k in range(genus + 1))
    chi = 2 - 2 * genus
    vals = True
    for t in (Fraction(1, 9), Fraction(2, 11), Fraction(-1, 5)):
        lhs = zeta_value(coeffs_num, p, 1 / (p * t))
        # chi is even for curves, so p^(chi/2) is rational
        rhs = Fraction(p ** (chi // 2)) * t ** chi * zeta_value(coeffs_num, p, t) \
            if chi >= 0 else Fraction(1, p ** (-chi // 2)) * t ** chi * zeta_value(coeffs_num, p, t)
        vals = vals and (lhs == rhs)
    return sym and vals


def main():
    elliptic = [(-1, 0), (0, 1), (1, 1), (2, 3), (-2, 2)]
    primes_e = [5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]
    ext_e = [(5, 2), (5, 3), (5, 4), (7, 2), (7, 3), (11, 2), (13, 2)]
    genus2 = [
        [1, 1, 0, 0, 0, 1],    # x^5 + x + 1
        [0, -1, 0, 0, 0, 1],   # x^5 - x
        [1, 2, 0, 1, 0, 1],    # x^5 + x^3 + 2x + 1
        [2, 0, 1, 0, 0, 1],    # x^5 + x^2 + 2
    ]
    primes_g2 = [5, 7, 11, 13, 17, 19, 23]
    ext_g2 = [(5, 2), (5, 3), (5, 4), (7, 2), (7, 3), (11, 2), (13, 2)]

    cases = []
    stats = dict(elliptic_cases=0, genus2_cases=0, extension_counts=0,
                 recount_mismatches=0, hasse_violations=0,
                 prediction_mismatches=0, max_root_modulus_rel_err=0.0,
                 functional_equation_failures=0, max_abs_a_over_2sqrtp=0.0)

    for A, B in elliptic:
        coeffs = [B, A, 0, 1]
        for p in primes_e:
            if (4 * A ** 3 + 27 * B ** 2) % p == 0:
                continue
            gf = GF(p, 1)
            n1 = count_brute(gf, coeffs)
            n1b = count_character(gf, coeffs)
            stats["recount_mismatches"] += n1 != n1b
            a = p + 1 - n1
            bound_ok = a * a <= 4 * p
            stats["hasse_violations"] += not bound_ok
            stats["max_abs_a_over_2sqrtp"] = max(
                stats["max_abs_a_over_2sqrtp"], abs(a) / (2 * math.sqrt(p)))
            num = [1, -a, p]  # P_1(T) = 1 - a T + p T^2
            # reciprocal roots alpha: roots of T^2 P(1/T) = T^2 - a T + p
            alphas = durand_kerner([p, -a, 1])
            rel = max(abs(abs(al) - math.sqrt(p)) / math.sqrt(p) for al in alphas)
            stats["max_root_modulus_rel_err"] = max(
                stats["max_root_modulus_rel_err"], rel)
            fe = functional_equation_ok(num, p, 1)
            stats["functional_equation_failures"] += not fe
            s = power_sums_from_coeffs(num, 4)
            ext = {}
            for (pp, n) in ext_e:
                if pp != p:
                    continue
                gfn = GF(p, n)
                nn = count_brute(gfn, coeffs)
                nnb = count_character(gfn, coeffs)
                stats["recount_mismatches"] += nn != nnb
                stats["extension_counts"] += 1
                pred = p ** n + 1 - s[n]
                stats["prediction_mismatches"] += nn != pred
                ext[str(n)] = dict(q=p ** n, N=nn, predicted=pred)
            stats["elliptic_cases"] += 1
            cases.append(dict(kind="elliptic", A=A, B=B, p=p, N1=n1, a_p=a,
                              hasse_ok=bound_ok, numerator=num,
                              root_moduli=[abs(al) for al in alphas],
                              sqrt_p=math.sqrt(p), extensions=ext))

    for coeffs in genus2:
        for p in primes_g2:
            if not separable(coeffs, p):
                continue
            gf = GF(p, 1)
            n1 = count_brute(gf, coeffs)
            stats["recount_mismatches"] += n1 != count_character(gf, coeffs)
            # need N_2 to fix c_2; brute over F_{p^2} for every case
            gf2 = GF(p, 2)
            n2 = count_brute(gf2, coeffs)
            stats["recount_mismatches"] += n2 != count_character(gf2, coeffs)
            stats["extension_counts"] += 1
            s1 = p + 1 - n1
            sum_sq = p * p + 1 - n2
            assert (s1 * s1 - sum_sq) % 2 == 0
            e2 = (s1 * s1 - sum_sq) // 2
            num = [1, -s1, e2, -p * s1, p * p]  # functional eq shape, g=2
            # Hasse-Weil: |N1 - (p+1)| <= 2g sqrt(p) = 4 sqrt(p)
            bound_ok = (n1 - p - 1) ** 2 <= 16 * p
            stats["hasse_violations"] += not bound_ok
            alphas = durand_kerner(list(reversed(num)))  # T^4 - s1 T^3 + ... + p^2
            rel = max(abs(abs(al) - math.sqrt(p)) / math.sqrt(p) for al in alphas)
            stats["max_root_modulus_rel_err"] = max(
                stats["max_root_modulus_rel_err"], rel)
            fe = functional_equation_ok(num, p, 2)
            stats["functional_equation_failures"] += not fe
            s = power_sums_from_coeffs(num, 4)
            ext = {"2": dict(q=p * p, N=n2, predicted=p * p + 1 - s[2],
                             used_to_fit=True)}
            for (pp, n) in ext_g2:
                if pp != p or n == 2:
                    continue
                gfn = GF(p, n)
                nn = count_brute(gfn, coeffs)
                stats["recount_mismatches"] += nn != count_character(gfn, coeffs)
                stats["extension_counts"] += 1
                pred = p ** n + 1 - s[n]
                stats["prediction_mismatches"] += nn != pred
                ext[str(n)] = dict(q=p ** n, N=nn, predicted=pred)
            stats["genus2_cases"] += 1
            cases.append(dict(kind="genus2", coeffs=coeffs, p=p, N1=n1, N2=n2,
                              hasse_weil_ok=bound_ok, numerator=num,
                              root_moduli=[abs(al) for al in alphas],
                              sqrt_p=math.sqrt(p), extensions=ext))

    out = dict(
        lane="Great Mysteries Lab three pillars: Weil conjectures",
        ai_declared=True, solved=0, claims=0, earnings_usd=0,
        method="exact brute force over F_p and F_{p^n}, independent character sum recount",
        stats=stats, cases=cases)
    (HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    for c in cases:
        if c["extensions"]:
            print(c["kind"], c.get("A", c.get("coeffs")), "p=", c["p"],
                  "N1=", c["N1"], "num=", c["numerator"],
                  "ext=", {k: v["N"] for k, v in c["extensions"].items()})


if __name__ == "__main__":
    main()
