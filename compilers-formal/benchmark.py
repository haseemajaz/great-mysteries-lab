"""Benchmarks and verification runs for the verified optimiser.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI). Writes results.json. No network, $0.
"""

import itertools
import json
import random
import time

import numpy as np

from optimiser import (C, V, check_exhaustive8, check_normal_form,
                       check_random, cost, evaluate, nodes, optimise,
                       show, signature8, swar_signature8, variables)

x, y, z = V("x"), V("y"), V("z")
RESULTS = {}


def gen_expr(rng, depth, varnames, ring_only=False):
    if depth == 0 or rng.random() < 0.25:
        if rng.random() < 0.6:
            return V(rng.choice(varnames))
        return C(rng.choice([0, 1, 2, 3, 4, 5, 7, 8, 10, 15, 16, 31,
                             100, 255, -1, -2]))
    if rng.random() < 0.12:
        return (rng.choice(["neg", "not"] if not ring_only else ["neg"]),
                gen_expr(rng, depth - 1, varnames, ring_only))
    if ring_only:
        op = rng.choice(["add", "add", "sub", "mul", "mul"])
    else:
        op = rng.choice(["add", "add", "sub", "mul", "mul", "and", "or",
                         "xor", "shl", "shr", "div", "mod"])
    a = gen_expr(rng, depth - 1, varnames, ring_only)
    if op in ("shl", "shr"):
        return (op, a, C(rng.randrange(0, 8)))
    if op in ("div", "mod"):
        return (op, a, C(rng.choice([2, 3, 4, 5, 7, 8, 10, 16])))
    return (op, a, gen_expr(rng, depth - 1, varnames, ring_only))


def bloat(rng, e):
    """Wrap e in semantics-preserving redundancy."""
    for _ in range(rng.randrange(1, 4)):
        kind = rng.randrange(6)
        if kind == 0:
            e = ("add", e, C(0))
        elif kind == 1:
            e = ("mul", C(1), e)
        elif kind == 2:
            e = ("neg", ("neg", e))
        elif kind == 3:
            v = V(rng.choice(["x", "y"]))
            e = ("add", e, ("sub", v, v))
        elif kind == 4:
            c = rng.randrange(1, 50)
            e = ("sub", ("add", e, C(c)), C(c))
        else:
            e = ("or", e, C(0))
    return e


def corpus_benchmark():
    rng = random.Random(20261227)
    out = {}
    for label, varnames, ring in [("ring_3var", ["x", "y", "z"], True),
                                  ("full_2var", ["x", "y"], False),
                                  ("full_3var", ["x", "y", "z"], False)]:
        exprs = [gen_expr(rng, 4, varnames, ring) for _ in range(2000)]
        bloated = [bloat(rng, e) for e in exprs]
        for width in (8, 32):
            t0 = time.perf_counter()
            opts = [optimise(e, width) for e in bloated]
            t_opt = time.perf_counter() - t0
            n0 = sum(nodes(e) for e in bloated)
            n1 = sum(nodes(e) for e in opts)
            c0 = sum(cost(e) for e in bloated)
            c1 = sum(cost(e) for e in opts)
            worse = sum(1 for a, b in zip(bloated, opts) if cost(b) > cost(a))
            raw_opts = [optimise(e, width) for e in exprs]
            rn0 = sum(nodes(e) for e in exprs)
            rn1 = sum(nodes(e) for e in raw_opts)
            rc0 = sum(cost(e) for e in exprs)
            rc1 = sum(cost(e) for e in raw_opts)
            out[f"{label}_w{width}"] = {
                "raw_node_reduction_pct": round(100 * (1 - rn1 / rn0), 2),
                "raw_cost_reduction_pct": round(100 * (1 - rc1 / rc0), 2),
                "exprs": len(exprs), "nodes_before": n0, "nodes_after": n1,
                "node_reduction_pct": round(100 * (1 - n1 / n0), 2),
                "cost_before": c0, "cost_after": c1,
                "cost_reduction_pct": round(100 * (1 - c1 / c0), 2),
                "optimise_seconds": round(t_opt, 3),
                "cost_worse_count": worse,
            }
    RESULTS["corpus"] = out
    return out


def verification_runs():
    rng = random.Random(777)
    out = {}
    # 1. Exhaustive width-8 proof for optimiser output, 2-var full
    #    language and 3-var ring language (sampled: 3-var truth
    #    table is 16.7M entries).
    checked = mismatches = 0
    t0 = time.perf_counter()
    for _ in range(300):
        e = bloat(rng, gen_expr(rng, 4, ["x", "y"]))
        ok, cex = check_exhaustive8(e, optimise(e, 8))
        checked += 1
        mismatches += 0 if ok else 1
    out["exhaustive8_2var"] = {"checked": checked, "mismatches": mismatches,
                               "seconds": round(time.perf_counter() - t0, 2)}
    checked = mismatches = 0
    t0 = time.perf_counter()
    for _ in range(20):
        e = bloat(rng, gen_expr(rng, 3, ["x", "y", "z"], ring_only=True))
        ok, cex = check_exhaustive8(e, optimise(e, 8))
        checked += 1
        mismatches += 0 if ok else 1
    out["exhaustive8_3var_ring"] = {
        "checked": checked, "mismatches": mismatches,
        "seconds": round(time.perf_counter() - t0, 2)}
    # 2. Normal-form proof for ring fragment at width 32 and
    #    unbounded: optimiser output must have identical normal
    #    form whenever the output stays in the ring fragment.
    proved = left_fragment = failed = 0
    for _ in range(2000):
        e = bloat(rng, gen_expr(rng, 4, ["x", "y", "z"], ring_only=True))
        for width in (32, None):
            o = optimise(e, width)
            verdict = check_normal_form(e, o, width)
            if verdict is True:
                proved += 1
            elif verdict is None:
                left_fragment += 1  # strength reduction introduced shifts
            else:
                failed += 1
    out["normal_form_ring"] = {"proved": proved,
                               "left_fragment_shift_introduced": left_fragment,
                               "failed": failed}
    # 3. Random differential testing at width 32, full language.
    #    Testing, not proof.
    checked = mismatches = 0
    for _ in range(2000):
        e = bloat(rng, gen_expr(rng, 4, ["x", "y", "z"]))
        ok, cex = check_random(e, optimise(e, 32), width=32,
                               trials=200, seed=rng.randrange(10**6))
        checked += 1
        mismatches += 0 if ok else 1
    out["random32_differential"] = {"checked": checked,
                                    "mismatches": mismatches,
                                    "trials_each_plus_edges": 200}
    # 4. Cross-check the two exhaustive evaluators against each
    #    other on random expressions (no div/mod: SWAR lacks them).
    agree = disagree = 0
    for _ in range(200):
        e = gen_expr(rng, 3, ["x", "y"])
        if any(op in show(e) for op in ("/", "%")):
            continue
        vs = sorted(variables(e))
        if signature8(e, vs) == swar_signature8(e, vs):
            agree += 1
        else:
            disagree += 1
    out["numpy_vs_swar"] = {"agree": agree, "disagree": disagree}
    RESULTS["verification"] = out
    return out


def trap_suite():
    """Plausible but wrong rewrites must be disproved with a
    counterexample; tricky true ones must be proved."""
    wrong = [
        ("(x << 1) >> 1 = x", ("shr", ("shl", x, C(1)), C(1)), x),
        ("(x + y) >> 1 = (x >> 1) + (y >> 1)",
         ("shr", ("add", x, y), C(1)),
         ("add", ("shr", x, C(1)), ("shr", y, C(1)))),
        ("x * 2 / 2 = x (width 8 overflow)",
         ("div", ("mul", C(2), x), C(2)), x),
        ("(x >> 1) << 1 = x", ("shl", ("shr", x, C(1)), C(1)), x),
        ("x - y = -(y - x) is true, but x - y = y - x is not",
         ("sub", x, y), ("sub", y, x)),
        ("(x & y) | x = y (absorption misapplied)",
         ("or", ("and", x, y), x), y),
        ("x / 3 = x >> 1 (rounding)", ("div", x, C(3)), ("shr", x, C(1))),
        ("(x % 8) + (x / 8) = x",
         ("add", ("mod", x, C(8)), ("div", x, C(8))), x),
    ]
    right = [
        ("(x ^ y) + 2*(x & y) = x + y",
         ("add", ("xor", x, y), ("mul", C(2), ("and", x, y))),
         ("add", x, y)),
        ("(x | y) + (x & y) = x + y",
         ("add", ("or", x, y), ("and", x, y)), ("add", x, y)),
        ("x + ~x = 255 at width 8", ("add", x, ("not", x)), C(255)),
        ("128*x*(x-1) = 0 at width 8, normal form cannot prove it",
         ("mul", C(128), ("mul", x, ("sub", x, C(1)))), C(0)),
        ("(x << 3) >> 3 = x & 31 at width 8",
         ("shr", ("shl", x, C(3)), C(3)), ("and", x, C(31))),
        ("x ^ (x >> 4) ^ (x >> 4) = x",
         ("xor", ("xor", x, ("shr", x, C(4))), ("shr", x, C(4))), x),
    ]
    out = {"wrong_rewrites": [], "true_rewrites": []}
    for name, a, b in wrong:
        ok, cex = check_exhaustive8(a, b)
        out["wrong_rewrites"].append(
            {"claim": name, "equal": ok, "counterexample": cex})
    for name, a, b in right:
        ok, cex = check_exhaustive8(a, b)
        nf = check_normal_form(a, b, 8)
        out["true_rewrites"].append(
            {"claim": name, "equal_exhaustive8": ok,
             "normal_form_verdict": nf})
    RESULTS["traps"] = out
    return out


def checker_timing():
    out = {}
    for vs in (["x", "y"], ["x", "y", "z"]):
        e = ("add", ("mul", x, y),
             ("xor", z if len(vs) == 3 else y, ("shr", x, C(2))))
        t0 = time.perf_counter()
        signature8(e, vs)
        out[f"numpy_{len(vs)}var_seconds"] = round(time.perf_counter() - t0, 4)
    e2 = ("add", ("mul", x, y), ("xor", y, ("shr", x, C(2))))
    t0 = time.perf_counter()
    swar_signature8(e2, ["x", "y"])
    out["swar_2var_seconds"] = round(time.perf_counter() - t0, 4)
    # Scalar Python exhaustive baseline, 2 vars, small expression
    t0 = time.perf_counter()
    s = bytes(evaluate(e2, {"x": a, "y": b}, 8)
              for a in range(256) for b in range(256))
    out["scalar_2var_seconds"] = round(time.perf_counter() - t0, 4)
    out["scalar_matches_numpy"] = s == signature8(e2, ["x", "y"])
    RESULTS["checker_timing"] = out
    return out


def eval_speed():
    """Compiled-lambda scalar evaluation, original vs optimised."""
    rng = random.Random(42)
    exprs = [bloat(rng, gen_expr(rng, 5, ["x", "y", "z"])) for _ in range(50)]
    opts = [optimise(e, 32) for e in exprs]

    def compile_expr(e):
        # Mask after EVERY operation: masking only at the end was
        # a real bug here, intermediate overflow then leaks into
        # shifts and divisions and the checksums disagreed.
        def gen(e):
            op = e[0]
            if op == "const":
                return f"({e[1]} & 0xFFFFFFFF)"
            if op == "var":
                return e[1]
            if op == "neg":
                return f"((-{gen(e[1])}) & 0xFFFFFFFF)"
            if op == "not":
                return f"((~{gen(e[1])}) & 0xFFFFFFFF)"
            sym = {"add": "+", "sub": "-", "mul": "*", "and": "&",
                   "or": "|", "xor": "^", "shl": "<<", "shr": ">>",
                   "div": "//", "mod": "%"}[op]
            return f"(({gen(e[1])} {sym} {gen(e[2])}) & 0xFFFFFFFF)"
        return eval(f"lambda x, y, z: {gen(e)}")

    inputs = [(rng.randrange(2**32), rng.randrange(2**32),
               rng.randrange(2**32)) for _ in range(20000)]
    out = {}
    for label, group in (("original", exprs), ("optimised", opts)):
        fns = [compile_expr(e) for e in group]
        t0 = time.perf_counter()
        total = 0
        for fn in fns:
            for a, b, c in inputs:
                total += fn(a, b, c)
        out[label] = {"seconds_50_exprs_x_20000_inputs":
                      round(time.perf_counter() - t0, 3),
                      "checksum_mod": total % 1000003}
    RESULTS["eval_speed"] = out
    return out


def superoptimise(max_size=7):
    """BFS over expression size (node count) for one variable at
    width 8, deduplicated by full 256-point signature. The first
    expression found for a signature is size-optimal within this
    grammar: terminals x and constants {0,1,2,3,7,8,15,16,255},
    unary neg/not, shifts by 1..4, binary +,-,*,&,|,^.
    No div/mod. Optimality is within the grammar, stated plainly."""
    base = np.arange(256, dtype=np.uint8)

    def sig_of(e):
        from optimiser import eval_numpy
        return np.broadcast_to(eval_numpy(e, {"x": base}), (256,)).tobytes()

    terminals = [x] + [C(v) for v in (0, 1, 2, 3, 7, 8, 15, 16, 255)]
    by_size = {1: []}
    seen = {}
    for e in terminals:
        s = sig_of(e)
        if s not in seen:
            seen[s] = e
            by_size[1].append((e, np.frombuffer(s, dtype=np.uint8).copy()))
    counts = {1: len(by_size[1])}
    binops = ["add", "sub", "mul", "and", "or", "xor"]
    for size in range(2, max_size + 1):
        t0 = time.perf_counter()
        lst = []

        def offer(e, arr):
            s = arr.tobytes()
            if s not in seen:
                seen[s] = e
                lst.append((e, arr.copy()))

        for e, a in by_size.get(size - 1, []):
            offer(("neg", e), -a)
            offer(("not", e), ~a)
        for e, a in by_size.get(size - 2, []):
            for k in range(1, 5):
                offer(("shl", e, C(k)), a << np.uint8(k))
                offer(("shr", e, C(k)), a >> np.uint8(k))
        for i in range(1, size - 1):
            j = size - 1 - i
            if j < i or i not in by_size or j not in by_size:
                continue
            for e1, a1 in by_size[i]:
                for e2, a2 in by_size[j]:
                    for op in binops:
                        if op in ("add", "mul", "and", "or", "xor") \
                                and i == j and show(e1) > show(e2):
                            continue
                        with np.errstate(all="ignore"):
                            if op == "add":
                                r = a1 + a2
                            elif op == "sub":
                                r = a1 - a2
                            elif op == "mul":
                                r = a1 * a2
                            elif op == "and":
                                r = a1 & a2
                            elif op == "or":
                                r = a1 | a2
                            else:
                                r = a1 ^ a2
                        offer((op, e1, e2), r)
        by_size[size] = lst
        counts[size] = len(lst)
        print(f"superopt size {size}: {len(lst)} new, "
              f"{len(seen)} total, {time.perf_counter() - t0:.1f}s",
              flush=True)
    targets = [
        ("mul", C(10), x), ("mul", C(7), x), ("mul", C(100), x),
        ("mul", C(255), x),
        ("or", ("and", x, C(15)), ("shl", x, C(4))),       # swap nibbles-ish
        ("xor", x, ("shr", x, C(4))),
        ("sub", x, ("shr", x, C(1))),
        ("and", x, ("sub", x, C(1))),                        # clear low bit
        ("add", x, ("shl", x, C(2))),                        # 5x
        ("mul", x, x),
    ]
    out = {"grammar_max_size": max_size,
           "distinct_functions_by_size": counts,
           "distinct_functions_total": len(seen),
           "targets": []}
    for t in targets:
        s = sig_of(t)
        best = seen.get(s)
        out["targets"].append({
            "target": show(t), "target_nodes": nodes(t),
            "optimal_in_grammar": show(best) if best else None,
            "optimal_nodes": nodes(best) if best else None,
            "optimiser_output": show(optimise(t, 8)),
            "optimiser_nodes": nodes(optimise(t, 8)),
            "optimal_cost": cost(best) if best else None,
            "optimiser_cost": cost(optimise(t, 8)),
        })
    RESULTS["superoptimise"] = out
    return out


if __name__ == "__main__":
    import sys
    print(json.dumps(corpus_benchmark(), indent=1))
    print(json.dumps(verification_runs(), indent=1))
    print(json.dumps(trap_suite(), indent=1))
    print(json.dumps(checker_timing(), indent=1))
    print(json.dumps(eval_speed(), indent=1))
    if "--no-superopt" not in sys.argv:
        print(json.dumps(superoptimise(
            int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit()
            else 8), indent=1))
    with open("results.json", "w") as f:
        json.dump(RESULTS, f, indent=1)
    print("wrote results.json")
