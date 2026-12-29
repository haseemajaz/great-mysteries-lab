"""Great Mysteries Lab, hands-on Ramsey number computations.

AI declared: this code and report were produced with AI assistance.
Solved: 0. Claims: 0. Public, local only, no posting, no spend, no signup.

Parts:
1. R(3,3) = 6 by counterexample colorings for n = 3, 4, 5 and exhaustive
   check of all 2^15 colorings for n = 6, recounted by a second method.
2. R(4,4) > 17 by the Paley coloring on 17 vertices, verified exactly over
   all C(17,4) quadruples in both colors. The value R(4,4) = 18 is cited
   from the literature only, it is not proved here.
3. Exact variable and clause counts for the standard SAT encoding of
   R(4,4) at n = 18 and R(5,5) at n = 43..48. No SAT solving is claimed.
4. Heuristic simulated annealing search for R(5,5) colorings at n = 42 and
   n = 43, minimizing the number of monochromatic K5 subgraphs. Seeds and
   iteration counts are recorded. No lower bound is claimed unless a count
   of zero is found and verified twice.

Run: python3 ramsey.py
Outputs, written next to this file: results.json, REPORT.md,
best_coloring_n42.json, best_coloring_n43.json.
"""

import itertools
import json
import math
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


# --------------------------------------------------------------------------
# Shared helpers
# --------------------------------------------------------------------------

def red_masks_from_edges(n, red_edges):
    red = [0] * n
    for u, v in red_edges:
        red[u] |= 1 << v
        red[v] |= 1 << u
    return red


def blue_masks(n, red):
    full = (1 << n) - 1
    return [full ^ red[i] ^ (1 << i) for i in range(n)]


def greater_masks(n):
    full = (1 << n) - 1
    return [full ^ ((1 << (i + 1)) - 1) for i in range(n)]


def triangle_count_in_set(s_mask, adj, greater):
    """Number of triangles in the induced subgraph on vertex set s_mask."""
    total = 0
    s = s_mask
    while s:
        lsb = s & -s
        x = lsb.bit_length() - 1
        s ^= lsb
        t_set = adj[x] & s
        t = t_set
        while t:
            lsb2 = t & -t
            y = lsb2.bit_length() - 1
            t ^= lsb2
            total += (adj[y] & t_set & greater[y]).bit_count()
    return total


def count_mono_cliques_bitmask(n, red, k):
    """Count monochromatic K_k subgraphs, red plus blue, by bitmask recursion.

    Only k = 4 and k = 5 are used. A K5 is counted as an ordered pair of
    increasing vertices (i, j) plus a triangle in their common neighborhood
    above j. A K4 is an increasing pair plus an edge in the common
    neighborhood above j.
    """
    greater = greater_masks(n)
    total = 0
    for adj in (red, blue_masks(n, red)):
        for i in range(n):
            ai = adj[i] & greater[i]
            s = ai
            while s:
                lsb = s & -s
                j = lsb.bit_length() - 1
                s ^= lsb
                common = ai & adj[j] & greater[j]
                if k == 5:
                    total += triangle_count_in_set(common, adj, greater)
                elif k == 4:
                    # Count edges inside common.
                    c = common
                    while c:
                        lsb2 = c & -c
                        x = lsb2.bit_length() - 1
                        c ^= lsb2
                        total += (adj[x] & common & greater[x]).bit_count()
                else:
                    raise ValueError("k must be 4 or 5")
    return total


def count_mono_cliques_bruteforce(n, red, k):
    """Independent recount: test every k-subset and all of its edges."""
    mono_red = 0
    mono_blue = 0
    checked = 0
    for subset in itertools.combinations(range(n), k):
        checked += 1
        all_red = True
        all_blue = True
        for a, b in itertools.combinations(subset, 2):
            if (red[a] >> b) & 1:
                all_blue = False
            else:
                all_red = False
            if not all_red and not all_blue:
                break
        if all_red:
            mono_red += 1
        elif all_blue:
            mono_blue += 1
    return {
        "subsets_checked": checked,
        "mono_red": mono_red,
        "mono_blue": mono_blue,
        "mono_total": mono_red + mono_blue,
    }


def adjacency_rows(n, red):
    return ["".join("1" if (red[i] >> j) & 1 else "0" for j in range(n))
            for i in range(n)]


# --------------------------------------------------------------------------
# Part 1: R(3,3) = 6
# --------------------------------------------------------------------------

def part1_r33():
    t0 = time.time()

    # Counterexamples: the 5-cycle in red, its diagonals in blue, and the
    # induced colorings on the first 4 and first 3 vertices.
    red_edges_5 = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]
    counterexamples = {}
    for n in (3, 4, 5):
        red_edges = [(u, v) for (u, v) in red_edges_5 if u < n and v < n]
        red = red_masks_from_edges(n, red_edges)
        # Brute triangle check, written out directly.
        mono = 0
        triangles = 0
        for a, b, c in itertools.combinations(range(n), 3):
            triangles += 1
            colors = [((red[x] >> y) & 1)
                      for x, y in ((a, b), (a, c), (b, c))]
            if all(v == 1 for v in colors) or all(v == 0 for v in colors):
                mono += 1
        counterexamples[str(n)] = {
            "red_edges": [list(e) for e in red_edges],
            "blue_edges": [[u, v] for u, v in
                           itertools.combinations(range(n), 2)
                           if not (red[u] >> v) & 1],
            "triangles_checked": triangles,
            "mono_triangles": mono,
        }
        assert mono == 0

    # Exhaustive counts of triangle-free colorings for n = 3, 4, 5 as well,
    # so the counterexamples are also counted, not just exhibited.
    exhaustive_small = {}
    for n in (3, 4, 5):
        edges = list(itertools.combinations(range(n), 2))
        edge_index = {e: i for i, e in enumerate(edges)}
        tri_bits = []
        for a, b, c in itertools.combinations(range(n), 3):
            tri_bits.append(tuple(edge_index[e] for e in
                                  ((a, b), (a, c), (b, c))))
        free = 0
        for mask in range(1 << len(edges)):
            ok = True
            for i, j, k in tri_bits:
                bits = ((mask >> i) & 1) + ((mask >> j) & 1) + \
                       ((mask >> k) & 1)
                if bits == 0 or bits == 3:
                    ok = False
                    break
            if ok:
                free += 1
        exhaustive_small[str(n)] = {
            "edges": len(edges),
            "colorings_checked": 1 << len(edges),
            "colorings_with_no_mono_triangle": free,
        }

    # n = 6, method A: bitmask over the 15 edges.
    n = 6
    edges = list(itertools.combinations(range(n), 2))
    assert len(edges) == 15
    edge_index = {e: i for i, e in enumerate(edges)}
    tri_bits = []
    for a, b, c in itertools.combinations(range(n), 3):
        tri_bits.append(tuple(edge_index[e] for e in ((a, b), (a, c), (b, c))))
    assert len(tri_bits) == 20
    histogram_a = {}
    total_mono_a = 0
    for mask in range(1 << 15):
        mono = 0
        for i, j, k in tri_bits:
            bits = ((mask >> i) & 1) + ((mask >> j) & 1) + ((mask >> k) & 1)
            if bits == 0 or bits == 3:
                mono += 1
        histogram_a[mono] = histogram_a.get(mono, 0) + 1
        total_mono_a += mono

    # n = 6, method B: independent recount with itertools.product over edge
    # colors and adjacency sets, a different code path from method A.
    histogram_b = {}
    total_mono_b = 0
    checked_b = 0
    for colors in itertools.product((0, 1), repeat=15):
        checked_b += 1
        red_set = set()
        for (u, v), col in zip(edges, colors):
            if col == 1:
                red_set.add((u, v))
        mono = 0
        for a, b, c in itertools.combinations(range(n), 3):
            cols = [(1 if e in red_set else 0)
                    for e in ((a, b), (a, c), (b, c))]
            if cols == [1, 1, 1] or cols == [0, 0, 0]:
                mono += 1
        histogram_b[mono] = histogram_b.get(mono, 0) + 1
        total_mono_b += mono

    assert histogram_a == histogram_b
    assert total_mono_a == total_mono_b
    assert checked_b == 32768
    assert histogram_a.get(0, 0) == 0

    return {
        "counterexamples": counterexamples,
        "exhaustive_small_n": exhaustive_small,
        "n6_method_a_bitmask": {
            "colorings_checked": 1 << 15,
            "colorings_with_no_mono_triangle": histogram_a.get(0, 0),
            "mono_triangle_count_histogram":
                {str(k): histogram_a[k] for k in sorted(histogram_a)},
            "min_mono_triangles": min(histogram_a),
            "total_mono_triangle_incidences": total_mono_a,
        },
        "n6_method_b_product_and_sets": {
            "colorings_checked": checked_b,
            "colorings_with_no_mono_triangle": histogram_b.get(0, 0),
            "mono_triangle_count_histogram":
                {str(k): histogram_b[k] for k in sorted(histogram_b)},
            "min_mono_triangles": min(histogram_b),
            "total_mono_triangle_incidences": total_mono_b,
        },
        "methods_agree": True,
        "conclusion": "R(3,3) = 6: a coloring of K5 with no monochromatic "
                      "triangle exists, and every one of the 32768 "
                      "colorings of K6 has a monochromatic triangle.",
        "seconds": round(time.time() - t0, 3),
    }


# --------------------------------------------------------------------------
# Part 2: R(4,4) > 17, Paley coloring
# --------------------------------------------------------------------------

def part2_r44_lower():
    t0 = time.time()
    p = 17
    residues = sorted({(x * x) % p for x in range(1, p)})
    residue_set = set(residues)
    # -1 mod 17 is 16, which is a residue, so the relation is symmetric.
    assert (-1) % p in residue_set
    red = [0] * p
    for i in range(p):
        for j in range(p):
            if i != j and ((j - i) % p) in residue_set:
                red[i] |= 1 << j
    # Symmetry and degree checks.
    for i in range(p):
        assert red[i].bit_count() == 8
        for j in range(p):
            assert ((red[i] >> j) & 1) == ((red[j] >> i) & 1)

    brute = count_mono_cliques_bruteforce(p, red, 4)
    bitmask_total = count_mono_cliques_bitmask(p, red, 4)
    assert brute["subsets_checked"] == math.comb(17, 4) == 2380
    assert brute["mono_total"] == 0
    assert bitmask_total == 0

    return {
        "construction": "Paley coloring on Z/17: edge (i, j) is red when "
                        "(j - i) mod 17 is a nonzero quadratic residue "
                        "mod 17, blue otherwise.",
        "quadratic_residues_mod_17": residues,
        "vertices": p,
        "red_degree_each_vertex": 8,
        "blue_degree_each_vertex": 8,
        "red_adjacency_rows": adjacency_rows(p, red),
        "quadruples_checked": brute["subsets_checked"],
        "mono_red_k4": brute["mono_red"],
        "mono_blue_k4": brute["mono_blue"],
        "mono_k4_total_bruteforce": brute["mono_total"],
        "mono_k4_total_bitmask_recount": bitmask_total,
        "conclusion": "R(4,4) > 17, proved here by the exhibited coloring.",
        "literature_value_not_proved_here":
            "R(4,4) = 18 is the known value from the literature "
            "(Greenwood and Gleason, 1955). It is cited, not proved here.",
        "seconds": round(time.time() - t0, 3),
    }


# --------------------------------------------------------------------------
# Part 3: SAT encoding counts
# --------------------------------------------------------------------------

def sat_counts(n, k):
    variables = math.comb(n, 2)
    clauses = 2 * math.comb(n, k)
    clause_length = math.comb(k, 2)
    return {
        "n": n,
        "k": k,
        "variables": variables,
        "variables_formula": "C(n,2)",
        "clauses": clauses,
        "clauses_formula": "2*C(n,k)",
        "clause_length": clause_length,
        "clause_length_formula": "C(k,2)",
        "total_literals": clauses * clause_length,
    }


def part3_sat():
    return {
        "encoding": "One Boolean variable x_uv per edge, true means red, "
                    "false means blue. For each k-subset S, two clauses: "
                    "the disjunction of the negated x_uv over edges inside "
                    "S (not all red), and the disjunction of the x_uv over "
                    "edges inside S (not all blue). A satisfying assignment "
                    "is exactly a 2-coloring of K_n with no monochromatic "
                    "K_k, so unsatisfiability at n is exactly R(k,k) <= n.",
        "r44_n18": sat_counts(18, 4),
        "r55_n43_to_48": [sat_counts(n, 5) for n in range(43, 49)],
        "symmetry_pruning_notes": [
            "Color swap: fixing x_01 to true (red) halves the search space "
            "and loses no solutions, because swapping red and blue maps "
            "solutions to solutions. This is one unit clause, or an "
            "assumption passed to the solver, and is not included in the "
            "base counts above.",
            "Vertex permutation: relabeling vertices maps solutions to "
            "solutions, an n! symmetry group. Lex-leader constraints, for "
            "example requiring the adjacency rows to be in nondecreasing "
            "lexicographic order, or requiring red degrees to be "
            "nondecreasing in vertex order, keep at least one "
            "representative of each isomorphism class. These add clauses "
            "and often auxiliary variables, so pruned counts differ from "
            "the base counts and depend on the exact scheme.",
            "Fixing the neighborhood of vertex 0: up to permutation, only "
            "the red degree d of vertex 0 matters for its incident edges, "
            "so a search can fix the first d neighbors red and the rest "
            "blue and split into cases over feasible d, then apply the "
            "same idea recursively inside the red and blue neighborhoods. "
            "Cube-and-conquer splitting uses such case splits to divide "
            "one instance into many independent subproblems.",
            "Degree bounds from smaller Ramsey numbers also prune: in a "
            "coloring with no monochromatic K_k, the red neighborhood of "
            "any vertex contains no red K_{k-1} and no blue K_k, so its "
            "size is below R(k-1,k), and likewise for the blue "
            "neighborhood. Encoding those bounds as cardinality "
            "constraints adds clauses beyond the base encoding.",
            "None of this was run here. This part counts the base encoding "
            "only and claims no SAT solving result.",
        ],
    }


# --------------------------------------------------------------------------
# Part 4: heuristic search for R(5,5)
# --------------------------------------------------------------------------

def anneal(n, seed, iterations, t_start, t_end):
    rng = random.Random(seed)
    red = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.5:
                red[i] |= 1 << j
                red[j] |= 1 << i
    blue = blue_masks(n, red)
    greater = greater_masks(n)
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    n_edges = len(edges)
    tri = triangle_count_in_set
    exp = math.exp
    rand = rng.random

    cur = count_mono_cliques_bitmask(n, red, 5)
    start_count = cur
    best = cur
    best_red = red[:]
    accepted = 0
    ratio = t_end / t_start
    for it in range(iterations):
        temp = t_start * ratio ** (it / iterations)
        u, v = edges[int(rand() * n_edges)]
        is_red = (red[u] >> v) & 1
        # Mono K5s through edge (u, v) correspond to triangles in the
        # common neighborhood of u and v in the edge color. Flipping the
        # edge swaps which color count applies, all other K5s are
        # unchanged, so the delta below is exact.
        red_tri = tri(red[u] & red[v], red, greater)
        blue_tri = tri(blue[u] & blue[v], blue, greater)
        delta = (blue_tri - red_tri) if is_red else (red_tri - blue_tri)
        if delta <= 0 or rand() < exp(-delta / temp):
            if is_red:
                red[u] &= ~(1 << v)
                red[v] &= ~(1 << u)
                blue[u] |= 1 << v
                blue[v] |= 1 << u
            else:
                blue[u] &= ~(1 << v)
                blue[v] &= ~(1 << u)
                red[u] |= 1 << v
                red[v] |= 1 << u
            cur += delta
            accepted += 1
            if cur < best:
                best = cur
                best_red = red[:]
                if best == 0:
                    break
    return {
        "seed": seed,
        "iterations_requested": iterations,
        "start_mono_k5": start_count,
        "best_mono_k5": best,
        "final_mono_k5": cur,
        "accepted_flips": accepted,
    }, best_red


def part4_heuristic():
    t0 = time.time()
    iterations = 200_000
    t_start, t_end = 3.0, 0.05
    results = {}
    for n in (42, 43):
        runs = []
        best_overall = None
        best_red = None
        for restart in range(3):
            seed = 20261229 + 100 * n + restart
            run, run_best_red = anneal(n, seed, iterations, t_start, t_end)
            runs.append(run)
            if best_overall is None or run["best_mono_k5"] < best_overall:
                best_overall = run["best_mono_k5"]
                best_red = run_best_red
        # Exact recounts of the saved best coloring, two methods.
        recount_bitmask = count_mono_cliques_bitmask(n, best_red, 5)
        brute = count_mono_cliques_bruteforce(n, best_red, 5)
        assert recount_bitmask == best_overall
        assert brute["mono_total"] == best_overall
        assert brute["subsets_checked"] == math.comb(n, 5)

        coloring = {
            "n": n,
            "meaning": "red_adjacency_rows[i][j] is 1 when edge (i, j) is "
                       "red, 0 when blue or i equals j.",
            "mono_k5_count": best_overall,
            "red_adjacency_rows": adjacency_rows(n, best_red),
            "red_edge_count": sum(r.bit_count() for r in best_red) // 2,
        }
        (HERE / f"best_coloring_n{n}.json").write_text(
            json.dumps(coloring, indent=2) + "\n")

        results[str(n)] = {
            "n": n,
            "method": "simulated annealing, single edge flips, exact delta "
                      "from triangle counts in common neighborhoods",
            "temperature_schedule": f"geometric from {t_start} to {t_end}",
            "iterations_per_restart": iterations,
            "restarts": len(runs),
            "total_proposals": iterations * len(runs),
            "runs": runs,
            "best_mono_k5": best_overall,
            "recount_bitmask": recount_bitmask,
            "recount_bruteforce": brute,
            "best_coloring_file": f"best_coloring_n{n}.json",
            "lower_bound_claim": (
                "LOUD FLAG: count zero found and verified twice, this "
                "would prove a lower bound. Check before believing it."
                if best_overall == 0 else
                "none, best count is above zero, so this search proves no "
                "lower bound"),
        }
    results["seconds"] = round(time.time() - t0, 3)
    return results


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------

def write_report(results):
    r1 = results["part1_r33"]
    r2 = results["part2_r44_lower_bound"]
    r3 = results["part3_sat_counts"]
    r4 = results["part4_heuristic_r55"]
    lines = []
    add = lines.append
    add("# Great Mysteries Lab: Ramsey numbers, hands-on Python")
    add("")
    add("AI declared: this code and report were produced with AI assistance. "
        "Solved: 0. Claims: 0. Local computation only, $0, no posting, no "
        "signup. Reproduce with `python3 ramsey.py` in this directory; "
        "machine-readable numbers are in `results.json`.")
    add("")
    add("## 1. R(3,3) = 6, exhaustive")
    add("")
    add("Counterexample colorings with no monochromatic triangle, the "
        "5-cycle in red and its diagonals in blue, restricted to fewer "
        "vertices for n = 3 and n = 4:")
    add("")
    add("| n | red edges | triangles checked | mono triangles | "
        "colorings with no mono triangle, exhaustive |")
    add("|---|---|---|---|---|")
    for n in (3, 4, 5):
        c = r1["counterexamples"][str(n)]
        e = r1["exhaustive_small_n"][str(n)]
        add(f"| {n} | {c['red_edges']} | {c['triangles_checked']} | "
            f"{c['mono_triangles']} | "
            f"{e['colorings_with_no_mono_triangle']} of "
            f"{e['colorings_checked']} |")
    a = r1["n6_method_a_bitmask"]
    b = r1["n6_method_b_product_and_sets"]
    add("")
    add(f"For n = 6, all 2^15 = {a['colorings_checked']} colorings were "
        f"checked. Colorings with no monochromatic triangle: "
        f"{a['colorings_with_no_mono_triangle']}. Minimum monochromatic "
        f"triangles in any coloring: {a['min_mono_triangles']}. "
        f"Histogram of monochromatic triangle counts: "
        f"{a['mono_triangle_count_histogram']}. Total monochromatic "
        f"triangle incidences over all colorings: "
        f"{a['total_mono_triangle_incidences']}.")
    add("")
    add(f"Independent recount by a second method (itertools.product over "
        f"edge colors plus adjacency sets, instead of edge bitmasks) gave "
        f"the identical histogram and total over "
        f"{b['colorings_checked']} colorings. Conclusion: R(3,3) = 6.")
    add("")
    add("## 2. R(4,4) > 17, Paley coloring")
    add("")
    add(f"{r2['construction']} Nonzero quadratic residues mod 17: "
        f"{r2['quadratic_residues_mod_17']}. Every vertex has red degree "
        f"{r2['red_degree_each_vertex']} and blue degree "
        f"{r2['blue_degree_each_vertex']}.")
    add("")
    add(f"Exact verification over all C(17,4) = {r2['quadruples_checked']} "
        f"quadruples: monochromatic red K4 count {r2['mono_red_k4']}, "
        f"monochromatic blue K4 count {r2['mono_blue_k4']}. A bitmask "
        f"recount also gives {r2['mono_k4_total_bitmask_recount']}. "
        f"So R(4,4) > 17, proved here by the exhibited coloring.")
    add("")
    add(f"{r2['literature_value_not_proved_here']}")
    add("")
    add("Red adjacency rows, 1 means red:")
    add("")
    add("```")
    for row in r2["red_adjacency_rows"]:
        add(row)
    add("```")
    add("")
    add("## 3. SAT encoding counts, no solving claimed")
    add("")
    add(r3["encoding"])
    add("")
    add("Formulas: variables = C(n,2), clauses = 2*C(n,k), clause length "
        "= C(k,2), total literals = clauses * clause length.")
    add("")
    add("| case | n | k | variables | clauses | clause length | "
        "total literals |")
    add("|---|---|---|---|---|---|---|")
    s = r3["r44_n18"]
    add(f"| R(4,4) | {s['n']} | {s['k']} | {s['variables']} | "
        f"{s['clauses']} | {s['clause_length']} | {s['total_literals']} |")
    for s in r3["r55_n43_to_48"]:
        add(f"| R(5,5) | {s['n']} | {s['k']} | {s['variables']} | "
            f"{s['clauses']} | {s['clause_length']} | "
            f"{s['total_literals']} |")
    add("")
    add("Symmetry pruning, explained but not run:")
    add("")
    for note in r3["symmetry_pruning_notes"]:
        add(f"- {note}")
    add("")
    add("## 4. Heuristic search for R(5,5), simulated annealing")
    add("")
    add("Single edge flips proposed uniformly at random. The change in "
        "monochromatic K5 count from a flip is computed exactly: "
        "monochromatic K5s through edge (u, v) correspond to triangles in "
        "the common neighborhood of u and v in that edge color, so the "
        "delta is the difference of the two triangle counts. A flip is "
        "accepted when delta is at most 0, or with probability "
        "exp(-delta / T). Temperature cools geometrically from 3.0 to "
        "0.05 over each restart. The best coloring seen is saved and then "
        "recounted exactly by two methods, bitmask clique counting and "
        "brute force over every 5-subset.")
    add("")
    add("| n | seeds | proposals | start counts | best mono K5 | "
        "recount bitmask | recount brute force | 5-subsets checked |")
    add("|---|---|---|---|---|---|---|---|")
    for n in (42, 43):
        h = r4[str(n)]
        seeds = ", ".join(str(run["seed"]) for run in h["runs"])
        starts = ", ".join(str(run["start_mono_k5"]) for run in h["runs"])
        add(f"| {n} | {seeds} | {h['total_proposals']} "
            f"({h['restarts']} restarts of "
            f"{h['iterations_per_restart']}) | {starts} | "
            f"{h['best_mono_k5']} | {h['recount_bitmask']} | "
            f"{h['recount_bruteforce']['mono_total']} "
            f"(red {h['recount_bruteforce']['mono_red']}, "
            f"blue {h['recount_bruteforce']['mono_blue']}) | "
            f"{h['recount_bruteforce']['subsets_checked']} |")
    add("")
    for n in (42, 43):
        h = r4[str(n)]
        per_run = ", ".join(
            f"seed {run['seed']}: best {run['best_mono_k5']}, "
            f"accepted {run['accepted_flips']}"
            for run in h["runs"])
        add(f"n = {n} per restart: {per_run}. Best coloring saved in "
            f"`{h['best_coloring_file']}`. Lower bound claim: "
            f"{h['lower_bound_claim']}.")
        add("")
    add("The best counts are far above zero, so this heuristic run found "
        "no (5,5)-free coloring at n = 42 or n = 43 and proves nothing "
        "about R(5,5). It is a baseline measurement of a plain annealing "
        "search, recorded with seeds so it can be repeated exactly.")
    add("")
    add("## Status")
    add("")
    add("Solved: 0. Claims: 0. Proved here: R(3,3) = 6 by exhaustion, and "
        "R(4,4) > 17 by the verified Paley coloring. Cited from "
        "literature only: R(4,4) = 18. Counted only: SAT encoding sizes. "
        "Heuristic only: the R(5,5) annealing results above.")
    add("")
    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text
    (HERE / "REPORT.md").write_text(text)


def main():
    results = {
        "ai_declared": True,
        "solved": 0,
        "claims": 0,
        "part1_r33": part1_r33(),
        "part2_r44_lower_bound": part2_r44_lower(),
        "part3_sat_counts": part3_sat(),
        "part4_heuristic_r55": part4_heuristic(),
    }
    (HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    write_report(results)
    print(json.dumps({
        "r33_n6_no_mono": results["part1_r33"]
            ["n6_method_a_bitmask"]["colorings_with_no_mono_triangle"],
        "r33_min_mono": results["part1_r33"]
            ["n6_method_a_bitmask"]["min_mono_triangles"],
        "paley17_mono_k4": results["part2_r44_lower_bound"]
            ["mono_k4_total_bruteforce"],
        "sat_r44_n18": results["part3_sat_counts"]["r44_n18"],
        "sat_r55": [(s["n"], s["variables"], s["clauses"])
                    for s in results["part3_sat_counts"]["r55_n43_to_48"]],
        "heuristic_best": {
            n: results["part4_heuristic_r55"][n]["best_mono_k5"]
            for n in ("42", "43")},
        "heuristic_seconds": results["part4_heuristic_r55"]["seconds"],
    }, indent=2))


if __name__ == "__main__":
    main()
