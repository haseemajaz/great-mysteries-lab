# Birch and Swinnerton-Dyer conjecture: Millennium Prize lane

Great Mysteries Lab. Owner: Haseem Ajaz. Public local work only, cost $0.
AI help declared. Accounting: solved 0, claims 0.
No posting and no submission were made for this report.
Rule used throughout: never call this solved without Clay recognition,
peer review, and the Clay two year rule. All 2026 AI-assisted claims
below are treated as provisional.

Date of status check: 29 December 2026.

## Headline numbers from the dent computed here

Three small conductor curves were checked from scratch in deterministic
Python (`bsd_check.py`, no Sage assumed, run time about 59 seconds):

| Curve | Rank (sourced) | Leading coefficient computed here | BSD right hand side | Absolute difference | Sha implied |
|---|---|---|---|---|---|
| 11a1 | 0 | L(E,1) = 0.253841860855910684 | 0.25384186085592 | 9.3e-15 | 0.999999999999963 |
| 14a1 | 0 | L(E,1) = 0.330223659344480539 | 0.330223659344483 | 2.8e-15 | 0.999999999999992 |
| 37a1 | 1 | L'(E,1) = 0.305999773834052302 | 0.305999773834052 | 2.8e-17 | 1.000000000000000 |

The differences are at the limit set by the 13 decimal digits of the
sourced real periods, not by the L-value computation: changing the
number of Dirichlet coefficients used in the approximate functional
equation from 80 to 160 to 240 changed the leading coefficient by
0.0 at 40 digit working precision for the rank 0 curves and by
1.8e-39 for 37a1. Exact integer point counts were cross-checked three
ways for every prime up to 199 (see Method). Full numbers are in
`results.json`.

This is a verification of known cases, not progress on the general
conjecture. Rank 0 and analytic rank 1 cases are already theorems
(Gross-Zagier and Kolyvagin, below), so agreement is expected. The
value of the dent is a reusable, checkable pipeline: exact a_p by
point counting, L-values by the approximate functional equation, and
the BSD leading term assembled from sourced invariants.

## Official status and 2026 AI-assisted claims

### Clay status

The Birch and Swinnerton-Dyer conjecture is one of the seven Clay
Millennium Prize Problems, with a $1,000,000 prize. As of the checks
reported on 20 to 28 December 2026, Clay does not list it as solved.
Reporting differs by date because the label changed during December:
sources reading the Clay site on 20 December 2026 report the label
"Unsolved", while sources reading it on 23 to 25 December 2026 report
the label "Active", the same label used for the Riemann hypothesis
and Navier-Stokes. Clay issued a statement on 23 December 2026
calling the 19 December release (below) an event of comparable
importance to the Riemann hypothesis announcement, saying the path to
rigorous human understanding will be arduous, that it will monitor
developments, and that its prize principles still hold: publication
in a qualifying refereed outlet, at least two years since
publication, and general acceptance by the mathematical community.
Nothing has appeared in a refereed journal, so the two year clock has
not started and no prize decision is possible before late 2028 at the
earliest. Sources:

- Cairn Commons status guide, 25 December 2026:
  https://cairn-commons.com/guides/birch-swinnerton-dyer-conjecture-proof-claim-december-2026
- Math Observer on the claimed proof, December 2026:
  https://math.observer/breakthroughs/openai-bsd-rank-conjecture-claim-2026/
- Beweislage file, checked 28 December 2026:
  https://beweislage.com/en/file/birch-swinnerton-dyer
- Post-Cutoff on the Clay statement of 23 December 2026:
  https://postcutoff.com/e/2026-12-23-clay-institute-update-riemann-birch-swinnerton-dyer-human-understanding/
- Wolfram MathWorld, Millennium Prize Problems (CMI status column
  read 20 December 2026):
  https://mathworld.wolfram.com/MillenniumPrizeProblems.html

### The 2026 claims, in order

1. 6 to 7 October 2026, OpenAI (unnamed internal model, public
   openai/math repository): claimed full BSD leading coefficient
   formula for every elliptic curve over Q whose q-power Selmer group
   has corank 0 or 1 at some prime q, with finiteness of Sha.
   Expert first reaction recorded 8 October 2026 (Frank Calegari):
   technical improvements on results already in the literature, no
   genuine progress towards the higher rank version. Provisional,
   not peer reviewed. Source: https://papex.org/problems/birch-swinnerton-dyer
2. 19 December 2026, OpenAI: 896 page manuscript "On the Birch and
   Swinnerton-Dyer Conjecture for elliptic curves over Q" claiming
   the weak (rank) form for every elliptic curve over Q, plus
   companion manuscripts claiming finiteness of the Tate-Shafarevich
   group for abelian varieties over number fields, a Riemann
   hypothesis for elliptic curves over Q and symmetric powers, and
   the Tate conjecture for divisors in positive characteristic with
   full BSD over global function fields. The manuscript explicitly
   does not determine the leading coefficient in general, so the
   strong form over Q was not claimed in this batch. A Lean 4
   formalisation was released with it. The formal statement is
   reported to match, word for word, the weakBSD statement in Google
   DeepMind's Formal Conjectures library as of 15 December 2026.
   Sources: https://en.wikipedia.org/wiki/Birch_and_Swinnerton-Dyer_conjecture
   and https://papex.org/blog/birch-swinnerton-dyer-conjecture-openai-proof-claim
3. Independent machine check, 20 December 2026, repeated 24 December
   2026: Andrew Sutherland (MIT) reported that all 48 of his checks
   passed, eight checks for each of six formal statements (the five
   released challenges plus an elliptic curve Riemann hypothesis
   statement he extracted), on isolated machines, using only the
   three standard Lean axioms propext, Classical.choice and
   Quot.sound, at openai/math commit 25d68c071b48, Lean v4.34.1,
   Mathlib tag v4.34.1. This establishes that the Lean kernel accepts
   the formal proof of the formal statement. It does not by itself
   establish that the formal statement means what Clay's text means
   (that is a human audit question, partly addressed by the Formal
   Conjectures match), nor that the 896 page written argument is
   correct or understood. No expert review of the manuscripts had
   been published as of 25 to 28 December 2026. Source:
   https://math.mit.edu/~drew/openai-bsd/
4. 25 December 2026 manuscripts, merged into the public repository
   26 to 27 December 2026, OpenAI: eight manuscripts totalling about
   2,478 pages claiming the strong BSD leading coefficient formula
   for every elliptic curve over Q and for abelian varieties over
   number fields, building on the 19 December batch. As of reporting
   on 28 December 2026, no completed independent replay of this
   second batch was documented and it is not peer reviewed.
   Provisional. Sources:
   https://freshsynapse.com/articles/openai-full-birch-swinnerton-dyer-claim-2026-12-28/
   and https://papex.org/problems/birch-swinnerton-dyer

Verdict for this lane: claimed, machine checked in part (weak form,
December 19 batch), not read and accepted by mathematicians, not
recognised by Clay. Solved count stays 0. If the Lean statement audit
holds up and the community accepts the formal proof, the mathematical
question may close well before the Clay prize process does; those are
different events and this report keeps them separate.

### Other recent progress (pre-claim literature and records)

- Average rank: Bhargava and Shankar proved the average rank of
  elliptic curves over Q ordered by height is bounded, first by 7/6
  using average 3-Selmer size 4, later below 0.885 using larger
  Selmer groups. Sources:
  https://en.wikipedia.org/wiki/Birch_and_Swinnerton-Dyer_conjecture
  and https://arxiv.org/html/1007.0052
- Most curves: Bhargava, Skinner and Zhang (2014) proved at least
  66.48 percent of elliptic curves ordered by height satisfy the
  rank part of BSD, combining Selmer statistics with Skinner-Urban
  and converse theorems. Source:
  https://www.inuslabs.com/research/points-and-zeros/known.html
- Skinner and Urban (2014) proved the Iwasawa main conjecture for
  GL(2) under hypotheses, giving converse theorems (small Selmer
  group implies L(E,1) nonzero, corank 1 implies analytic rank 1)
  and p-parts of the BSD formula in many cases. Same source as above.
- Rank records moved fast in 2026: the largest known lower bound for
  the rank of an elliptic curve over Q reached at least 32
  (Elkies, Klagsbrun and Li, 2026, after Alpoge and Howell reached
  30 and 31 in August 2026, and Elkies and Klagsbrun reached 29 in
  2024). Exact rank 32 for the record curves is conditional on GRH
  type assumptions or on the December 2026 claims; the largest
  unconditionally established exact rank reported is 22 (Samuel Li,
  September 2026). Whether ranks are bounded at all is open; the
  Park, Poonen, Voight and Wood heuristic (2019) predicts they are.
  Sources: https://web.math.pmf.unizg.hr/~duje/tors/rankhist.html
  and https://www.quantamagazine.org/updates/transformation/race-to-find-high-ranking-curves-shows-ais-current-limits/

## Plain English statement

An elliptic curve over Q is a smooth cubic equation such as
y^2 + y = x^3 - x^2 - 10x - 20, together with a point at infinity.
Its rational points (solutions with x and y fractions, plus infinity)
form a group under a geometric addition rule. By the Mordell-Weil
theorem this group is finitely generated: a finite torsion part
(points that return to infinity after finitely many additions) times
r copies of Z. The integer r is the rank. Rank 0 means finitely many
rational points. Rank 1 or more means infinitely many, generated by
r independent starting points.

For each prime p, count the solutions of the equation modulo p. For
good primes the count is p + 1 - a_p for a small integer a_p with
|a_p| at most 2 sqrt(p) (Hasse). These a_p assemble into the
Hasse-Weil L-function L(E, s), an Euler product over primes that
converges for Re(s) greater than 3/2 and extends, by modularity, to
an entire function of s. Near s = 1 it has a Taylor expansion
L(E, s) = c_r (s-1)^r + higher terms, where r is the order of
vanishing at s = 1 (the analytic rank) and c_r is the leading
coefficient.

Weak BSD (the Clay prize statement, in Andrew Wiles's formulation):
for every elliptic curve E over Q,

  ord_{s=1} L(E, s) = rank of E(Q).

Strong BSD (the refined formula): the Tate-Shafarevich group Sha(E/Q)
is finite, and

  L^{(r)}(E, 1) / r! =
      Omega_E * Reg_E * |Sha(E/Q)| * (product over p of c_p)
      / |E(Q)_tors|^2,

where Omega_E is the real period (integral of the invariant
differential over the real points, counting both components when
there are two), Reg_E is the regulator (determinant of the canonical
height pairing on a basis of E(Q) modulo torsion, equal to 1 when
r = 0), c_p are the Tamagawa numbers (local component indices, equal
to 1 at good primes), and |E(Q)_tors| is the torsion order. Every
factor on the right except Omega_E and Reg_E is a positive integer,
and |Sha| is predicted to be a perfect square when finite.

In one sentence: counting solutions modulo primes, packaged as an
L-function, exactly determines how many independent rational
solutions exist, and even the first nonzero Taylor coefficient at
s = 1 is an explicit product of arithmetic invariants.

## Known partial results (before the December 2026 claims)

- Modularity: every elliptic curve over Q is modular (Wiles;
  Breuil, Conrad, Diamond and Taylor). This gives analytic
  continuation and the functional equation for L(E, s), so the
  statement at s = 1 makes sense, and the root number w = plus or
  minus 1 forces the analytic rank to be even or odd respectively.
- Coates and Wiles (1977): for CM elliptic curves, L(E,1) nonzero
  implies E(Q) is finite (rank 0 direction in the CM case), using
  Iwasawa theory over the CM field.
- Gross and Zagier (1986): L'(E,1) is, up to explicit nonzero
  factors, the canonical height of a Heegner point. In particular
  analytic rank 1 implies the Heegner point has infinite order, so
  algebraic rank is at least 1.
- Kolyvagin (1989): combined with Gross-Zagier, analytic rank 0
  implies algebraic rank 0, and analytic rank 1 implies algebraic
  rank 1; in both cases Sha is finite. So weak BSD is a theorem for
  analytic rank 0 and 1, and the strong formula is known up to
  controlled factors in these cases, with p-parts from Iwasawa
  theory (Kato; Skinner and Urban).
- Converse direction in low Selmer corank: Skinner-Urban and related
  Iwasawa main conjectures give, under hypotheses, that Selmer
  corank 0 implies L(E,1) nonzero and corank 1 implies analytic
  rank 1.
- Statistics: bounded average rank (Bhargava-Shankar) and BSD rank
  equality for at least 66.48 percent of curves
  (Bhargava-Skinner-Zhang), as above.
- Computation: the formula is verified numerically for millions of
  curves in the LMFDB; analytic Sha always comes out a perfect
  square. This is evidence, not proof, for rank 2 and above.

## Why it is hard, and the barriers

1. Higher rank has no Heegner point machine. Gross-Zagier produces
   one point from L'(E,1). For analytic rank 2 or more there is no
   general construction of r independent points from derivatives of
   L, and no Euler system known to bound the Selmer group by the
   analytic rank in general. Before December 2026, no curve of
   analytic rank 2 or more had even one rational point proved to
   exist from the analytic side in general.
2. Sha finiteness is not known in general. Sha measures the failure
   of the local-to-global principle for E. The strong formula needs
   |Sha| to be a finite integer; without finiteness the right hand
   side is not even defined. Finiteness is known in analytic rank
   0 and 1 (Kolyvagin) and is part of the December 2026 claims.
3. The two sides live in different worlds. The rank is discrete
   algebra; the order of vanishing is complex analysis of an Euler
   product defined by finite field point counts. Every known bridge
   (modularity, Heegner points, Euler systems, Iwasawa theory)
   reaches only low rank or average cases.
4. Rank itself is not known to be computable. There is no proven
   algorithm that computes the rank of an arbitrary elliptic curve
   over Q with a guarantee, and no known bound on rank. BSD would
   give such an algorithm in principle (compute analytic rank from
   L, search for points until they match).
5. Verification barrier for the 2026 claims: an 896 page manuscript
   and a Lean development with about 14,694 modules in the BSD
   import closure cannot be read line by line quickly. Trust has to
   move to statement auditing (does the formal statement match the
   intended one, including bad prime factors in the L-series
   definition and the meaning of rank) plus kernel checking, which
   is exactly what Sutherland's checks and the Formal Conjectures
   match begin to do, and what peer review has not yet done.

## Method of the dent

Curves, in Cremona notation with a-invariants [a1, a2, a3, a4, a6]:

- 11a1: [0, -1, 1, -10, -20], conductor 11, rank 0, torsion order 5,
  Tamagawa product 5, real period 1.2692093042796, regulator 1,
  Sha order 1, root number +1.
- 14a1: [1, 0, 1, 4, -6], conductor 14, rank 0, torsion order 6,
  Tamagawa product 6, real period 1.9813419560669, regulator 1,
  Sha order 1, root number +1.
- 37a1: [0, 0, 1, -1, 0], conductor 37, rank 1, torsion order 1,
  Tamagawa product 1, real period 5.9869172924639 (two real
  components), regulator 0.051111408239969, Sha order 1,
  root number -1, generator (0, 0).

Sourced invariants: 11a1 and 37a1 from the bundled LMFDB and Cremona
table at
https://raw.githubusercontent.com/owenpkent/birch-swinnerton-dyer/main/experiments/_shared/curve_data.py
(attribution there: LMFDB Collaboration 2024; Cremona ecdata);
14a1 period, regulator, Tamagawa product, torsion and L-value from
https://qourat.com/research/bsd-rank-tests/laboratory/ ;
cross-check values for 11a1 and 37a1 from
https://www.inuslabs.com/research/points-and-zeros/conjecture.html .
Rank, period, regulator, Tamagawa product, torsion order, root
number and Sha order are taken from these tables and are not derived
from the L-value, so the comparison is a genuine cross-check. The
code additionally exhibits torsion points of order exactly 5 on 11a1
(for example (5, 5)) and exactly 6 on 14a1 ((9, 23)) by exact rational
group law, matching the sourced torsion orders from below, and
approximates the canonical height of the 37a1 generator (0, 0) by the
doubling limit h(2^n P) / 4^n, reaching 0.051110649 at n = 8 against
the sourced regulator 0.051111408, consistent convergence from the
naive height sequence.

Exact a_p: for every prime p up to 199, the affine point count over
F_p was computed three ways and all three asserted equal:
(1) brute enumeration of all (x, y) pairs in F_p^2;
(2) value-frequency counting of y solutions for each x;
(3) for odd p, completing the square and counting
1 + Legendre(g(x)) with g(x) = 4x^3 + b2 x^2 + 2 b4 x + b6.
Then a_p = p - (affine count), which is correct both at good primes
(total count p + 1 - a_p including infinity) and at the multiplicative
bad primes here (a_p = +1 split, -1 nonsplit). Hasse's bound
|a_p| at most 2 sqrt(p) was asserted at good primes. First values,
for example 37a1: a_2 = -2, a_3 = -3, a_5 = -2, a_7 = -1, a_11 = -5,
a_13 = -2, a_37 = -1 (bad, nonsplit). Full table in `results.json`.
Discriminants computed exactly from the a-invariants give bad primes
{11}, {2, 7} and {37} respectively, matching the conductors.

L-values: Dirichlet coefficients a_n for n up to 240 were built from
a_p by multiplicativity (good p: a_{p^k} = a_p a_{p^{k-1}} -
p a_{p^{k-2}}; bad p: a_{p^k} = a_p^k). L(E, s) was evaluated by the
approximate functional equation for the completed L-function
Lambda(s) = N^{s/2} (2 pi)^{-s} Gamma(s) L(E, s) with
Lambda(s) = w Lambda(2 - s):

  Lambda(s) = sum_n a_n [ c_n^s Gamma(s, alpha n)
                          + w c_n^{2-s} Gamma(2-s, alpha n) ],

alpha = 2 pi / sqrt(N), c_n = sqrt(N) / (2 pi n), Gamma(s, x) the
upper incomplete gamma function (mpmath, 40 digit precision).
L'(E,1) for 37a1 was obtained by differentiating this expression.
Sanity checks: L(E,1) for 37a1 came out 0.0 exactly as the root
number -1 forces; the partial Euler product at s = 3 over primes up
to 199 matched the AFE value L(E,3) to about 3e-6, 1.4e-7 and 1.5e-6
for the three curves, the expected truncation size at s = 3.

Result: headline table above. In each case the Sha value implied by
solving the BSD formula for |Sha| is 1 to within 4e-14, a perfect
square as predicted, using only the computed leading coefficient and
the sourced period, regulator, Tamagawa product and torsion.

Limitations, stated plainly: period and regulator are sourced, not
computed here (the height sequence only corroborates the regulator);
rank is sourced from tables, although analytic rank 0 and 1 plus
Gross-Zagier and Kolyvagin make the algebraic rank a theorem once
the analytic side is computed; Tamagawa numbers and torsion order
are sourced, with torsion corroborated from below by explicit
points. Nothing here touches rank 2 or above, Sha finiteness in
general, or the truth of the December 2026 claims.

## Lean formalisation target

Mathlib status, as evidenced by the December 2026 formalisation and
Sutherland's verification page: Mathlib has WeierstrassCurve with
Affine.Point as a group, a Hasse-Weil LSeries definition, meromorphic
order (meromorphicOrderAt), and Module.finrank for the rank. The
weak BSD statement used in the claim is:

  exists L, HasMeromorphicContinuation E L and
  meromorphicOrderAt L 1 = Module.finrank Z E.Point,

matching the Formal Conjectures library statement
WeierstrassCurve.Affine.Rat.weakBSD. So the statement layer exists;
what Mathlib does not have as accepted library material is the proof,
the BSD invariants in the strong formula (regulator, Tamagawa
numbers, Sha as a defined group with finiteness), or the analytic
theory of L(E, s) beyond definitions. The claimed proof is an
external development of about 14,694 modules, not Mathlib.

No Lean toolchain is installed in this workspace (checked: no lean,
lake or elan on PATH), so no Lean code was compiled for this report.
Realistic dents, in order:

1. Statement audit table (no toolchain needed): map each symbol in
   the Lean weakBSD statement to Clay's text and to the definitions
   used here, flagging the two known pressure points: bad prime
   Euler factors in WeierstrassCurve.LSeries, and finrank versus
   freeRank under finite generation of E(Q). This is the human check
   that kernel checking cannot do.
2. Small decidable facts in Lean once a toolchain exists: for 11a1,
   a_2 = -2 and a_3 = -1 by deciding finite field point counts,
   mirroring the exact counts in `bsd_check.py`. This tests that the
   LSeries coefficients in Mathlib agree with point counting on a
   concrete curve.
3. A bridge lemma proved from Mathlib alone: uniqueness of
   meromorphic continuation implies every continuation has the same
   order at s = 1, and finrank equals freeRank for a finitely
   generated abelian group. A version of this bridge already exists
   in a public repository connecting the claimed proof to another
   frozen statement; reproducing it independently, without importing
   the claimed proof as truth, is a checkable dent.

Explicitly not a dent: importing the December 2026 Lean development
and restating its theorem. That adds no verification.

## Falsifier

Any one of these would falsify BSD or break this lane's accounting:

- A single elliptic curve over Q with proven algebraic rank different
  from proven analytic rank (for example analytic rank 0 with a
  proven infinite order rational point, contradicting Kolyvagin, or
  analytic rank 2 with proven algebraic rank 0 or 1).
- A rank 0 or 1 curve where the leading coefficient, computed with
  rigorous error bounds, differs from the BSD right hand side with
  independently computed period, regulator, Tamagawa numbers and
  torsion, so that implied Sha is not a positive integer square.
  For the three curves here that would mean a rerun difference above
  1e-12, far above the observed 1e-14 level set by period digits.
- A statement mismatch in the December 2026 Lean formalisation, for
  example LSeries using wrong bad prime factors or finrank not
  equalling the Mordell-Weil rank, which would falsify the claim
  that the checked theorem is Clay's problem, without falsifying
  BSD itself.
- Sha proved infinite for some curve over Q, which would kill the
  strong formula as stated.

## Next criterion

One measurable next step, still $0 and local: extend the pipeline to
the rank 2 curve 389a1 and compute L''(E,1) / 2 by the same AFE
method, checking implied Sha against sourced invariants to within
1e-10, and independently compute one real period by numerical
integration (or AGM from the cubic roots) to 12 digits so that at
least one curve in the table has no sourced period. Success is a
results.json entry meeting both tolerances with the three-way point
count assertions passing; failure at either tolerance is reported
as a negative result, not tuned away. In parallel, the Lean
statement audit table (dent 1 above) is the next formalisation
criterion. Neither step changes the accounting: solved 0, claims 0,
until Clay recognition, peer review and the two year rule are all
met for some proof, whoever produced it.

## Files

- `REPORT.md`: this file.
- `bsd_check.py`: deterministic checker, exact point counts,
  AFE L-values, BSD comparison, torsion and height exhibits.
- `results.json`: full numeric output, including a_p tables,
  stability checks and implied Sha values.
