# Scottish Book, three pillars lane

## Accounting and declaration

Solved by this lab: 0. Claims made by this lab: 0. Money spent or earned: $0.
AI help is declared: this report and the accompanying code were prepared with
AI assistance, then checked by running the code and by reading the sources
listed at the end. No posting, submission, spend, or outreach was done.
This is a local, public, $0 study note. It does not solve any Scottish Book
problem.

Headline status, checked 29 December 2026: Problem 153 is solved, negatively,
by Per Enflo, with the live goose presented in 1972 and the paper published
in 1973. The book as a whole has no single authoritative count of remaining
open problems in the sources checked. A 2026 counterexample claim for
Problem 155 is a preprint claim and is treated below as provisional until
refereed and independently accepted.

## History, exact as the sources allow

The Scottish Book was the notebook of the Lwow School of Mathematics, kept
at the Scottish Cafe in Lwow, then in Poland, now Lviv in Ukraine. The
usual story is that problems were first written on the marble tabletops and
wiped away, so a large notebook was kept by the headwaiter and brought to
the table on request. Who first suggested the notebook is disputed in the
sources: Ulam recalled that Stefan Banach suggested keeping track of the
problems, while other accounts say Banach's wife Lucja most likely proposed
it and provided the notebook. This report does not settle that dispute.

Problem 1, by Banach, is dated 17 July 1935. The last dated entry is
31 May 1941, item 193, by Hugo Steinhaus, on the distribution of the number
of matches in a box. The German occupation that summer ended the entries.
The usual count is 193 problems, but the count is soft: the Banach family
manuscript has 193 with the last unnumbered, an Alexiewicz family typescript
has 155, and the English typescript translated by Stanislaw Ulam and held in
Wroclaw has 193. Multi part problems can also be counted in more than one
way. Regular names include Banach, Steinhaus, Stanislaw Mazur, Ulam, Juliusz
Schauder, and Stefan Kaczmarz, with visitors and refugees adding problems
later, including John von Neumann.

Prizes were mostly food and drink, which was not trivial in the Depression
and on the eve of war. Recorded prizes include a cup of coffee, one small
beer, two small beers, five small beers, a bottle of wine, a flask of
brandy, a dinner, a fondue in Geneva for Problem 151, one kilo of bacon,
and von Neumann's bottle of whiskey of measure greater than 0, a measure
theory joke. Problem 152, by Steinhaus, entered 6 November 1936, offered
100 grammes of caviar for computing a frequency, a small beer for proving
the frequency exists, and a demitasse, a small coffee, for a counterexample.
That tiered prize is itself a lesson: a counterexample was priced as a real
answer, not as a failure.

## Problem 153 and the goose

Problem 153 was entered by Mazur on 6 November 1936, the same day as
Problem 152, with the prize line, a live goose. In plain form it asks:
given a continuous function f(x, y) on the unit square and epsilon greater
than 0, do there exist numbers a_k, b_k, c_k such that the sum over k of
c_k f(a_k, y) f(x, b_k) approximates f(x, y) within epsilon everywhere on
the square? A remark in the book says the answer is yes if f has a
continuous first derivative in x or in y. The open question was whether
continuity alone is enough.

Precision matters here. Problem 153 as written is a function approximation
question. It is not, word for word, the question whether every separable
Banach space has a Schauder basis. A Schauder basis is a sequence of vectors
such that every vector in the space has a unique expansion as a convergent
infinite series in that fixed order. Banach had asked in his 1932 book
whether every separable Banach space has one. Grothendieck's work in the
1950s showed Mazur's problem to be equivalent to the approximation problem.
A Banach space has the approximation property if the identity operator can
be approximated, uniformly on compact sets, by finite rank operators. A
space with a Schauder basis has the approximation property, because its
partial sum projections are finite rank and uniformly bounded. So a
separable space without the approximation property has no Schauder basis,
and also answers Mazur's question negatively.

## How it was cracked

Per Enflo constructed a separable reflexive Banach space without the
approximation property, hence without a Schauder basis. The paper is
"A counterexample to the approximation problem in Banach spaces",
Acta Mathematica, volume 130, 1973, pages 309 to 317. The answer to
Problem 153 is therefore no. Mazur presented Enflo with the live goose in
Warsaw in 1972, in a ceremony reported as broadcast throughout Poland,
36 years after the problem was entered.

The shape of the solution is the point for this lab. Nobody proved the
positive statement harder. The winning move was to build one space where
the hoped for approximation cannot happen. A universal claim, every
continuous function, every separable space, dies by a single verified
counterexample. But the counterexample was not small or casual: it needed
a new construction in Banach space theory, and it settled three linked
questions at once, Mazur's problem, Banach's basis problem, and
Grothendieck's approximation problem.

## Current status of the remaining problems, 2026

There is no complete, current, authoritative ledger in the sources checked.
Mauldin's edited volume, second edition 2015, is the reference text for
English statements and commentary. Domoradzki, Stawiska, and Zarichnyi,
"90+ years of the Scottish Book", arXiv:2603.27867, dated 24 August 2026,
reviews progress in the decade since Mauldin, but gives no count of problems
that remain open, and the review literature checked here knows of no other
published complete count. Older summaries say roughly a quarter to a third
remained unsolved at their dates. Those fractions should not be quoted as a
2026 count, because the denominator itself depends on how multi part
problems are counted and which version of the book is used.

Examples of the range of status in 2026:

1. Problem 107, by Sternbach, on fixed points for maps of a bounded
   continuum that does not separate the plane, is described in the 2026
   survey as remaining open.
2. Problem 54, by Schauder, on an infinite dimensional Brouwer fixed point
   theorem, has a claimed affirmative solution by Robert Cauty from 2001
   and later work, but the 2026 survey judges that it cannot be assumed
   that Cauty's proof is accepted by the entire mathematical community.
   Claimed is not the same as settled.
3. Problem 192, by Knaster and Szpilrajn, May 1941, on the Suslin and
   Knaster properties, has partial work recorded, not a full settlement in
   the sources checked.
4. Problem 155, by Mazur and Sternbach, asks whether a bijection between
   Banach spaces that is isometric on a neighbourhood of every point must
   be a global isometry. Mori proved a separable domain case in 2023, with
   the nonseparable case then open. On 30 August 2026 Yoshito Ishiki posted
   "A counterexample to Scottish Book Problem 155", arXiv:2609.29665,
   constructing real Banach spaces X and Y and a bijection preserving all
   pairwise distances on every closed ball of radius 1/4 but not a global
   isometry. The manuscript declares AI assistance, including that OpenAI
   Codex suggested the counterexample construction, with the author taking
   responsibility. A Lean formalisation project for a selected statement
   also exists. In the review checked here, no report had appeared that
   other mathematicians have accepted it as a solution. Status for this
   lab: provisional preprint claim, not counted as solved, until refereed
   and independently checked. That is the correct default for any recent
   claim, AI assisted or not.

Successor books exist, the New Scottish Book in Wroclaw after the war and
the Lviv Scottish Book from 2014, but they are different collections and
their problems are not counted here.

## Lesson for the lab, counterexample search

1. Price the counterexample. Steinhaus priced computation, existence, and
   counterexample separately in Problem 152. For every lab question, write
   down in advance what a counterexample would have to look like, and treat
   finding one as a full answer.
2. Find the equivalent form. Problem 153 became solvable when it was seen
   as the approximation problem. Before searching, restate the question in
   operator, projection, or finite section language, where a failure has a
   measurable size.
3. Track the uniform constant. A Schauder basis needs partial sum
   projections bounded by one constant for all lengths. In finite searches,
   the analogue is: does the constant stay bounded as size grows, or does
   it grow like n or sqrt(n)? Growth in truncations is a warning sign and
   a guide to where a counterexample might live. It is not a proof.
4. Change the norm and the boundary. The toy below shows the same basis
   shape can have constant 1 in one norm and n in another, and that two
   natural truncations differ. A search that only tests one norm, one
   order, or one boundary convention can miss the failure.
5. Keep status discipline. Enflo's goose came after a construction the
   community could check. Cauty's Problem 54 claim and Ishiki's Problem 155
   preprint show the other states: claimed, formalised in part, accepted.
   The lab counts only the last state as solved.

## Computation, finite basis toy

Code: analysis.py. Output: results.json. Seed 20261229. Run with
python3 analysis.py. It rewrites results.json and prints headline numbers.

Setup. In R^n with an l_p norm, p in {1, 2, inf}, a basis is the columns of
an invertible matrix B. The k-th partial sum projection is
P_k = B D_k B^{-1}, where D_k has k ones then zeros on the diagonal. The
finite basis constant is K = max over k of the operator norm of P_k. This
mirrors the Schauder definition, where the supremum over all k must be
finite. Operator norms used: p = 1, maximum absolute column sum; p = inf,
maximum absolute row sum; p = 2, largest singular value.

Bases tested, n in {2, 4, 8, 16, 32, 64, 128}:

- Standard basis, B = identity.
- Summing lower, column i is e_1 + ... + e_i, lower triangular ones.
- Summing upper, column i is e_i + ... + e_n, upper triangular ones. Its
  coefficients a_i = x_i - x_{i+1}, with x_{n+1} = 0, match the infinite
  summing basis coefficient formula at the boundary.
- Geometric, column i is e_i + 0.5 e_{i+1}, last column e_n.
- Random Gaussian basis matrices, 200 trials each for n in {2, 4, 8, 16, 32}.

Exact formulas, derived from explicit projections and asserted in code:

- Standard: K = 1 for all p and all n.
- Summing lower: P_k x = (x_1, ..., x_k, x_k, ..., x_k). Hence
  K_1 = n, K_2 = sqrt(n), K_inf = 1. For p = 2,
  ||P_k x||^2 = sum_{i<k} x_i^2 + (n - k + 1) x_k^2, at most
  (n - k + 1) ||x||^2, with equality at x = e_k, worst at k = 1.
- Summing upper: for k < n, P_k x has entries x_i - x_{k+1} for i <= k and
  0 after. Hence K_1 = max(1, n - 1) and K_inf = 2 for n >= 2. For p = 2,
  the nonzero block M = [I_k, -1] satisfies M M^T = I + J_k, with
  eigenvalues 1 and k + 1, so ||P_k||_2 = sqrt(k + 1), worst at k = n - 1,
  giving K_2 = sqrt(n).

Headline numbers at n = 128, from results.json:

| basis | K_1 | K_2 | K_inf | condition number, p = 2 |
|---|---|---|---|---|
| standard | 1 | 1 | 1 | 1 |
| summing lower | 128 | 11.313708498984761 | 1 | 163.60007615775 |
| summing upper | 127 | 11.313708498984761 | 2 | 163.60007615775 |
| geometric r = 0.5 | 1.5 | 1.1547005383792517 | 1 | 2.9980509989496786 |

Random Gaussian bases, median over 200 trials, with maximum K_2:

| n | median condition number | median K_1 | median K_2 | median K_inf | max K_2 |
|---|---|---|---|---|---|
| 2 | 4.1725037138335175 | 1.680117677070519 | 1.3535722306016549 | 1.5550935251825475 | 682.2897721995819 |
| 4 | 9.128139089687473 | 4.361125557834579 | 3.2459260895202027 | 4.404398745700314 | 356.5845646709708 |
| 8 | 23.930406908759046 | 11.774560194925854 | 7.341604183116431 | 12.18708003836124 | 2847.6249141064363 |
| 16 | 45.51327816116837 | 24.833983068341904 | 14.03075166661338 | 26.156641085506582 | 3189.489036826521 |
| 32 | 111.16007714381536 | 62.59317069033758 | 32.43120246624011 | 69.91153885285463 | 1527.475006986433 |

Reading: a random basis is typically a bad basis in this ordered sense, and
its finite basis constant grows with n in these samples, roughly like n for
the median K_2 at n = 32. That is an observed sample pattern, not a theorem.
Condition number and basis constant are different quantities: at n = 128 the
summing bases have condition number about 163.6 while K_inf is 1 or 2, so a
large condition number alone does not mean partial sums blow up in every
norm, and a small K in one norm does not transfer to another norm.

Independent recounts in code, all asserted with tolerance 1e-8:

1. Projection identities: P_k^2 = P_k, P_n = identity, P_k b_i = b_i for
   i <= k and 0 for i > k, and reconstruction of a test vector from its
   coefficients. Worst idempotence error observed in the checked cases was
   about 5.7e-11, in a random n = 8 case.
2. Norm recount by a second method: p = 1 by enumerating coordinate
   vectors, p = inf by enumerating all sign vectors for n <= 8 and by
   entry by entry row sums above that, p = 2 from eigenvalues of P^T P
   instead of singular values. Worst recount difference observed was about
   3.4e-13.
3. Closed forms above asserted for every tested n, not just printed.

## Toy limits, plainly

Every space here is finite dimensional. In finite dimensions every basis
works, every projection is bounded, and there is no approximation problem.
The toy cannot prove or disprove anything about infinite dimensional
Schauder bases, the approximation property, or Problem 153, which is in any
case already solved. Truncation is ambiguous: summing lower and summing
upper are two different finite analogues, they differ at the boundary, and
neither is the infinite summing basis of c_0, whose basis constant is 2.
Growth of a finite constant with n is a heuristic signal for where uniform
boundedness would fail if the pattern continued, nothing more. Random
Gaussian results are sample medians for one seed, not distribution theory.

## Checkable dent

The dent is small, exact, and checkable in minutes. Two natural finite
truncations of the summing shape have the same K_2 = sqrt(n) and the same
condition number, but K_inf = 1 for the lower truncation and K_inf = 2 for
the upper truncation, and K_1 = n versus n - 1. Anyone can verify this from
the two explicit projection formulas above, or by running analysis.py and
reading results.json. The lab rule that follows is concrete: in any future
counterexample search involving bases, series, or approximation, record the
norm, the order, and the boundary convention next to every constant, and
report how the constant grows with truncation size. A constant quoted
without those three items is not yet a checkable claim.

## Sources

Checked live on 29 December 2026. URLs copied from search results.

- Scottish Book overview, 193 problems, goose, dates:
  https://en.wikipedia.org/wiki/Scottish_Book
- Mazur biography, Problem 153 entered 6 November 1936, goose in 1972:
  https://mathshistory.st-andrews.ac.uk/Biographies/Mazur/
- Enflo, basis problem, approximation problem, Acta Mathematica 1973:
  https://en.wikipedia.org/wiki/Per_Enflo
- 2026 survey, Domoradzki, Stawiska, Zarichnyi, arXiv:2603.27867:
  https://arxiv.org/html/2603.27867
- Notebooks review, remaining problems, Problem 155 claim status, prizes:
  https://secsig.org/research-library/mathematics/scottish-book-kourovka/
- Ishiki preprint, Problem 155, arXiv:2609.29665, provisional:
  https://arxiv.org/abs/2609.29665v1
- Schauder basis definition, uniformly bounded projections:
  https://en.wikipedia.org/wiki/Schauder_basis
- Prize list, beers, wine, bacon, fondue, whiskey of measure greater than 0:
  http://kielich.amu.edu.pl/Stefan_Banach/e-scottish-book.html

Final accounting: solved 0, claims 0, $0.
