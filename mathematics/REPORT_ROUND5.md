# Mathematics lane report, round five, 27 December 2026

## Accounting first

- Mysteries solved by us: 0
- Public claims made by this lane: 0
- Money spent: $0
- Money earned: $0
- Counterexample found: no
- New OEIS lower bound found: no, best remains 44
- Exact progress: the consecutive odd 22-set is now proved to have
  no improving swap of k = 6 elements over all integers, extending
  the k = 1 to 5 result. Local optimality only, a(22) = 44 is still
  not proved.
- Graph progress: new lab bests at n = 64 (c16 = 24, was 29),
  n = 66 (c16 = 20, was 62 with c4 = c8 = 0), n = 68 (c16 = 71,
  was 83) and n = 70 (c16 = 67, was 90), all with c4 = c8 = 0.
  Search results, not theorems.

## Task 1: Erdos-Gyarfas search, n = 64, 66, 68, 70

### Methods

Driver run_search_round5.py, annealing search3.c, same edge swaps
and energy as earlier rounds, checkpointed on every improvement.
The round four expansion path was reconstructed exactly from the
n = 64 winner: split vertex 31 gives the n = 66 graph with counts
(c4, c8, c16) = (0, 1, 26), verified by checker A, and split
vertex 12 from there gives n = 68 with counts (0, 3, 49), also
verified. n = 70 was seeded from the round three winner (0, 0, 90).

A first attempt with larger budgets (n = 66 at 8 restarts of 8,000
iterations, others 6 of 6,000 to 8,000) was stopped under shared
CPU across twelve lanes. Its partial checkpoints already held
n = 64 at c16 = 24 and n = 66 at (0, 0, 39), and those graphs
seeded the final reduced run: n = 64, 68, 70 at 3 restarts of
4,000 iterations, n = 66 at 4 restarts of 4,000. Partial
checkpoints are kept as checkpoint_round5_n64_partial.json,
checkpoint_round5_n66_partial.json and
checkpoint_round5_n66_partial2.json (the last from a timed-out
rerun that reached c16 = 22 before being killed; the final run
passed it).

Verification: every winner recounted by checker B (meet in the
middle, Python, lengths 4, 8, 16, 32), checker A (canonical DFS,
Python, lengths 4, 8, 16) and both C counters in the search3
output. All agree exactly at every size. Checker A at length 32
was skipped this round, it took 180 to 563 seconds per winner in
round four, and three exact c32 counts already agree.

### Results

Exact counts, all counters agree. Every winner cubic, connected,
girth 3. Baseline is the mean over 20 random cubic graphs at the
same n, counted exactly.

| n | c4 | c8 | c16 | c32 | triangles | baseline c16 | baseline c32 | evaluations |
|---|---|---|---|---|---|---|---|---|
| 64 | 0 | 0 | 24 | 267,950 | 18 | 1,356.0 | 3,464,456.6 | 10,938 |
| 66 | 0 | 0 | 20 | 207,366 | 19 | 1,355.0 | 3,898,265.6 | 14,679 |
| 68 | 0 | 0 | 71 | 358,022 | 18 | 1,333.5 | 4,185,667.1 | 11,004 |
| 70 | 0 | 0 | 67 | 421,402 | 20 | 1,438.8 | 5,048,786.0 | 11,013 |

Notes:

- The n = 66 target worked. The expansion seed (0, 1, 26) led,
  through the stopped attempt and the final run, to (0, 0, 20),
  the lowest c16 in the lab at any size with c4 = c8 = 0. The
  earlier n = 66 best with c4 = c8 = 0 was c16 = 62.
- n = 64 improved from 29 to 24 in the stopped attempt. The final
  run never beat the partial seed on c16, its best energy graph
  was c16 = 25 with lower c32, and the archive kept the c16 = 24
  seed as winner.
- n = 68 zeroed c8 but c16 rose from the expansion seed 49 to 71.
  Zeroing c8 still costs c16 at this size under this budget, the
  same pattern as round four at 76 and 78.
- n = 70 improved from 90 to 67, seeded from the round three
  winner rather than the expansion path.
- c32 remains in the hundreds of thousands everywhere. A
  counterexample needs c16 and c32 both zero. Not close.

## Task 2: OEIS A352178, closing the k = 6 swap case

a(22) is the maximum number of power-of-two-sum pairs in a set of
22 distinct integers. Known lower bound 44 from the consecutive
odd set S = odds from -17 to 25. Code in a352178_k6.py and
a352178_k6.c, data in a352178_k6.json. Full proof is in the
a352178_k6.py docstring; summary here.

Removing 6 elements costs at least 15 (exhaustive over 74,613
removal sets), so an improving added 6-set X needs gain at least
16, where gain is degree sum into S plus internal pairs e(X).

New steps beyond round four:

- Six integers span at most 7 power-sum pairs. In a C4-free graph
  on 6 vertices, neighbours of a maximum-degree vertex induce a
  matching and each remaining vertex has at most one neighbour in
  that neighbourhood, bounding edges by 7 for every maximum
  degree. So gain at least 16 forces at least three elements from
  D2, the 12 outside integers with 2 neighbours in S, and at most
  five, since D2 internal edges are a matching of 3 pairs.
- Every element of X has degree into S plus internal degree at
  least 3, else deleting it leaves a 5-set of gain at least 14,
  impossible by round four.
- Pool elements satisfy degree into S plus D2 neighbours at most
  4, and integers outside the round three universe U of 32 satisfy
  that sum at most 1. A case split on the number of D2 elements
  (3, 4 or 5) then shows every element of an improving X lies in
  U2 = U plus pool2, where pool2 is the 33 integers outside U with
  degree at least 1 into S and a neighbour in U, or at least two
  neighbours in U. Pool2 is finite by the power-difference bound
  and enumerated exactly in the script. U2 has 65 elements.

All 82,598,880 six-subsets of U2 were enumerated in C. Maximum
gain is exactly 16, attained by exactly two sets:
{-23, -19, 27, 31, 33, 39} and {-21, -19, 27, 29, 35, 37}.
Both were recounted in plain Python and checked against all
74,613 removal sets with the exact delta formula. Best delta is
-2, recounted by direct scoring of the swapped set. No improving
6-swap exists over all integers.

Proof status, honestly: exact local optimality for k = 1 to 6,
not a proof that a(22) = 44. A better set differing in 7 or more
elements is not ruled out, and no 45 was found. Next exact steps:
k = 7 with the same machinery (minimum removal cost and the
contribution argument will need the k = 6 gain bound, and the
universe may grow again), or branch and bound over the pair graph
aimed at a(22) itself.

## Failures and limits

- No counterexample, no new OEIS lower bound, nothing solved.
- Budgets were cut once. The first attempt and one rerun were
  stopped or timed out under shared CPU across twelve lanes;
  partial checkpoints were preserved and seeded the final run, so
  no progress was lost, but final budgets are smaller than round
  three per size and the n = 68 result is budget-limited.
- The search energy trades c8 against c16, so the n = 66 seed
  (0, 1, 26) was not itself retained as a checkpoint; it is
  reconstructible exactly from the recorded split, and its counts
  were verified before annealing.
- Checker A c32 verification was skipped, as recorded above.

## Next steps

1. Seed n = 66 from the c16 = 20 winner and n = 64 from c16 = 24
   with larger budgets when CPU allows; expand the n = 66 winner
   to 68 and 70 instead of the older expansion path.
2. Bridge and block seed constructions instead of triangle splits.
3. OEIS: extend the reduction to k = 7, or branch and bound.
4. Recheck literature status before any claim-shaped step.

## Files

- run_search_round5.py: seeds, baselines, verification,
  incremental results writing.
- results_round5.json: seed counts, baselines, winning edge lists,
  exact counts from all counters, degrees, components, girth,
  triangles.
- checkpoint_round5_n64.json to checkpoint_round5_n70.json and
  seed_round5_n*.txt: best-so-far graphs and seed edge lists.
  Partial checkpoints from stopped attempts kept alongside.
- a352178_k6.py, a352178_k6.c, a352178_k6.json and
  a352178_k6_universe.txt: exact k = 6 reduction, enumeration and
  data.
- round5_search.log and round5_search_attempt1.log: final run and
  stopped first attempt.
- Round one to four files unchanged.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for hypothesis generation, code and computation. All
statements, code and data needed to check the results are in this
folder. Errors are ours, including the budget cuts recorded above.
We claim only the level of verification stated: exact counts for
the graphs listed, exact k = 6 local optimality for the odd
22-set, no counterexample, no new lower bound, no new theorem,
nothing solved.
