# Mathematics lane report, round three, 26 December 2026

## Accounting first

- Mysteries solved by us: 0
- Public claims made by this lane: 0
- Money spent: $0
- Money earned: $0
- Counterexample found: no
- New OEIS lower bound found: no, best remains 44
- Exact progress: the consecutive odd 22-set is now proved to have no
  improving swap of k = 4 elements over all integers, extending the
  round two k = 1, 2, 3 result. Local optimality only, a(22) = 44 is
  still not proved.
- Graph progress: seeded search reached c16 = 29 at n = 64, better
  than the round two standout c16 = 37 at n = 58, with c4 = c8 = 0.
  Larger sizes 66 to 70 did worse, c16 = 62, 83, 90. Search results,
  not theorems.

## Task 1: seeded Erdos-Gyarfas search, n = 58, 64, 66, 68, 70

### Methods

New search program search3.c, driver run_search_round3.py. Same edge
swap moves and energy as round two:
1000*c4 + 200*c8 + 5*c16 + 50*log10(1 + min(c32, 600000)).

Seeding: restart 0 starts at the seed graph, later restarts at the
seed plus 5, 15, 40, 80, 25 random valid edge swaps, with random
cubic restarts interleaved. Budget 6 restarts of 10,000 iterations
per size, about 54,000 to 55,100 evaluations per size, checkpointed
on every improvement.

Seeds: n = 58 is the round two winner itself. Larger seeds are built
from it by greedy triangle splits: a vertex v with neighbours a, b, c
is replaced by a triangle v-x-y with a-v, b-x, c-y, adding two
vertices and preserving cubicity. Each split chosen to minimise
(c4, c8, c16) exactly. Seed counts before annealing:

| n | seed c4 | seed c8 | seed c16 | seed c32 |
|---|---|---|---|---|
| 58 | 0 | 0 | 37 | 242,235 |
| 64 | 0 | 9 | 51 | 316,185 |
| 66 | 0 | 12 | 67 | 338,019 |
| 68 | 0 | 15 | 96 | 340,386 |
| 70 | 0 | 18 | 125 | 352,368 |

Verification: every winner recounted by checker A (canonical DFS,
Python, including c32), checker B (meet in the middle, Python), the
C meet-in-the-middle counter and the C DFS counter. All four agree
exactly at every size in the final results.

### Results

Exact counts, all counters agree. Every winner cubic, connected,
girth 3. Baseline is the mean over 20 random cubic graphs at the
same n, counted exactly.

| n | c4 | c8 | c16 | c32 | triangles | baseline c16 | baseline c32 | evaluations |
|---|---|---|---|---|---|---|---|---|
| 58 | 0 | 0 | 37 | 242,235 | 17 | 1,260.8 | 2,143,266 | 54,134 |
| 64 | 0 | 0 | 29 | 269,507 | 18 | 1,352.5 | 3,529,973 | 54,632 |
| 66 | 0 | 0 | 62 | 418,663 | 20 | 1,384.4 | 3,933,019 | 54,866 |
| 68 | 0 | 0 | 83 | 392,440 | 19 | 1,378.4 | 4,436,154 | 55,058 |
| 70 | 0 | 0 | 90 | 430,914 | 20 | 1,365.2 | 4,870,247 | 55,075 |

Notes:

- n = 58 local search never beat the seed. The round two winner is a
  strong local optimum under this move set and budget: 54,134
  evaluations, archive of 129 feasible graphs, best unchanged.
- n = 64 is the new standout: c16 = 29, about 47 times fewer
  16-cycles than the random baseline mean, found at evaluation 8,789
  in restart 0, straight from the expansion seed. Seeding worked
  here.
- n = 66 to 70 seeding did not work as well. Expansion seeds start
  with c8 = 12 to 18, annealing zeroes c4 and c8 but c16 ends at
  62 to 90, worse than n = 64 and worse than round two n = 62
  (c16 = 72 from random starts). Triangle splits add triangles,
  20 per winner, and the structure may trap the search.
- At n = 66 the lexicographic winner (c16 = 62, c32 = 418,663) and
  the energy winner (c16 = 63, c32 = 310,881) differ; both are
  recorded in results_round3.json.
- c32 remains in the hundreds of thousands everywhere. A
  counterexample needs c16 and c32 both zero. Not close.

### Failure recorded and fixed: 64-bit mask overflow

The first run at n = 66, 68, 70 produced invalid counts. The C
counters used 64-bit vertex masks, which overflow above 64 vertices,
and checker B used uint64 numpy masks with the same limit. The
disagreement was caught by verification: at n = 68 the C counters
said c16 = 24 while checkers A and B said c16 = 193 with c4 = 1,
c8 = 3. Those first-run numbers are discarded and must not be
quoted. Fixes: C masks widened to 128-bit, checker B masks split
into low and high 64-bit halves, verification suite rerun, then
n = 66, 68, 70 searched again from scratch. Final table above is
the rerun, all four counters agreeing. The lesson is recorded
plainly: raising MAXN without widening masks silently corrupts
counts, and independent checkers are what caught it.

## Task 2: OEIS A352178, closing the k = 4 swap case

a(22) is the maximum number of power-of-two-sum pairs in a set of 22
distinct integers. Known lower bound 44 from the consecutive odd set
S = odds from -17 to 25. Round two proved no improving swap of
k = 1, 2, 3 elements over all integers; the crude gain bound failed
at k = 4. Code in a352178_k4.py, full data in a352178_k4.json.

### The sharper finite reduction

- Every outside integer has at most 2 neighbours in S, and exactly
  12 have 2: -21, -19, 27, 29, 31, 33, 39, 41, 43, 45, 47, 49.
  Call them D2. Finite candidate argument as in round two.
- Removing any 4 elements of S loses cost at least 10, exhaustive
  over all 7,315 removal sets.
- Adding a 4-set X gains at most its degree sum into S plus its
  internal edges e(X). Improving needs gain at least 11.
- Case split on e(X): e at most 2 gives gain at most 10, impossible.
  e = 3 forces X inside D2. e = 4 forces at least three D2 elements,
  the fourth adjacent to a D2 element with degree at least 1 into S.
  e = 5 forces at least two D2 elements and every other element
  adjacent to a D2 element with degree at least 1 into S.
  e = 6 forces at least one D2 element, every other element adjacent
  to it, with at most one degree-0 element, which is then adjacent
  to at least two D2 elements.
- An element y adjacent to a D2 element v with degree at least 1
  into S satisfies y = P - v = Q - a for powers of two P, Q and
  a in S, so |P - Q| = |v - a| at most 66. Distinct powers above
  132 differ by more than 66, and P = Q would put y in S, so
  P at most 132: finitely many such y. The degree-0 case is bounded
  the same way using its two D2 neighbours. The enumerated pool has
  20 elements; universe D2 plus pool is 32 integers.
- All 31,115 four-subsets X of the universe containing a D2 element
  were checked against all 7,315 removal sets with the exact delta
  formula, and the best example was recounted by direct scoring.

### Result

Best 4-swap delta is exactly -1, with 10 ties at that delta. Best
example: remove -17, -15, 23, 25 and add -27, 29, 35, 43, giving
score 43. No improving 4-swap exists over all integers. Combined
with round two, the odd 22-set is k-swap locally optimal for
k = 1, 2, 3, 4, with best deltas -1, 0, -1, -1.

Proof status, honestly: this is exact local optimality, not a proof
that a(22) = 44. A better set differing in 5 or more elements is
not ruled out, and no 45 was found this round either. The next exact
step is k = 5 with the same reduction (min removal cost 13, gain
needs at least 14, case split will be wider) or a branch and bound
over the pair graph. Lean formalisation of the local optimality is
also open.

## Failures and limits

- No counterexample, no new OEIS lower bound, nothing solved.
- Mask overflow invalidated the first n = 66 to 70 run; caught by
  independent checkers, fixed, rerun. See above.
- Triangle-split seeding helped at n = 64 and hurt at 66 to 70.
  Structural seeds are not uniformly good.
- Shared CPU across eight lanes made wall time long; budgets kept at
  6 restarts of 10,000 iterations per size.

## Next steps

1. Seed from the n = 64 winner (c16 = 29): local search at 64, and
   expansion to 66 to 78 from there instead of from n = 58.
2. Try bridge and block constructions as alternative seeds, since
   triangle splits trap at larger n.
3. OEIS: extend the finite reduction to k = 5, or branch and bound.
4. Recheck literature status before any claim-shaped step.

## Files

- search3.c and search3: seeded annealing, 128-bit masks.
- run_search_round3.py: expansion seeds, baselines, verification,
  incremental results writing, size selection by argument.
- results_round3.json: seeds, baselines, winning edge lists, exact
  counts from all counters, degrees, components, girth, triangles.
- checkpoint_round3_n58.json to checkpoint_round3_n70.json and
  seed_round3_n*.txt: best-so-far graphs and seed edge lists.
- a352178_k4.py and a352178_k4.json: exact k = 4 reduction and data.
- cycle_checkers.py: checker B mask fix for n above 64, suite rerun.
- Round one and two files unchanged, except cycle_checkers.py.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for hypothesis generation, code and computation. All
statements, code and data needed to check the results are in this
folder. Errors are ours, including the mask overflow recorded above.
We claim only the level of verification stated: exact counts for the
graphs listed, exact k = 4 local optimality for the odd 22-set, no
counterexample, no new lower bound, no new theorem, nothing solved.
