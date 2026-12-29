# Ramsey Numbers: three-pillars lane report

Great Mysteries Lab. AI declared. Public, local, $0.
Solved 0. Claims 0. Spend $0. No posting, no submission.
Date of this check: 29 December 2026.

## Headline

- R(3,3) = 6, exact, classical.
- R(4,4) = 18, exact, classical (Greenwood and Gleason, 1955).
- R(5,5) is open. Current published bounds are 43 to 46, not 43 to 48.
  The task brief said 43 to 48 or updated. Live checking on 29 December 2026
  confirms the update: the upper bound 46 is Angeltveit and McKay, arXiv
  2409.15709 in 2024, published in the Journal of Graph Theory in 2026.
  The lower bound 43 is Exoo, 1989. Radziszowski, Small Ramsey Numbers,
  Electronic Journal of Combinatorics Dynamic Survey DS1, revision 18,
  24 April 2026, Table Ia lists 43 to 46. No later accepted movement of
  either endpoint was found in this check.
- Only nine nontrivial two-colour Ramsey numbers are known exactly:
  R(3,3)=6, R(3,4)=9, R(3,5)=14, R(3,6)=18, R(3,7)=23, R(3,8)=28,
  R(3,9)=36, R(4,4)=18, R(4,5)=25. No new two-colour value has been
  determined since R(4,5)=25 in 1995.
- Our computation verifies the two classical lower-bound graphs exactly
  and runs a heuristic search at n = 42, 43, 44. It makes no claim and
  moves no bound. Counts are in the computation section below and in
  results.json.

## What a Ramsey number is

R(s,t) is the smallest n such that every red and blue colouring of the
edges of the complete graph K_n contains a red clique K_s or a blue
clique K_t. Equivalently, every graph on n vertices contains a clique
of size s or an independent set of size t. The party version: R(3,3)=6
says that among any six people there are three mutual acquaintances or
three mutual strangers, and five people can avoid both.

A lower bound R(s,t) > n is proved by exhibiting one colouring of K_n
with no red K_s and no blue K_t. That is a single checkable object.
An upper bound R(s,t) <= n is proved by ruling out every colouring of
K_n. That is the hard direction, and it is where almost all the work
and all the computation goes.

## History

- 1930: Frank P. Ramsey proves his theorem as a lemma in a paper on
  formal logic, On a Problem of Formal Logic. He dies the same year,
  aged 26.
- 1935: Erdos and Szekeres rediscover the result in a geometric setting
  and prove the recursion R(s,t) <= R(s-1,t) + R(s,t-1), giving
  R(s,t) <= binomial(s+t-2, s-1). For R(5,5) this classical bound gives
  at most 70. For the diagonal it gives R(k,k) <= 4^k, a ceiling that
  stood, in exponential terms, for 88 years.
- 1947: Erdos proves R(k,k) > 2^(k/2) by a counting argument over
  random colourings. This short paper is often taken as the start of
  the probabilistic method. Note the shape of the problem already:
  lower bounds come from constructions or counting, upper bounds from
  structure, and the two ends are exponentially far apart in general.
- 1955: Greenwood and Gleason compute R(3,4)=9, R(3,5)=14, R(4,4)=18
  and the three-colour R(3,3,3)=17, using finite-field constructions.
  The 17-vertex Paley graph we verify below is their R(4,4) witness:
  red edges join vertices whose difference mod 17 is a quadratic
  residue. Because 17 is 1 mod 4, minus 1 is a residue, the graph is
  undirected, 8-regular and self-complementary, and neither it nor its
  complement contains a K4.
- 1964 to 1995: the remaining exact values fall one at a time, each
  needing more computation: R(3,6)=18, R(3,7)=23, R(3,9)=36,
  R(3,8)=28, and finally R(4,5)=25 by McKay and Radziszowski in 1995
  with a large computer search. Nothing exact since.
- 1989: Exoo constructs a colouring of K_42 with no monochromatic K5,
  so R(5,5) >= 43. This lower bound still stands in 2026.
- 1997: McKay and Radziszowski prove R(5,5) <= 49 and, with Exoo,
  conjecture R(5,5) = 43. The evidence: 656 known critical graphs on
  42 vertices (328 graphs and their complements), none of which
  extends to 43 vertices, and heuristic searches that never find a
  43-vertex example. A conjecture is not a proof: there could be
  unknown 42-vertex graphs, or a 43-vertex graph whose every
  42-vertex deletion is also unknown.
- 2018: Angeltveit and McKay improve the upper bound to 48.
- 2023: Campos, Griffiths, Morris and Sahasrabudhe prove
  R(k,k) <= (4 - epsilon)^k for some fixed epsilon > 0, the first
  exponential improvement on the 1935 upper bound, published in the
  Annals of Mathematics in 2026. Later optimisations and 2026
  preprints claim smaller bases for large k. Those are asymptotic
  results. They say nothing direct about R(5,5).
- 2024, journal 2026: Angeltveit and McKay prove R(5,5) <= 46.
  Current interval: 43, 44, 45 or 46, with 43 conjectured.

## Why it is hard

1. The search space is doubly punishing. K_43 has 903 edges, so about
   2^903 colourings, a number with 272 digits. Dividing by relabelling
   (43 factorial, 53 digits) barely dents it. Brute force is not a
   scaled-down version of the real method. It is a different universe.
2. The two directions need different mathematics. A lower bound is one
   object. An upper bound is a proof that no object exists, so it must
   extract forced structure from a hypothetical colouring and derive a
   contradiction from counting constraints.
3. The neighbourhood recursion explodes near the frontier. In a
   hypothetical (5,5,n) graph, the neighbourhood of a vertex is a
   (4,5) graph and the non-neighbourhood is a (5,4) graph. For n near
   43 the degrees sit around 19 to 22, exactly where the catalogue of
   (4,5,d) graphs explodes into trillions of isomorphism types. The
   Angeltveit and McKay proof avoids cataloguing all of them: linear
   programming on neighbourhood edge counts shows only dense
   (4,5,n) graphs for n = 21, 22, 23, 24 can occur, those are
   enumerated, and pairs of them are glued along an edge by computer
   to check that no completion avoids a monochromatic K5. Both authors
   implemented the computation independently and got consistent
   results. They state that pushing the same method to 45 would need
   new theoretical insight, not just more computer time. Reported
   scale is tens of CPU-years per implementation.
4. Heuristics get tantalisingly close and then stop. The best public
   near misses at n = 43 are colourings with exactly two monochromatic
   K5s. Zero would prove R(5,5) >= 44 and refute the conjecture.
   Decades of local search, simulated annealing and tabu search have
   not found zero, which is evidence for the conjecture and also a
   warning about how rugged the energy landscape is near the optimum.
5. Symmetry helps and then runs out. Circulant and vertex-transitive
   constructions are closed off: no cyclic graph improves the known
   lower bounds in this range, and since 43 is prime, a vertex
   transitive (5,5,43) graph would have to be circulant, so none
   exists. Any 43-vertex example, if it exists, is asymmetric and
   unstructured, which is precisely what makes it hard to find and
   hard to rule out.

## SAT solvers and formal verification: what they have and have not done

Encoding is easy. One Boolean variable per edge, one clause per
5-subset forbidding all-red and one forbidding all-blue: at n = 43
that is 903 variables and 2 times C(43,5) = 1,925,196 clauses. Modern
CDCL solvers with cube-and-conquer splitting, symmetry breaking and
DRAT proof certificates have settled neighbouring Ramsey-type
problems, for example the three-colour R(3,3,4) = 30 by Codish and
coauthors in 2016, the Boolean Pythagorean triples problem, and Schur
number S(5) = 160, the last with a proof certificate of about
2 petabytes checked by a verified checker. So the tooling is real.

For R(5,5) itself, plain SAT at n = 43, 44 or 45 is far beyond reach:
the formula is highly symmetric, the clauses are long and weak, and
there is no known splitting that brings it into range. What SAT does
do well here is subproblems with most structure fixed. Examples found
in this check, all provisional and none moving the published bounds:

- Extension checks: for each of the 656 known 42-vertex critical
  graphs, the one-vertex extension problem is a 42-variable SAT
  instance, and all 656 are UNSAT, independently re-verified in 2026
  with CaDiCaL. This replays the McKay and Radziszowski evidence. It
  does not prove R(5,5) = 43, because it assumes the 656-graph
  catalogue is complete, which is the unproved part.
- Prescribed-automorphism searches: DRAT-certified UNSAT results
  ruling out (5,5,n) graphs with certain large prime-order
  automorphisms for n = 43 to 47, and rigidity results for the two
  known 2-defect colourings at n = 43 under edge flips. Consistent
  with R(5,5) = 43, not a proof of it.
- Formalisation in Lean: small values including R(3,3)=6 and
  R(4,4)=18 are kernel-checked in Lean 4, and a December 2026
  development adds R(3,6)=18 with a computation-free upper-bound
  proof. That is genuine formal verification of known values.
- Claims to treat as provisional: at least one public repository
  claims a Lean proof of R(5,5) = 43. On inspection in search results
  it rests on an axiom asserting the SAT unsatisfiability at n = 43,
  plus axioms for the lower bound and for a reduction from a
  nonstandard model. An axiom that assumes the hard step is not a
  proof of the hard step. It is not in Radziszowski revision 18 and
  the interval remains 43 to 46. Rule for this lane: a claim counts
  only when the certificate is independently checkable without
  assuming the conclusion, and ideally when the survey records it.

## Computation done here

Code: analysis.py. Output: results.json. Everything below is
reproducible by running python3 analysis.py in this folder.
No em dash is used in these files. Seeds are fixed.

### Exact: R(3,3) lower-bound graph

Red edges form a 5-cycle, blue edges form the complementary 5-cycle.
All C(5,3) = 10 triples checked: monochromatic triangles red 0,
blue 0, total 0. Independent recount by a separate edge-set brute
force agrees: 0. This proves R(3,3) > 5 and nothing more.
Bonus exhaustive check: all 2^15 = 32,768 colourings of K6 were
enumerated. Colourings with zero monochromatic triangles: 0.
Minimum monochromatic triangles over all colourings: 2.
Together with the 5-cycle this re-derives R(3,3) = 6 from scratch.

### Exact: R(4,4) lower-bound graph

Paley circulant on 17 vertices. Quadratic residues mod 17 are
1, 2, 4, 8, 9, 13, 15, 16. Red edge count 68, every degree 8.
All C(17,4) = 2,380 four-subsets checked exactly: monochromatic K4
red 0, blue 0, total 0. Independent recount agrees: 0 over 2,380
subsets. This proves R(4,4) > 17 and nothing more. The upper bound
R(4,4) <= 18 is the classical Greenwood and Gleason result, not
re-proved here. Exhaustion over K18 would be 2^153 colourings and
is not attempted.

### Heuristic: monochromatic K5 minimisation at n = 42, 43, 44

Method: Exoo-style incremental simulated annealing with tabu tenure.
Start from a random graph on 30 vertices. At each stage n, minimise
the exact monochromatic K5 count: every iteration scores every edge
flip by its exact delta (mono triangles in the common neighbourhood
of the edge endpoints, in each colour), then flips a random edge
among the T smallest deltas, with T cooling geometrically from
edges/10 to 1 and tabu tenure 10 to 20 on flipped edges. Budget
70,000 iterations per stage, seed 777. Then add one vertex with
random incident edges and repeat, up to n = 44. The search core is C
embedded in analysis.py and compiled at run time, with a small
pure-Python fallback if gcc is absent. Each best graph at
n = 42, 43, 44 was recounted by the independent edge-set checker
over all C(n,5) subsets, and the recount agreed with the search
core count in every case. Best graphs, degrees and red edge lists
are stored in results.json so anyone can recount them. Total
runtime of analysis.py was 97 seconds on this machine.

Stage results, best monochromatic K5 count at each n:

| n | best mono K5 | iterations used |
|---|---:|---:|
| 30 | 0 | 278 |
| 31 | 0 | 518 |
| 32 | 0 | 5,378 |
| 33 | 0 | 8,818 |
| 34 | 0 | 17,783 |
| 35 | 0 | 26,357 |
| 36 | 0 | 46,631 |
| 37 | 4 | 70,000 |
| 38 | 10 | 70,000 |
| 39 | 22 | 70,000 |
| 40 | 42 | 70,000 |
| 41 | 67 | 70,000 |
| 42 | 90 | 70,000 |
| 43 | 135 | 70,000 |
| 44 | 173 | 70,000 |

Headline counts at the requested sizes, with independent recount:

| n | best mono K5 | red | blue | subsets checked | red edges | degree range |
|---|---:|---:|---:|---:|---:|---|
| 42 | 90 | 49 | 41 | 850,668 | 433 | 19 to 22 |
| 43 | 135 | 62 | 73 | 962,598 | 452 | 19 to 22 |
| 44 | 173 | 82 | 91 | 1,086,008 | 471 | 20 to 24 |

Reading the results honestly:

- The search finds zero monochromatic K5s up to n = 36 inside its
  budget, then stalls: 4 at n = 37 and rising counts after that.
  That stall is the point. Fixed-order and incremental local search
  at this budget does not reach the frontier, which matches the
  literature: Exoo needed a far larger, carefully tuned incremental
  schedule to build (5,5,42) graphs, and produced thousands of them
  only with that machinery.
- At n = 42 a zero exists in the literature (Exoo, and 656 known
  critical graphs), so our 90 is purely a statement about this
  search budget. It is not evidence about existence, and finding
  zero would only have rediscovered a known object.
- At n = 43 zero would be a new result refuting the conjecture.
  The best public near misses have exactly 2 monochromatic K5s.
  Our 135 is a documented residue of a small search, reported as
  such, with the graph stored for recount.
- At n = 44 the same applies, one step further from the frontier:
  our best is 173.
- No count in this section is a bound, a claim, or evidence strong
  enough to publish. It is a checkable dent: exact verification of
  the classical witnesses, an exhaustive re-derivation of
  R(3,3) = 6, zero-count graphs up to n = 36 found by the search
  itself, plus a documented heuristic residue at 42, 43 and 44
  with stored graphs that anyone can recount in seconds.

## What a real dent would look like

1. A certified 43-vertex colouring with zero monochromatic K5s,
   stored as an edge list and recounted independently. That would
   prove R(5,5) >= 44. Nobody has one.
2. A nonexistence proof at n = 45 or 44 with an independently
   checkable certificate, for example a DRAT proof from a SAT
   encoding with symmetry breaking that a verified checker accepts,
   or a gluing and linear programming argument in the Angeltveit and
   McKay style with both implementations public. That would prove
   R(5,5) <= 45 or <= 44. Nobody has one.
3. Smaller honest dents: independent re-verification of the 656
   critical graphs and their non-extendability, circulant and
   automorphism censuses with certificates, Lean formalisation of
   known values with no hidden axioms, or a better documented
   near-miss residue at n = 43 with stored graphs. These are
   checkable and useful. They do not move the interval.

## Sources checked live on 29 December 2026

- Radziszowski, Small Ramsey Numbers, revision 18, 24 April 2026,
  via the table at https://cairn-commons.com/guides/small-ramsey-numbers-table
  and summaries quoting Table Ia: R(5,5) between 43 and 46.
- Angeltveit and McKay, R(5,5) <= 46, https://arxiv.org/pdf/2409.15709v2.pdf
  and Journal of Graph Theory 2026,
  https://onlinelibrary.wiley.com/doi/full/10.1002/jgt.70029
- Known exact values: https://mathworld.wolfram.com/RamseyNumber.html
  and https://encyclopediaofmath.org/wiki/Ramsey_number
- Small Ramsey numbers in Lean, December 2026,
  https://arxiv.org/html/2612.04412v1
- Provisional 2026 repositories on extension barriers, rigidity and
  claimed formal proofs, treated as provisional for the reasons
  given above. None is recorded in the survey.
