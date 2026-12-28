#!/usr/bin/env python3
"""Exact checkable dent for P versus NP lane. AI help declared.
No claim about P versus NP itself. Two exact computations:
A) Minimum Boolean formula size (basis AND, OR, NOT; literals and constants
   cost 0; each gate costs 1) by exhaustive set enumeration.
   n=3: complete classification of all 256 functions.
   n=4: exact counts up to size 5 and lower bounds for named functions.
B) Deterministic DPLL with unit propagation on structured SAT families,
   every answer verified by brute force enumeration of all assignments.
Counts are exact and deterministic. No randomness except fixed seeds for
random 3-SAT instances, whose answers are still brute force verified.
"""
import itertools, json, random
from pathlib import Path

OUT = Path(__file__).with_name("results.json")

def truth_tables(n):
    # bit r of mask = value on assignment r, variable i is bit i of r
    full = (1 << (1 << n)) - 1
    lits = {}
    for i in range(n):
        m = 0
        for r in range(1 << n):
            if (r >> i) & 1:
                m |= 1 << r
        lits[f"x{i+1}"] = m
        lits[f"not x{i+1}"] = full ^ m
    lits["0"] = 0
    lits["1"] = full
    return full, lits

def formula_levels(n, max_size):
    """Exact minimum formula sizes. E[k] = truth tables whose minimum
    formula size is exactly k; levels[k] = union up to k. Recurrence:
    size k formulas are NOT of an exact size k-1 formula, or AND/OR of
    exact sizes a, b with a+b+1 = k. Pair sets computed with numpy."""
    import numpy as np
    full, lits = truth_tables(n)
    dtype = np.uint64 if n >= 4 else np.uint64
    exact = [set(lits.values())]
    levels = [set(exact[0])]
    for k in range(1, max_size + 1):
        cur = set()
        for m in exact[k - 1]:
            cur.add(full ^ m)
        for a in range(k):
            b = k - 1 - a
            if b < a:
                continue
            A = np.array(sorted(exact[a]), dtype=dtype)
            B = np.array(sorted(exact[b]), dtype=dtype)
            # chunk rows to bound memory
            for i in range(0, len(A), 512):
                chunk = A[i:i + 512]
                cur.update(int(v) for v in np.unique(chunk[:, None] & B[None, :]))
                cur.update(int(v) for v in np.unique(chunk[:, None] | B[None, :]))
        exact.append(cur - levels[-1])
        levels.append(levels[-1] | cur)
        if len(levels[-1]) == 1 << (1 << n):
            break
    return full, levels, exact

def min_size(levels, m):
    for k, s in enumerate(levels):
        if m in s:
            return k
    return None

def reconstruct(n, levels, exact, m):
    """Rebuild one minimum-size witness expression for mask m by searching
    the exact-size splits. Verified separately by evaluation."""
    full, lits = truth_tables(n)
    k = min_size(levels, m)
    assert k is not None
    if k == 0:
        return next(name for name, v in lits.items() if v == m)
    if (full ^ m) in exact[k - 1]:
        return f"NOT({reconstruct(n, levels, exact, full ^ m)})"
    for a in range(k):
        b = k - 1 - a
        for x in sorted(exact[a]):
            # AND: need y in exact[b] with x & y == m
            if m & ~x == 0:
                for y in sorted(exact[b]):
                    if x & y == m:
                        return f"({reconstruct(n, levels, exact, x)} AND {reconstruct(n, levels, exact, y)})"
            # OR: need y in exact[b] with x | y == m
            if x & ~m == 0:
                for y in sorted(exact[b]):
                    if x | y == m:
                        return f"({reconstruct(n, levels, exact, x)} OR {reconstruct(n, levels, exact, y)})"
    raise AssertionError("no witness found")

def named_mask(n, fn):
    m = 0
    for r in range(1 << n):
        bits = [(r >> i) & 1 for i in range(n)]
        if fn(bits):
            m |= 1 << r
    return m

def eval_witness_check(n, witness_expr, mask):
    """Verify a witness expression by direct evaluation on all inputs.
    Only our own generated grammar: x1..xn, 0, 1, NOT(...), (A AND B), (A OR B)."""
    import re
    expr = witness_expr
    expr = re.sub(r"\bAND\b", " and ", expr)
    expr = re.sub(r"\bOR\b", " or ", expr)
    expr = re.sub(r"\bNOT\b", " not ", expr)
    expr = re.sub(r"\bnot x(\d)\b", r"(not x\1)", expr)
    for r in range(1 << n):
        env = {f"x{i+1}": bool((r >> i) & 1) for i in range(n)}
        val = bool(eval(expr, {"__builtins__": {}}, env))  # own generated expr only
        assert val == bool((mask >> r) & 1), (witness_expr, r)
    return True

# ---------- DPLL ----------
def dpll(clauses, nvars):
    """Deterministic DPLL, unit propagation, branch on smallest unassigned
    variable occurring in clauses, try True then False. Returns
    (sat, assignment or None, nodes, decisions)."""
    nodes = 0; decisions = 0
    def simplify(cls, var, val):
        out = []
        for c in cls:
            if (var if val else -var) in c:
                continue
            nc = [l for l in c if l != (-var if val else var)]
            out.append(nc)
        return out
    def solve(cls, assign):
        nonlocal nodes, decisions
        nodes += 1
        # unit propagation loop
        while True:
            if any(len(c) == 0 for c in cls):
                return None
            units = [c[0] for c in cls if len(c) == 1]
            if not units:
                break
            lit = units[0]; var = abs(lit); val = lit > 0
            if var in assign and assign[var] != val:
                return None
            assign = dict(assign); assign[var] = val
            cls = simplify(cls, var, val)
        if not cls:
            return assign
        var = min(abs(l) for c in cls for l in c)
        decisions += 1
        for val in (True, False):
            a2 = dict(assign); a2[var] = val
            res = solve(simplify(cls, var, val), a2)
            if res is not None:
                return res
        return None
    res = solve([list(c) for c in clauses], {})
    return (res is not None), res, nodes, decisions

def brute(clauses, nvars):
    """Exact brute force over all 2^nvars assignments, bit-parallel:
    bit r of a mask records truth under assignment r. Clause masks are
    ORs of literal masks; the solution mask is their AND; its popcount
    is the exact number of satisfying assignments."""
    total = 1 << nvars
    full = (1 << total) - 1
    var_mask = []
    for i in range(nvars):
        # repeating blocks of 2^i zeros then 2^i ones, built by one
        # geometric-series multiplication instead of many shifts
        half = 1 << i
        unit = ((1 << half) - 1) << half
        period_ones = (1 << (2 * half)) - 1
        var_mask.append(unit * (full // period_ones))
    sol = full
    for c in clauses:
        cm = 0
        for l in c:
            vm = var_mask[abs(l) - 1]
            cm |= vm if l > 0 else (full ^ vm)
        sol &= cm
        if sol == 0:
            break
    count = sol.bit_count()
    first = None
    if count:
        r = (sol & -sol).bit_length() - 1
        first = {i + 1: bool((r >> i) & 1) for i in range(nvars)}
    return count, first

def check_instance(name, clauses, nvars):
    sat, assign, nodes, decisions = dpll(clauses, nvars)
    count, _ = brute(clauses, nvars)
    assert sat == (count > 0), name
    if sat:
        full_assign = {i + 1: assign.get(i + 1, False) for i in range(nvars)}
        for c in clauses:
            assert any(full_assign[abs(l)] == (l > 0) for l in c), name
    return {"instance": name, "vars": nvars, "clauses": len(clauses),
            "sat": sat, "solutions_exact": count,
            "brute_assignments_checked": 1 << nvars,
            "dpll_nodes": nodes, "dpll_decisions": decisions,
            "verified_by_brute_force": True}

def php(holes):
    # pigeons = holes+1, var(p,h) = p*holes+h+1
    P = holes + 1
    clauses = []
    for p in range(P):
        clauses.append([p * holes + h + 1 for h in range(holes)])
    for h in range(holes):
        for p, q in itertools.combinations(range(P), 2):
            clauses.append([-(p * holes + h + 1), -(q * holes + h + 1)])
    return clauses, P * holes

def random_3sat(n, ratio, seed):
    rng = random.Random(seed)
    m = int(round(ratio * n)); clauses = []
    for _ in range(m):
        vs = rng.sample(range(1, n + 1), 3)
        clauses.append([v if rng.random() < 0.5 else -v for v in vs])
    return clauses

def chain(n):
    # x1, x1->x2, ..., x(n-1)->xn, plus not xn variant handled by caller flag
    clauses = [[1]] + [[-i, i + 1] for i in range(1, n)]
    return clauses

def main():
    results = {"accounting": {"solved": 0, "claims": 0, "cost_usd": 0,
                              "ai_help_declared": True,
                              "note": "Local exact computation only. No claim about P versus NP."}}

    # A1: n=3 complete
    full3, levels3, exact_sets3 = formula_levels(3, 10)
    exact3 = [len(s) for s in exact_sets3]
    assert len(levels3[-1]) == 256
    assert sum(exact3) == 256
    max_size3 = len(levels3) - 1
    hardest3 = sorted(levels3[-1] - levels3[-2])
    hardest_witnesses = [reconstruct(3, levels3, exact_sets3, m) for m in hardest3[:5]]
    for m, w in zip(hardest3[:5], hardest_witnesses):
        eval_witness_check(3, w, m)
    parity3 = named_mask(3, lambda b: sum(b) % 2 == 1)
    majority3 = named_mask(3, lambda b: sum(b) >= 2)
    results["formula_n3_complete"] = {
        "basis": "AND, OR, NOT; literals and constants cost 0; each gate costs 1",
        "total_functions": 256,
        "exact_count_by_minimum_size": exact3,
        "cumulative_count_by_size": [len(s) for s in levels3],
        "maximum_minimum_size": max_size3,
        "hardest_function_count": len(hardest3),
        "hardest_examples_truth_table_masks": hardest3[:10],
        "hardest_example_witness": hardest_witnesses[0],
        "hardest_witnesses_verified_by_evaluation": min(5, len(hardest3)),
        "parity3_minimum_size": min_size(levels3, parity3),
        "parity3_witness": reconstruct(3, levels3, exact_sets3, parity3),
        "majority3_minimum_size": min_size(levels3, majority3),
        "majority3_witness": reconstruct(3, levels3, exact_sets3, majority3),
    }
    eval_witness_check(3, results["formula_n3_complete"]["parity3_witness"], parity3)
    eval_witness_check(3, results["formula_n3_complete"]["majority3_witness"], majority3)

    # A2: n=4 up to size 5
    full4, levels4, exact_sets4 = formula_levels(4, 5)
    exact4 = [len(s) for s in exact_sets4]
    parity4 = named_mask(4, lambda b: sum(b) % 2 == 1)
    majority4 = named_mask(4, lambda b: sum(b) >= 3)
    and4 = named_mask(4, lambda b: all(b))
    results["formula_n4_up_to_size_5"] = {
        "total_functions": 65536,
        "exact_count_by_minimum_size_up_to_5": exact4,
        "cumulative_count_by_size": [len(s) for s in levels4],
        "functions_requiring_size_at_least_6": 65536 - len(levels4[-1]),
        "parity4_minimum_size_if_at_most_5_else_lower_bound_6": min_size(levels4, parity4),
        "majority4_at_least_3_minimum_size_if_at_most_5_else_lower_bound_6": min_size(levels4, majority4),
        "and4_minimum_size": min_size(levels4, and4),
        "and4_witness": reconstruct(4, levels4, exact_sets4, and4),
    }
    eval_witness_check(4, results["formula_n4_up_to_size_5"]["and4_witness"], and4)
    if min_size(levels4, parity4) is not None:
        w = reconstruct(4, levels4, exact_sets4, parity4)
        eval_witness_check(4, w, parity4)
        results["formula_n4_up_to_size_5"]["parity4_witness"] = w
    if min_size(levels4, majority4) is not None:
        w = reconstruct(4, levels4, exact_sets4, majority4)
        eval_witness_check(4, w, majority4)
        results["formula_n4_up_to_size_5"]["majority4_witness"] = w

    # B: DPLL scaling, all brute verified
    rows = []
    for holes in range(2, 6):  # vars 6,12,20,30: brute 2^30 too big, cap below
        clauses, nv = php(holes)
        if nv <= 22:
            rows.append(check_instance(f"pigeonhole_{holes+1}_pigeons_{holes}_holes_unsat", clauses, nv))
    for n in (10, 14, 18, 22):
        for seed in (1, 2, 3):
            rows.append(check_instance(f"random_3sat_n{n}_ratio4.26_seed{seed}",
                                       random_3sat(n, 4.26, seed), n))
    for n in (10, 16, 22):
        rows.append(check_instance(f"implication_chain_n{n}_sat", chain(n), n))
        rows.append(check_instance(f"implication_chain_n{n}_plus_not_xn_unsat",
                                   chain(n) + [[-n]], n))
    results["dpll_vs_brute_force"] = rows
    results["dpll_summary"] = {
        "instances": len(rows),
        "all_verified_by_brute_force": all(r["verified_by_brute_force"] for r in rows),
        "total_brute_assignments_checked": sum(r["brute_assignments_checked"] for r in rows),
        "total_dpll_nodes": sum(r["dpll_nodes"] for r in rows),
    }
    OUT.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
