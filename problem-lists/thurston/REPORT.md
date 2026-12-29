# Thurston's 24 questions: catalogue

Great Mysteries Lab, Haseem Ajaz. AI help declared. Public lane, $0 spent,
solved 0, claims 0. No posting, submission, outreach or spend was done.
Status checked 29 Dec 2026 by web search. This is a catalogue and a small
exact computation, not new mathematics.

## What the list is

William P. Thurston, "Three-dimensional manifolds, Kleinian groups and
hyperbolic geometry", Bulletin of the American Mathematical Society 6 (3),
1982, pages 357 to 379 in the journal citation (some sources give 357 to
381). The paper announced the geometrization conjecture and closed with
24 questions on 3-manifolds, Kleinian groups and hyperbolic geometry.

Geometrization relation: Question 1 is geometrization itself. Every closed
orientable 3-manifold decomposes canonically (prime decomposition, then
torus or JSJ decomposition) into pieces carrying one of eight model
geometries: S3, E3, H3, S2 x R, H2 x R, the universal cover of SL(2,R),
Nil and Sol. The Poincare conjecture is a special case. Thurston proved
the Haken case (hyperbolization) himself; Grigori Perelman proved the full
conjecture in 2002 to 2003 by Ricci flow with surgery. Most other questions
are the working programme around that picture: tameness and ending
laminations for Kleinian groups (Q5 to Q14), virtual properties of
hyperbolic 3-manifolds (Q15 to Q18, Q24), arithmetic manifolds (Q19),
computation (Q20 to Q22) and hyperbolic volume (Q23).

## Counts, Dec 2026

- Total: 24.
- Resolved or addressed: 22.
- Open: 2, namely Q19 and Q23.
- Partial or programme type inside the 22: Q4 and Q7 are theory-building
  programmes counted as resolved through bodies of work, and Q20 to Q22
  are software requests counted as addressed by SnapPea and successors,
  not single theorems. Strict single-theorem resolutions are therefore
  fewer than 22.
- Dating note: sources say 22 resolved by 2012, while the table below
  carries some 2013 dates. That is announcement versus publication dating,
  mainly Ian Agol's virtual Haken work announced in 2012 and published
  2012 to 2013. Quanta (2 Oct 2012) framed it as 23 main questions plus
  one side question, with Agol settling the last four main ones.
- Q19 is an open-ended programme ("find topological and geometric
  properties of quotient spaces of arithmetic subgroups of PSL(2,C)"),
  so it has partial progress but no binary finish line.
- Q23 is a sharp binary question and is still open unconditionally: are
  hyperbolic volumes of 3-manifolds not all rationally related, i.e. do
  two exist with irrational volume ratio? No such pair is known
  unconditionally. Finite covers multiply volume by the degree, so
  commensurable manifolds always have rational ratio; the question is
  whether every rational relation arises that way.
- Dec 2026 caution: search results show very recent conditional,
  AI-assisted preprints (for example a 14 Dec 2026 note by Lee Grofman,
  and MathWorld's hyperbolic volume page updated days before this check)
  claiming algebraic independence of specific volumes such as the
  figure-eight knot and Whitehead link complements, conditional on
  assumed period and realisation lemmas. Conditional claims are not a
  resolution. This lab does not count Q23 as solved and has not verified
  those preprints.

## Catalogue table

| Q | Short topic | Status Dec 2026 | Credit and date |
|---|---|---|---|
| 1 | Geometrization conjecture, eight geometries | Solved | Perelman, 2003 |
| 2 | Finite group actions equivalent to isometric actions | Solved | Meeks, Scott, Dinkelbach, Leeb, 2009 |
| 3 | Orbifold geometrization | Solved | Boileau, Leeb, Porti, 2005 |
| 4 | Global hyperbolic Dehn surgery theory | Resolved as programme | Agol, Lackenby and others, 2000 to 2013 |
| 5 | Kleinian groups geometrically tame | Solved | Bonahon, Canary, 1986 to 1993 |
| 6 | Kleinian groups as limits of geometrically finite groups | Solved | Namazi and Souto, Ohshika, 2012 |
| 7 | Schottky groups and limits theory | Resolved as programme | Brock, Canary, Minsky, 2012 |
| 8 | Quasi-Fuchsian limits with accidental parabolics | Solved | Anderson, Canary, 2000 |
| 9 | Kleinian groups topologically tame | Solved | Agol; Calegari and Gabai, 2004 |
| 10 | Ahlfors measure zero problem | Solved | Consequence of tameness, 2004 |
| 11 | Ending lamination conjecture | Solved | Brock, Canary, Minsky, 2012 |
| 12 | Quasi-isometry type of Kleinian groups | Solved | With ending lamination theorem, 2012 |
| 13 | Limit set Hausdorff dimension below 2 implies geometrically finite | Solved | Bishop, Jones, 1997 |
| 14 | Cannon-Thurston maps | Solved | Mahan Mj, 2009 to 2012 |
| 15 | Residual separability of finitely generated subgroups | Solved | Agol, building on Wise, 2013 |
| 16 | Virtually Haken conjecture | Solved | Agol, 2012 |
| 17 | Finite cover with positive first Betti number | Solved | Agol, 2013 |
| 18 | Virtually fibered conjecture | Solved | Agol, 2013 |
| 19 | Topology and geometry of arithmetic PSL(2,C) quotients | Open, programme type | Partial progress only, e.g. Reid and others on arithmetic manifolds |
| 20 | Software for surface diffeomorphisms and lamination spaces | Addressed | SnapPea and other software, 1990s to 2000s |
| 21 | Software to compute hyperbolic structures | Addressed | SnapPea, now SnapPy lineage, 1990s to 2000s |
| 22 | Software to tabulate volumes, Chern-Simons, knots | Addressed | SnapPea and census software, 1990s to 2000s |
| 23 | Hyperbolic volumes not all rationally related | Open, binary | No unconditional irrational-ratio pair known |
| 24 | Hyperbolic structures with given Heegaard genus | Solved | Namazi, Souto, 2009 |

## Prestige

Very high, but as a research programme rather than a prize list. Q1
contains the Poincare conjecture, whose proof carried the Clay Millennium
prize offer that Perelman declined in 2010, and Thurston received the
Fields Medal in 1982 partly for the Haken case of geometrization. The
list effectively organised three decades of 3-manifold topology, and its
near-complete resolution (Perelman, Brock-Canary-Minsky, Agol) is one of
the landmark completions in modern geometry. The two survivors are
prestigious but hard in different ways: Q19 has no finish line, and Q23
looks elementary while needing deep arithmetic input (dilogarithm values,
Bloch group, regulators, period conjectures).

## Exact computation done here

Code: `compute.py`. Output: `results.json`. All checks passed.

1. Hyperbolic triangle with angles pi/2, pi/3, pi/7. Exact Fraction
   arithmetic gives defect pi times (1 - 1/2 - 1/3 - 1/7) = pi/42.
   For curvature -1, Gauss-Bonnet area equals defect, numerically
   0.07479982508547126758.
2. Trefoil Alexander polynomial from Seifert matrix V = [[-1,1],[0,-1]]:
   exact integer determinant det(V - t V^T) has coefficients [1,-1,1],
   i.e. t^2 - t + 1, normalised t - 1 + t^-1. Checks: value at t=1 is 1,
   coefficients are reciprocal-symmetric.
3. Q23 context volumes at 50-digit precision via the Bloch-Wigner
   dilogarithm D(z): figure-eight knot complement volume
   2 D(exp(i pi/3)) = 2.02988321281930725004, Whitehead link complement
   volume 4 D(i) = 3.66386237670887606022, with D(i) equal to Catalan's
   constant as an exact identity check. Ratio = 0.55402823690192284018.
   Best rational approximation with denominator at most 10000 is
   1451/2619, error about 1.82e-8. This bounded search proves nothing
   about irrationality. It only shows no small-denominator rational hits
   the ratio at this precision.

## Checkable dents at $0, ranked

1. Q23 data dent: reproduce a small volume table (figure-eight, Whitehead,
   Weeks manifold and a few census manifolds) from first principles or
   free SnapPy, cross-check against published values, and run bounded
   integer-relation searches with explicit denominator bounds and error
   bars. Checkable, honest, and it trains exactly the dilogarithm
   machinery Q23 needs. It cannot settle Q23.
2. Q19 arithmetic table: tabulate Bianchi orbifolds and classic arithmetic
   examples (figure-eight, Whitehead, Borromean rings, magic manifold)
   with volume by Humbert-type formulas, cusps and homology, each entry
   sourced. A verified mini-census is a real, citable-shaped artefact.
3. Statement pinning: write precise definitions for Q23 (finite-volume
   hyperbolic 3-manifold, volume, rational relation, cover scaling) and
   prove only the trivial direction, that commensurable manifolds have
   rational ratio. Guards against the common false reading that volumes
   are claimed rationally independent as a whole set, which covering
   already refutes.
4. Q20 to Q22 reproduction: recompute one triangulation invariant end to
   end in free software (Alexander polynomial above is the seed) and
   document where SnapPea or SnapPy agrees or differs.
5. Primary-source catalogue upgrade: replace secondary table entries with
   one primary reference per question, with announcement and publication
   dates separated. Slow, but it removes the 2012 versus 2013 ambiguity.

## Falsifier and next step

Falsifier for this report: a peer-reviewed or otherwise independently
verified unconditional proof that some two hyperbolic 3-manifold volumes
have irrational ratio would move Q23 to solved and the count to 23 of 24;
likewise a community-accepted completion criterion for Q19 would change
its status. The Dec 2026 conditional preprints do not meet that bar as
far as this check could establish, because their conclusions assume
unproven lemmas.

Next step, still $0 and internal: read Thurston's original Q19 and Q23
wording on the closing pages of the 1982 paper, then do dent 1 for three
manifolds with published cross-checks. No posting, submission, outreach
or spend without Haseem's exact approval.

## Sources

- Thurston, W. P. (1982), "Three-dimensional manifolds, Kleinian groups
  and hyperbolic geometry", Bulletin of the American Mathematical Society
  6 (3): 357 to 379, doi:10.1090/S0273-0979-1982-15003-0. Cited via:
  https://en.wikipedia.org/wiki/Thurston%27s_24_questions
  (page crawled 13 Nov 2026, read 29 Dec 2026; table and counts above).
- Quanta Magazine, "Getting Into Shapes: From Hyperbolic Geometry to Cube
  Complexes and Back", 2 Oct 2012:
  https://www.quantamagazine.org/getting-into-shapes-from-hyperbolic-geometry-to-cube-complexes-and-back-20121002/
  (23 main questions plus one side question; Agol settling the last four;
  Perelman and the declined Clay prize).
- Cornell, Bill Thurston Legacy Conference 2014 abstracts, Alan Reid on
  arithmetic hyperbolic manifolds, quoting Q19 wording:
  https://pi.math.cornell.edu/~thurston/current/abstracts.php
- Kellerhals, "Hyperbolic volume, commensurability and Problem 23 of
  Thurston", Queenstown, 19 Feb 2016:
  https://www.math.auckland.ac.nz/~dleemans/SCDO2016/SCDO-TALKS/Friday/Kellerhals.pdf
  (figure-eight versus Whitehead volumes, Lobachevsky function route).
- Wolfram MathWorld, "Hyperbolic Volume", updated days before 29 Dec 2026:
  https://mathworld.wolfram.com/HyperbolicVolume.html
  (conditional Dec 2026 claims flagged above; treated as unverified).
- Independent status ledger, statuses read 14 Aug 2026, 22 resolved and
  Q19 and Q23 open:
  https://tecunningham.github.io/ai-discovery-data/math-thurston.html
