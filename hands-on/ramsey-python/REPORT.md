# Great Mysteries Lab: Ramsey numbers, hands-on Python

AI declared: this code and report were produced with AI assistance. Solved: 0. Claims: 0. Local computation only, $0, no posting, no signup. Reproduce with `python3 ramsey.py` in this directory; machine-readable numbers are in `results.json`.

## 1. R(3,3) = 6, exhaustive

Counterexample colorings with no monochromatic triangle, the 5-cycle in red and its diagonals in blue, restricted to fewer vertices for n = 3 and n = 4:

| n | red edges | triangles checked | mono triangles | colorings with no mono triangle, exhaustive |
|---|---|---|---|---|
| 3 | [[0, 1], [1, 2]] | 1 | 0 | 6 of 8 |
| 4 | [[0, 1], [1, 2], [2, 3]] | 4 | 0 | 18 of 64 |
| 5 | [[0, 1], [1, 2], [2, 3], [3, 4], [0, 4]] | 10 | 0 | 12 of 1024 |

For n = 6, all 2^15 = 32768 colorings were checked. Colorings with no monochromatic triangle: 0. Minimum monochromatic triangles in any coloring: 2. Histogram of monochromatic triangle counts: {'2': 1760, '3': 5760, '4': 7500, '5': 6264, '6': 5040, '7': 3360, '8': 1530, '9': 720, '10': 432, '11': 160, '12': 90, '13': 120, '16': 30, '20': 2}. Total monochromatic triangle incidences over all colorings: 163840.

Independent recount by a second method (itertools.product over edge colors plus adjacency sets, instead of edge bitmasks) gave the identical histogram and total over 32768 colorings. Conclusion: R(3,3) = 6.

## 2. R(4,4) > 17, Paley coloring

Paley coloring on Z/17: edge (i, j) is red when (j - i) mod 17 is a nonzero quadratic residue mod 17, blue otherwise. Nonzero quadratic residues mod 17: [1, 2, 4, 8, 9, 13, 15, 16]. Every vertex has red degree 8 and blue degree 8.

Exact verification over all C(17,4) = 2380 quadruples: monochromatic red K4 count 0, monochromatic blue K4 count 0. A bitmask recount also gives 0. So R(4,4) > 17, proved here by the exhibited coloring.

R(4,4) = 18 is the known value from the literature (Greenwood and Gleason, 1955). It is cited, not proved here.

Red adjacency rows, 1 means red:

```
01101000110001011
10110100011000101
11011010001100010
01101101000110001
10110110100011000
01011011010001100
00101101101000110
00010110110100011
10001011011010001
11000101101101000
01100010110110100
00110001011011010
00011000101101101
10001100010110110
01000110001011011
10100011000101101
11010001100010110
```

## 3. SAT encoding counts, no solving claimed

One Boolean variable x_uv per edge, true means red, false means blue. For each k-subset S, two clauses: the disjunction of the negated x_uv over edges inside S (not all red), and the disjunction of the x_uv over edges inside S (not all blue). A satisfying assignment is exactly a 2-coloring of K_n with no monochromatic K_k, so unsatisfiability at n is exactly R(k,k) <= n.

Formulas: variables = C(n,2), clauses = 2*C(n,k), clause length = C(k,2), total literals = clauses * clause length.

| case | n | k | variables | clauses | clause length | total literals |
|---|---|---|---|---|---|---|
| R(4,4) | 18 | 4 | 153 | 6120 | 6 | 36720 |
| R(5,5) | 43 | 5 | 903 | 1925196 | 10 | 19251960 |
| R(5,5) | 44 | 5 | 946 | 2172016 | 10 | 21720160 |
| R(5,5) | 45 | 5 | 990 | 2443518 | 10 | 24435180 |
| R(5,5) | 46 | 5 | 1035 | 2741508 | 10 | 27415080 |
| R(5,5) | 47 | 5 | 1081 | 3067878 | 10 | 30678780 |
| R(5,5) | 48 | 5 | 1128 | 3424608 | 10 | 34246080 |

Symmetry pruning, explained but not run:

- Color swap: fixing x_01 to true (red) halves the search space and loses no solutions, because swapping red and blue maps solutions to solutions. This is one unit clause, or an assumption passed to the solver, and is not included in the base counts above.
- Vertex permutation: relabeling vertices maps solutions to solutions, an n! symmetry group. Lex-leader constraints, for example requiring the adjacency rows to be in nondecreasing lexicographic order, or requiring red degrees to be nondecreasing in vertex order, keep at least one representative of each isomorphism class. These add clauses and often auxiliary variables, so pruned counts differ from the base counts and depend on the exact scheme.
- Fixing the neighborhood of vertex 0: up to permutation, only the red degree d of vertex 0 matters for its incident edges, so a search can fix the first d neighbors red and the rest blue and split into cases over feasible d, then apply the same idea recursively inside the red and blue neighborhoods. Cube-and-conquer splitting uses such case splits to divide one instance into many independent subproblems.
- Degree bounds from smaller Ramsey numbers also prune: in a coloring with no monochromatic K_k, the red neighborhood of any vertex contains no red K_{k-1} and no blue K_k, so its size is below R(k-1,k), and likewise for the blue neighborhood. Encoding those bounds as cardinality constraints adds clauses beyond the base encoding.
- None of this was run here. This part counts the base encoding only and claims no SAT solving result.

## 4. Heuristic search for R(5,5), simulated annealing

Single edge flips proposed uniformly at random. The change in monochromatic K5 count from a flip is computed exactly: monochromatic K5s through edge (u, v) correspond to triangles in the common neighborhood of u and v in that edge color, so the delta is the difference of the two triangle counts. A flip is accepted when delta is at most 0, or with probability exp(-delta / T). Temperature cools geometrically from 3.0 to 0.05 over each restart. The best coloring seen is saved and then recounted exactly by two methods, bitmask clique counting and brute force over every 5-subset.

| n | seeds | proposals | start counts | best mono K5 | recount bitmask | recount brute force | 5-subsets checked |
|---|---|---|---|---|---|---|---|
| 42 | 20265429, 20265430, 20265431 | 600000 (3 restarts of 200000) | 1796, 1754, 1616 | 142 | 142 | 142 (red 61, blue 81) | 850668 |
| 43 | 20265529, 20265530, 20265531 | 600000 (3 restarts of 200000) | 1890, 1275, 1794 | 170 | 170 | 170 (red 84, blue 86) | 962598 |

n = 42 per restart: seed 20265429: best 142, accepted 12079, seed 20265430: best 165, accepted 11812, seed 20265431: best 154, accepted 12024. Best coloring saved in `best_coloring_n42.json`. Lower bound claim: none, best count is above zero, so this search proves no lower bound.

n = 43 per restart: seed 20265529: best 175, accepted 10977, seed 20265530: best 170, accepted 10649, seed 20265531: best 178, accepted 10734. Best coloring saved in `best_coloring_n43.json`. Lower bound claim: none, best count is above zero, so this search proves no lower bound.

The best counts are far above zero, so this heuristic run found no (5,5)-free coloring at n = 42 or n = 43 and proves nothing about R(5,5). It is a baseline measurement of a plain annealing search, recorded with seeds so it can be repeated exactly.

## Status

Solved: 0. Claims: 0. Proved here: R(3,3) = 6 by exhaustion, and R(4,4) > 17 by the verified Paley coloring. Cited from literature only: R(4,4) = 18. Counted only: SAT encoding sizes. Heuristic only: the R(5,5) annealing results above.
