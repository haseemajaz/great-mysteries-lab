# Mathematics lane report, round two, 26 December 2026

## Accounting first

- Mysteries solved by us: 0
- Public claims made by this lane: 0
- Money spent: $0
- Money earned: $0
- Counterexample found: no
- New OEIS lower bound found: no
- Best results: cubic graphs on 54 to 62 vertices with zero 4-cycles and
  zero 8-cycles and far fewer 16 and 32 cycles than random cubic graphs,
  exact counts agreed by four counters; and an exhaustive plus heuristic
  attack on OEIS A352178 a(22) that found nothing above the known 44.
  Both are search results, not new theorems.

## Task 1: Erdos-Gyarfas at the first possible cubic sizes

Question: does every finite graph with minimum degree at least 3 contain
a simple cycle whose length is a power of two? Round one calibrated at
n = 24 to 40. The literature complete search to order 52 means the first
possible cubic counterexample sizes are 54 to 62, obstruction set
{4, 8, 16, 32}. Round two searched exactly those sizes.

### Methods

New search program search2.c, driver run_search_round2.py.

- Moves: edge swaps preserving cubicity, as in round one.
- Energy: 1000*c4 + 200*c8 + 5*c16 + 50*log10(1 + min(c32, 400000)).
  Zeroing 4 and 8 dominates, then 16, and each decade of 32-cycle
  reduction is worth 10 fewer 16-cycles. The c32 count in the energy is
  exact but capped at 400,000 with early exit, and only computed near
  the feasible region (c4 = 0 and c8 at most 2); outside it the cap
  penalty applies. Archived graphs were rescored with uncapped exact
  c32 at the end.
- Budget per size: 4 restarts of 15,000 iterations, about 53,600 to
  54,500 evaluations per size, sizes run two at a time under shared
  CPU. Best-so-far graph checkpointed to checkpoint_n54.json and
  siblings on every improvement, and results_round2.json rewritten
  after each finished size.
- Selection: lexicographic (c4, c8, c16, c32) over an archive of up to
  500 near-best graphs. A second energy winner was also tracked; at
  every size it coincided with the lexicographic winner, so only one
  graph per size is reported.
- Verification: every winner recounted by checker A (canonical DFS,
  Python, including the 32-cycle count), checker B (meet in the
  middle, Python), the C meet-in-the-middle counter and the C DFS
  counter. All four agree exactly at every size. Checker A c32 took
  50 to 135 seconds per graph.

### Results

Exact counts, all counters agree. Every winner is cubic, connected,
girth 3. Baseline is the mean over 20 random cubic graphs at the same
n, counted exactly with the C counter.

| n | c4 | c8 | c16 | c32 | triangles | baseline c16 | baseline c32 | evaluations |
|---|---|---|---|---|---|---|---|---|
| 54 | 0 | 0 | 103 | 234,250 | 15 | 1,138.5 | 1,313,727 | 53,577 |
| 56 | 0 | 0 | 126 | 375,348 | 14 | 1,222.4 | 1,692,545 | 53,832 |
| 58 | 0 | 0 | 37 | 242,235 | 17 | 1,305.7 | 2,277,030 | 54,205 |
| 60 | 0 | 0 | 124 | 376,862 | 15 | 1,182.5 | 2,352,521 | 54,184 |
| 62 | 0 | 0 | 72 | 354,221 | 17 | 1,321.7 | 3,116,454 | 54,544 |

Baseline c4 means were 2.0 to 2.9 and baseline c8 means 14.8 to 17.9,
so the winners zero both against a nonzero random background.

Notes:

- The n = 58 winner is the standout: c16 = 37, found in the first
  restart and never beaten in the remaining three. That is 35 times
  fewer 16-cycles than the random baseline mean. It suggests strong
  structure at 58, or luck in restart one. Either way it is the graph
  to seed round three from.
- c32 fell by a factor of about 5.6 at n = 54, 9.4 at n = 58 and 8.8
  at n = 62 against baseline means, but remains in the hundreds of
  thousands. Zeroing 32 is not close yet, and c16 is still the binding
  obstruction: a counterexample needs both at zero.
- Winners keep using triangles, 14 to 17 each, girth 3 throughout.
- Restart pattern: best energy often found in restart 0 or 1 and then
  not improved, at n = 58 and n = 60 in particular. More restarts with
  different seeds, or seeding from the n = 58 winner, beats longer
  single runs at this budget.

### Interpretation

Nothing here contradicts or extends the literature bounds. f(4), the
smallest cubic order dodging {4, 8, 16}, is reported between 54 and 78.
Our c16 counts of 37 to 126 at 54 to 62 say the annealing is far from
zero, so either f(4) sits higher in that range or our search needs
structural seeds, for example bridge and block constructions, rather
than random starts. Heuristic search proves no lower bound either way.

## Task 2: OEIS A352178, attack a(22)

a(n) is the maximum, over sets of n distinct integers, of the number of
pairs whose sum is a power of two. Known a(21) = 41 exact, a(22)
unknown, reported lower bound 44 from consecutive odd sets. Code in
a352178_search.py, full data in a352178_round2.json.

### Constructions encoded and verified

- Consecutive odds, exhaustive over all shifts with a tail argument:
  maximum exactly 41 at n = 21 and 44 at n = 22. The n = 22 winner is
  the odds from -17 to 25. Qualifying pairs by sum: 2 appears 9 times,
  4 appears 10, 8 appears 11, 16 appears 9, 32 appears 5, total 44.
  Recounted by three independent implementations.
- Consecutive integers, exhaustive over all shifts: exactly 40 at
  n = 21 and 42 at n = 22.
- Arithmetic progressions with step 1 to 64: best 41 and 44, the odd
  construction and its scaled copies.
- Two odd blocks, 108,122 evaluated at n = 22, and three balanced odd
  blocks: best 44, effectively the consecutive odd set.
- Symmetric, scaled, translate and reflect variants: at most 44.
  Two-scale union: 39 at n = 22.

### Heuristic search

Simulated annealing with incremental scoring and 1-swap hill-climb
polish, seeded from random pools, narrow windows, random odds, greedy
randomised sets and perturbed constructions.

- Pool -256 to 256: 144 restarts of 60,000 proposals, 8.64 million
  proposals. Restart best was 44 in 129 restarts, never above.
- Pool -1024 to 1024: 36 restarts of 50,000 proposals, 1.8 million
  proposals. Best 44 in 20 restarts, never above.
- Total 10.44 million proposals. Eight to ten distinct 44-sets found,
  mostly scaled odd constructions and near variants. No 45.

### Restricted exact result

The consecutive odd 22-set is exactly k-swap locally optimal over all
integers for k = 1, 2, 3. No outside integer has 3 or more neighbours
in the set; the 12 degree-2 candidates are listed in the JSON, removal
costs and gain bounds close the mixed case, and the remaining
all-degree-2 swaps were checked exhaustively. Best swap deltas: k = 1
gives -1, k = 2 gives 0 with a unique tie (remove -17 and 25, add -19
and 27), k = 3 gives -1. The bound does not close at k = 4 or 5. This
is local optimality only. It does not prove a(22) = 44, and a better
set differing in 4 or more elements is not ruled out.

## Failures and limits

- No counterexample and no new lower bound. Both targets resisted the
  budgets used.
- Shared CPU throttling made wall time about 34 minutes for the graph
  search driver, far above the solo timing test. Budgets were kept at
  4 restarts of 15,000 iterations per size for that reason.
- The c32 cap of 400,000 saturates early in each run, so c32 gradient
  only appears once counts fall below the cap. Final winners are all
  below it, so selection used exact values.
- Archive selection is lexicographic, so a graph with slightly higher
  c16 but far lower c32 could be missed. The tracked energy winner
  coincided with the lexicographic winner at every size this round.
- Annealing from random starts may simply be the wrong tool for
  c16 = 0 at these sizes. Structural constructions are untested here.

## Next steps

1. Seed round three from the n = 58 winner (c16 = 37): local search
   around it, plus sizes 64 to 78 toward the known f(4) upper end.
2. Add bridge-aware and block constructions as seeds, since long-cycle
   suppression at larger n is usually structural.
3. For A352178, stop annealing: 149 of 180 restarts converged to 44.
   Next is an exact method, branch and bound on the pair graph or
   closing the k = 4 swap case, or Lean formalisation of the lower
   bound and local optimality.
4. Recheck literature status before any claim-shaped step. This area
   moves monthly.

## Files

- search2.c and search2: round two annealing with capped c32 energy,
  checkpointing and baseline mode.
- run_search_round2.py: driver, baselines, verification, incremental
  results writing.
- results_round2.json: baselines, winning edge lists, exact counts
  from all counters, degrees, components, girth, triangles.
- checkpoint_n54.json to checkpoint_n62.json: best-so-far graphs as
  recorded during the run.
- a352178_search.py and a352178_round2.json: constructions, heuristic
  search distributions, distinct best sets, k-swap exact data.
- cycle_checkers.py, search.c, run_search.py, results.json, REPORT.md:
  round one, unchanged.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for literature search, hypothesis generation, code and
computation. All statements, code and data needed to check the result
are in this folder. Errors are ours. We claim only the level of
verification stated: exact counts for the graphs and sets listed, no
counterexample, no new lower bound, no new theorem, nothing solved.
