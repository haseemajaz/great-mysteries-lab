# Weil Conjectures: how a counting problem forced a new field

Great Mysteries Lab, three pillars lane. AI declared. Solved 0, claims 0, $0.
Public local work only. No posting, no submission, no spend.
Verified by live web search on 29 Dec 2026 (PKT). Computation in
`analysis.py`, exact results in `results.json`.

## Headline numbers

- 81 curve cases counted exactly: 56 elliptic curves (genus 1) and
  25 genus 2 curves, primes from 5 to 43.
- 65 extension field counts over F_{p^n}, n = 2, 3, 4, largest field
  F_{625}. Of these, 40 were genuine predictions from the zeta numerator
  fitted on smaller fields, and 25 genus 2 counts over F_{p^2} were used
  to fit the second numerator coefficient.
- Prediction mismatches: 0 of 40. Independent recount mismatches: 0.
  Hasse-Weil bound violations: 0. Functional equation failures: 0.
- Closest approach to the Hasse bound: y^2 = x^3 - x over F_29 has
  N_1 = 40 points, a_p = -10, so |a_p| / (2 sqrt(p)) = 0.9285.
- Reciprocal roots of every zeta numerator had modulus sqrt(p), with
  maximum relative error 9.7e-9 in the floating point root finder. The
  counts themselves are exact integers, no floating point involved.

## The conjectures (Weil, 1949)

For a smooth projective variety X of dimension d over a finite field
F_q, let N_m be the number of points over F_{q^m} and form the zeta
function Z(X, T) = exp(sum_{m>=1} N_m T^m / m). Weil conjectured in
1949, modelled consciously on the Riemann zeta function:

1. Rationality. Z(X, T) is a rational function, a ratio of polynomials
   P_i(T) with integer coefficients, alternating odd over even, with
   P_0(T) = 1 - T and P_{2d}(T) = 1 - q^d T.
2. Functional equation. Z(X, 1/(q^d T)) = plus or minus
   q^{d chi / 2} T^{chi} Z(X, T), where chi is an Euler characteristic.
3. Betti numbers. The degree of P_i equals the i-th Betti number of
   the corresponding complex variety, when X lifts to characteristic 0.
4. Riemann hypothesis analogue. Writing P_i(T) = product over j of
   (1 - alpha_{ij} T), every alpha_{ij} is an algebraic integer with
   |alpha_{ij}| = q^{i/2} under every complex embedding.

Sources: https://en.wikipedia.org/wiki/Weil_conjectures and
https://arxiv.org/html/1807.10812v2

## How it was cracked

- Curves first. Emil Artin had posed the curve case in the 1920s, Hasse
  proved the bound for elliptic curves, and Weil himself proved the
  conjectures for curves. The general case had no tools at all: there
  was no cohomology theory for varieties over finite fields in which
  point counts could be a Lefschetz fixed point trace.
- Dwork, 1960. Bernard Dwork proved rationality by p-adic analysis,
  a completely different route from the one Weil had imagined.
- Grothendieck, 1960 to 1965. Alexander Grothendieck, with Michael
  Artin and collaborators, invented the missing machinery: schemes as
  the underlying language, the etale site (etale maps playing the role
  of local homeomorphisms), and l-adic cohomology. With the
  Grothendieck-Lefschetz trace formula, point counts became alternating
  traces of Frobenius on cohomology groups, and rationality, the
  functional equation (from Poincare duality) and the Betti number
  statement followed by 1965.
- Deligne, 1974. The Riemann hypothesis analogue, the eigenvalue bound
  |alpha| = q^{i/2}, was the hardest part. Grothendieck had planned to
  reach it through his standard conjectures on algebraic cycles, which
  remain open in general. Pierre Deligne bypassed them with an
  ingenious argument using Lefschetz pencils and monodromy, published
  as La conjecture de Weil I (1974). In 1980 (Weil II) he generalised
  it to weight bounds for sheaves, and also proved the hard Lefschetz
  theorem, the one standard conjecture now known.
- Payoff. Deligne used the result to prove the Ramanujan-Petersson
  bound for modular forms, a statement about Fourier coefficients that
  had resisted direct attack, by realising the coefficients in the
  cohomology of a variety where the Weil bound applies.

Sources: https://en.wikipedia.org/wiki/Weil_conjectures ,
https://en.wikipedia.org/wiki/%C3%89tale_cohomology

## Status in 2026, and what is still open

- The four classical conjectures are theorems, complete since 1974,
  with Deligne's 1980 weight theory as the working generalisation.
- Grothendieck's standard conjectures on algebraic cycles, and the
  full theory of motives that would explain the proof conceptually,
  remain open. Deligne's proof circumvented them rather than proving
  them, so the intended explanation is still only partly realised.
- The Langlands programme is the main descendant. Over function fields
  (curves over finite fields, Weil's middle column of his Rosetta
  stone) reciprocity for GL_n is proved (Drinfeld, Laurent Lafforgue),
  and Vincent Lafforgue parameterised the arithmetic direction for
  general groups in 2018. The unramified categorical geometric
  Langlands conjecture over complex curves was announced proved in
  2024 in five papers by Gaitsgory, Raskin and collaborators; search
  results in Dec 2026 still describe these as preprints not yet fully
  refereed, so treat that status as provisional. Over number fields
  such as Q, general reciprocity and functoriality remain wide open.
  Sources: https://www.bourbaki.fr/TEXTES/Exp1239-Caraiani.pdf ,
  https://bourbaki.fr/TEXTES/Exp1252-Scholze.pdf ,
  https://math.maclabs.studio/en/problems/langlands-program
- Provisional claims flagged, not relied on: live search also surfaced
  Dec 2026 web pages claiming Lean formalisations of the classical
  Riemann hypothesis and other open problems, and a Lean formalisation
  of the Weil conjectures themselves. These are unrefereed claims found
  by search, not verified here, and nothing in this report depends on
  them. The finite field Riemann hypothesis analogue being a theorem
  since 1974 says nothing by itself about the classical hypothesis
  over Q, which this lane does not claim to touch.

## The lesson: new field invention

Weil's 1949 paper did not just pose a problem, it specified the shape
of a theory that did not exist: a cohomology for finite field geometry
with Betti numbers, duality, and a Lefschetz trace formula. The proof
took 25 years and required inventing schemes and etale cohomology,
tools that then reorganised all of algebraic geometry and fed into
Fermat's Last Theorem and Langlands. The pattern for this lab: when a
counting or pattern problem resists every existing frame, the move
that worked historically was to state precisely what the missing
theory must satisfy (Weil's axioms for a cohomology theory), build it,
and let the original problem become a trace formula inside it. Dwork's
parallel p-adic proof is the counterpoint: a second, unrelated frame
can crack one part while the structural frame is still being built.

## Computation: exact point counts

Method, all exact integer arithmetic, stdlib only:

- Elliptic curves y^2 = x^3 + A x + B for five (A, B) pairs over primes
  5 to 43, skipping singular reductions: 56 cases. Genus 2 curves
  y^2 = f(x), deg f = 5, four polynomials over primes 5 to 23,
  skipping non-separable reductions: 25 cases.
- Method 1, brute force: build the square table of the field, count y
  for each x, add the point at infinity. Extension fields F_{p^n} are
  built as F_p[t] modulo a brute-force-verified irreducible polynomial.
- Method 2, independent recount: quadratic character sum
  N = q + 1 + sum_x chi(f(x)) with chi(a) = a^{(q-1)/2}. This shares
  no counting code with method 1 beyond field arithmetic.
  Recount mismatches: 0 across all 81 base counts and 65 extension
  counts.
- Genus 1: a_p = p + 1 - N_1, numerator P_1(T) = 1 - a_p T + p T^2.
  Checked |a_p| <= 2 sqrt(p) exactly as a_p^2 <= 4p: 0 violations,
  maximum ratio 0.9285. Predicted N_n = p^n + 1 - (alpha^n + beta^n)
  by Newton identities and compared with brute force over F_{p^n}.
- Genus 2: N_1 and N_2 fix the numerator
  1 - s_1 T + e_2 T^2 - p s_1 T^3 + p^2 T^4. Checked the Hasse-Weil
  bound |N_1 - (p+1)| <= 4 sqrt(p): 0 violations. Predicted N_3 and
  N_4 where the field was small enough, against brute force.
- Genuine predictions tested: 40, mismatches 0. Examples:
  y^2 = x^3 - x over F_5: N_1 = 8, numerator 1 + 2T + 5T^2, predicted
  and counted N_2 = 32, N_3 = 104, N_4 = 640 over F_625.
  y^2 = x^5 + x + 1 over F_5: N_1 = 6, N_2 = 46, numerator
  1 + 10T^2 + 25T^4, predicted and counted N_3 = 126, N_4 = 526.
  y^2 = x^5 - x over F_5: numerator (1 - 5T^2)^2, N_2 = 6, exactly on
  the Hasse-Weil boundary for F_25, reciprocal roots plus or minus
  sqrt(5), each double.
- Reciprocal roots: Durand-Kerner on the reciprocal polynomial, all
  moduli equal to sqrt(p) within relative error 9.7e-9, the Riemann
  hypothesis analogue in miniature. For genus 1 this is also exact:
  discriminant a_p^2 - 4p < 0 in every case here, so the roots are
  complex conjugates with product p, hence modulus sqrt(p) exactly.
- Functional equation: coefficient symmetry c_{2g-k} = p^{g-k} c_k
  checked exactly for all 81 numerators, plus exact rational values of
  Z(1/(pT)) against plus or minus p^{chi/2} T^{chi} Z(T) at three
  rational points per case, chi = 2 - 2g: 0 failures.

What this does and does not show: it verifies the four conjectures in
the curve case on small examples by exact counting, including the
nontrivial content that two counts (N_1, N_2) determine all later
counts. It is a check of known theorems, not new mathematics, and it
claims nothing about higher dimensions or the classical Riemann
hypothesis. Solved 0, claims 0, $0.
