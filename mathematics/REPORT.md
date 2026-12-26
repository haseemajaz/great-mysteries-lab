# Mathematics lane report, 26 December 2026

## Accounting first

- Mysteries solved by us: 0
- Public claims made: 0
- Money spent: $0
- Money earned: $0
- Counterexample found: no
- Best result: cubic graphs on 24, 30, 32 and 40 vertices with zero
  4-cycles and zero 8-cycles, exact counts verified by three counters.
  This is a calibration and search result, not a new theorem. The
  literature already implies no cubic counterexample exists at these
  sizes, see Interpretation below.

## Task 1: Erdos-Gyarfas attack

Question: does every finite graph with minimum degree at least 3 contain
a simple cycle whose length is a power of two, 4, 8, 16, 32 and so on?
Posed by Erdos and Gyarfas in 1995, still open.

### Methods

Two independent exact counters in cycle_checkers.py:

- Checker A, canonical DFS: root each cycle at its smallest vertex, walk
  only through larger vertices, keep one direction only.
- Checker B, meet in the middle: split each cycle at its antipode into
  two internally disjoint paths of length L/2 from the smallest vertex,
  enumerate paths, count disjoint pairs with numpy.

A third counter, canonical DFS in C inside search.c, recounts each winner.
The C search itself uses a meet-in-the-middle counter for speed, because
exact 16-cycle counting is the annealing bottleneck.

Search: simulated annealing in C, 8 restarts of 50,000 iterations per n,
seeds 101, 202, 303, 404 for n = 24, 30, 32, 40. Moves are edge swaps
preserving cubicity. Energy is 20*c4 + 5*c8 + c16/20 with reheating
cycles. Final selection over an archive of near-best graphs is
lexicographic in (c4, c8, c16, c32), smallest lengths first, matching
the f(k) convention in the literature. About 305,000 to 343,000 graph
evaluations per n. Full edge lists are in results.json.

### Checker verification

Both Python checkers agree on every case, and the C DFS counter agrees
on every winner.

| graph | n | c4 | c8 | c16 | c32 |
|---|---|---|---|---|---|
| Petersen | 10 | 0 | 15 | 0 | 0 |
| Cube Q3 | 8 | 6 | 6 | 0 | 0 |
| Utility K3,3 | 6 | 9 | 0 | 0 | 0 |
| Complete K4 | 4 | 3 | 0 | 0 | 0 |
| Cycle C8 | 8 | 0 | 1 | 0 | 0 |
| Cycle C16 | 16 | 0 | 0 | 1 | 0 |
| Random cubic | 18 | 2 | 14 | 60 | 0 |
| Random cubic | 22 | 1 | 17 | 237 | 0 |
| Random cubic | 24 | 2 | 7 | 229 | 0 |
| Random cubic | 30 | 1 | 6 | 693 | 0 |

Random cubic n = 10 and n = 14 cases are also in results.json and agree.

### Search results

Exact counts, agreed by checker A, checker B and the C DFS counter.
Every winner is cubic, connected, girth 3. Baseline is the mean over
20 random cubic graphs at the same n.

| n | c4 | c8 | c16 | c32 | triangles | baseline c4 | baseline c8 | baseline c16 | baseline c32 |
|---|---|---|---|---|---|---|---|---|---|
| 24 | 0 | 0 | 207 | 0 | 6 | 2.2 | 15.8 | 359.9 | 0 |
| 30 | 0 | 0 | 210 | 0 | 9 | 2.4 | 15.2 | 607.0 | 0 |
| 32 | 0 | 0 | 236 | 3 | 9 | 1.9 | 15.2 | 731.4 | 66.6 |
| 40 | 0 | 0 | 142 | 21,854 | 12 | 2.0 | 14.3 | 898.6 | 70,348.8 |

Notes:

- The n = 32 winner has only 3 Hamiltonian cycles, against a random
  baseline mean of 66.6. That is the most striking single number.
- The n = 40 winner trades a very low c16 for a still large c32.
  Lexicographic selection causes this on purpose. A c32-first search
  is a separate run, listed in next steps.
- Best c16 values 207 at n = 24 and 210 at n = 30 repeated across
  restarts and across two different energy weightings. That suggests
  a real plateau near these values for connected cubic graphs that
  dodge 4 and 8, not just weak search. It is not a proof of optimality.

### Interpretation against the literature

Let f(k) be the smallest order of a cubic graph with no cycle of length
2^m for m at most k. Published and reported values: f(2) = 10,
f(3) = 24, and 54 to 78 for f(4), the lower bound from a complete
search of cubic graphs up to order 52 for {4, 8, 16} avoidance.
Sources: https://arxiv.org/html/2609.04686 and
https://austegard.com/experiments/erdos-gyarfas/note.html

Consequences for us:

- Our n = 24 graph dodging 4 and 8 matches f(3) = 24 exactly in size.
  Good calibration, no novelty.
- No cubic graph on 30, 32 or 40 vertices can dodge 4, 8 and 16 if the
  reported complete search to order 52 is correct. So a zero result at
  these sizes would have contradicted the literature and would have
  meant a bug in our code, not a discovery. The first possible cubic
  counterexample sizes are 54 to 62, where the obstruction set is
  exactly {4, 8, 16, 32}.
- Triangles are doing real work in our winners, girth 3 in all four.
  Dodging 4 and 8 is easier with triangles present.

### Failures and limits

- No counterexample, as expected at these sizes.
- Archive cap of 300 graphs filled early in every run. A replacement
  rule for the worst archived graph was added after the first long run
  returned a winner worse than the best primary score seen. Final runs
  above use the fixed code and winner counts match best primary scores.
- Generalized Petersen graphs GP(n, k) were checked as known
  constructions for all four sizes. All were worse, with c8 at least 15
  in every case. Annealing beat the textbook family here.
- Search is heuristic. Nothing here proves a lower bound or optimality.

## Task 2: OEIS shortlist for Lean formalisation

Status warning first: AlphaProof Nexus reported proving 44 of 492 OEIS
conjectures, https://arxiv.org/pdf/2605.22763, and a later benchmark
reports language models resolving 147 of the same 492,
https://arxiv.org/pdf/2608.11941v1.pdf. The pool of easy OEIS
conjectures is being drained fast. Every target below was checked with
web search on 26 December 2026 and still appears open, and none is a
small autoformalised benchmark item. Recheck status immediately before
any proof attempt, including OEIS comments and recent Lean repositories.

### 1. A352178, determine a(22). Most tractable.

Exact statement: a(n) is the maximum, over sets of n distinct integers,
of the number of pairs whose sum is a power of two. Known exact values
run to n = 21 with a(21) = 41. Determine a(22). A lower bound of 44 is
known from consecutive odd sets, sequence A357574.
Source: https://oeis.org/A352178

Why tractable: finite, exact, and our lab already has a calibration
probe on it. A lower bound is one explicit set, checkable by decide.
The upper bound side has known structure, the pair graph has no
4-cycles, and graph admissibility algorithms exist in the literature.

First formalisation step: Lean definition of the pair count for a
Finset of integers, test lemmas reproducing a(n) for n up to 9, then
encode an explicit 22-element set attaining 44 and prove the lower
bound. Only then attack the upper bound.

### 2. A036248, Gilbreath conjecture. Statement already formalised.

Exact statement: start with the primes 2, 3, 5, 7, 11 and so on, form
rows of absolute differences d^(k+1)(n) = |d^k(n+1) - d^k(n)|. Then
d^k(0) = 1 for every k at least 1.
Source: https://en.wikipedia.org/wiki/Gilbreath%27s_conjecture

Why tractable as formalisation work: a Lean statement already exists in
the formal-conjectures repository, tagged research open, and the
structural lemmas are elementary. Entries after the first in each row
are even, and a row of the form 1 followed by 0s and 2s settles all
rows below it. The full conjecture is hard and verified only
computationally to very large row indices.

First formalisation step: reproduce the difference triangle definition
in Lean, prove the parity lemma and the 0-2 row reduction lemma.
Those are real, checkable dents even though the conjecture stays open.

### 3. A000945, Euclid-Mullin sequence contains every prime.

Exact statement: a(1) = 2, and a(n+1) is the smallest prime factor of
1 + a(1) * a(2) * ... * a(n). Conjecture: every prime occurs in the
sequence. Still open, confirmed in a December 2026 partial result that
states the full seed-1 problem remains open.
Source: https://oeis.org/A000945/internal

Why tractable as formalisation work: Mathlib has Nat.minFac and prime
factor machinery. Proving all terms are distinct primes is a clean
first theorem. The occurrence conjecture itself is hard, and computing
further terms needs factoring enormous numbers, so the dent is
formalisation plus partial occurrence results, not a full proof.

First formalisation step: define the sequence by recursion on the
running product, prove each term is prime and distinct from earlier
terms, and prove test values 2, 3, 7, 43, 13, 53, 5.

### 4. A005132, Recaman sequence contains every nonnegative integer.

Exact statement: a(0) = 0. For n at least 1, a(n) = a(n-1) - n if that
value is positive and has not appeared before, otherwise
a(n) = a(n-1) + n. Conjecture, due to Sloane: every nonnegative
integer appears. Unproved. After 10^612 terms computed by others,
852655 is still the smallest missing number.
Source: https://en.wikipedia.org/wiki/Recam%C3%A1n%27s_sequence

Why tractable as formalisation work: the definition is elementary but
stateful, it depends on the set of previous terms, which makes it a
good Lean modelling exercise. The conjecture itself looks very hard.

First formalisation step: define the sequence by recursion carrying a
Finset of visited values, prove the first 20 terms, then state the
conjecture as: for every m, there exists n with a(n) = m.

### 5. A002858, Ulam numbers have positive density. Hardest here.

Exact statement: a(1) = 1, a(2) = 2, and each later term is the least
integer larger than the previous term that is a sum of two distinct
earlier terms in exactly one way. Open questions: does the sequence
have a natural density, and is it positive? Computation suggests
density near 0.074. Ulam originally conjectured density 0.
Source: https://oeis.org/A002858/internal

Why it is on the list despite difficulty: the definition formalises
cleanly through a representation-count function, and finite certified
advances exist, such as growth-bound constants. The density statement
itself needs analysis machinery and is a long-horizon target.

First formalisation step: define the indicator function by the
representation count r(n), prove the first 25 terms match OEIS, and
state positive lower density precisely. Do not claim density exists.

## Next 14-day steps

1. Move the Erdos-Gyarfas search to the first possible cubic sizes,
   n = 54, 56, 58, 60, 62, obstruction set {4, 8, 16, 32}. Add c32 to
   the energy with a capped counter, and add bridge-aware moves, since
   block structure is how long cycles get suppressed at larger n.
2. Run a c32-first variant at n = 40 to map the c16 versus c32 trade
   off properly, instead of lexicographic selection only.
3. Encode literature constructions for {4, 8}-free cubic graphs and
   compare c16 counts at n = 24 against our plateau value 207. If a
   known graph beats it, our search needs the construction as a seed.
4. Start A352178 in Lean: definition, test lemmas to n = 9, explicit
   lower bound set for n = 22 attaining 44. Recheck OEIS status first.
5. Gilbreath structural lemmas in Lean: parity and the 0-2 reduction.
6. Keep a status watch on all five OEIS targets. This area is moving
   monthly and a solved-elsewhere check is now step zero, every time.

## Files

- cycle_checkers.py: checker A, checker B, known graphs, verification
  suite. Run it directly to reproduce the verification table.
- search.c: annealing search with meet-in-the-middle counting and a
  canonical DFS recount of the winner.
- run_search.py: compiles, runs all four sizes in parallel, recounts
  winners with both Python checkers, writes results.json.
- results.json: verification suite, winning edge lists, exact counts
  from all counters, degrees, components, girth, random baselines.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for literature search, hypothesis generation, code and computation.
All statements, code and data needed to check the result are in this
folder. Errors are ours. We claim only the level of verification
stated: exact counts for the graphs listed, no counterexample, no new
theorem, nothing solved.
