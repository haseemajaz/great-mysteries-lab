# Taniyama problems (1955): catalogue and exact computation

AI declared. Local only, public sources, $0. No posting, submission, entry, signup, spend or outreach.
Solved by this lab: 0. Claims: 0. Checked 29 Dec 2026.

## What the sources actually support

- A collection of 36 problems was distributed in mimeographed form at the International
  Symposium on Algebraic Number Theory, Tokyo and Nikko, September 1955. Problems 12 and 13
  are the origin of the Taniyama-Shimura conjecture, now the modularity theorem: every elliptic
  curve over the rationals is modular. Sources: Shimura 1989 tribute (Bull. London Math. Soc.
  21, 186-196, PDF at mathshistory.st-andrews.ac.uk), Lang 1995 (Notices AMS 42(11), 1301-1307),
  Mazur 1991, all as cited on the Taniyama's problems page (crawled 13 Nov 2026).
- Authorship of all 36 is NOT settled in the sources consulted. Wikipedia says Taniyama posed
  all 36 and compiled them as "Problems of Number Theory". Lang says Taniyama formulated four
  problems, numbers 10, 11, 12, 13, in a collection of 36. One secondary summary says problems
  11 to 14 were written by Taniyama. Shimura says two of the problems posed by Taniyama concern
  an elliptic curve as a factor of a Jacobian. This report therefore does not assert that all 36
  are Taniyama's own, and does not invent contents for the unrecovered ones.
- No readily available full list of the 36 was found; the unsolved-problems list page records
  the solved count for this list as unknown and notes no list of the 36 is readily available.
  The problems circulated in English at the conference but were formally published in Japanese;
  problems 12 and 13 appeared in Sugaku vol. 7 (1956), p. 269, and in Taniyama's collected works.
- Timeline of the famous part: Taniyama stated a preliminary, slightly incorrect version in
  1955 as problem 12; Taniyama and Shimura refined it to 1957; Weil rediscovered it and in 1967
  showed it would follow from functional equations for twisted L-series; Wiles with Taylor proved
  the semistable case in 1995, enough for Fermat's Last Theorem; Breuil, Conrad, Diamond and
  Taylor completed all elliptic curves over Q in 2001. The conjecture sits inside the Langlands
  program. Sources: modularity theorem page (updated about Nov 2026), Thorne survey on elliptic
  curves and modularity (EMS, 2023).
- Over general number fields the analogue remains open in general. Known partial territory
  includes all elliptic curves over real quadratic fields, totally real cubic fields, and totally
  real quartic fields not containing sqrt(5), per the survey of Roy and Vaishya (arXiv 2304.09003)
  and Thorne. Mazur is quoted that the status of problem 12 for curves over number fields remains
  unclear, and Shimura noted the original Mellin transform formulation would only work over Q.
- Prize link: no dedicated prize for the 1955 list was found in the sources consulted. The
  downstream proof was honoured by the Abel Prize 2016 to Andrew Wiles, citation "for his stunning
  proof of Fermat's Last Theorem by way of the modularity conjecture for semistable elliptic
  curves", NOK 6,000,000 (about USD 700,000 at the time), announced 15 Mar 2016, ceremony
  24 May 2016 in Oslo. Source: Abel Prize press release 2016 and Oxford and AMS notices.

## Catalogue table (honest about unverified items)

| No. | Content as far as sources allow | Status | Confidence |
|---|---|---|---|
| 1-9 | Not recovered in sources consulted | Unknown | Unverified, do not guess |
| 10 | Totally real field k, Hilbert modular form F, obtain Hecke L-series with Grossencharakter by Mellin transform, one to one | Partial or absorbed: Hilbert modular forms and Hecke theory developed greatly, exact status as stated not verified here | Content verified from Lang translation; status judgement is ours |
| 11 | Elliptic curves with complex multiplication (Lang: unrelated to 12 and 13) | Partial or absorbed: CM theory of abelian varieties developed by Shimura and Taniyama, book 1961; exact status as stated not verified here | Topic verified; status judgement is ours |
| 12 | Elliptic curve C over a number field k, L-function L_C(s); if Hasse-Weil holds, inverse Mellin transform is an automorphic form; can one prove Hasse-Weil by finding the automorphic form first | Solved over Q in refined form (semistable 1995, full 2001); partial over number fields (real quadratic, cubic, some quartic); open in general; original statement imprecise | Verified |
| 13 | Characterise elliptic modular function field of level N; decompose Jacobian J into simple factors up to isogeny; known CM elliptic factors when N = q prime, q = 3 mod 4; what for general N | Partial or absorbed: Jacobians of modular curves and Eichler-Shimura theory answer much of the spirit; exact status as stated not verified here | Content verified from Shimura translation; status judgement is ours |
| 14 | Attributed to Taniyama by one secondary summary only; content not recovered | Unknown | Unverified |
| 15-36 | Not recovered in sources consulted | Unknown | Unverified, do not guess |

Reading of the table: only problems 10 to 13 have verified content here. Calling the whole list
"solved" or "open" would be false precision. The one clean solved item is the refined form of
problem 12 over Q, and even that is not literally the 1955 statement.

## Exact computation run here (compute.py, results.json)

Method: brute force over all (x, y) in F_p squared plus the point at infinity, cross-checked by
an independent Legendre symbol sum, Hasse bound checked in exact integers as a_p squared <= 4p.
No floating point in any verdict. Hasse's theorem (1933, published 1936) says
|N - (p+1)| <= 2 sqrt(p) where a_p = p + 1 - N.

Part A, four short Weierstrass curves, good primes up to 101, bad primes excluded:

| Curve | j invariant (exact) | Good primes | Hasse | Notes |
|---|---|---|---|---|
| y^2 = x^3 + x + 1 | 6912/31 | 24 | all pass | a_p for p=3,5,7,11,13: 0, -3, 3, -2, -4 |
| y^2 = x^3 - x | 1728 | 25 | all pass | CM by Z[i]; a_p = 0 at all 13 good p = 3 mod 4 tested |
| y^2 = x^3 + 1 | 0 | 24 | all pass | CM by Z[omega]; a_p = 0 at all 13 good p = 2 mod 3 tested |
| y^2 = x^3 - 2x + 2 | -13824/19 | 24 | all pass | a_p for p=3,5,7,11,13: 0, 1, -1, -3, 4 |

Total Part A: 97 good prime counts, all Hasse checks pass, both CM vanishing patterns hold
exactly. The CM patterns are the concrete shadow of problem 11 and of the CM remark in problem 13.

Part B, one modularity instance checked exactly: curve 11a1,
y^2 + y = x^3 - x^2 - 10x - 20 (conductor 11), point counts at all good primes up to 101 matched
against coefficients of the weight 2 level 11 newform
q prod (1 - q^n)^2 (1 - q^{11n})^2 computed by exact integer series arithmetic.
First matches: p=2,3,5,7,13,17,19,23,29,31 give a_p = -2, -1, 1, -2, 4, -2, 0, -1, 0, 7 on both
sides. All matched, Hasse holds throughout. This verifies one instance of the modularity matching
that problem 12 grew into; it is not a proof of any part of the theorem.

## Checkable dents, ranked, all $0

1. Recover the full 36. Find a scan or transcription of the 1955 mimeograph or the collected
   works list in public sources, transcribe numbers 1 to 9 and 14 to 36, and settle the
   authorship conflict (all 36 versus problems 10 to 13 versus 11 to 14). Highest value because
   every status claim about this list is blocked on it.
2. Extend Part B to more conductors where the newform is an eta product or computable by exact
   modular symbols, and tabulate a_p matches to larger p. Pure integer arithmetic, fully checkable.
3. CM check for problem 13: for level N = q prime, q = 3 mod 4, small q, compute genus and
   Jacobian dimension data for X0(q) from known formulas and identify the CM elliptic factor
   predicted, comparing a_p patterns. Needs care to stay exact.
4. Class polynomials for small CM discriminants: compute j invariants of CM orders exactly as
   algebraic integers for the smallest discriminants and verify integrality. Ties problem 11 to
   computable objects.
5. Hilbert modular dent for problem 10: point counts over F_{p^2} for a curve over Q(sqrt(5))
   reduced at split and inert primes, exact finite field arithmetic in a quadratic extension.

## Falsifier

This report is wrong if a public source produces the full 36 with contents or statuses that
contradict the unknown markings above, or if rerunning compute.py fails an assertion (Legendre
cross-check, Hasse integer check, CM vanishing, or 11a1 matching). Either outcome must be recorded
as a correction, not silently edited.

## Next criterion

Next step counts as progress only if it either (a) recovers at least one previously unverified
problem's content from a named primary or scholarly source, or (b) adds an exact computation with
an independent cross-check, like Part B, for a new curve or level. Restating the modularity
theorem or adding unverified status labels does not count.

## Accounting

Cost $0. Solved 0, claims 0. Files: REPORT.md, compute.py, results.json in this folder.
No external action taken. AI declared.
