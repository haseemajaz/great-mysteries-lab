# Smale's problems: status catalogue and one exact check

Great Mysteries Lab lane. Public working, $0 spent, solved 0, claims 0.
AI help is declared: this report and the code in this folder were prepared
with AI assistance for Haseem Ajaz. Nothing here is a lab discovery.
No posting, submission, outreach or spend is authorised by this file.

Date of status check: 29 December 2026.
Computation in this folder: `check_jacobian.py`, output `results.json`.

## What the list is

Steve Smale proposed eighteen problems for the twenty-first century in
1998, in reply to a request from Vladimir Arnold on behalf of the
International Mathematical Union. The original paper is "Mathematical
Problems for the Next Century", Mathematical Intelligencer 20 (2), 7 to 15,
1998, republished in 1999. Four of the eighteen later became Clay
Millennium Prize Problems: Riemann hypothesis (1), Poincare conjecture
(2), P versus NP (3), and Navier-Stokes (15).

Sources used for status, with the dates the sources themselves carry:

- Wikipedia, "Smale's problems", page crawled 2026-12-23.
  https://en.wikipedia.org/wiki/Smale%27s_problems
- Wolfram MathWorld, "Smale's Problems", page crawled 2026-12-28.
  https://mathworld.wolfram.com/SmalesProblems.html
- Secsig, "Smale's eighteen problems: a list for the computer age, and how
  much of it has moved", status documented on 26 November 2026.
  https://secsig.org/research-library/mathematics/smales-problems/
- Wikipedia, "Millennium Prize Problems", updated within a day of the
  29 December 2026 check, for Clay prize status and rules.
  https://en.wikipedia.org/wiki/Millennium_Prize_Problems
- Jacobian counterexample explanations, for the explicit map checked here.
  https://jacobianfun.org/jacobian-explained
  https://tekete.co.nz/research/jacobian-verification

## How to read the counts

2026 produced several large claims on this list. The sources do not agree
on a single word such as "solved" for them, so this report keeps five
separate buckets. A claimed or Lean-formalised result is not counted as
accepted, and a Clay listing is reported separately from mathematical
evidence.

| Bucket | Count | Problems |
| --- | ---: | --- |
| Accepted resolved | 3 | 2, 14, 17 |
| Refuted as stated for all dimensions, named subcase still open | 1 | 16 (false for dimension 3 and above, dimension 2 open) |
| 2026 claim or formalisation, pending digestion or acceptance | 5 | 1, 5, 9, 13, 15 |
| Partial or split progress, general case open | 5 | 6, 8, 10, 11, 12 |
| Open, or open-ended programme with no agreed finish line | 4 | 3, 4, 7, 18 |
| Total | 18 | 1 to 18 |

Stricter pre-2026 reading, for comparison: the same 3 accepted solutions
(2, 14, 17), the real half of 11 solved in 2007, and everything else open,
partial, split or programmatic. The movement in 2026 is real as a record
of claims and certificates, but only problem 16 in that group is a short
finite certificate that this lab could check exactly at $0, which is why
it is the computation below.

## Catalogue

| # | Problem, shortened | Status at 29 Dec 2026 | Evidence source |
| --- | --- | --- | --- |
| 1 | Riemann hypothesis: every nontrivial zeta zero has real part 1/2 | Claimed formal proof, pending digestion. Lean proof announced 20 Nov 2026, certified by the Lean FRO and Mathlib Initiative on 21 Nov 2026 per Secsig. Clay listing still Active, not accepted. MathWorld says proved, Wikipedia says formally proven but not yet digested. | Secsig, status 26 Nov 2026; MathWorld, crawled 2026-12-28; Wikipedia Smale page, crawled 2026-12-23 |
| 2 | Poincare conjecture: every simply connected closed 3-manifold is homeomorphic to the 3-sphere | Accepted resolved, yes. Perelman, Ricci flow, preprints 2002 to 2003. | Wikipedia Smale page; Secsig; MathWorld |
| 3 | P versus NP | Open. Classical Turing version unsolved per Clay. Smale's complex-number version is a separate question and also unsettled in the sources checked. | Secsig, 26 Nov 2026; MathWorld |
| 4 | Shub-Smale tau-conjecture: number of distinct integer zeros of f in Z[x] bounded by a polynomial in its straight-line complexity tau(f) | Open as stated. Related 2026 lab claims on arithmetic circuits do not resolve it in the sources checked. | Secsig; MathWorld; Wikipedia Smale page |
| 5 | Decide whether a plane Diophantine equation f(x, y) = 0 has an integer solution in exponential time (2s)^c | Claimed in 2026 manuscripts, pending. Wikipedia and Secsig still list it unresolved or open as stated. MathWorld records Li (2026, version 2.0 dated 19 Dec 2026) reporting membership in NP, plus Chandler (2026) and Zhang and Xuan (2026) deterministic algorithms. | MathWorld, crawled 2026-12-28; Secsig; Wikipedia Smale page |
| 6 | Finitely many relative equilibria (central configurations) in the n-body problem for any positive masses | Partial, general case open. Four bodies proved by Hampton and Moeckel (2006). Almost all planar five-body systems by Albouy and Kaloshin (2012). Secsig records October 2026 preprints claiming planar five bodies for all positive masses. | MathWorld; Secsig; Wikipedia Smale page |
| 7 | Polynomial-time algorithm for N points on the 2-sphere with logarithmic energy within a constant of the minimum | Open. Secsig records a November 2026 conditional construction with sublinear energy gap. MathWorld records Kabra et al., 11 Nov 2026, and notes the construction does not attain the target even under its assumptions. | Secsig; MathWorld |
| 8 | Dynamical model of general equilibrium with price adjustment | Partial, not a sharply stated yes or no question. Gjerstad (2013) stochastic extension tested on a two-commodity experiment. Lindgren (2022) dynamic programming model with Lyapunov conditions. No consensus in sources that this closes Smale's ask. | Wikipedia Smale page; Secsig; MathWorld |
| 9 | Strongly polynomial time linear programming: decide Ax >= b over the reals | Claimed in 2026, pending. Wikipedia: proof claimed by OpenAI in its repository of mathematical papers. Secsig: open in refereed sources checked, 24 Nov 2026 lab manuscript with rational case formalised by its authors. MathWorld: OpenAI reports a strongly polynomial algorithm, Lean scope covers the rational case. | Wikipedia Smale page; Secsig; MathWorld |
| 10 | Pugh closing lemma in higher smoothness | Partial, general case open. C^1 case known from Pugh (1967). C-infinity closing lemma for Hamiltonian diffeomorphisms of closed surfaces by Asaoka and Irie (2016). General C^r case open. | MathWorld; Secsig; Wikipedia Smale page |
| 11 | Is one-dimensional dynamics generally hyperbolic? (a) complex polynomials, (b) real interval maps | Split. (b) resolved by Kozlovski, Shen and van Strien (2007). (a) complex case open, including the Mandelbrot parameter space. | Wikipedia Smale page; Secsig; MathWorld |
| 12 | Diffeomorphisms with trivial centralizer dense in Diff^r(M) | Partial, higher smoothness open. C^1 generic case proved by Bonatti, Crovisier and Wilkinson (2009). Open for r greater than 1. | Wikipedia Smale page; Secsig; MathWorld |
| 13 | Quantitative Hilbert 16: limit cycles of a planar polynomial vector field of degree d bounded by d^q for a universal q | Claimed negative answer in 2026, pending review. Wikipedia records a Lean-formalised claim of a superpolynomial lower bound, of order d^(c log log d), with independent review pending, retrieved 2026-12-23. Secsig and MathWorld still list it open as stated. | Wikipedia Smale page; Secsig; MathWorld |
| 14 | Lorenz attractor: does it exhibit strange attractor properties? | Accepted resolved, yes. Warwick Tucker, computer-assisted proof, 2002. | Wikipedia Smale page; Secsig; MathWorld |
| 15 | Navier-Stokes in R^3, no external force: always a unique smooth solution for all time? | Claimed counterexample in 2026, pending acceptance. Wikipedia records a claim by Levent Alpoge and Tristan Buckmaster for the unforced case. MathWorld adds that their Lean development is conditional on a numerical certificate not in the release. Clay listing Active per the Millennium sources, no prize decided. | Wikipedia Smale page; MathWorld; Millennium Prize Problems page |
| 16 | Jacobian conjecture: polynomial map with nonzero constant Jacobian determinant has a polynomial inverse | Refuted for dimension 3 and above by an explicit counterexample announced 19 to 20 July 2026 by Levent Alpoge, crediting AI assistance. Dimension 2 remains open, so the planar problem is not closed. This lab checked the dimension 3 certificate exactly, see below. | MathWorld; Secsig; Jacobian explanation pages listed above |
| 17 | Solving polynomial systems: approximate zero in average polynomial time | Accepted resolved, yes. Beltran and Pardo (2008) randomised average Las Vegas algorithm. Lairez deterministic version, 2016 in Wikipedia and Secsig, journal 2017 in MathWorld. | Wikipedia Smale page; Secsig; MathWorld |
| 18 | Limits of intelligence: mathematical models of human and machine intelligence and learning | Open-ended programme. No generally accepted definition of intelligence or single criterion for solved in the sources checked. | MathWorld; Secsig; Wikipedia Smale page |

## Prize and prestige note

The Smale list itself carries no prize money. Prestige is the reward for
most entries, plus the usual academic credit for partial results.

Money enters only through the four Clay overlaps. Each Millennium Prize
Problem carries one million US dollars pledged by the Clay Mathematics
Institute. As of the December 2026 sources checked, the only Millennium
Prize Problem officially declared solved is the Poincare conjecture,
awarded to Grigori Perelman in 2010, and he declined the money. Clay does
not consider a claimed solution until at least two years after publication
in a qualifying outlet and general acceptance in the mathematical
community. So even if the 2026 Riemann and Navier-Stokes claims hold up,
no prize is decided in December 2026, and P versus NP remains open with
its prize untouched. For this lab the working figure stays $0 earned,
$0 spent, and no prize claim of any kind.

## Checkable dents at $0, ranked

Ranked by exact checkability first, then by chance of a small new record
or a clean negative result, then by cost. All are local computation and
reading. None needs a purchase, a submission or an account.

1. Problem 4, tau-conjecture record table. Enumerate straight-line
   programs up to a small tau bound, build each polynomial exactly with
   integer coefficients, count distinct integer zeros exactly, and record
   the largest ratio of zero count to (1 + tau)^2. The exponent 2 is the
   known lower bound direction noted by Smale via Strassen. A finite
   table is fully checkable, and any record entry is a concrete dent,
   even though it cannot prove or refute the conjecture. This is the top
   dent because every step is exact integer arithmetic.
2. Problem 16, planar case bounded search plus seed family checks.
   Verify exact families of dimension 3 Keller maps from seed
   polynomials, and separately run an exact bounded-degree search for
   dimension 2 Keller maps with a collision, recording a negative result
   with its search bounds. The dimension 2 case is open, so a bounded
   negative certificate is honest progress in bookkeeping, not a solution.
3. Problem 7, sphere points finite N records. Run deterministic
   constructions for N up to a few hundred, compute logarithmic energy in
   high precision, and compare against published records and lower
   bounds. Checkable, but floating point or interval arithmetic makes the
   certificate weaker than rank 1.
4. Problem 5, certificate size audit. For small plane curves, search for
   integer points up to a stated height bound and record the smallest
   witness found against input size s. Directly probes the shape of the
   2026 claims at toy scale, exact throughout.
5. Problem 17, Newton benchmark with exact starts. The problem is solved,
   so the dent is implementation: exact rational starting points,
   certified approximate zeros, and timing against the average-case
   theory. Useful lab infrastructure, low novelty.
6. Problem 9, pivot rule stress tests. Exact rational Klee-Minty style
   instances where named pivot rules take exponentially many steps.
   Fully checkable, but the phenomenon is classical, so novelty is low.
7. Problem 6, central configurations for fixed masses. Numerical solving
   for four and five bodies at specific rational masses, then exact
   residual checks. Interesting, but the certificate story is harder.
8. Problem 1, finite zeta zero verification. Exact in principle and
   classical, but the verified height is already enormous, so a $0 lab
   run adds nothing. Listed last on purpose.

## Computation done in this folder

Honest label: verification of someone else's announced counterexample,
not a discovery, and not evidence about dimension 2.

Problem 16, dimension 3. With u = 1 + xy, the announced map is:

- f1 = u^3 z + y^2 u (4 + 3xy)
- f2 = y + 3x u^2 z + 3x y^2 (4 + 3xy)
- f3 = 2x - 3x^2 y - x^3 z

`check_jacobian.py` uses exact integer polynomial arithmetic, written
from scratch with dictionaries of exponent triples, and exact rational
evaluation with Python fractions. No floating point is used.

Results, saved in `results.json`:

- Jacobian determinant polynomial has exactly one term, the constant -2.
- Component degrees are 7, 6 and 4, with 7, 6 and 3 terms.
- The three distinct points (0, 0, -1/4), (1, -3/2, 13/2) and
  (-1, 3/2, 13/2) all map to (-1/4, 0, 0).
- All four exact checks pass: determinant is constant -2, points are
  pairwise distinct, images equal the expected common image, degrees
  are 7, 6, 4.

Scope limit: this checks the two finite certificates for dimension 3.
Extension to dimension above 3 by appending identity coordinates is the
standard logical step recorded in the sources, not a separate computation
here. Nothing here touches the open dimension 2 case.

## Falsifier and next criterion

Falsifiers, stated before any further work:

- Computation falsifier: rerun `python3 check_jacobian.py`. If the
  determinant gains any nonconstant term, or any of the three images
  differs from (-1/4, 0, 0), the verification in this folder is wrong
  and must be withdrawn from the lab record.
- Status falsifier: the counts above are wrong the moment Clay changes a
  listing, a refereed journal accepts or rejects a 2026 claim, or a
  source above corrects its status line. Any republication of these
  counts must recheck the five dated sources first.
- Dent falsifier for rank 1: if enumeration up to the chosen tau bound
  only reproduces ratios already in the literature, with no new record
  and no clean structural observation, the tau dent is bookkeeping only
  and must be labelled that way.

Next criterion, one step only: build the problem 4 enumerator, validate
it on hand-checkable small programs where tau and the integer zero count
are known by inspection, and only then run a bounded search with the tau
bound, program count and exact zero counts written into a results file.
Stop and report if validation fails. No claim beyond the enumerated bound
is permitted at any stage.
