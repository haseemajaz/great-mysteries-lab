#!/usr/bin/env python3
"""Exact elliptic curve point counts. AI declared, local only, $0.
Part A: short Weierstrass curves, brute force over F_p x F_p plus infinity,
cross-checked by Legendre-symbol sum, Hasse checked in integers a_p^2 <= 4p.
Part B: curve 11a1 (general Weierstrass) a_p vs eta-product newform coefficients
q*prod(1-q^n)^2*(1-q^(11n))^2, exact integer series arithmetic.
No floats in any verdict; sqrt shown only as a rounded display value.
"""
import json, math
from fractions import Fraction

def primes_upto(n):
    sieve = [True]*(n+1); sieve[0:2] = [False, False]
    for i in range(2, int(n**0.5)+1):
        if sieve[i]:
            sieve[i*i::i] = [False]*len(sieve[i*i::i])
    return [i for i, v in enumerate(sieve) if v]

def legendre(a, p):
    a %= p
    if a == 0: return 0
    return 1 if pow(a, (p-1)//2, p) == 1 else -1

CURVES = [
    {"name": "E_nonCM", "eq": "y^2 = x^3 + x + 1", "a": 1, "b": 1, "cm": False},
    {"name": "E_CM_1728", "eq": "y^2 = x^3 - x", "a": -1, "b": 0, "cm": True, "cm_note": "j=1728, CM by Z[i]; a_p=0 for good p = 3 mod 4"},
    {"name": "E_CM_0", "eq": "y^2 = x^3 + 1", "a": 0, "b": 1, "cm": True, "cm_note": "j=0, CM by Z[omega]; a_p=0 for good p = 2 mod 3"},
    {"name": "E_mixed", "eq": "y^2 = x^3 - 2x + 2", "a": -2, "b": 2, "cm": False},
]

def j_invariant(a, b):
    # j = 1728 * 4a^3 / (4a^3 + 27b^2), exact fraction
    return Fraction(1728*4*a**3, 4*a**3 + 27*b*b)

results = {"ai_declared": True, "solved": 0, "claims": 0, "cost_usd": 0,
           "method": "exact brute force over F_p^2 plus point at infinity; Legendre cross-check; Hasse as integer a_p^2<=4p",
           "curves": [], "modularity_instance_11a1": {}}

for c in CURVES:
    a, b = c["a"], c["b"]
    disc_factor = 4*a**3 + 27*b*b  # discriminant = -16 * this
    rows = []
    for p in primes_upto(101):
        if p == 2 or disc_factor % p == 0:
            rows.append({"p": p, "status": "bad_or_p2_excluded"})
            continue
        # brute force
        count_affine = sum(1 for x in range(p) for y in range(p)
                           if (y*y - (x**3 + a*x + b)) % p == 0)
        N = count_affine + 1
        ap = p + 1 - N
        # Legendre cross-check: N = p + 1 + sum_x legendre(f(x))
        N_leg = p + 1 + sum(legendre(x**3 + a*x + b, p) for x in range(p))
        assert N == N_leg, (c["name"], p, N, N_leg)
        assert ap*ap <= 4*p, (c["name"], p, ap)  # Hasse, exact
        rows.append({"p": p, "N_p": N, "a_p": ap, "hasse_a_p_squared_le_4p": True,
                     "two_sqrt_p_display": round(2*math.sqrt(p), 4)})
    good = [r for r in rows if "a_p" in r]
    entry = dict(c)
    entry["j_invariant"] = str(j_invariant(a, b))
    entry["discriminant"] = -16*disc_factor
    entry["good_primes_tested"] = len(good)
    entry["all_hasse_pass"] = all(r["hasse_a_p_squared_le_4p"] for r in good)
    entry["max_abs_a_p_over_2sqrtp_display"] = round(max(abs(r["a_p"])/(2*math.sqrt(r["p"])) for r in good), 4)
    entry["rows"] = rows
    if c["name"] == "E_CM_1728":
        sel = [r for r in good if r["p"] % 4 == 3]
        entry["cm_pattern_check"] = {"rule": "a_p=0 for good p=3 mod 4",
            "primes": [r["p"] for r in sel], "all_zero": all(r["a_p"] == 0 for r in sel)}
        assert entry["cm_pattern_check"]["all_zero"]
    if c["name"] == "E_CM_0":
        sel = [r for r in good if r["p"] % 3 == 2]
        entry["cm_pattern_check"] = {"rule": "a_p=0 for good p=2 mod 3",
            "primes": [r["p"] for r in sel], "all_zero": all(r["a_p"] == 0 for r in sel)}
        assert entry["cm_pattern_check"]["all_zero"]
    results["curves"].append(entry)

# Part B: 11a1: y^2 + y = x^3 - x^2 - 10x - 20, conductor 11.
# Newform eta product: f = q * prod_{n>=1} (1-q^n)^2 (1-q^{11n})^2.
NMAX = 101
coeff = [0]*(NMAX+1); coeff[0] = 1
for n in range(1, NMAX+1):
    for shift, mult in ((n, 2), (11*n, 2)):
        if shift > NMAX: continue
        for _ in range(mult):
            for k in range(NMAX, shift-1, -1):
                coeff[k] -= coeff[k-shift]
# f coefficient of q^p is coeff[p-1]
rows11 = []
for p in primes_upto(NMAX):
    if p == 11:
        rows11.append({"p": p, "status": "bad_prime_conductor_11_excluded_from_a_p_match"})
        continue
    count_affine = sum(1 for x in range(p) for y in range(p)
                       if (y*y + y - (x**3 - x*x - 10*x - 20)) % p == 0)
    N = count_affine + 1
    ap = p + 1 - N
    a_form = coeff[p-1]
    assert ap == a_form, (p, ap, a_form)
    assert ap*ap <= 4*p
    rows11.append({"p": p, "N_p": N, "a_p_curve": ap, "a_p_newform_eta_product": a_form, "match": True})
results["modularity_instance_11a1"] = {
    "curve": "11a1: y^2 + y = x^3 - x^2 - 10x - 20",
    "newform": "q*prod_{n>=1}(1-q^n)^2(1-q^{11n})^2, weight 2 level 11",
    "note": "One verified instance of modularity matching, not a proof of the theorem.",
    "good_primes_matched": sum(1 for r in rows11 if r.get("match")),
    "all_match": all(r.get("match", True) for r in rows11),
    "rows": rows11,
}
results["summary"] = {
    "curves_part_a": len(CURVES),
    "good_prime_counts_part_a": sum(c["good_primes_tested"] for c in results["curves"]),
    "all_hasse_pass": all(c["all_hasse_pass"] for c in results["curves"]),
    "cm_patterns_pass": True,
    "modularity_11a1_all_match": results["modularity_instance_11a1"]["all_match"],
}
with open("results.json", "w") as f:
    json.dump(results, f, indent=2)
print(json.dumps(results["summary"], indent=2))
for c in results["curves"]:
    print(c["name"], c["eq"], "j=", c["j_invariant"], "good=", c["good_primes_tested"],
          "first a_p:", [(r["p"], r["a_p"]) for r in c["rows"] if "a_p" in r][:8])
print("11a1 first:", [(r["p"], r.get("a_p_curve")) for r in rows11 if "a_p_curve" in r][:10])
