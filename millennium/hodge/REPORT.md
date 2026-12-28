# Great Mysteries Lab: Hodge Conjecture lane

Date: 29 December 2026. Owner: Haseem Ajaz. Local public work only, cost $0.
AI help declared: this report and code were produced with AI assistance.
Accounting: solved 0, claims 0. Nothing here is a proof, a disproof, a
submission, or a post. The general conjecture is never called solved here.
A solution counts only after Clay Mathematics Institute recognition, which
itself requires a qualifying refereed publication, at least two years since
publication, and general acceptance in the mathematical community. All 2026
claims below are treated as provisional.

## 1. Status verified by search, 29 December 2026

### Clay status: unsolved

- Clay Mathematics Institute lists the Hodge conjecture as unsolved and the
  prize as unclaimed. Sources checked against Clay pages on 20 to 28
  December 2026 agree: MathWorld summary of Clay listing dated 20 December
  2026, MathAtlas status page dated 24 December 2026, Papex page checked
  28 December 2026, DataCamp summary December 2026.
- Prize: $1,000,000, one of seven Millennium Prize Problems named 24 May
  2000. Official problem description by Pierre Deligne. Clay does not
  accept direct submissions. Rules adopted 26 September 2018: qualifying
  refereed publication, at least two years after publication, general
  acceptance, then board recommendation and directors decision.
- Expert snapshot just before the October 2026 AI claims: Burt Totaro guest
  post 11 September 2026 and Claire Voisin guest post 12 September 2026 on
  Terence Tao blog. Both describe the general conjecture as open, the first
  open general case being codimension 2 cycles on a complex fourfold, and
  Markman 2025 work on abelian fourfolds and fivefolds as major progress.

### 2026 AI assisted claims: special families only, provisional

No 2026 source found claims a peer reviewed proof or disproof of the
general conjecture. The claims found are all for special families:

1. CM abelian varieties, OpenAI, 6 October 2026. Claimed rational Hodge
   conjecture for every complex abelian variety with complex multiplication,
   every dimension and codimension, plus finite products and powers.
   Pol van Hoften and Jack Sempliner wrote a human version following it,
   dated 15 to 18 October 2026 in sources. A Lean formalisation of the main
   statement was reported added 26 October 2026, with consequences such as
   Tate for abelian varieties outside the formalised statement. One
   secondary source, Post-Cutoff, filed 7 October and last verified
   23 December 2026, says James Milne regards the result as proved.
   MathAtlas, 24 December 2026, still labels it claimed and still being
   checked. Honest label here: strongest 2026 claim, specialist support
   reported, not Clay recognised, peer review not established by the
   sources read, scope is a special family, not the general conjecture.
2. Withdrawn companions, 6 to 7 October 2026, date varies by source.
   Three OpenAI Hodge manuscripts were withdrawn after a sign error:
   Weil classes on split abelian eightfolds, Kuga-Satake correspondences,
   and products of K3 surfaces. Withdrawal notices say the proof fails,
   not that the statements are false. Lekili and Sheridan later explained
   the failure through homological mirror symmetry and a Lagrangian
   immersion obstruction. This is the key cautionary example for this
   lane: a confident AI proof in this area already collapsed on a sign.
3. Other October 2026 OpenAI family claims still listed: self-powers of
   Jacobians of abelian covers of curves, self-powers of K3 surfaces on a
   specified rational quadratic locus, split Weil sixfolds and abelian
   varieties of dimension at most 5 with imaginary quadratic action.
   Provisional, special families.
4. Weil classes on abelian sixfolds of Weil type for Q(sqrt(-3)),
   Benjamin Severn, 22 October 2026, AI models declared on the claim page.
   Provisional.
5. Tensor powers of Yun G2 and E8 motives, Dongzhe Zheng, 11 December
   2026, declared primarily AI generated with partial human checking.
   Provisional.
6. Fermat type Calabi-Yau sixfold and powers up to the fifth, Claude
   operated by Juan Ospina, December 2026 preprint with AI disclaimer and
   a verification script. Provisional.
7. Human and mixed preprints late 2026: Floccari and Fu on hyper-Kahler
   varieties of generalised Kummer type, even cases, November 2026
   revision; Wen and Wen, December 2026, odd cases, with GPT-6 Astra
   credited for one argument. Provisional as preprints.

Rumours in September 2026 that AI had solved or disproved the full
conjecture are reported as wrong in the sources. No general proof has
been published.

### Recent human progress, sourced

- Abelian varieties: Moonen and Zarhin 1999 reduced the abelian case,
  below dimension 5, to divisor classes plus Weil classes. Markman,
  arXiv 2502.03415, first posted 5 February 2025, constructs cycles for
  Weil classes on abelian sixfolds of Weil type with discriminant -1;
  with Schoen degeneration this gives Weil classes on abelian fourfolds
  of every discriminant, hence the rational Hodge conjecture for every
  abelian fourfold, and by his ICM 2026 account for abelian varieties of
  dimension at most 5. Status in sources: major progress, preprint plus
  ICM chapter, no journal publication claimed on MathAtlas.
- Weil fourfolds of discriminant 1 and all their powers: Floccari and Fu,
  published journal article 2026 in one source, geometric proof.
- Cubic fourfolds: Zucker 1977 proved the rational conjecture for every
  smooth cubic hypersurface in projective 5-space, by normal functions.
  Voisin proved the integral version in codimension 2 for smooth cubic
  fourfolds. Perry gave a published proof also covering smooth
  Gushel-Mukai fourfolds. General fourfolds in codimension 2 remain open.
- K3 and hyper-Kahler powers: Floccari 2024 and Floccari and Fu results
  for powers of K3 surfaces on specified loci and for generalised Kummer
  type in dimension divisible by 4, with late 2026 preprints extending
  cases. Special loci, not all K3 powers in general.
- Integral version: false in general, see section 3. Secondary sources
  also report a 2025 result that integral Hodge fails even for abelian
  varieties of dimension at least 4, where curve classes are even
  multiples of a minimal class, and for intermediate Jacobians of very
  general cubic threefolds. Treated here as reported, not reproved.

## 2. Statement, plain English and exact

Plain English: take a shape cut out by polynomial equations, smooth, in
projective space over the complex numbers. Topology and calculus give a
catalogue of its holes, called cohomology. Some catalogue entries carry a
special balanced label, type (p,p), and are defined with rational
coefficients. The conjecture says every such entry can be built, allowing
fractions, from smaller equation cut pieces inside the shape.

Exact statement, Deligne form: let X be a smooth projective complex
variety, complex dimension n. For each p with 0 <= p <= n, define the
rational Hodge classes

  Hdg^p(X) = H^{2p}(X, Q) intersect H^{p,p}(X),

where H^{2p}(X, C) = direct sum over r+s=2p of H^{r,s}(X) is the Hodge
decomposition. The conjecture says every class in Hdg^p(X) is a rational
linear combination of cohomology classes cl(Z) of algebraic cycles Z of
codimension p, that is, formal rational combinations of irreducible
complex subvarieties of X of dimension n-p. Equivalently the cycle class
map CH^p(X) tensor Q to Hdg^p(X) is surjective for every X and p.

Three words carry the whole difficulty. Smooth projective: the analogue
for general compact Kahler manifolds is false, counterexamples by Voisin
2002 and already in Zucker 1977 appendix, so algebraicity of X itself is
essential. Rational: the integral version is false, section 3. Every:
one explicit X and one rational Hodge class proved not algebraic would
disprove it; a proof must work for all X, first unknown in dimension 4,
codimension 2.

## 3. Known partial results and the integral distinction

Known for every smooth projective X:

- p = 0 and p = n: trivial, class of X and of a point.
- p = 1, divisors: Lefschetz (1,1) theorem, 1924. Every integral (1,1)
  class is a divisor class. This is the only codimension settled in full
  generality by a classical theorem.
- p = n-1, curves: follows from p = 1 by hard Lefschetz and Poincare
  duality.
- Dimension n <= 3: all codimensions follow from the above. Curves,
  surfaces, threefolds are done. For a surface, p=1 is Lefschetz (1,1)
  and p=2 is a rational multiple of a point.
- Complete intersections and projective space: cohomology generated by
  hyperplane powers, all algebraic.

Known for special families: cubic fourfolds, abelian varieties of
dimension at most 5 by Markman 2025 and 2026 account, Weil type cases,
products of elliptic curves and general abelian varieties where divisor
classes generate the Hodge ring, certain K3 and hyper-Kahler powers on
special loci, fourfolds covered by rational curves, and the provisional
2026 CM abelian claim above. None of these covers a general fourfold.

Integral version, false: replace Q by Z in both places. Atiyah and
Hirzebruch 1962 disproved it using topological K-theory, with torsion
classes, smallest example 2-cycles on a 7-fold. Torsion classes map to
zero over C, so they are automatically Hodge, but need not be algebraic.
Kollar 1992 gave non-torsion counterexamples for 1-cycles on threefolds:
for a very general hypersurface in P^4 of degree d divisible by p^3 for a
prime p coprime to 6, every curve degree is divisible by p, so the Hodge
class h^2/d of degree 1 is not an integral cycle class, although d times
it is. Totaro, Voisin, Hassett and Tschinkel, Horing and Voisin, and
Benoist and Ottem 2018 extended the picture, including threefolds of
Kodaira dimension 0 such as Enriques surface times a curve. Lesson: any
proof must use denominators in an essential way, and any claimed proof
that would also prove the integral version is automatically wrong. That
is a cheap and powerful audit test for future claims in this lane.

## 4. Why it is hard, barriers

1. No construction method. Deligne, quoted in Papex summary: progress is
   blocked by a lack of methods to construct interesting algebraic
   cycles. A Hodge class is linear algebra data; a cycle is a subvariety
   satisfying polynomial equations. There is no general machine turning
   the first into the second.
2. Hodge classes are rare and jump in families. In a family of varieties,
   a rational class stays Hodge only on a Hodge locus. Cattani, Deligne
   and Kaplan proved Hodge loci are algebraic, strong evidence, but that
   locates where a class is Hodge, it does not build the cycle.
3. Normal functions and intermediate Jacobians work when the geometry is
   special, as for cubic fourfolds, and stall in general because the
   inversion step, producing a cycle from Jacobian data, has no general
   form. Totaro September 2026 verdict in summary: general fourfold
   codimension 2 still looks far out of reach.
4. Neighbouring conjectures are also open: generalised Hodge conjecture
   on support and coniveau, standard conjectures, Tate conjecture over
   finite fields, and the theory of motives. Absolute Hodge classes,
   Deligne, and motivated cycles, Andre, give halfway classes that are
   known algebraic in many abelian cases, which is why abelian varieties
   progressed first: extra symmetry makes the Hodge ring computable.
5. Counterexample search has no foothold either. Every computed family
   agrees, integral and Kahler failures show the statement is sharp, and
   a rational counterexample would need a proof of non-algebraicity,
   for which there is no general invariant known. The 2026 sign error
   withdrawals show how fragile long arguments here are.

## 5. Checkable dent computed now, $0, exact arithmetic

Code: hodge_exact.py. Output: results.json. Deterministic Python, integer
and rational arithmetic only, no floating point. 99 checks passed.
This verifies Hodge numbers and lattice data for explicit families. It
does not test the open case, and it is not evidence for or against the
general conjecture beyond consistency of the known families.

Headline numbers:

- Projective space P^n, n = 0 to 6: h^{p,p} = 1, all other h^{p,q} = 0,
  Betti numbers 1 in even degrees, Euler characteristic n+1. Hodge class
  space dimension 1 in each codimension, generated by h^p.
- Product of g elliptic curves, g = 1 to 5: h^{p,q} = C(g,p) C(g,q),
  Betti b_k = C(2g,k), Euler characteristic 0, symmetry and Serre duality
  checked. Complex h^{p,p} values: g=4 gives 1, 16, 36, 16, 1. Warning
  recorded in code and here: complex h^{p,p} is not the rational Hodge
  class dimension. A very general principally polarised abelian surface
  has h^{1,1} = 4 but Neron-Severi rank 1. Rationality cuts the space
  down drastically, which is exactly where the conjecture lives.
- Fermat hypersurfaces, 15 cases, dimension n and degree d in
  (1,3), (1,4), (2,3), (2,4), (2,5), (3,3), (3,4), (3,5), (3,6), (4,3),
  (4,4), (4,5), (4,6), (5,3), (6,3): primitive Hodge numbers by exact
  monomial counting in the Jacobian ring R = Q[x_0..x_{n+1}]/(x_i^{d-1}),
  h^{n-p,p}_{prim} = dim R_{(p+1)d-(n+2)}, Griffiths residue formula.
  Hodge symmetry, Serre duality, and Euler characteristic against an
  independent Chern class coefficient computation all check exactly.
  Spot values: cubic fourfold h^{3,1} = 1, h^{2,2} = 21 with primitive
  part 20, Euler 27, b_4 = 23. Quartic K3 h^{1,1} = 20, Euler 24.
  Quintic threefold h^{2,1} = 101, Euler -200. Cubic surface
  h^{1,1} = 7, Euler 9. Sextic fourfold h^{3,1} = 426, h^{2,2} = 1751,
  Euler 2610.
- K3 lattice U^3 + E8(-1)^2 built explicitly as a 22 by 22 integer Gram
  matrix: rank 22, determinant -1, signature (3,19) by exact rational
  Schur complement recursion, even diagonal. K3 diamond 1; 0,0; 1,20,1;
  0,0; 1, Betti 1,0,22,0,1, Euler 24.
- Lefschetz (1,1) concrete surfaces: P^1 x P^1 intersection form
  [[0,1],[1,0]], determinant -1, signature (1,1), h^{1,1} = Neron-Severi
  rank = 2, generators the two fibre classes. Blowup of P^2 at r points,
  r = 0 to 6: h^{1,1} = Neron-Severi rank = 1+r, intersection form
  diag(1,-1,...,-1), determinant (-1)^r, signature (1,r), generators
  pullback of a line and exceptional curves.
- Cubic fourfold algebraic lattice: very general case algebraic rank 1
  generated by h^2 with (h^2)^2 = 3, while complex h^{2,2} = 21, so 20
  complex dimensions of (2,2) classes contain only a 1 dimensional
  rational Hodge space in the very general case. Plane containing case
  Gram matrix [[3,1],[1,3]] for h^2 and the plane class: determinant 8,
  positive definite, signature (2,0). Rank statements are known inputs,
  Hassett, Zucker, Voisin; Gram arithmetic is computed here.
- Kollar integral illustration: degrees d up to 1000 with p^3 dividing d
  for a prime p coprime to 6: 10 degrees, first 125 = 5^3, also 343 =
  7^3 and multiples. This lists where the quoted integral counterexample
  theorem applies. The theorem is not reproved here.

Reproduce: python3 hodge_exact.py, writes results.json, prints headline
and check count. Runtime about one second, cost $0.

## 6. Lean formalisation target status

- Mathlib has no Hodge theory for manifolds: no de Rham or singular
  cohomology of manifolds in the needed form, no Hodge decomposition, no
  cycle class map. Source: Prove2Me formalisation mission page, read in
  search 29 December 2026. So a faithful Lean statement must build or
  axiomatise the objects first, and the audit question is always whether
  the axioms smuggle in the conclusion.
- Statement level projects exist: a HodgeConjecture Lean project defining
  a type-checked proposition for smooth projective schemes over C, noted
  in a GitHub issue checked December 2026, and the Prove2Me mission with
  Deligne statement as target. Statement only, no proof.
- The reported OpenAI CM abelian Lean formalisation, added 26 October
  2026, covers the main CM statement only, not Tate or standard
  conjecture consequences, per Post-Cutoff summary of its docs. One
  secondary audit page questions extra hypotheses in that formalisation.
  Label here: provisional, scope and hypotheses need independent audit
  before any weight is put on it.
- Realistic dent for this lane, in order: first, a finite dimensional
  rational Hodge structure in Lean, vector space over Q with complex
  decomposition and conjugation, (p,p) subspace defined, and the P^n and
  blowup surface lattice computations of section 5 proved as linear
  algebra. Second, a statement skeleton for the general conjecture with
  every unbuilt object as an explicit structure field, no sorry presented
  as proof, and a written equivalence audit against Deligne statement.
  Third, only if the CM Lean code is publicly auditable, a hypothesis by
  hypothesis scope check. A general proof formalisation is not a
  realistic target while the mathematics is open.

## 7. Falsifier and next criterion

Falsifier of the conjecture: one explicit smooth projective complex
variety X, dimension at least 4, and one rational Hodge class in
Hdg^2(X) for a fourfold, with a proof that no rational algebraic cycle
has that class. Equivalent forms: a Hodge locus shown not to come from
cycles, or an invariant of algebraic classes, in the style of Atiyah and
Hirzebruch for the integral case, that a rational Hodge class violates.
No such example or invariant is known.

Falsifier of any future claimed proof in this lane, cheap audits first:
it also proves the integral version; it also proves the Kahler version;
it covers only a special family while claiming generality; denominators
never appear; the Lean version has extra hypotheses or axioms that
assume algebraicity; no refereed publication and two year clock started.

Next criterion for this lane, concrete and $0: compute the Neron-Severi
rank of the Fermat quartic K3 surface exactly by character decomposition
of the Jacobian ring under the Fermat automorphism group, with exact
cyclotomic integer arithmetic, and verify the known value rho = 20 with
an explicit basis of algebraic classes from lines, or report the exact
gap. In parallel, audit the CM abelian claim scope from primary sources
if they become openly readable, and recheck Clay status. Success means
a reproduced exact number with code, not a claim about the conjecture.

## 8. Sources

Search performed 29 December 2026. URLs copied verbatim from search
results. Secondary summaries are labelled as such in the text; Clay
status rests on Clay pages as reported by the dated checks cited.

- MathAtlas, Where It Stands, status 24 December 2026:
  https://mathatlas.app/hodge-conjecture/where-it-stands
- MathAtlas, Why Integers Are Not Enough:
  https://mathatlas.app/hodge-conjecture/why-integers-fail
- DataCamp, The Hodge Conjecture, December 2026:
  https://www.datacamp.com/blog/ai-and-the-hodge-conjecture
- Papex, Hodge conjecture, checked 28 December 2026:
  https://papex.org/problems/hodge-conjecture
- Papex, Has AI solved a Millennium Prize Problem, 15 October 2026 with
  updates: https://papex.org/blog/has-ai-solved-a-millennium-prize-problem
- Post-Cutoff, Hodge conjecture for CM abelian varieties, filed
  7 October 2026, verified 23 December 2026:
  https://postcutoff.com/e/2026-10-06-hodge-conjecture-cm-abelian-varieties-openai/
- Wolfram MathWorld, Hodge Conjecture:
  https://mathworld.wolfram.com/HodgeConjecture.html
- Wolfram MathWorld, Millennium Prize Problems, Clay status 20 December
  2026: https://mathworld.wolfram.com/MillenniumPrizeProblems.html
- Qourat, What is known and what is open, checked 2 December 2026:
  https://qourat.com/research/hodge-conjecture/
- OpenMath, Hodge conjecture:
  https://openmath.dev/problems/hodge-conjecture?version=8
- Zucker 1977, Hodge conjecture for cubic fourfolds:
  http://archive.numdam.org/item/CM_1977__34_2_199_0.pdf
- Totaro, integral Hodge and Tate over a number field:
  https://www.math.ucla.edu/~totaro/papers/public_html/integral.pdf
- Benoist and Ottem, integral Hodge failure, Kodaira dimension zero:
  https://arxiv.org/pdf/1802.01845
- Prove2Me, Formalize Hodge conjecture, Lean and Mathlib status:
  https://prove2.me/missions/Formalize_Hodge_conjecture
- GitHub issue, Rational Hodge Conjecture, Lean statement project and
  Markman, Floccari and Fu references:
  https://github.com/OpenRSI-Foundation/physics-commons/issues/322
- Accumath, Clay prize rules summary, 29 October 2026:
  https://www.accumath.net/unsolved-equations

Accounting restated: solved 0, claims 0, cost $0, AI help declared.
