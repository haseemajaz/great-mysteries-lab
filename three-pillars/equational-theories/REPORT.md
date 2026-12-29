# Equational Theories Project

Great Mysteries Lab, three-pillars lane. AI declared. Solved 0, claims 0, $0.
Public and local only. Nothing posted, submitted, or spent. This report
reproduces a small exact sample of the method. It makes no claim on the
full graph.

## The question

A magma is a set with one binary operation, written x ◇ y, and no axioms.
An equational law is an identity the operation may satisfy for all values
of its variables, for example commutativity x ◇ y = y ◇ x, or
associativity (x ◇ y) ◇ z = x ◇ (y ◇ z). One law implies another when
every magma satisfying the first also satisfies the second. A
non-implication is shown by one countermodel: a magma satisfying the
first law and failing the second.

Terence Tao proposed the project in September 2024, inspired by a 2023
MathOverflow question about whether any law lies strictly between
associativity and the constant law. Take every law using the operation at
most four times, up to renaming variables and swapping the two sides.
There are 4,694 such laws, hence 4,694 × 4,693 = 22,028,942 ordered pairs
of distinct laws to decide.

## History and how it was attacked

1. Brute force first. Enumerating all small finite magmas refuted a large
   share of false implications at once, because one small table settles
   every pair where it satisfies the first law and fails the second.
2. Automated provers next. Vampire, Prover9, the model finder Mace4, and
   SAT solvers such as Kissat and Glucose handled most of the remainder:
   superposition proofs for true implications, finite model search for
   false ones.
3. Human constructions for the hard core. Just under a thousand
   implications resisted the cheap methods. Contributors built new magma
   constructions for them: linear models over rings, greedy infinite
   tables, a new invariant called the twisting semigroup, and others.
   All of the remaining hard cases turned out to be non-implications.
4. Lean as referee. Every proof and refutation had to be entered as Lean
   code and pass the kernel checker. Transitivity and duality (reversing
   the operation) reduced the work: only 10,657 true implications needed
   a direct proof, with 586,925 explicit refutations, and programs
   outside Lean derived the rest of the graph from that generating set.
   The codebase was about 166,564 lines of Lean, about 77 percent of it
   machine generated. Extra checks, such as lean4checker and a ban on
   native_decide, guarded against exploit style proofs.

Modern large language models played only a small part in the original
project, which was largely done in 2024. The December 2025 report says
the older automated theorem provers were far cheaper and already handled
the overwhelming majority of what advanced AI tools could resolve.

## Current status, verified live 29 Dec 2026

- Unrestricted magmas: complete. The primary goal was reached on
  14 April 2025. Counting each law implying itself, 8,178,279 of
  22,033,636 implications (37.12 percent) are true and 13,855,357
  (62.88 percent) are false. The 4,694 laws fall into 1,415 equivalence
  classes; the largest, 1,496 laws, is equivalent to the singleton law.
  The final report is arXiv:2512.07087, December 2025, 34 authors:
  https://arxiv.org/abs/2512.07087
- Finite magmas: the December 2025 paper left exactly one pair open, up
  to duality: does E677, x = y ◇ (x ◇ ((y ◇ x) ◇ y)), imply E255,
  x = ((x ◇ x) ◇ x) ◇ x, for finite magmas? The authors conjectured no.
  December 2026 sources report this is now settled, provisionally:
  a 377-element finite countermodel was posted on 7 Dec 2026, smaller
  ones followed the same day, and a Lean refutation on 197 elements was
  merged into the project repository on 9 Dec 2026. The project
  dashboard now shows both the general graph and the finite graph at
  100.00000 percent complete, with zero entries lacking proof:
  https://teorth.github.io/equational_theories/dashboard/
  Treat the finite completion as provisional until an updated formal
  report appears; the merged Lean refutation and the dashboard are the
  checkable evidence, not press coverage. One secondary source reports
  the smallest known countermodel at 131 elements as of 27 Dec 2026,
  with minimality open. That figure is unverified here.
- Remaining unknowns are now outside the original graph: laws of order
  five and beyond, where implication becomes undecidable for
  sufficiently long laws; the smallest finite E677 countermodel; and
  structural patterns the project observed without proof, such as the
  reported sizes of weak central groupoids.

## The lesson: automated search plus formal checking

The project is the cleanest demonstration so far of a division of labour
that scales. Machines search: brute force, SAT, and superposition
provers are tireless and cheap, and their output does not need to be
trusted. A formal checker referees: Lean accepts or rejects each piece
mechanically, so dozens of contributors, many not professional
mathematicians, could add results nobody had to re-read by hand. Humans
spend their effort only on the residue the machines cannot crack, and
that residue is where new mathematics appeared. The same pattern, search
freely and verify formally, is the template for any large case analysis
where each case has a machine checkable certificate.

## Our checkable dent: an exact 12-law sample

Code: analysis.py. Output: results.json. Rerun with: python3 analysis.py

Method. A term evaluator for magma laws, then exhaustive enumeration of
every magma table on 2 elements (2^4 = 16) and on 3 elements
(3^9 = 19,683), 19,699 tables in total. Twelve sample laws:

| ID | Law | Models, n=2 | Models, n=3 | Combined |
|---|---|---:|---:|---:|
| S1 | x = x (trivial) | 16 | 19,683 | 19,699 |
| S2 | x = y (singleton) | 0 | 0 | 0 |
| S3 | x ◇ y = z ◇ w (constant) | 2 | 3 | 5 |
| S4 | x ◇ y = y ◇ x (commutativity) | 8 | 729 | 737 |
| S5 | (x ◇ y) ◇ z = x ◇ (y ◇ z) (associativity) | 8 | 113 | 121 |
| S6 | x ◇ x = x (idempotence) | 4 | 729 | 733 |
| S7 | x ◇ y = x (left projection) | 1 | 1 | 2 |
| S8 | x ◇ y = y (right projection) | 1 | 1 | 2 |
| S9 | x = y ◇ (y ◇ x) | 4 | 64 | 68 |
| S10 | x = (x ◇ y) ◇ y | 4 | 64 | 68 |
| S11 | x = ((x ◇ x) ◇ x) ◇ x (E255) | 4 | 1,331 | 1,335 |
| S12 | x = y ◇ (x ◇ ((y ◇ x) ◇ y)) (E677) | 0 | 0 | 0 |

Exact implication matrix restricted to sizes 2 and 3. Rows are the
antecedent, columns the consequent. X means refuted by a recorded
countermodel of size at most 3, which refutes the implication for all
magmas. ? means not refuted up to size 3, which proves nothing in
general. Dot is the diagonal.

```
       S1   S2   S3   S4   S5   S6   S7   S8   S9  S10  S11  S12
  S1    .    X    X    X    X    X    X    X    X    X    X    X
  S2    ?    .    ?    ?    ?    ?    ?    ?    ?    ?    ?    ?
  S3    ?    X    .    ?    ?    X    X    X    X    X    X    X
  S4    ?    X    X    .    X    X    X    X    X    X    X    X
  S5    ?    X    X    X    .    X    X    X    X    X    X    X
  S6    ?    X    X    X    X    .    X    X    X    X    ?    X
  S7    ?    X    X    X    ?    ?    .    X    X    ?    ?    X
  S8    ?    X    X    X    ?    ?    X    .    ?    X    ?    X
  S9    ?    X    X    X    X    X    X    X    .    X    X    X
 S10    ?    X    X    X    X    X    X    X    X    .    X    X
 S11    ?    X    X    X    X    X    X    X    X    X    .    X
 S12    ?    ?    ?    ?    ?    ?    ?    ?    ?    ?    ?    .
```

Headline counts. 132 ordered pairs of distinct sample laws. 90 refuted
by a countermodel of size at most 3, each recorded in results.json with
its table, table code, and a failing variable assignment, and each
re-verified by the script. 42 not refuted up to size 3.

Reading the 42 honestly:

- 22 are vacuous. S2 (singleton) and S12 (E677) have no models of size
  2 or 3 at all, so nothing of that size can refute their implications.
  This is exactly why E677 was hard: its smallest known finite models
  that fail E255 have well over a hundred elements, far beyond brute
  force over all tables. For S2 the implication is genuinely true in
  general, since a one-element magma satisfies every law. For S12 the
  sample says nothing.
- 10 are the trivial consequent S1, which every law implies.
- The remaining 10 are real small-size survivors, several of them true
  in general by short proofs: constant implies commutativity and
  associativity; idempotence implies E255; left projection implies
  associativity, idempotence, S10, and E255; right projection implies
  associativity, idempotence, S9, and E255. The sample does not prove
  these; it only fails to refute them at sizes 2 and 3.

Worked countermodels, all recorded in results.json:

- Commutativity does not imply associativity: 668 countermodels of size
  at most 3; first is the size 2 table rows [1,0], [0,0], failing
  associativity at (x,y,z) = (0,0,1).
- Associativity does not imply commutativity: 52 countermodels; first
  is right projection, rows [0,1], [0,1].
- E255 does not imply idempotence: 602 countermodels, and none of size
  2; the first needs size 3, rows [0,0,1], [0,1,2], [0,0,0], failing
  idempotence at x = 2. A size 2 search alone would have missed this.
- Every sampled law with a model of size at most 3 fails to imply both
  S2 and S12, refuted in each case by its own small models.

Independent recount. A second implementation in the same script, using
itertools.product tables and the laws written as direct Python lambdas,
recomputes every model count and every countermodel count. The script
asserts exact agreement on all 19,699 tables, all 12 model counts, and
all 132 countermodel counts, and re-verifies all 90 recorded
countermodels. It passes.

## Limits

Sample only: 12 laws, sizes 2 and 3. Refuted entries are exact and
general. Not-refuted entries are bounded evidence only, and 22 of the 42
are vacuous. Nothing here touches the 4,694-law graph, and no novelty is
claimed: brute force over small magmas was the project's own first step,
run there up to size 4 and far beyond this sample. Solved 0, claims 0,
$0. AI declared.

## Sources

- Project paper, arXiv:2512.07087, December 2025:
  https://arxiv.org/abs/2512.07087
- Project dashboard, both graphs 100.00000 percent, zero without proof:
  https://teorth.github.io/equational_theories/dashboard/
- Finite case completion report, 7 to 8 Dec 2026, provisional:
  https://thehighergeometer.wordpress.com/2026/12/08/finite-case-equational-theories-project-complete/
- Review noting the merged Lean refutation of 9 Dec 2026:
  https://github.com/lefttosolve2/open-math-agents/issues/333564
