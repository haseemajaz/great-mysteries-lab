# Mathematics lane report, round four, 26 December 2026

## Accounting first

- Mysteries solved by us: 0
- Public claims made by this lane: 0
- Money spent: $0
- Money earned: $0
- Counterexample found: no
- New OEIS lower bound found: no, best remains 44
- Exact progress: the consecutive odd 22-set is now proved to have
  no improving swap of k = 5 elements over all integers, extending
  the k = 1 to 4 result. Local optimality only, a(22) = 44 is still
  not proved.
- Graph progress: n = 64 local search never beat the round three
  winner c16 = 29. New sizes 72 to 78 reached c16 = 75, 108, 171,
  174 with c4 = c8 = 0. Search results, not theorems.

## Task 1: seeded Erdos-Gyarfas search, n = 64, 72, 74, 76, 78

### Methods

Driver run_search_round4.py, annealing search3.c, same edge swaps
and energy as rounds two and three. Seeds are built from the round
three n = 64 winner (c16 = 29) by greedy triangle splits, each split
minimising (c4, c8, c16) exactly. The n = 72 seed used for the final
run was the partial checkpoint graph with c16 = 75 found by an
earlier, larger-budget attempt that was stopped under shared CPU;
see failures below. Final budgets after two reductions for shared
CPU: n = 64, 6 restarts of 4,000 iterations; n = 72 to 78, 4
restarts of 4,000 iterations. Checkpointed on every improvement.

Seed counts before annealing, final run:

| n | seed c4 | seed c8 | seed c16 | seed c32 |
|---|---|---|---|---|
| 64 | 0 | 0 | 29 | 269,507 |
| 72 | 0 | 0 | 75 | 431,199 |
| 74 | 0 | 7 | 118 | 384,117 |
| 76 | 0 | 10 | 118 | 422,634 |
| 78 | 0 | 13 | 120 | 457,830 |

Verification: every winner recounted by checker A (canonical DFS,
Python, including c32), checker B (meet in the middle, Python), the
C meet-in-the-middle counter and the C DFS counter. All four agree
exactly at every size.

### Results

Exact counts, all counters agree. Every winner cubic, connected,
girth 3. Baseline is the mean over 20 random cubic graphs at the
same n, counted exactly.

| n | c4 | c8 | c16 | c32 | triangles | baseline c16 | baseline c32 | evaluations |
|---|---|---|---|---|---|---|---|---|
| 64 | 0 | 0 | 29 | 269,507 | 18 | 1,293.8 | 3,367,060.5 | 21,841 |
| 72 | 0 | 0 | 75 | 409,445 | 20 | 1,381.9 | 5,198,656.5 | 14,775 |
| 74 | 0 | 0 | 108 | 533,565 | 21 | 1,422.7 | 5,991,656.2 | 14,741 |
| 76 | 0 | 0 | 171 | 665,508 | 18 | 1,408.7 | 6,425,655.2 | 14,826 |
| 78 | 0 | 0 | 174 | 703,349 | 20 | 1,436.0 | 6,870,423.5 | 14,857 |

Notes:

- n = 64 deeper local search never beat the seed in 21,841
  evaluations. Like the n = 58 winner in round three, it is a
  strong local optimum under this move set.
- n = 72 improved on its expansion seed (c16 = 118) to 75 across
  the stopped attempt and the final run combined. The final run
  itself only reduced c32, 431,199 to 409,445, at fixed c16 = 75.
- n = 74 to 78 zeroed c4 and c8 but c16 ended worse than the
  expansion seeds at 76 and 78 (171 and 174 against seed 118 and
  120, where the seeds still had c8 = 10 and 13). Zeroing c8 costs
  c16 at these sizes under this budget. Triangle-split seeding
  keeps trapping, as in round three.
- The expansion path itself passed through an n = 66 graph with
  counts (0, 1, 26) and n = 68 with (0, 3, 49), recorded in
  results_round4.json. Those sizes were not searched this round.
- c32 remains in the hundreds of thousands everywhere. A
  counterexample needs c16 and c32 both zero. Not close.

## Task 2: OEIS A352178, closing the k = 5 swap case

a(22) is the maximum number of power-of-two-sum pairs in a set of 22
distinct integers. Known lower bound 44 from the consecutive odd
set S = odds from -17 to 25. Code in a352178_k5.py, data in
a352178_k5.json.

### New lemma

In the graph on integers where adjacency means the pair sum is a
power of two, any two distinct vertices a, b have at most one
common neighbour: a common neighbour c satisfies
2^p - 2^q = a - b for some powers, and a fixed nonzero difference
has at most one such pair of powers. So the graph has no 4-cycle.
Counting common neighbours, sum over vertices of C(deg, 2) is at
most C(5, 2) = 10 on 5 vertices, which rules out 7 edges (degree
sum 14 forces that sum to at least 13). So 5 integers span at most
6 power-sum pairs, and 4 integers span at most 4 by the same count
against C(4, 2) = 6.

### Finite reduction

Reusing round three facts, all rechecked in the script: every
outside integer has at most 2 neighbours in S, exactly 12 have 2
(call them D2), and removing 5 elements costs at least 13
(exhaustive over 26,334 removal sets). An improving added 5-set X
needs gain at least 14, where gain is at most its degree sum into
S plus internal edges e(X), and e(X) <= 6 by the lemma.

- e <= 3: gain at most 13, impossible.
- e = 4: degree sum 10, X entirely inside D2.
- e = 5: at least four elements in D2, the fifth has degree at
  least 1 into S and internal degree at least 1 (else the other
  four span 5 edges), so it is adjacent to a D2 element and lies
  in the finite pool from round three.
- e = 6: at least three elements in D2. With four in D2, the fifth
  has internal degree at least 2, so it is adjacent to at least two
  D2 elements and lies in the pool whether its degree into S is 0
  or at least 1. With exactly three in D2, both others have degree
  exactly 1 into S and each is adjacent to a D2 element (else
  removing it leaves 4 vertices spanning at least 5 edges), so both
  lie in the pool.

So an improving X lies inside the same 32-integer universe as
round three and contains at least three D2 elements. All 52,492
such 5-subsets were enumerated: the maximum gain over all of them
is exactly 13, attained for example at X = -23, -19, 27, 31, 33,
recounted by an independent plain-Python enumeration with no numpy.
Gain 13 against minimum removal cost 13 gives delta at most 0.
No improving 5-swap exists over all integers.

Proof status, honestly: exact local optimality for k = 1 to 5, not
a proof that a(22) = 44. A better set differing in 6 or more
elements is not ruled out, and no 45 was found. Next exact steps:
k = 6 with the same lemma (minimum removal cost 15, gain needs at
least 16; the common-neighbour counting bounds internal edges on
6 vertices at 8, since 9 edges force sum C(deg, 2) to at least 18
against C(6, 2) = 15, so the case split will be wider), or branch
and bound over the pair graph.

## Failures and limits

- No counterexample, no new OEIS lower bound, nothing solved.
- Budgets were cut twice. The first attempt (n = 64 at 10 restarts
  of 15,000, others 6 of 10,000) and the second (8 and 5 restarts
  of 6,000) were stopped under shared CPU across eight lanes;
  partial checkpoints were preserved and the n = 72 partial graph
  seeded the final run. Final budgets are smaller than round three
  per size, so 76 and 78 results are budget-limited, not evidence
  about what larger budgets would find.
- Triangle-split seeding traps at larger n for the third round in
  a row. Bridge and block constructions remain untried.
- Checker A c32 verification took 180 to 563 seconds per winner
  under shared CPU. It agreed everywhere, but it is now the
  bottleneck after annealing itself.

## Next steps

1. Search n = 66 and 68 from the expansion-path graphs with
   counts (0, 1, 26) and (0, 3, 49), which look more promising
   than the 76 and 78 winners.
2. Bridge and block seed constructions instead of triangle splits.
3. OEIS: extend the lemma reduction to k = 6, or branch and bound.
4. Recheck literature status before any claim-shaped step.

## Files

- run_search_round4.py: expansion seeds, baselines, verification,
  incremental results writing, cached seeds and baselines.
- results_round4.json: seeds, baselines, winning edge lists, exact
  counts from all counters, degrees, components, girth, triangles.
- checkpoint_round4_n64.json to checkpoint_round4_n78.json and
  seed_round4_n*.txt: best-so-far graphs and seed edge lists.
  Partial checkpoints from the stopped attempts are kept as
  checkpoint_round4_n64_partial.json and
  checkpoint_round4_n72_partial.json.
- a352178_k5.py and a352178_k5.json: exact k = 5 reduction and data.
- round4_search.log, round4_search2.log, round4_search3.log: the
  two stopped attempts and the final run.
- Round one to three files unchanged.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for hypothesis generation, code and computation. All
statements, code and data needed to check the results are in this
folder. Errors are ours, including the budget cuts recorded above.
We claim only the level of verification stated: exact counts for
the graphs listed, exact k = 5 local optimality for the odd 22-set,
no counterexample, no new lower bound, no new theorem, nothing
solved.
