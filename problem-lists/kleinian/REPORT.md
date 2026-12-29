# Kleinian groups problem lists: Marden, Bers, Ahlfors

AI declared. Local only. Public lane, $0 spent, no posting, submission, entry, signup, spend or outreach.
Solved by this lab: 0. Claims: 0. Date checked: 29 Dec 2026 (browser.search, live).

## Honest catalogue note

No single canonical numbered "Marden list", "Bers list" or "Ahlfors list" was found in the
sources checked. What exists is a cluster of named conjectures by Marden, Bers and Ahlfors,
plus the adjacent Thurston 24 questions (1982), which absorbed several of them. Anything
below marked unverified was not confirmed against a primary source in this pass and must
not be quoted as settled.

## Status table

| Problem | Statement, short | Status | Key dates and solvers |
|---|---|---|---|
| Marden tameness conjecture | Every complete hyperbolic 3-manifold with finitely generated fundamental group is topologically tame, homeomorphic to the interior of a compact 3-manifold | Solved | Posed by Marden 1974. Proved 2004 independently by Agol, and by Calegari and Gabai. Agol arXiv 29 May 2004 |
| Ahlfors measure conjecture | Limit set of a finitely generated Kleinian group is either the whole Riemann sphere or Lebesgue measure zero; ergodic action in the whole sphere case | Solved, as a consequence | Ahlfors proved geometrically finite case. Canary 1993 proved it for topologically tame groups. Tameness theorem 2004 closed it in general |
| Ahlfors finiteness theorem | Domain of discontinuity quotient of a finitely generated Kleinian group is finite type | Theorem, not open | Ahlfors, with a correction noted in biographical sources about thrice punctured spheres; detail unverified in this pass |
| Bers density conjecture, original | Singly degenerate Kleinian surface group lies in the Bers slice closure for its conformal boundary | Solved in the no parabolics case in Bromberg work; general case via later density theorem | Bromberg 2002 to 2007 era, using cone manifold deformations plus Minsky bounded geometry case. Exact journal dates unverified here |
| Bers, Sullivan, Thurston density conjecture | Every finitely generated Kleinian group is an algebraic limit of geometrically finite Kleinian groups | Solved | Partial: Brock and Bromberg, Dec 2002, no cusps and incompressible ends. Full: Ohshika 2011 and Namazi and Souto, Acta Math 2012, building on tameness and ending lamination theorem |
| Thurston ending lamination conjecture | Tame hyperbolic 3-manifold determined by homeomorphism type, parabolic locus, conformal boundary and ending laminations | Solved | Minsky, with Brock, Canary and Masur. Announced in stages, complete by about 2004 to 2012 in the sources checked; exact completion date unverified here |
| Thurston 24 questions, overall | 1982 list in Bulletin of the AMS | 22 of 24 resolved by 2012 per secondary table; treat count as unverified against primary list | Open per that table: Q19 arithmetic quotients description, Q23 rational relations among hyperbolic volumes |
| Bromberg Bers slice local connectivity conjecture | Bers slice for surface other than punctured torus or 4 punctured sphere is not locally connected | Open, unverified beyond secondary source | Conjectured in Bromberg punctured torus paper, 18 Sep 2007 version. A secondary database says no resolution recorded; not confirmed in primary literature in this pass |
| Deformation space AH(S) local connectivity | AH(S) for closed surface genus at least 2 is not locally connected | Solved per abstract found; date and authors unverified here | Proves a Bromberg conjecture, extending punctured torus case |

## Prizes found

- Clay Research Award 2009: Agol, Calegari and Gabai, for proof of Marden tameness conjecture.
- Breakthrough Prize in Mathematics 2016, $3 million: Agol, for contributions including solutions of tameness, virtual Haken and virtual fibering conjectures. Presented 8 Nov 2015.
- Oswald Veblen Prize 2013: Agol with Wise, broader work, not tameness alone.
- No separate prize specifically for Ahlfors measure or for density conjecture was found in this search. Absence is unverified, not proof that none exists.
- No open prize money attached to the remaining open items above was found. Do not assume any.

## Sources checked live, 29 Dec 2026

- https://arxiv.org/abs/math/0405568 (Agol tameness, v1 29 May 2004)
- https://en.wikipedia.org/wiki/Tameness_theorem
- https://en.wikipedia.org/wiki/Ahlfors_measure_conjecture
- https://www2.math.utah.edu/~bromberg/papers/tameness.pdf (Brock, Bromberg, Evans, Souto, 2003)
- https://jeffbrock.net/home/text/papers/gf/www/gf.pdf (Brock and Bromberg, 12 Dec 2002)
- http://msp.org/gt/2011/15-2/gt-v15-n2-p07-p.pdf (Ohshika, Geometry and Topology 15, 2011, published 8 June 2011)
- https://archive.ymsc.tsinghua.edu.cn/pacm_download/117/6764-11511_2012_Article_88.pdf (Namazi and Souto, Acta Math 209, 2012)
- https://en.wikipedia.org/wiki/Thurston%27s_24_questions
- http://www.math.utah.edu/~bromberg/papers/nonlocal.pdf (Bromberg, 18 Sep 2007 version)
- https://breakthroughprize.org/Laureates/L162
- https://en.wikipedia.org/wiki/Ian_Agol
- http://www.math.stonybrook.edu/Videos/dfest/PDFs/37-Canary.pdf (Canary, 1 June 2011)

## Exact small computation run

File: check_trace.py. Output: results.json.

Fricke trace identity for A, B in SL(2,C), the group whose discrete subgroups are Kleinian:
tr([A,B]) = x^2 + y^2 + z^2 - x*y*z - 2, where x = tr A, y = tr B, z = tr AB.

Method: exact Gaussian rational arithmetic only, fractions.Fraction pairs, no floats.
200 deterministic seeded cases, seed 20261229, matrices built as products of elementary
det 1 matrices, det checked exactly in every case.

Result: 200 of 200 equal, 0 failures.
Sanity case: A = [[1,1],[0,1]], B = [[1,0],[2i,1]] gives tr A = 2, tr B = 2,
tr AB = 2+2i, tr commutator = -2 exactly, the parabolic commutator condition used for
punctured torus groups.

This is a known classical identity. Verifying it on samples proves nothing new and solves
none of the listed problems. Its value is a checked exact harness for later trace work.

Falsifier: any exact det 1 case with left side not equal to right side would falsify the
identity as coded, or expose a coding error. None occurred. A stronger falsifier for the
harness itself is an independent reimplementation disagreeing on the same seed.

## Checkable dents, ranked, all $0

1. Done here: exact Fricke trace harness over Gaussian rationals, reusable for Riley slice and punctured torus trace coordinates.
2. Ford circles exact tangency: for rational and Gaussian rational Mobius maps, verify circle centre and radius formulas and tangency conditions exactly, no floats.
3. Jorgensen inequality exact spot checks: for explicit discrete examples, verify the inequality quantity exactly and record where it is sharp or near sharp. Discreteness itself must come from a cited theorem, not from the numeric check.
4. Primary source catalogue of Thurston 24: replace the secondary table with the 1982 paper text and one primary resolution source per question, flagging Q19 and Q23 precisely.
5. Bers slice local connectivity literature check: confirm current status from primary or review sources before calling it open. Catalogue only, no proof attempt expected at this scale.
6. Hyperbolic volume rational relations, Q23: literature catalogue only. No computation here can settle irrationality of a volume ratio; do not claim otherwise.

## Next criterion

Next step counts as progress only if it produces a new exact, reproducible check (dent 2 or 3)
with a stated falsifier, or upgrades one unverified catalogue row to primary source status.
More secondary summaries do not count.

## Accounting

Cost: $0. Solved: 0. Claims: 0. AI declared: yes. Posting, submission, entry, signup,
spend, outreach: none. Files local only in this folder: REPORT.md, check_trace.py, results.json.
