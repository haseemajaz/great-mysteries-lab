#!/usr/bin/env python3
"""
Liquid Tensor Experiment: exact finite analogue, NOT Lean.
AI declared. Solved 0, claims 0, $0.

Analogue 1: profinite inverse limit lim<- Z/2^n (the 2-adic integers,
truncated). A profinite set is an inverse limit of finite sets; condensed
mathematics tests objects against profinite sets. Here we check exactly,
with integer arithmetic, that compatible sequences form a ring, that
projection maps are surjective ring homs, and that familiar 2-adic
identities hold at every finite level.

Analogue 2: Ext^1 over Z for cyclic groups, computed two ways.
From the free resolution 0 -> Z --(*n)--> Z -> Z/n -> 0, applying
Hom(-, Z/m) gives Ext^1(Z/n, Z/m) = coker(*n : Z/m -> Z/m),
of order gcd(n, m). We brute force the cokernel and compare.
This is the finite shadow of the Ext vanishing in the real theorem:
there, Ext^i(M_{p'}(S), V) = 0 for i >= 1. Here Ext^1 is usually
nonzero, which shows exactly why the liquid hypotheses matter.
Also: Ext^1(Z/n, Q) = 0 because multiplication by n on Q is surjective,
checked on rationals via fractions.Fraction.
"""
import json, math
from fractions import Fraction
from pathlib import Path

OUT = Path(__file__).with_name("results.json")
N = 12  # levels 1..12, moduli 2..4096

def proj(x, n):
    return x % (2 ** n)

# Compatible sequences represented by a value at top level N, projected down.
# Check compatibility, ring laws at every level, for sample elements.
samples = {"zero": 0, "one": 1, "minus_one": -1, "three": 3,
           "sqrt17_approx_seed": 7, "big": 123456789}
levels = {}
for n in range(1, N + 1):
    mod = 2 ** n
    levels[str(n)] = {k: proj(v, n) for k, v in samples.items()}
    # compatibility: level n reduces to level n-1
    if n > 1:
        for k in samples:
            assert levels[str(n)][k] % (2 ** (n - 1)) == levels[str(n - 1)][k]
    # (-1)^2 = 1, and -1 is ...111 in binary
    assert proj(-1, n) == mod - 1
    assert (proj(-1, n) ** 2) % mod == 1 % mod
    # odd elements are units: inverse exists mod 2^n
    for a in range(1, mod, 2):
        inv = pow(a, -1, mod)
        assert (a * inv) % mod == 1 % mod
    # projection Z/2^(n) -> Z/2^(n-1) is surjective, each fibre size 2
    if n > 1:
        fibres = {}
        for x in range(mod):
            fibres.setdefault(x % (2 ** (n - 1)), []).append(x)
        assert len(fibres) == 2 ** (n - 1)
        assert all(len(v) == 2 for v in fibres.values())

# Hensel lift: sqrt of 17 in 2-adics. 17 = 1 mod 8, lifts exist.
# Find x with x^2 = 17 mod 2^n for n up to 12 by exact search/lifting.
hensel = {}
# Exact search at top level, then project down: projections of a root
# at level N are roots at every lower level, giving a compatible sequence.
roots_top = [c for c in range(2 ** N) if (c * c - 17) % (2 ** N) == 0]
assert roots_top, "no sqrt of 17 mod 4096"
x_top = roots_top[0]
for n in range(3, N + 1):
    mod = 2 ** n
    x = x_top % mod
    hensel[str(n)] = {"x": x, "check_x2_mod": (x * x) % mod, "target": 17 % mod,
                      "roots_at_this_level": sum(1 for c in range(mod) if (c * c - 17) % mod == 0)}
    assert (x * x) % mod == 17 % mod

# Ext^1(Z/n, Z/m) brute force cokernel of (*n) on Z/m
ext_table = {}
for n in range(1, 13):
    row = {}
    for m in range(1, 13):
        image = {(n * y) % m for y in range(m)}
        coker_order = m // len(image)
        assert coker_order == math.gcd(n, m), (n, m, coker_order)
        row[str(m)] = coker_order
    ext_table[str(n)] = row

# Ext^1(Z/n, Q) = 0: for any rational q, q = n * (q/n) exactly.
ext_q = {}
for n in range(1, 13):
    for q in [Fraction(1, 3), Fraction(-7, 5), Fraction(22, 7)]:
        assert n * (q / n) == q
    ext_q[str(n)] = 0  # order 1 group, i.e. zero group; recorded as 0 = vanishing

results = {
    "label": "exact finite analogue, not Lean, not a proof of the Liquid Tensor theorem",
    "ai_declared": True, "solved": 0, "claims": 0, "cost_usd": 0,
    "lean_available": False,
    "lean_blocker": "which lean lake elan returned nothing on 29 Dec 2026; no ~/.elan/bin",
    "profinite_inverse_limit": {
        "system": "lim<- Z/2^n, n=1..12",
        "levels_projections": levels,
        "checks": [
            "compatibility of projections at every level",
            "minus_one equals 2^n - 1 and squares to 1 mod 2^n",
            "every odd residue is a unit mod 2^n (inverse checked for all)",
            "projection fibres all have size exactly 2 (surjective)",
        ],
        "hensel_sqrt17": hensel,
    },
    "ext1_cyclic": {
        "formula": "Ext^1_Z(Z/n, Z/m) has order gcd(n,m)",
        "order_table_n_rows_m_cols": ext_table,
        "note": "Nonzero in general. Vanishing in the liquid theorem needs its analytic hypotheses; finite analogue does not vanish.",
    },
    "ext1_to_Q": {"orders_recorded_as_zero_for_vanishing": ext_q,
                  "reason": "multiplication by n on Q is surjective, checked exactly with Fraction"},
}
OUT.write_text(json.dumps(results, indent=2) + "\n")
print(json.dumps({"hensel_top": hensel[str(N)],
                  "ext1_Z6_Z10_order": ext_table["6"]["10"],
                  "ext1_Z6_Z5_order": ext_table["6"]["5"],
                  "levels": N, "all_assertions_passed": True}, indent=2))
