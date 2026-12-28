# Poincare Conjecture, Millennium Prize lane report

Great Mysteries Lab, for Haseem Ajaz. Local public work only, cost $0.
No posting, no submission.
AI help declared: this report and the accompanying code were produced with
AI assistance, and every computed number below was produced by running
the code in this folder.
Accounting for our lab: solved 0, claims 0. We solved nothing. This lane
studies a problem that other people settled, and adds one small exact
computation that verifies known values.

Date of this report: 29 December 2026.

## 1. Official status, stated precisely

The Poincare conjecture is the one Millennium Prize Problem that is
officially settled. That sentence needs all of its parts:

1. The Clay Mathematics Institute (CMI) named it one of seven Millennium
   Prize Problems in 2000, with a prize of US $1 million.
2. Grigori Perelman posted a proof in three arXiv preprints between
   November 2002 and July 2003, completing Richard Hamilton's Ricci flow
   programme and proving the stronger Thurston geometrization conjecture
   as well.
3. Independent teams worked through the argument in detail from 2003 to
   2006, and the mathematical community accepted it. Perelman was
   awarded a Fields Medal in August 2006 for his contributions to
   geometry and his insights into Ricci flow, and he declined it.
4. On 18 March 2010 CMI awarded him the Millennium Prize for resolution
   of the Poincare conjecture, following its rules: recommendation by a
   Special Advisory Committee (Donaldson, Gabai, Gromov, Tao, Wiles),
   then its Scientific Advisory Board, then its Board of Directors.
5. Perelman declined the prize money, confirming this publicly on
   1 July 2010, saying in reported remarks that Hamilton's contribution
   was no less than his own. CMI later used the declined funds to endow
   a Poincare Chair with the Institut Henri Poincare.

So the precise status is: proved by Perelman (2002 to 2003), verified by
independent expositions (by 2006), recognised by CMI with the Millennium
Prize (2010), prize declined by the recipient. It is the only one of the
seven problems with this status. Our lab rule stands for every other
lane: never call anything solved without Clay recognition plus peer
review plus the two year rule, meaning CMI only considers a claimed
solution after publication in a qualifying outlet, at least two years
passing, and general acceptance in the community. Poincare is the one
case that has cleared that whole ladder.

### Prize and proof history

- 1904: Henri Poincare poses the question, after finding his own
  counterexample to a weaker homology version (see section 3).
- 1982: William Thurston states the geometrization conjecture, a
  classification of all closed 3-manifolds into pieces with one of eight
  geometries. The same year, Richard Hamilton introduces Ricci flow and
  proves that closed 3-manifolds with positive Ricci curvature are
  spherical space forms.
- 1982 to 1999: Hamilton builds the programme: maximum principles,
  Harnack estimate, compactness, singularity models, surgery in a
  four-dimensional setting, and a 1999 outline of how Ricci flow might
  prove geometrization. It stalls on controlling singularities in
  dimension three, in particular the possibility of collapsing regions
  where volume shrinks faster than curvature grows.
- 11 November 2002, 10 March 2003, 17 July 2003: Perelman posts three
  preprints, arXiv math/0211159, math/0303109, math/0307245. He never
  submits them to a journal. The papers are terse and leave many steps
  to the reader.
- 2003: Perelman lectures in the United States, then withdraws from
  public mathematical life.
- 2003 to 2006: three independent groups write detailed expositions and
  confirm the argument is complete and correct: Bruce Kleiner and John
  Lott (notes from 2003, published in Geometry and Topology in 2008),
  John Morgan and Gang Tian (arXiv 2006, CMI monograph 2007), and
  Huai-Dong Cao and Xi-Ping Zhu (2006). A fourth account of
  geometrization by Bessieres, Besson, Boileau, Maillot and Porti
  followed in 2010.
- 22 August 2006: the International Mathematical Union awards Perelman
  a Fields Medal at the International Congress of Mathematicians in
  Madrid. He declines, the first person ever to decline a Fields Medal.
  Science names the verification of the proof its Breakthrough of the
  Year for 2006.
- 18 March 2010: CMI awards the Millennium Prize. 1 July 2010:
  Perelman confirms he has declined it.

### The proof route in outline

Ricci flow deforms a Riemannian metric by the equation dg/dt = -2 Ric,
where Ric is the Ricci curvature tensor. It smooths geometry the way
the heat equation smooths temperature: regions of high positive
curvature shrink, and the shape tends toward a standard form. The
obstruction is that singularities form in finite time, for example a
neck pinching off like a dumbbell handle. Hamilton's programme was to
cut out singularities by surgery, glue in standard caps, restart the
flow, and read off the topology of the original manifold from the pieces
that survive.

Perelman supplied the missing controls:

1. Entropy functionals (the F and W functionals) that are monotone
   under the flow, giving a no local collapsing theorem: volume cannot
   collapse at the scale where curvature is controlled. This rules out
   the pathological singularity models Hamilton could not exclude.
2. Classification of high curvature regions: near a singularity, after
   rescaling, the geometry looks like a standard neck, cap, or round
   piece (canonical neighbourhoods).
3. Ricci flow with surgery, with parameters chosen so surgeries are
   controlled, finitely many in any finite time interval, and the flow
   continues for all time.
4. Finite extinction: if the manifold is simply connected (more
   generally has finite fundamental group), the flow with surgery
   becomes extinct in finite time. The surgery history then shows the
   original manifold is a connected sum of spherical space forms and
   copies of S2 x S1. Simple connectivity rules out every summand
   except S3 itself. That is the Poincare conjecture. The long time
   analysis of the surviving pieces gives full geometrization.

### 2026 AI assisted claims touching this area, treated as provisional

Two December 2026 and September 2026 items came up in search. Neither
changes the status above, and both are provisional until peer review.

1. Smooth four-dimensional Poincare conjecture, claimed false,
   December 2026. On 4 December 2026 OpenAI released six manuscripts
   claiming that an unreleased internal model disproved the smooth
   4-dimensional Poincare conjecture, by constructing exotic
   4-spheres, smooth manifolds homeomorphic but not diffeomorphic to
   S4, via Khovanov homology (skein lasagna modules) and via
   nonabelian monopoles. On 7 December 2026 a second, independent
   construction by Levent Alpoge at Anthropic, obtained with an
   unreleased Claude model, was released by other mathematicians.
   Lean formalisations accompany both, and Andrew Sutherland at MIT
   reported on 8 December 2026 extensive computational checks of both
   proofs and equivalence of their main statements. Status: the
   manuscripts are unrefereed, OpenAI itself calls them raw research
   data at different stages of verification, and expert scrutiny of
   the definitions and of the unformalised infinite families is still
   under way. This is a different problem from the Millennium one:
   dimension four, smooth category. The topological 4-dimensional
   statement was proved true by Freedman in 1982, and the
   3-dimensional Millennium statement is untouched either way. Our
   lab records it as a strong provisional claim, not a settled result,
   until refereeing and community acceptance catch up.
2. Lean formalisation of the Hamilton-Perelman proof, September 2026.
   A paper dated 27 September 2026 (arXiv 2609.33842) claims a Lean 4
   formalisation of the smooth and topological 3-dimensional Poincare
   conjecture via Ricci flow with surgery, plus Moise smoothing,
   matching statements marked proof_wanted in Mathlib v4.33.1, with
   axiom closure reducing to propext, Classical.choice and Quot.sound.
   Status: as of this report, Mathlib itself still records the theorem
   as proof_wanted with no Ricci flow machinery, so this is an
   external unrefereed claim. A Lean kernel check, if independently
   reproduced, would verify that the formal statement follows from the
   formal definitions. It would not by itself verify that the formal
   definitions capture the intended geometry. That audit, plus peer
   review, is still owed. Provisional.

Headline discipline: a headline saying "AI solved the Poincare
conjecture" in December 2026 refers to the smooth 4-dimensional
relative, claimed false, not to the Millennium problem, which was
already settled by a human proof two decades earlier.

## 2. Plain English explanation

Take an ordinary sphere surface. Any loop drawn on it can be slid and
shrunk to a point without leaving the surface. On a donut surface this
fails: a loop through the hole cannot shrink away. Poincare asked the
same question one dimension up. Consider a closed 3-dimensional space,
meaning a finite space with no boundary, where every point has a
neighbourhood like ordinary 3-dimensional space, the way points on a
sphere surface have neighbourhoods like a flat disc. If every loop in
that space can be shrunk to a point, must the space be the 3-sphere,
the set of points at distance 1 from the origin in 4-dimensional space,
the natural analogue of a sphere surface? The answer is yes. That is
the theorem.

Exact statement: every closed, simply connected 3-manifold is
homeomorphic to the 3-sphere S3. Closed means compact and without
boundary. Simply connected means path connected with trivial fundamental
group, equivalently every loop contracts to a point. Homeomorphic means
there is a continuous bijection with continuous inverse between the two
spaces. In dimension three, topological, piecewise linear and smooth
structures coincide in the relevant sense (Moise), so the conclusion can
equally be read as diffeomorphic to S3.

Why each hypothesis matters:

- Without closed: ordinary 3-dimensional space itself is simply
  connected and is not S3, and neither is an open ball.
- Without simply connected: the torus analogue T3, the product S2 x S1,
  lens spaces, and the Poincare homology sphere below all fail the loop
  test and are not S3.
- Dimension three is the hard case, for reasons in section 4.

## 3. Known partial results and related settled cases

The generalised Poincare conjecture asks, in each dimension n, whether
a closed n-manifold homotopy equivalent to the n-sphere must be the
n-sphere, in the topological, piecewise linear, or smooth category.
Strangely, dimension three was settled last among the topological cases:

- Dimensions 1 and 2: classical, from classification of curves and
  surfaces. A simply connected closed surface is S2.
- Dimensions 5 and up, topological: true, proved by Stephen Smale in
  1961 using handle decompositions and the Whitney trick, with the
  h-cobordism theorem. Stallings and Zeeman gave related proofs in
  dimensions 5 and 6, and Newman extended engulfing to the topological
  category in 1966.
- Dimension 4, topological: true, proved by Michael Freedman in 1982
  using Casson handles, infinite towers that substitute for the Whitney
  discs that do not exist smoothly in dimension four. Fields Medal 1986.
- Dimension 3: true, Perelman 2002 to 2003, as above.
- Smooth category: false in general. Milnor found exotic 7-spheres in
  1956 to 1957, smooth manifolds homeomorphic but not diffeomorphic to
  S7. The smooth statement is true in dimensions 1, 2, 3, 5, 6, 12, 56
  and 61, false in many others, and in dimension 4 it is the subject of
  the provisional December 2026 claim in section 1. Before that claim
  it was the famous remaining open case.
- Piecewise linear category: true except possibly dimension 4, where
  it is equivalent to the smooth case.

Partial progress toward dimension three before Perelman included:
Thurston's geometrization programme and his proof for Haken manifolds
(1980s), Hamilton's Ricci flow results from 1982 onward (positive Ricci
curvature case, then the general programme), and the prime decomposition
and torus decomposition of 3-manifolds, which reduce classification to
geometric pieces. Perelman's work completed geometrization, which is
strictly stronger than the Poincare conjecture.

The cautionary example that shaped the statement: Poincare first hoped
homology alone could recognise S3. In 1904 he found the Poincare
homology sphere, a closed 3-manifold with exactly the homology of S3,
namely H0 = Z, H1 = 0, H2 = 0, H3 = Z, which is nevertheless not S3.
It is the quotient of S3 by the binary icosahedral group 2I of order
120 acting freely, so its fundamental group is 2I, nontrivial, and it
fails simple connectivity. Homology cannot see this because H1 is the
abelianisation of the fundamental group and 2I is perfect, equal to its
own commutator subgroup, so its abelianisation is trivial. Section 5
verifies this group computation exactly. This example is why the
conjecture is stated with the fundamental group, not with homology.

## 4. Why it was hard, and which barriers had to fall

1. No room to manoeuvre. The high dimensional proofs work because in
   dimension 5 and up there is space to push discs off themselves (the
   Whitney trick). In dimension 3, surfaces and loops inevitably
   intersect, and purely topological surgery methods stall.
2. Homology is blind to the key example. As above, the homology sphere
   shows the obvious algebraic invariants cannot distinguish S3 from a
   non-sphere. Any proof must use the fundamental group or geometry,
   not just homology.
3. The analytic route creates singularities. Ricci flow is the right
   smoothing process, but it blows up in finite time, and for twenty
   years nobody could prove the blow-ups always look standard, or that
   surgery could be performed without losing control. Collapsing
   regions, where volume disappears at bounded curvature scale, were
   the specific fear.
4. The proof had to classify, not just recognise. In practice the
   statement fell as a corollary of geometrization, a classification of
   all closed 3-manifolds. The barriers that fell were: monotone
   entropy and no local collapsing (Perelman), canonical neighbourhoods
   classifying high curvature regions (Perelman, building on Hamilton),
   controlled surgery for all time (Perelman), and finite extinction
   for the simply connected case (Perelman, with an independent proof
   by Colding and Minicozzi).
5. Verification itself was a barrier. The proof arrived as three terse
   preprints, never journal submitted. Acceptance required three
   independent teams to expand it into hundreds of pages of checked
   detail over three years, and CMI recognition took until 2010, inside
   its two year plus general acceptance rule. A correct proof and a
   recognised proof are different events, separated here by seven
   years.

### Lessons for our lab verification ladder

1. Separate the rungs and name which one you are on: claim, preprint,
   independent exposition, peer review, community acceptance, official
   recognition. Poincare climbed every rung between 2002 and 2010.
   December 2026 headlines about dimension four are on rung one or two.
2. A machine check verifies a formal statement against formal
   definitions. The definitions still need human audit against the
   intended meaning. Both 2026 items above need that audit.
3. Invariants can be blind. Homology said the Poincare sphere was S3.
   Any dent we compute must state what it cannot distinguish.
4. Independent re-derivation is the gold standard: Kleiner-Lott,
   Morgan-Tian and Cao-Zhu did not trust the preprints, they rebuilt
   them. Our equivalent at $0 is exact recomputation from explicit
   data, with the code and inputs in the folder, rerunnable by anyone.
5. Credit and recognition are social processes with rules. The two
   year rule exists because early consensus has been wrong before.
   Our accounting stays solved 0, claims 0 until a result clears the
   ladder, and for this lane it never will, because the problem is
   already settled by others.

## 5. Checkable dent computed now, at $0

Code: homology_dent.py in this folder. Python standard library only,
deterministic, exact integer and exact rational arithmetic throughout,
no floating point. Output: results.json. Runtime under a minute.

### Part A. Simplicial homology over the integers

Boundary matrices for four triangulated closed spaces, with exact
checks: d squared equals 0 as integer matrices in every degree, each
codimension 1 face lies in exactly 2 facets (closed pseudomanifold),
Euler characteristic, Betti numbers over Q, integral torsion from Smith
normal form invariant factors, and Betti numbers modulo 2 and 3.

| Space | f-vector | chi | Betti over Q | Torsion | Betti mod 2 |
|---|---|---|---|---|---|
| S2, octahedron | 6, 12, 8 | 2 | 1, 0, 1 | none | 1, 0, 1 |
| T2, torus 3x3 grid | 9, 27, 18 | 0 | 1, 2, 1 | none | 1, 2, 1 |
| RP2, projective plane | 6, 15, 10 | 1 | 1, 0, 0 | Z/2 in H1 | 1, 1, 1 |
| S3, boundary of 4-simplex | 5, 10, 10, 5 | 0 | 1, 0, 0, 1 | none | 1, 0, 0, 1 |

Headline numbers: d squared equals 0 exactly in all degrees for all
four complexes. The Smith diagonal of the RP2 boundary map d2 is
1,1,1,1,1,1,1,1,1,2, and that single invariant factor 2 is exactly the
Z/2 torsion in H1(RP2). It is invisible over Q (Betti numbers 1,0,0)
and visible modulo 2 (Betti numbers 1,1,1), a small exact demonstration
of why coefficient choice matters, the same moral as the homology
sphere at one level up. The torus is distinguished from both spheres by
b1 = 2. All values match the known homology of these spaces, and the
code asserts that match and exits nonzero on any mismatch.

### Part B. The Poincare homology sphere group, exactly

The binary icosahedral group 2I is built as the 120 vertices of the
600-cell: unit quaternions with coordinates in Q(sqrt(5)), represented
exactly as pairs of fractions. Verified by exact arithmetic:

- 120 distinct elements, every one of unit norm exactly.
- Closure under quaternion multiplication: all 14400 products lie in
  the set. Conjugate is inverse for every element.
- Centre has size 2, namely plus and minus 1, so the quotient by the
  centre has order 60, the icosahedral rotation group A5.
- Element order distribution: order 1: 1 element, order 2: 1, order 3:
  20, order 4: 30, order 5: 24, order 6: 20, order 10: 24. Sum 120.
- The commutator subgroup, computed by breadth-first closure from all
  commutators, has size 120, the whole group. So 2I is perfect, its
  abelianisation is trivial, and therefore H1 of the Poincare homology
  sphere S3 / 2I is 0, matching S3, while its fundamental group has
  order 120, so it is not simply connected and not S3.
- Independent cross-check: the presentation with generators s, t and
  relations (st)^2 = s^3 = t^5 abelianises to -s + 2t = 0 and
  3s - 5t = 0, determinant -1, so the abelianisation is trivial by
  exact integer arithmetic as well. Two routes, same answer.

Scope honesty: Part B verifies the group theory of the standard
construction. It cites, and does not reprove, the topology facts that
2I acts freely on S3 and that the quotient is a closed 3-manifold with
fundamental group 2I. Nothing here reproves the Poincare conjecture,
and nothing here is new mathematics. It is a verified dent: exact,
rerunnable, and it makes the key cautionary example concrete.

## 6. Lean and formalisation target

What exists: Mathlib has the vocabulary, namely topological manifolds
via ChartedSpace, SimplyConnectedSpace, CompactSpace, T2Space,
Homeomorph and the unit sphere, and it records the 3-dimensional
topological Poincare statement as proof_wanted in
Mathlib/Geometry/Manifold/PoincareConjecture.lean. Mathlib does not
have Ricci flow, Hamilton-Perelman surgery, or the proof. The
September 2026 external claim of a full Lean formalisation is recorded
in section 1 as provisional and unrefereed.

A realistic formalisation dent for our lab, in increasing order:

1. Statement pinning: write the exact Lean statement, with each
   hypothesis justified, and prove trivial instances and sanity checks,
   for example that S3 itself satisfies the hypotheses. This catches
   definition drift, the main risk in the 2026 claims.
2. Finite combinatorics in Lean: formalise Part A of the dent, namely
   boundary matrices, d squared equals 0, and homology of S2, T2, RP2
   and S3 from explicit triangulations. Finite, exact, and checkable
   with decide or explicit matrix computation where feasible.
3. Group dent in Lean: formalise 2I as a finite group, prove order 120
   and perfectness, hence trivial abelianisation. This is the algebraic
   heart of why homology cannot recognise S3.
4. Not realistic for us: Ricci flow with surgery. That is a
   multi-year expert formalisation even if the September 2026 claim
   holds up. Our role is audit literacy, not replication.

## 7. Falsifier and next criterion, fixed in advance

Falsifier for the theorem: a closed simply connected 3-manifold not
homeomorphic to S3 would overturn Perelman's theorem and the whole
verification history. None is known, and our lab will not produce one.
Falsifier for our dent: any mismatch between computed and known values
in Part A or Part B, any nonzero entry in a d squared product, failure
of closure of the 120 element set, or a commutator subgroup smaller
than 120. The code already asserts all of these and exits nonzero on
failure. Falsifier for our status reading: a CMI source contradicting
the 2010 award, or refereeing outcomes that settle the two 2026 claims
either way. If the smooth 4-dimensional claim is refuted in review, we
update section 1 to say so. If it is confirmed, we update it to settled
for that different problem, and the Millennium status does not change.

Next criterion, fixed now before any further work: the next dent in
this lane counts as done only if it computes homology from an explicit
triangulation of the Poincare homology sphere itself (for example a
published 16-vertex triangulation with f-vector 16, 106, 180, 90),
verifies d squared equals 0 exactly, obtains integral homology
Z, 0, 0, Z matching S3, and independently computes a fundamental group
presentation from the triangulation whose abelianisation is trivial
while a coset enumeration or quotient map shows the group is nontrivial
of order 120. Success requires all checks passing in one rerun from
the files in the folder and results written to results.json. Any single
mismatch means the dent is reported as failed, not adjusted after the
fact. Until that criterion is met, this lane stays at the dent reported
in section 5, accounting solved 0, claims 0.

## 8. Sources

Checked 29 December 2026. Dates given are publication or event dates.

1. Clay Mathematics Institute, press release, 18 March 2010, Prize for
   Resolution of the Poincare Conjecture Awarded to Dr. Grigoriy
   Perelman. https://www.claymath.org/wp-content/uploads/2022/06/Poincare-press-release.pdf
2. Clay Mathematics Institute, Poincare Chair announcement, on the
   declined prize funds endowing the chair.
   https://www.claymath.org/news/poincare-chair-2/
3. Clay Mathematics Institute, Annual Report 2010, The Resolution of
   the Poincare Conjecture.
   https://www.claymath.org/library/annual_report/ar2010/ar2010.pdf
4. Nature, 22 August 2006, Maths Nobel prize declined by Russian
   recluse, on the Fields Medal refusal in Madrid.
   https://www.nature.com/news/2006/060821/full/news060821-5.html
5. Math Observer, Poincare Conjecture problem page, status checked
   22 December 2026, with verification timeline Kleiner-Lott,
   Morgan-Tian, Cao-Zhu. https://math.observer/problems/poincare-conjecture/
6. Math Observer, CMI awards the first Millennium Prize for the
   Poincare conjecture, 18 March 2010 event record.
   https://math.observer/breakthroughs/cmi-millennium-prize-poincare-2010/
7. Generalised Poincare conjecture, status by dimension and category,
   Smale 1961 and Freedman 1982.
   https://en.wikipedia.org/wiki/Generalized_Poincar%C3%A9_conjecture
8. Millennium Prize Problems, including the CMI two year rule and
   Poincare as the only officially solved problem as of 2026.
   https://en.wikipedia.org/wiki/Millennium_Prize_Problems
9. The Hindu, December 2026, OpenAI, Anthropic claim Poincare
   conjecture in AI's year of math miracles, reporting the smooth
   4-dimensional claim of 4 and 7 December 2026 and Sutherland checks
   of 8 December 2026.
   https://www.thehindu.com/sci-tech/science/openai-anthropic-claim-smooth-poincare-conjecture-ai-year-math-miracles/article71790920.ece
10. Post-Cutoff, 4 December 2026 claim record, exotic four-spheres and
    the smooth 4-dimensional Poincare conjecture, Lean proofs noted as
    unrefereed.
    https://postcutoff.com/e/2026-12-04-openai-exotic-four-spheres-smooth-4d-poincare-conjecture-disproved/
11. Papers With Lean, 27 September 2026, A Lean Formalization of the
    Hamilton-Perelman Proof of the Three-Dimensional Poincare
    Conjecture, arXiv 2609.33842, provisional.
    https://paperswithlean.com/paper/2609.33842.html
12. Lean formalisation leaderboard, 3D topological Poincare conjecture,
    recording the Mathlib proof_wanted statement and the absence of
    Ricci flow machinery in Mathlib.
    https://lean-lang.org/eval/problems/poincare_3d_topological/
13. Sage reference, PoincareHomologyThreeSphere, 16-vertex Bjorner-Lutz
    triangulation, homology equal to S3, fundamental group order 120.
    https://sporadic.stanford.edu/reference/homology/sage/homology/examples.html

## 9. Files in this folder

- REPORT.md, this report.
- homology_dent.py, the exact computation, standard library only.
- results.json, machine readable output of the run reported above.

Accounting restated: solved 0, claims 0, cost $0, AI help declared.
