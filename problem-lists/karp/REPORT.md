# Karp 21 NP-complete problems

Great Mysteries Lab, problem-lists lane. Muhammad Haseem Ajaz, Tetra
Technology. AI help declared: Muse (Meta AI) used for literature search,
computation, code and drafting. Haseem is author and director and approves
every claim.

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted,
submitted, entered, signed up for, or sent to anyone. Local files only.
Status checked live by web search on 29 Dec 2026 (PKT).

## What this list is

Richard Karp, "Reducibility Among Combinatorial Problems", in Complexity of
Computer Computations (Plenum, 1972), pages 85 to 103. Stephen Cook proved
in 1971 that Boolean satisfiability (SAT) is NP-complete; Leonid Levin
proved the equivalent result independently, published 1973, so the result
is called the Cook-Levin theorem. Karp then gave polynomial-time many-one
reductions (Karp reductions) from SAT through a tree of 20 further classic
problems, showing all 21 are NP-complete: each is in NP (a yes answer has a
polynomial-size certificate checkable in polynomial time) and NP-hard
(every problem in NP reduces to it in polynomial time).

Consequence, stated exactly: the 21 stand or fall together. A polynomial
time algorithm for any one of them gives polynomial time algorithms for all
of NP, so P = NP. A proof that any one of them has no polynomial time
algorithm gives P not equal NP. Neither is known.

## Status on 29 Dec 2026

All 21 remain NP-complete, none is known to be in P, and P versus NP
remains open. Search results checked 29 Dec 2026 list P versus NP as
unsolved, including a MathWorld page reporting the Clay Mathematics
Institute still listing it unsolved on 20 Dec 2026, and December 2026
summaries reporting Clay listed P versus NP as unsolved in its
23 Dec 2026 Millennium Prize Problems update. No accepted proof in either
direction exists. Purported proofs circulate regularly and none has been
accepted; this lab counts none of them.

Three proved barriers constrain any future separation proof:
relativization (Baker, Gill and Solovay, 1975: oracle worlds exist on both
sides, so black-box diagonalization cannot settle it), natural proofs
(Razborov and Rudich, 1997: under standard cryptographic hardness
assumptions, no constructive and large circuit property can separate NP
from polynomial-size circuits), and algebrization (Aaronson and Wigderson,
2009: arithmetization-style arguments also cannot settle it). Any valid
proof must be non-relativizing, non-naturalizing and non-algebrizing.

## Prize

There is no prize attached to any single Karp problem. The money sits one
level up: P versus NP is one of the seven Clay Mathematics Institute
Millennium Prize Problems announced in 2000, with US$1,000,000 for the
first correct solution in either direction. Clay rules require a
qualifying refereed publication, at least two years, and general
acceptance before a proposed solution is considered; Clay does not accept
direct submissions. The prize is unclaimed. Solving one Karp problem in
polynomial time, with a correct proof, would be a route to that prize, and
so would proving one of them is not in P. Nothing in this folder is such a
solution or proof, and nothing has been submitted anywhere.

## The 21, in Karp tree order

Full catalogue with decision questions, certificates and notes:
`catalogue.csv` (21 rows). Parent in the tree means Karp reduced the
parent to this problem.

| # | Karp name | Modern name | Reduced from |
|---|---|---|---|
| 1 | Satisfiability | SAT | root, Cook 1971 |
| 2 | 0-1 integer programming | 0-1 integer programming, Cx = d | 1 |
| 3 | Clique | Clique | 1 |
| 4 | Set packing | Set packing | 3 |
| 5 | Node cover | Vertex cover | 3 |
| 6 | Set covering | Set cover | 5 |
| 7 | Feedback node set | Feedback vertex set | 5 |
| 8 | Feedback arc set | Feedback arc set | 5 |
| 9 | Directed Hamilton circuit | Directed Hamiltonian cycle | 5 |
| 10 | Undirected Hamilton circuit | Undirected Hamiltonian cycle | 9 |
| 11 | Satisfiability, at most 3 literals per clause | 3-SAT | 1 |
| 12 | Chromatic number | Graph colouring | 11 |
| 13 | Clique cover | Clique cover | 12 |
| 14 | Exact cover | Exact cover | 12 |
| 15 | Hitting set | Hitting set | 14 |
| 16 | Steiner tree | Steiner tree | 14 |
| 17 | 3-dimensional matching | 3DM | 14 |
| 18 | Knapsack | Knapsack, Karp form close to subset sum | 14 |
| 19 | Job sequencing | Job sequencing, deadlines and penalties | 18 |
| 20 | Partition | Partition | 18 |
| 21 | Max cut | Max cut | 20 |

Two common errors avoided here. Travelling salesman is not in Karp 21; it
is a later descendant of Hamiltonian cycle. Karp knapsack is the exact-sum
form: integers a1 to ar and b, is there a 0-1 vector x with sum a_j x_j
equal to b, which is subset sum in modern terms, and Karp 0-1 integer
programming is feasibility Cx = d with no objective.

Sharp boundaries worth teaching from this list: 2-SAT is in P and 3-SAT is
NP-complete; 2-colouring is in P and 3-colouring is NP-complete;
bipartite matching (2-dimensional) is in P and 3DM is NP-complete;
Eulerian circuit is in P and Hamiltonian circuit is NP-complete; vertex
cover on bipartite graphs is in P (Konig) and in general NP-complete;
knapsack and partition are only weakly NP-complete, with pseudo-polynomial
dynamic programming in the numeric values, so binary encoding of the input
is what makes them hard. David Zuckerman showed in 1996 that every one of
the 21 has a constrained optimization version that cannot be approximated
within any constant factor unless P = NP.

## Computation run in this lane, exact

Code: `karp_reduction.py`. Output: `results.json`. Rerun with
`python3 karp_reduction.py` (about 30 seconds, local, $0).

Reduction implemented: the standard textbook 3-SAT to Clique reduction.
Karp original edge was SAT to Clique; the 3-SAT restriction uses the same
construction. Given a 3-CNF formula with m clauses, build a graph with one
vertex per literal occurrence (3m vertices), joining two vertices when
they are in different clauses and their literals are not complementary.
Claim: the formula is satisfiable if and only if the graph has a clique of
size m. Both sides were decided independently by brute force, and
witnesses were transported in both directions (satisfying assignment to
clique, clique to satisfying assignment) and checked.

Instance universes, all formulas are sets of clauses, each clause 3
literals on 3 distinct variables:

| Stratum | Universe | Instances | Satisfiable | Unsatisfiable | Mismatches |
|---|---|---|---|---|---|
| A | 3 variables, 0 to 8 clauses, exhaustive over the pool of 8 clauses | 256 | 255 | 1 | 0 |
| B | 4 variables, 0 to 4 clauses from pool of 32 | 41,449 | 41,449 | 0 | 0 |
| C | 5 variables, 0 to 3 clauses from pool of 80 | 85,401 | 85,401 | 0 | 0 |
| D | 4 variables, pool of 16 clauses supported on {0,1,2} or {1,2,3}, all subsets of size 8, 9, 10 | 32,318 | 31,758 | 560 | 0 |
| Total | | 159,424 | 158,863 | 561 | 0 |

Witness transport failures: 0. In strata A to C the clique side was
decided by plain subset enumeration. In stratum D, where graphs have 24
to 30 vertices and target cliques of size 8 to 10, the clique side was
decided by an exact branch-and-bound maximum clique solver with a greedy
colouring bound; that solver was cross-checked against subset enumeration
on every instance of strata A to C before being trusted on D, with 0
disagreements. Stratum D exists because small clause counts are almost
always satisfiable: strata B and C contain no unsatisfiable instance at
all, and stratum A contains exactly one, the formula with all 8 sign
patterns on 3 variables. Stratum D supplies 560 unsatisfiable instances
so the no side of the equivalence is genuinely exercised. In stratum D the
unsatisfiable counts by clause count are 16 of 12,870 at 8 clauses, 128 of
11,440 at 9 clauses, and 416 of 8,008 at 10 clauses.

Second reduction checked as a bonus: Clique to Vertex Cover by graph
complement, G has a clique of size at least k if and only if the
complement graph has a vertex cover of size at most n minus k. Checked on
all 32,768 labelled graphs on 6 vertices and all k from 0 to 6, which is
229,376 graph and k pairs, plus the identity omega(G) plus
tau(complement of G) equals n on every graph. Mismatches: 0.

Honest scope: this is finite verification of two known textbook
reductions. It is a checkable dent in understanding and in lab tooling,
not progress on P versus NP, and it proves nothing new. The general proof
of the reduction is the short argument in the code docstring: a clique of
size m picks exactly one occurrence per clause, since no edges run inside
a clause, and the picked literals are pairwise non-complementary, so they
extend to a satisfying assignment.

## Checkable $0 dents, ranked

Ranked by checkability first, then teaching and reuse value. None of these
can settle P versus NP; each produces an exact, rerunnable artifact.

1. Reduction verifier library for the whole Karp tree. Implement all 20
   tree edges as exact instance transformers with brute force equivalence
   checks on exhaustive small universes, as done here for 3-SAT to Clique
   and Clique to Vertex Cover. Next edges by ease: Clique to Set Packing,
   Vertex Cover to Set Cover, Exact Cover to Hitting Set, Partition to
   Max Cut. Criterion: each edge 0 mismatches on a stated exhaustive
   universe that includes both yes and no instances.
2. Boundary map certificates. For each sharp boundary (2-SAT against
   3-SAT, 2-colouring against 3-colouring, bipartite matching against
   3DM, Eulerian against Hamiltonian, bipartite vertex cover against
   general), implement the polynomial algorithm for the easy side and
   verify it against brute force on all small instances, with exact
   counts. This turns the catalogue notes into checked facts.
3. Weak against strong NP-completeness table. Implement the
   pseudo-polynomial DP for knapsack and partition, verify against brute
   force on all small integer lists, and measure running time against
   input bit length to show exactly where binary encoding bites.
4. Approximation gap exhibits. Small exact instances showing the vertex
   cover 2-approximation is tight, set cover greedy log n behaviour, and
   max cut values against the Goemans-Williamson 0.878 bound, all decided
   exactly by brute force at small size.
5. Claimed-proof triage checklist. A one-page barrier checklist
   (relativization, natural proofs, algebrization, plus encoding and
   certificate checks) applied to any future claimed P versus NP proof
   before the lab spends time on it. Verification literacy, no claim.
6. Formalization watch. Track machine-checked formalizations of Karp 21
   (for example Lean efforts) and record which of the 20 edges are
   formalized, with dates. Reading only, no submission.

## Falsifier

This report is wrong, and must be updated, if any of the following is
observed: a refereed and generally accepted proof of P = NP or P not equal
NP; a Clay status change for P versus NP; a polynomial time algorithm for
any Karp 21 problem accepted by the complexity community; or a rerun of
`karp_reduction.py` producing a mismatch, which would falsify either the
code or the stated instance universes and counts.

## Next criterion

Next step is dent 1, next edge Clique to Set Packing, then Vertex Cover to
Set Cover, each with an exhaustive small universe containing both yes and
no instances and 0 mismatches, added to `results.json` by rerunning
extended code. The lane is done for this round when the catalogue, this
report, the code and `results.json` agree with each other and a clean
rerun reproduces the counts above. No posting, submission, entry, signup,
spend or outreach is part of any next step; any public declaration needs
Haseem exact-text approval first.

## Sources, checked 29 Dec 2026

- Karp 21 list, tree nesting, Cook 1971 root, Zuckerman 1996:
  https://en.wikipedia.org/wiki/Karp%27s_21_NP-complete_problems
- Karp 1972 bibliographic detail, pages 85 to 103, definitions including
  Cx = d and subset-sum knapsack:
  https://prove2.me/missions/Reducibility_among_combinatorial_problems
  and https://algorithm.tamnd.com/karps-21-np-complete-problems/
- P versus NP unsolved, Clay US$1,000,000, status in December 2026:
  https://mathworld.wolfram.com/MillenniumPrizeProblems.html
  and https://en.wikipedia.org/wiki/P_=_NP_problem
  and https://tirajart.com/guides/millennium-prize-problems/
- Clay rules, qualifying publication, two years, general acceptance, no
  direct submissions: https://www.xlvii.dev/millennium
- Three barriers, dates and statements:
  https://pequalsnp.watch/articles/three-barriers-relativization-natural-proofs-algebrization/
  and https://www.math.ias.edu/~avi/PUBLICATIONS/MYPAPERS/SCOTT/alg.pdf
- Linearly growing reductions and the numbered list of 21:
  https://arxiv.org/pdf/1902.10349

## Files

- `REPORT.md`, this file.
- `catalogue.csv`, all 21 problems with decision questions, certificates,
  status and notes.
- `karp_reduction.py`, exact reduction checkers.
- `results.json`, machine-readable results of the run reported above.
