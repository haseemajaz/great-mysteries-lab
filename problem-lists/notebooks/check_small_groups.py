#!/usr/bin/env python3
"""Exact brute-force checks, Kourovka / Sverdlovsk style, small cases only.
AI declared. No open problem is claimed solved. All arithmetic is exact integer
or permutation composition. Re-run: python3 check_small_groups.py
Writes results.json beside this file.
"""
import itertools, json, math, os
from collections import Counter

def perm_compose(p, q):  # apply q then p, tuples are images of 0..n-1
    return tuple(p[q[i]] for i in range(len(p)))

def perm_order(p):
    n = len(p); seen = [False]*n; o = 1
    for i in range(n):
        if not seen[i]:
            j, length = i, 0
            while not seen[j]:
                seen[j] = True; j = p[j]; length += 1
            o = o * length // math.gcd(o, length)
    return o

def group_stats(name, elems, mul, identity):
    orders = Counter()
    for a in elems:
        x, k = a, 1
        while x != identity:
            x = mul(x, a); k += 1
            assert k <= len(elems) + 1, (name, a)
        orders[k] += 1
    exponent = 1
    for k in orders:
        exponent = exponent * k // math.gcd(exponent, k)
    abelian = all(mul(a, b) == mul(b, a) for a in elems for b in elems)
    # Burnside-type identity x^e = identity for every element, checked directly
    def power(a, e):
        x = identity
        for _ in range(e):
            x = mul(x, a)
        return x
    burnside_holds = all(power(a, exponent) == identity for a in elems)
    # exponent 2 implies abelian, checked pair by pair where it applies
    exp2_implies_abelian = None
    if exponent == 2:
        exp2_implies_abelian = all(
            power(mul(a, b), 2) == identity and mul(a, b) == mul(b, a)
            for a in elems for b in elems)
    return {"group": name, "order": len(elems),
            "element_order_counts": {str(k): orders[k] for k in sorted(orders)},
            "exponent": exponent, "abelian": abelian,
            "x_to_exponent_is_identity_for_all_x": burnside_holds,
            "exponent2_pair_check_ab_equals_ba": exp2_implies_abelian}

results = {"declared_ai": True, "claim": "none, small exact checks only",
           "solved": 0, "claims": 0, "groups": []}

# Symmetric groups S3, S4 as permutations
for n in (3, 4):
    elems = list(itertools.permutations(range(n)))
    results["groups"].append(group_stats(
        f"S{n}", elems, perm_compose, tuple(range(n))))

# Elementary abelian 2-group (Z/2)^3, exponent 2
elems = list(itertools.product(range(2), repeat=3))
results["groups"].append(group_stats(
    "(Z/2)^3", elems,
    lambda a, b: tuple((x + y) % 2 for x, y in zip(a, b)), (0, 0, 0)))

# Quaternion group Q8 as pairs (sign, unit), units 0=1,1=i,2=j,3=k
unit_mul = {(0,0):(1,0),(0,1):(1,1),(0,2):(1,2),(0,3):(1,3),
            (1,0):(1,1),(1,1):(-1,0),(1,2):(1,3),(1,3):(-1,2),
            (2,0):(1,2),(2,1):(-1,3),(2,2):(-1,0),(2,3):(1,1),
            (3,0):(1,3),(3,1):(1,2),(3,2):(-1,1),(3,3):(-1,0)}
def q_mul(a, b):
    s, u = unit_mul[(a[1], b[1])]
    return (a[0] * b[0] * s, u)
results["groups"].append(group_stats(
    "Q8", [(s, u) for s in (1, -1) for u in range(4)], q_mul, (1, 0)))

# Heisenberg group mod p, upper triangular 3x3 with unit diagonal, p = 2, 3, 5
for p in (2, 3, 5):
    elems = list(itertools.product(range(p), repeat=3))  # (a,b,c): [[1,a,c],[0,1,b],[0,0,1]]
    def h_mul(x, y, p=p):
        return ((x[0] + y[0]) % p, (x[1] + y[1]) % p,
                (x[2] + y[2] + x[0] * y[1]) % p)
    results["groups"].append(group_stats(
        f"Heisenberg mod {p}", elems, h_mul, (0, 0, 0)))

# All subgroups of S4 by brute force over subsets containing identity is 2^23,
# too blunt; instead generate subgroups from all pairs and collect closures.
s4 = list(itertools.permutations(range(4)))
ident = tuple(range(4))
def closure(gens):
    H = {ident}; frontier = [ident]
    while frontier:
        x = frontier.pop()
        for g in gens:
            y = perm_compose(g, x)
            if y not in H:
                H.add(y); frontier.append(y)
    return frozenset(H)
subgroups = {closure([a, b]) for a in s4 for b in s4}
subgroups.add(frozenset([ident]))
results["s4_subgroups_generated_by_at_most_2_elements"] = {
    "count": len(subgroups),
    "orders_present": sorted({len(H) for H in subgroups}),
    "note": "Every subgroup of S4 is 2-generated except possibly checked here only as generated closures; count is a lower bound style check, not a classification proof."}

# Sverdlovsk-flavoured finite check: all associative binary operations on a
# 3-element set with a zero 0 such that x^3 = 0 for all x (nil index at most 3).
# 3^9 = 19683 tables, exact enumeration.
count_assoc = count_nil = 0
for table in itertools.product(range(3), repeat=9):
    def op(a, b, t=table):
        return t[a * 3 + b]
    if any(op(op(a, b), c) != op(a, op(b, c))
           for a in range(3) for b in range(3) for c in range(3)):
        continue
    count_assoc += 1
    if all(op(op(x, x), x) == 0 and op(0, x) == 0 and op(x, 0) == 0
           for x in range(3)):
        count_nil += 1
results["semigroups_on_3_elements"] = {
    "tables_enumerated": 3 ** 9,
    "associative_tables": count_assoc,
    "associative_with_zero_and_x_cubed_zero_for_all_x": count_nil,
    "note": "Finite toy analogue only. The Sverdlovsk Shevrin-Sapir problem asked for a finitely presented infinite nil semigroup, settled in the literature with x^9 = 0; nothing here touches it."}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
with open(out, "w") as f:
    json.dump(results, f, indent=2)
print(json.dumps(results, indent=2))
