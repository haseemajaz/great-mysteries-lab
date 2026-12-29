# Marden tameness

Great Mysteries Lab, three pillars lane. AI declared. Solved 0, claims 0, $0.
Public local work only. No posting, no submission, no spend.
Status checked by live web search on 29 Dec 2026.

## Headline

Marden tameness is a solved theorem, not an open problem. It was conjectured
by Albert Marden in 1974 and proved in 2004 by Ian Agol, and independently
by Danny Calegari and David Gabai. The local toy in this folder verifies the
hyperbolic volume arithmetic of the simplest finite volume example, the
figure eight knot complement, by two independent methods plus exact
arithmetic. It proves nothing about tameness itself.

## The statement

Every complete hyperbolic 3-manifold with finitely generated fundamental
group is topologically tame: it is homeomorphic to the interior of a compact
3-manifold. In plain words, finite generation of the symmetry group rules
out wild ends. The ends of such a manifold can be described with finite
topological data, even when the volume is infinite and the geometry runs
off to infinity in a complicated way.

## History

- 1974: Albert Marden, in a paper in the Annals of Mathematics on finitely
  generated Kleinian groups, raised the question and proved the
  geometrically finite case himself. The conjecture was also called the
  Marden conjecture or the tame ends conjecture.
- Late 1970s and 1982: William Thurston built the geometrization programme.
  His hyperbolization theorem handled Haken manifolds, and his list of
  questions included tameness. Thurston also introduced geometric tameness,
  the statement that every end is either geometrically finite or simply
  degenerate, meaning it has a neighbourhood modelled on a surface times a
  ray with the geometry degenerating in a controlled way.
- Partial progress: work by Bonahon and others, then Richard Canary, who
  showed with a branched covering trick that topological tameness implies
  geometric tameness. So the whole question reduced to the topological
  statement. Canary also connected tameness to the Ahlfors measure
  conjecture about limit sets of Kleinian groups.
- 2002 to 2003: Grigori Perelman proved Thurston geometrization by Ricci
  flow with surgery. That settled closed 3-manifolds, including the
  Poincare conjecture, but it did not by itself classify complete
  hyperbolic 3-manifolds of infinite volume with finitely generated
  fundamental group. That is the territory of tameness.
- 2004: Agol announced a proof, and Calegari and Gabai announced an
  independent proof weeks later. Teruhiko Soma later gave a simplified
  proof combining ideas from both, and Brian Bowditch gave a self contained
  exposition.
- 2009: Agol, Calegari and Gabai received the Clay Research Award for the
  two independent solutions.

## How it was cracked

The two proofs attacked the same obstruction, a possibly wild end, with
different imported machinery.

1. Agol used manifolds of pinched negative curvature and a trick of Canary,
   together with a disk busting argument: find surfaces that cut up the
   manifold enough to force a compact core to exist, then control the ends
   outside it.
2. Calegari and Gabai used shrinkwrapping: they built closed, non
   positively curved surfaces inside the manifold, obtained by shrinking a
   surface in a controlled way, and used them to trap the topology of each
   end. The shrinkwrapped surface cannot escape to infinity in a wild way,
   so the region beyond it has finite topological type.

Both proofs first reduce to understanding ends, then import a tool that
produces good surfaces inside a hyperbolic manifold. Once every end has a
product neighbourhood, the manifold is the interior of a compact manifold.

## Role in the larger classification

Tameness is one of three pillars of the classification of hyperbolic
3-manifolds with finitely generated fundamental group, alongside the ending
lamination theorem and the density theorem.

- Ending laminations: Brock, Canary and Minsky announced in 2003, and
  published in the Annals in 2012, that a topologically tame hyperbolic
  3-manifold is determined up to isometry by its topological type and its
  end invariants. Tameness removes the words topologically tame from that
  hypothesis, so the classification covers every finitely generated case.
- Ahlfors measure conjecture: tameness implies that the limit set of a
  finitely generated Kleinian group is either the whole sphere or has
  measure zero. A long standing question in conformal dynamics fell as a
  corollary.
- Density: Namazi and Souto proved in 2012 that every finitely generated
  Kleinian group is an algebraic limit of geometrically finite groups,
  using tameness and ending laminations.
- Geometrization: Perelman classified closed manifolds. Tameness plus
  ending laminations classify the open, finitely generated hyperbolic
  ones. Together they say finite topological data plus end data determine
  the geometry.

## Lesson: new tools from other fields

This whole region of mathematics was cracked by imports. Perelman brought
Ricci flow, an analytic heat like equation from differential geometry, into
topology. Calegari and Gabai brought shrinkwrapping, in the spirit of
minimal surface theory. Agol later proved the virtual Haken conjecture
using cubulations and CAT(0) cube complexes from geometric group theory,
building on work of Wise and on the surface subgroup theorem of Kahn and
Markovic. The pattern for this lab: when a problem resists its home field
for decades, look for a neighbouring field whose basic objects, surfaces,
flows or cube complexes, can be made to live inside the problem.

## Current status in 2026

- Tameness: settled theorem since 2004. No open tameness question remains
  in the finitely generated hyperbolic setting.
- Virtual Haken: solved. Agol announced the proof on 12 March 2012 and it
  appeared in Documenta Mathematica in 2013. Every closed hyperbolic
  3-manifold has a finite sheeted Haken cover, and in fact a finite sheeted
  cover that fibres over the circle, which also settled Thurston virtual
  fibering question.
- Thurston 24 questions: 22 of the 24 were resolved by 2012. Two remain
  open in current listings. Question 19 asks for a description of the
  topology and geometry of arithmetic quotients of hyperbolic 3-space.
  Question 23 asks whether hyperbolic volumes of 3-manifolds are rationally
  independent. Question 23 is directly tied to the toy below: we can
  compute individual volumes such as 2.0298832128 to many digits, but
  whether distinct hyperbolic volumes satisfy rational linear relations is
  still unknown in general.

## Computation toy

Files: analysis.py and results.json in this folder. Run with
python3 analysis.py. It uses only the Python standard library.

An ideal tetrahedron has all four vertices at infinity and finite volume.
With dihedral angles a, b, c summing to pi, its volume is
Lambda(a) + Lambda(b) + Lambda(c), where the Lobachevsky function is
Lambda(theta) = -integral from 0 to theta of log|2 sin u| du.

The code evaluates Lambda(pi/3) two independent ways.

1. Fourier series: Lambda(theta) = (1/2) sum over n of sin(2 n theta)/n^2,
   summed to 200000 terms with a rigorous tail bound of 2.5e-06.
2. Quadrature: the log singularity at 0 is removed analytically by writing
   log(2 sin u) = log(2u) + log(sin u / u), integrating the first part in
   closed form and applying composite Simpson to the smooth remainder,
   with a Richardson error estimate from two resolutions.

Results, all asserted in code:

- Lambda(pi/3) = 0.338313868803 by quadrature. Series and quadrature agree
  to 3.6e-12, well inside the series tail bound.
- Regular ideal tetrahedron volume v3 = 3 Lambda(pi/3)
  = 1.014941606409654, matching the known value 1.0149416064096536250 to
  about 2e-16 by quadrature.
- Figure eight knot complement, glued from two regular ideal tetrahedra,
  volume 2 v3 = 2.029883212819308, matching the known value
  2.0298832128193072500.
- Identities checked by quadrature: Lambda(pi/2) = 0 and
  Lambda(pi - theta) = -Lambda(theta) at theta = pi/3, both to under 1e-10.
- A grid scan over the angle simplex at step 0.01 finds its maximum at
  angles near pi/3, pi/3, pi/3, with grid volume 1.014927973951, below v3.
  This is evidence for the regular tetrahedron being the volume maximiser,
  not a proof.
- Exact arithmetic in Q(sqrt(-3)) with fractions: the regular shape
  parameter z = 1/2 + sqrt(-3)/2 satisfies z^2 - z + 1 = 0 exactly, has
  norm 1 exactly, and its three edge parameters z, 1/(1-z) and (z-1)/z are
  all exactly equal to z. Six dihedral angles of pi/3 around an edge sum
  to exactly 2 pi, the gluing consistency check for the figure eight
  complement.
- Cusp shape arithmetic: the figure eight cusp shape is tau = 2 sqrt(-3),
  with minimal polynomial tau^2 + 12 = 0 exactly, cusp torus area 2 sqrt(3),
  and slope lengths given by the exact integer form p^2 + 12 q^2 for a
  slope p times meridian plus q times longitude. The shortest slope has
  squared length 1, the meridian. The longitude has squared length 12.
  Every slope length in the code is recomputed through the exact norm in
  Q(sqrt(-3)) and asserted equal to the integer form.

## Toy limits

- This verifies volume and cusp arithmetic for one finite volume cusped
  example. The figure eight complement is tame for elementary reasons: it
  is a knot complement in a compact manifold.
- It does not model geometrically infinite ends, which are the heart of
  Marden tameness, and it proves nothing about discreteness, completeness
  in general, or tameness.
- The grid maximisation is numerical evidence at step 0.01, not a proof.
- Known values used for comparison come from the sources below. The two
  independent evaluations agreeing with each other is the internal check.

## Checkable dent

Anyone can rerun analysis.py and confirm every asserted number in seconds,
with no external packages. The dent is a small, fully checkable bridge
between the abstract theorem and concrete hyperbolic arithmetic: the same
volume constant v3 that the toy computes is the building block whose
rational relations with other hyperbolic volumes are Thurston question 23,
still open. A natural next local step, not done here, is to extend the
exact Q(sqrt(-3)) checks and the two method volume evaluation to a small
table of cusped manifolds with known shape parameters, and record where
exact arithmetic stops and numerical solving of gluing equations begins.

## Sources

- Tameness theorem overview: https://en.wikipedia.org/wiki/Tameness_theorem
- Canary, Marden tameness conjecture history and applications:
  https://arxiv.org/pdf/1008.0118
- Canary survey PDF: https://websites.umich.edu/~canary//tamenessrevise.pdf
- Brock, Canary and Minsky, ending lamination theorem:
  https://annals.math.princeton.edu/wp-content/uploads/annals-v176-n1-p01-p.pdf
- Namazi and Souto, density conjecture proof:
  https://archive.ymsc.tsinghua.edu.cn/pacm_download/117/6764-11511_2012_Article_88.pdf
- Virtually Haken conjecture: https://en.wikipedia.org/wiki/Virtually_Haken_conjecture
- Agol, the virtual Haken conjecture: https://arxiv.org/html/1204.2810
- Thurston 24 questions: https://en.wikipedia.org/wiki/Thurston%27s_24_questions
- Ideal tetrahedron and figure eight volume:
  https://neckpinch.com/guide/three-manifolds-and-geometrization/hyperbolic-three-manifolds/
- Cusp shape convention and figure eight value:
  https://people.mpim-bonn.mpg.de/stavros/publications/torsion.pdf
