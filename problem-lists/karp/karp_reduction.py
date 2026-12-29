#!/usr/bin/env python3
"""Exact brute force verification of the standard 3-SAT to Clique reduction,
plus the Clique to Vertex Cover complement reduction.

AI help declared: Muse (Meta AI) wrote this code for Great Mysteries Lab.
Local only, $0. No claim about P vs NP is made or implied.

Reduction 1 (standard textbook form; Karp 1972 used SAT to Clique):
  Given a 3-CNF formula with m clauses, build a graph with one vertex per
  literal occurrence (3m vertices). Join two vertices by an edge iff they
  lie in different clauses and their literals are not complementary.
  Claim: formula satisfiable iff graph has a clique of size m.
  (A clique of size m must pick exactly one occurrence per clause, since
  no edges run inside a clause, and picked literals are pairwise
  non-complementary, so they extend to a satisfying assignment.)

Reduction 2 (complement):
  G has a clique of size at least k iff the complement graph has a vertex
  cover of size at most n - k.

Both sides of each equivalence are decided by independent brute force.
Instance universes are enumerated exhaustively as stated in results.json.
"""
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def clause_pool(nvars):
    """All clauses of 3 literals on 3 distinct variables.
    Literal = (var, sign), sign True means x_var, False means not x_var."""
    pool = []
    for vs in itertools.combinations(range(nvars), 3):
        for signs in itertools.product([False, True], repeat=3):
            pool.append(tuple(zip(vs, signs)))
    return pool


def satisfiable(formula, nvars):
    for bits in itertools.product([False, True], repeat=nvars):
        if all(any(bits[v] == s for v, s in clause) for clause in formula):
            return True, bits
    return False, None


def build_graph(formula):
    """Vertices are (clause_index, position). Returns adjacency as sets."""
    verts = [(i, j) for i, clause in enumerate(formula) for j in range(len(clause))]
    adj = {v: set() for v in verts}
    for a, b in itertools.combinations(verts, 2):
        if a[0] == b[0]:
            continue
        va, sa = formula[a[0]][a[1]]
        vb, sb = formula[b[0]][b[1]]
        if va == vb and sa != sb:
            continue
        adj[a].add(b)
        adj[b].add(a)
    return verts, adj


def find_clique(verts, adj, k):
    if k == 0:
        return ()
    for combo in itertools.combinations(verts, k):
        if all(b in adj[a] for a, b in itertools.combinations(combo, 2)):
            return combo
    return None


def max_clique_masks(adj_masks, n):
    """Exact maximum clique by branch and bound with greedy colouring bound
    (Tomita style). Returns one maximum clique as a tuple of vertex indices.
    Cross-checked against plain subset enumeration on every small instance
    in this file before it is trusted on the larger stratum."""
    best = []

    def colour_sort(P):
        verts, colours = [], []
        uncoloured = list(P)
        colour = 0
        while uncoloured:
            colour += 1
            avail = uncoloured[:]
            while avail:
                v = avail.pop()
                verts.append(v)
                colours.append(colour)
                uncoloured.remove(v)
                avail = [u for u in avail if not (adj_masks[v] >> u & 1)]
        return verts, colours

    def expand(clique, P):
        verts, colours = colour_sort(P)
        for i in range(len(verts) - 1, -1, -1):
            if len(clique) + colours[i] <= len(best):
                return
            v = verts[i]
            new_p = [u for u in verts[:i] if adj_masks[v] >> u & 1]
            if new_p:
                expand(clique + [v], new_p)
            elif len(clique) + 1 > len(best):
                best.clear()
                best.extend(clique + [v])

    if n:
        expand([], list(range(n)))
    return tuple(best)


def graph_masks(formula):
    verts = [(i, j) for i, clause in enumerate(formula)
             for j in range(len(clause))]
    masks = [0] * len(verts)
    for a, b in itertools.combinations(range(len(verts)), 2):
        ia, ja = verts[a]
        ib, jb = verts[b]
        if ia == ib:
            continue
        va, sa = formula[ia][ja]
        vb, sb = formula[ib][jb]
        if va == vb and sa != sb:
            continue
        masks[a] |= 1 << b
        masks[b] |= 1 << a
    return verts, masks


def check_3sat_to_clique():
    strata = []
    total = sat_total = mismatches = witness_failures = 0
    # (nvars, max clauses). For nvars=3, max=8 covers every formula that is a
    # set of clauses from the pool of 8, i.e. all 256 such formulas.
    for nvars, max_m in [(3, 8), (4, 4), (5, 3)]:
        pool = clause_pool(nvars)
        count = sat = mis = wit = 0
        by_m = {}
        for m in range(max_m + 1):
            c_m = s_m = 0
            for formula in itertools.combinations(pool, m):
                count += 1
                c_m += 1
                is_sat, assignment = satisfiable(formula, nvars)
                verts, adj = build_graph(formula)
                clique = find_clique(verts, adj, m)
                has_clique = clique is not None
                _, masks = graph_masks(formula)
                bb_clique = max_clique_masks(masks, len(verts))
                if (len(bb_clique) >= m) != has_clique:
                    wit += 1
                if is_sat:
                    sat += 1
                    s_m += 1
                if is_sat != has_clique:
                    mis += 1
                    continue
                # Witness transport, both directions.
                if is_sat:
                    picked = []
                    for i, clause in enumerate(formula):
                        j = next(j for j, (v, s) in enumerate(clause)
                                 if assignment[v] == s)
                        picked.append((i, j))
                    if not all(b in adj[a] for a, b in
                               itertools.combinations(picked, 2)):
                        wit += 1
                if has_clique and m > 0:
                    partial = {}
                    ok = True
                    for i, j in clique:
                        v, s = formula[i][j]
                        if v in partial and partial[v] != s:
                            ok = False
                        partial[v] = s
                    full = tuple(partial.get(v, False) for v in range(nvars))
                    if not ok or not all(
                            any(full[v] == s for v, s in clause)
                            for clause in formula):
                        wit += 1
            by_m[str(m)] = {"instances": c_m, "satisfiable": s_m,
                            "unsatisfiable": c_m - s_m}
        strata.append({
            "nvars": nvars,
            "clause_pool_size": len(pool),
            "max_clauses": max_m,
            "instances": count,
            "satisfiable": sat,
            "unsatisfiable": count - sat,
            "mismatches": mis,
            "witness_failures": wit,
            "by_clause_count": by_m,
        })
        total += count
        sat_total += sat
        mismatches += mis
        witness_failures += wit
    # Stratum D: many unsatisfiable instances. Pool is the 16 clauses
    # supported on {0,1,2} or {1,2,3}; all subsets of size 8, 9, 10.
    # Clique side decided by the exact branch-and-bound solver above,
    # already cross-checked against enumeration on strata A to C.
    pool = []
    for support in [(0, 1, 2), (1, 2, 3)]:
        for signs in itertools.product([False, True], repeat=3):
            pool.append(tuple(zip(support, signs)))
    count = sat = mis = wit = 0
    by_m = {}
    for m in (8, 9, 10):
        c_m = s_m = 0
        for formula in itertools.combinations(pool, m):
            count += 1
            c_m += 1
            is_sat, assignment = satisfiable(formula, 4)
            verts, masks = graph_masks(formula)
            bb = max_clique_masks(masks, len(verts))
            has_clique = len(bb) >= m
            if is_sat:
                sat += 1
                s_m += 1
            if is_sat != has_clique:
                mis += 1
                continue
            if is_sat:
                picked = []
                for i, clause in enumerate(formula):
                    j = next(j for j, (v, sg) in enumerate(clause)
                             if assignment[v] == sg)
                    picked.append(3 * i + j)
                if not all(masks[a] >> b & 1 for a, b in
                           itertools.combinations(picked, 2)):
                    wit += 1
            if has_clique:
                partial = {}
                ok = True
                for idx in bb[:m]:
                    i, j = verts[idx]
                    v, sg = formula[i][j]
                    if v in partial and partial[v] != sg:
                        ok = False
                    partial[v] = sg
                full = tuple(partial.get(v, False) for v in range(4))
                if not ok or not all(any(full[v] == sg for v, sg in clause)
                                     for clause in formula):
                    wit += 1
        by_m[str(m)] = {"instances": c_m, "satisfiable": s_m,
                        "unsatisfiable": c_m - s_m}
    strata.append({
        "nvars": 4,
        "clause_pool_size": len(pool),
        "clause_pool": "clauses supported on {0,1,2} or {1,2,3}, all sign patterns",
        "clause_counts": [8, 9, 10],
        "clique_decision": "exact branch-and-bound maximum clique, cross-checked against subset enumeration on strata A to C",
        "instances": count,
        "satisfiable": sat,
        "unsatisfiable": count - sat,
        "mismatches": mis,
        "witness_failures": wit,
        "by_clause_count": by_m,
    })
    total += count
    sat_total += sat
    mismatches += mis
    witness_failures += wit
    return {
        "reduction": "3-SAT to Clique (standard form; Karp 1972 edge was SAT to Clique)",
        "construction": "one vertex per literal occurrence; edge iff different clauses and literals not complementary; target clique size = number of clauses",
        "instance_universe": "formulas as sets of clauses, each clause 3 literals on 3 distinct variables; strata A (nvars=3, clauses 0..8, exhaustive over pool of 8), B (nvars=4, clauses 0..4 from pool of 32), C (nvars=5, clauses 0..3 from pool of 80), D (nvars=4, pool of 16 clauses supported on {0,1,2} or {1,2,3}, all subsets of size 8, 9, 10, giving many unsatisfiable instances)",
        "strata": strata,
        "total_instances": total,
        "total_satisfiable": sat_total,
        "total_unsatisfiable": total - sat_total,
        "mismatches": mismatches,
        "witness_failures": witness_failures,
        "equivalence_holds_on_all_checked": mismatches == 0 and witness_failures == 0,
    }


def check_clique_to_vertex_cover():
    n = 6
    pairs = list(itertools.combinations(range(n), 2))
    graphs = pairs_checked = mismatches = 0
    for mask in range(1 << len(pairs)):
        edges = {pairs[i] for i in range(len(pairs)) if mask >> i & 1}
        comp_edges = [p for p in pairs if p not in edges]
        graphs += 1
        # Brute force max clique size in G and min vertex cover in complement.
        max_clique = 0
        for r in range(n + 1):
            for combo in itertools.combinations(range(n), r):
                if all(tuple(sorted(p)) in edges
                       for p in itertools.combinations(combo, 2)):
                    max_clique = max(max_clique, r)
        min_cover = n
        for r in range(n + 1):
            found = False
            for combo in itertools.combinations(range(n), r):
                s = set(combo)
                if all(a in s or b in s for a, b in comp_edges):
                    found = True
                    break
            if found:
                min_cover = r
                break
        for k in range(n + 1):
            pairs_checked += 1
            if (max_clique >= k) != (min_cover <= n - k):
                mismatches += 1
        if max_clique + min_cover != n:
            mismatches += 1
    return {
        "reduction": "Clique to Vertex Cover via complement graph",
        "instance_universe": "all labelled graphs on 6 vertices (2^15), all k in 0..6",
        "graphs": graphs,
        "graph_k_pairs_checked": pairs_checked,
        "identity_checked": "omega(G) + tau(complement of G) = n for every graph",
        "mismatches": mismatches,
        "equivalence_holds_on_all_checked": mismatches == 0,
    }


def main():
    results = {
        "lab": "Great Mysteries Lab",
        "lane": "problem-lists/karp",
        "date_checked": "2026-12-29",
        "ai_declared": "Muse (Meta AI) used for search, code and drafting; Haseem Ajaz is author and director",
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0, "earned_usd": 0,
                       "posted_or_submitted": "nothing"},
        "note": "Finite verification of known reductions. This proves nothing about P vs NP; the general proof is the textbook argument sketched in the docstring.",
        "checks": [check_3sat_to_clique(), check_clique_to_vertex_cover()],
    }
    out = HERE / "results.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
