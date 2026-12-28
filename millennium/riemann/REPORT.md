# Great Mysteries Lab, Millennium Prize lane, Riemann hypothesis

Date: 29 December 2026. Owner: Haseem Ajaz. Local public work only, cost 0 dollars.
Accounting: solved 0, claims 0. AI help declared: this report and code were prepared with AI assistance.
No posting and no submission were made.

Headline rule used here: never call this solved without Clay plus peer review plus the 2 year waiting rule.
Treat any 2026 AI assisted solved headline as provisional until peer review and Clay verification.

## 1. Official Clay status and 2026 AI assisted claims

### Official status, checked 29 December 2026

Clay Mathematics Institute lists the Riemann hypothesis as Active, not Solved.
Only the Poincare conjecture is in the Solved group.
Clay awarded nothing for the 2026 claims.
In its 23 December 2026 update Clay called the 20 November announcement a moment of enormous historic significance, said the journey to rigorous human understanding will be arduous, and kept its principles: correctness and broad acceptance that comes from understanding.
Clay rules, revised 26 September 2018, require publication in a qualifying refereed outlet, at least 2 years since that publication, and general acceptance in the global mathematics community, at Clay discretion.
The 2 year clock has not started for a qualifying publication, so no award is possible before late 2028 at the earliest, and later if publication is later.

Sources:
- Cairn Commons, status of all seven, 25 December 2026: https://cairn-commons.com/guides/millennium-prize-problems-status-2026
- Pebblous summary of Clay stance, December 2026: https://blog.pebblous.ai/blog/clay-mathematics-institute-millennium-prize-ai-proofs-active/en/
- Post-Cutoff, Clay update 23 December 2026, verified 26 December 2026: https://postcutoff.com/e/2026-12-23-clay-institute-update-riemann-birch-swinnerton-dyer-human-understanding/
- Math Observer, Clay lists Riemann as Active, November 2026: https://math.observer/breakthroughs/cmi-lists-riemann-hypothesis-active-2026/
- Wikipedia summary, updated December 2026: https://en.wikipedia.org/wiki/Millennium_Prize_Problems

### Claim A, Alpoge with Claude, 20 November 2026

Who: Levent Alpoge, mathematician at Anthropic, working with Claude.
What claimed: a Lean formal proof of the Riemann hypothesis and of the generalized Riemann hypothesis for Dirichlet L functions.
First release was reported as about 17.4 million lines of Lean in 14 files with a 4 page note.
A shorter version followed on 25 November 2026, reported in different summaries as about 76,000 lines, 112,827 lines, or about 300,000 lines depending on what is counted. That counting difference itself needs care.
Verification status: on 21 November 2026 the Lean Focused Research Organization and the Mathlib Initiative jointly certified that both the statement and the proof are correct.
Andrew Sutherland at MIT independently compiled and rechecked it with the Lean kernel, with only the three standard axioms, and said the chance that anything is fishy is approximately zero.
A comparator run was reported complete, checking that symbols were not redefined and that independent kernels accept it.
Expert reaction: machine checking is widely accepted as very strong, but no mathematician has yet read and understood the full argument, written accounts are partial or unreviewed, and a Polymath effort is trying to make a readable proof.
Some voices object that no human can yet take responsibility for the argument.
Status in this lane: provisional, machine verified claim, not refereed, not Clay solved.

Sources:
- Scientific American, 20 to 21 November 2026: https://www.scientificamerican.com/article/the-ai-riemann-hypothesis-proof-is-almost-certainly-true-independent-mathematicians-attest/
- AcadLink summary, 23 December 2026 state: https://acadlink.com/blog/riemann-hypothesis-solved-ai-proof-explained
- Primal summary, late December 2026: https://tsunami-dev.primal.net/news/ai-generated-riemann-hypothesis-proof-survives-all-scrutiny-3020998

### Claim B, OpenAI extended Riemann hypothesis, 12 December 2026

Who: OpenAI, unnamed internal model.
What claimed: a 145 page manuscript, The extended Riemann hypothesis for Dedekind zeta functions, claiming every zero of the Dedekind zeta function of every number field in the strip 0 less than Re s less than 1 lies on Re s equals 1/2.
The rational case is the classical Riemann hypothesis.
It also claims related Hecke and Artin L function statements, without excluding poles on the line for Artin.
Verification status: Andrew Sutherland reported on 12 December 2026 that the Lean proof passes all his checks, 1,081 modules and 199,784 lines on top of Mathlib, sandboxed build, only propext, Classical.choice and Quot.sound, leanchecker and lean4lean replays accept, comparator challenges pass.
Michael Rubinstein also reran checks with the same result.
Caveat stated by Sutherland: checks validate the Lean challenge statements, whether they say what the paper claims is a separate question.
Expert reaction: no peer review and no independent expert assessment of the manuscript argument yet.
Status in this lane: provisional, second machine checked claim, not refereed, not Clay solved.

Sources:
- Math Observer, 12 December 2026 claim: https://math.observer/breakthroughs/openai-extended-riemann-hypothesis-claim-2026/
- Neural Brew, 13 December 2026: https://neuralbrew.ai/en/articles/2026/12/openai-extended-riemann-hypothesis-lean-proof-independent-checks/
- TSN summary of Sutherland checks, 12 December 2026: https://tsnmedia.org/sutherland-openai-lean-checks/

### Earlier 2026 partial result, proportion jump in August 2026

On 10 to 13 August 2026 a Claude produced result, communicated by Levent Alpoge and Ralph Furman as arXiv:2608.13637, claimed at least two thirds, and with an optimised window 67.25 percent, of nontrivial zeros are simple and on the critical line, and at least 83.625 percent are distinct.
Previous unconditional record was 5/12, about 41.67 percent, by Pratt, Robles, Zaharescu and Zeindler in 2020.
A later simpler proof by Youness Lamzouri, dated 9 September 2026, supports the same constants.
This is a proportion result only. It does not prove all zeros are on the line, and it cannot detect a sparse set of off line zeros.
Treat the exact refereeing status as still to confirm before citing it as settled literature.

Sources:
- arXiv:2608.13637, submitted 13 August 2026, revised 19 August 2026: https://arxiv.org/abs/2608.13637
- Claude manuscript PDF, 11 August 2026: https://assets.claude.com/95c246936988e43127bc6b2ceb7077c1dad2d68e.pdf
- Lamzouri simpler proof PDF, 9 September 2026: https://arxiv.org/pdf/2609.02882.pdf

## 2. Plain English statement

Prime numbers are the atoms of multiplication.
Counting primes up to x is easy to do for one x, hard to predict exactly for all x.
Riemann built a function, zeta of s, from the primes.
For Re s greater than 1, zeta(s) equals the sum over n of n to the power minus s, and also equals a product over primes.
That formula extends to almost the whole complex plane, with one pole at s equals 1.
The extended function has easy zeros at s equals minus 2, minus 4, minus 6, and so on. Those are the trivial zeros.
All other zeros are nontrivial and lie in the critical strip, 0 less than Re s less than 1.

Exact statement: every nontrivial zero of the Riemann zeta function has real part 1/2.
In symbols, if zeta(rho) equals 0 and rho is not a trivial zero, then Re(rho) equals 1/2.
The line Re s equals 1/2 is the critical line.

Why it matters: zeros control the error in prime counting.
If all zeros sit on the middle line, the error in the prime number theorem is about square root of x times log x, the smallest scale one can reasonably expect.
One zero off the line would create a larger wave in the prime count at some huge scale.

## 3. Known partial results, before the 2026 claims

- No zeros with Re s at least 1. Hadamard and de la Vallee Poussin, 1896. This is equivalent in strength to the prime number theorem.
- Zero free region near Re s equals 1, best classical form essentially Vinogradov and Korobov. It pinches shut as height grows. It is far from the critical line.
- Infinitely many zeros on the line. Hardy, 1914.
- Positive proportion on the line. Selberg, 1942.
- More than one third on the line. Levinson, 1974.
- More than two fifths, about 40.77 percent, simple and on the line. Conrey, 1989.
- More than 5/12, about 41.67 percent. Pratt, Robles, Zaharescu and Zeindler, 2020, the standing published record before August 2026.
- August 2026 claim, 67.25 percent simple and on the line, see section 1.
- Zero density estimates bound how many zeros can lie far from the line. Guth and Maynard, 2024, improved the exponent near sigma equals 3/4 to N(sigma, T) at most T to the power 30(1 minus sigma)/13 plus o(1), for 3/4 at most sigma at most 1.
- de Bruijn Newman constant Lambda is at most 0.2, by Polymath15 and Platt and Trudgian. Riemann hypothesis is equivalent to Lambda at most 0. So this is close in one sense and still not the result.
- Computation: Platt and Trudgian, 2021, rigorously verified with interval arithmetic that every nontrivial zero with height 0 less than gamma at most 3 times 10 to the 12 has real part 1/2. That is 12,363,153,437,138 zeros, all simple and on the line.
- Gourdon in 2004 checked the first 10 to the 13 zeros to a lower standard of rigour, and Odlyzko computed zeros in windows near the 10 to the 22nd zero. No counterexample has ever been found.
- Finite checking can never prove the infinite statement.

Sources for this section:
- MathLumen structural summary: https://www.mathlumen.com/articles/riemann-hypothesis-what-is-proven-and-why-its-hard
- Math and Cobb explorer: https://mathandcobb.org/riemann-hypothesis-explorer/
- Basecamp Lens evidence page: https://learn.basecamplens.com/riemann-hypothesis/09-evidence

## 4. Why it is hard, and barriers

- Symmetry is not enough. The functional equation reflects zeros across the critical line, and conjugation reflects across the real axis. That forces zeros to come in symmetric sets. It does not force them onto the line.
- Transform methods have a ceiling. Mellin transforms, contour integration and the explicit formula are powerful, and each known version stops strictly below the full hypothesis. Zero free regions pinch, density bounds allow some off line zeros, proportion methods reach a fraction, not all.
- Mollifier methods, Levinson and Conrey style, detect zeros on the line by amplifying zeta near the line. Pushing the proportion to 100 percent by that route alone has resisted decades of work.
- Hilbert Polya idea: find a self adjoint operator whose eigenvalues are the zero heights. Then reality of eigenvalues would put zeros on the line. No such operator with the right arithmetic has been constructed. Random matrix theory predicts the spacing statistics of zeros match eigenvalues of random unitary matrices, Montgomery pair correlation and Odlyzko numerics. That is strong evidence, not a proof, and it does not name the operator.
- Weil positivity and explicit formula approaches turn the hypothesis into a positivity statement. Proving that positivity in full is the whole difficulty.
- Function field analogue is proved, Deligne and Weil, using geometry of curves over finite fields. No equally strong geometry is known for the integers. Reports on the November 2026 proof mention Deligne type input, and also say that part may not be logically necessary in the code. That needs human reading to settle.
- Numerical evidence is overwhelming and logically weak. Trillions of zeros on the line do not rule out a first off line zero higher up.
- A proof must control all heights at once. Any method that loses a factor as height grows will fall short.

## 5. Checkable dent computed now, cost 0 dollars

Code: riemann_dent.py. Output: results.json. Deterministic Python, mpmath 1.2.1, dps 15.
Method: Riemann Siegel Hardy Z sign scan with step 0.05 to height T equals 200.
Hardy Z(t) is real, and Z(t) equals 0 exactly when zeta(1/2 plus i t) equals 0.
Each sign change brackets a zero on the critical line.
Brackets at or below 100 were refined by 40 bisection steps using mpmath siegelz.
Higher brackets were refined by bisection on the Riemann Siegel approximation, so their residuals are larger and are reported honestly.
Prime counting used a sieve to 1,000,000 and the offset logarithmic integral Li(x).
Explicit formula partial sums used psi(x) approx x minus sum over conjugate zero pairs of x to rho over rho, minus log 2 pi.

Headline numbers:
- Zeros found to height 200: 79.
- Counts match known N(T): N(50) equals 10, N(100) equals 29, N(150) equals 52, N(200) equals 79.
- Riemann von Mangoldt main term at those heights: 9.423, 29.002, 52.746, 79.193. Close to the true counts, with the expected fluctuation.
- First zero height: 14.1347251417347. First 10 heights are in results.json.
- Cross check against mpmath zetazero for the first 10: maximum error 2.13 times 10 to the minus 14.
- Maximum absolute zeta at the first 29 refined zeros: 5.87 times 10 to the minus 14.
- Maximum absolute zeta over all 79 found zeros: 0.00292, driven by the Riemann Siegel approximation above height 100. This is a method limit, not a counterexample.
- pi(1,000,000) equals 78,498. Li(1,000,000) equals 78,626.504. Difference 128.504, relative error 0.164 percent.
- pi table: at x equals 100, 1,000, 10,000, 100,000, 1,000,000, Li minus pi equals 4.081, 8.564, 16.092, 36.764, 128.504.
- Ratio of absolute Li minus pi to square root x log x falls from 0.0886 at x equals 100 to 0.00930 at x equals 1,000,000, consistent with the square root scale, not a proof of it.
- Explicit formula psi check: psi(100) exact 94.045, partial sum with 79 zero pairs 94.012, error minus 0.033. psi(1,000) exact 996.681, 79 pair sum 993.657, error minus 3.024. psi(10,000) exact 10,013.397, 79 pair sum 10,019.333, error 5.936.
- Truncation error does not shrink monotonically at fixed x as more zeros are added in this small range. That is expected, the explicit formula is conditionally convergent and needs smoothing or many more zeros.

Exact checks passed:
- Every reported zero came from a sign change bracket of width 0.05.
- Counts at 50, 100, 150 and 200 match known values exactly.
- First 10 heights match mpmath zetazero to 2.13 times 10 to the minus 14.
- Sieve prime counts match standard values, for example pi(1,000,000) equals 78,498.

What this dent does not do: it does not prove there is no off line zero, even below height 200, because a sign scan on the line alone cannot exclude off line zeros. Count agreement is the extra evidence at these heights, and Platt and Trudgian already did this rigorously to height 3 times 10 to the 12.

Run it again with: python3 riemann_dent.py

## 6. Lean formalisation target

Mathlib status, from Loeffler and Stoll, Formalizing zeta and L functions in Lean, Annals of Formalized Mathematics 2025, arXiv:2503.00959:
- riemannZeta is defined in Mathlib.
- riemannZeta_two, zeta(2) equals pi squared over 6.
- Euler product formula.
- Functional equation, riemannZeta_one_sub.
- Nonvanishing for Re s at least 1, riemannZeta_ne_zero_of_one_le_re.
- RiemannHypothesis is a formal statement, a Prop, not a theorem in Mathlib itself: for all complex s, if riemannZeta s equals 0, and s is not minus 2(n plus 1) for any natural n, and s is not 1, then s.re equals 1/2.
- Dirichlet L functions and Dirichlet theorem on primes in arithmetic progressions are also formalised.

Source: https://arxiv.org/pdf/2503.00959

Realistic dent for this lane, given the 2026 claims:
1. Statement fidelity audit. Write a one page checklist mapping each clause of Mathlib RiemannHypothesis to the classical statement, including the junk value at s equals 1 and the trivial zero exclusion. This is the part kernel checking cannot judge.
2. Independent comparator audit plan. Record exact Lean and Mathlib versions, axiom list, and kernel replays needed to reproduce Sutherland style checks, without claiming we ran them.
3. Small formal target. Formalise in Lean, or prepare a precise statement for, a Hardy Z sign change giving the first zero in the interval 14.1 to 14.15, with interval bounds. That is a real, finishable formal dent.
4. Lemma map extraction. Turn any public human readable account of the November or December proof into a dependency list of named lemmas, marking each as understood, checked by kernel only, or not yet read.
Do not attempt to reprove the hypothesis in Lean from scratch in this lane. That work is claimed done by others and now needs audit and understanding, not duplication.

## 7. Falsifier and next criterion

Falsifier: one verified nontrivial zero with real part not equal to 1/2.
Concretely, a rigorously enclosed zero rho with Re rho bounded away from 1/2, checked by interval arithmetic and independent recomputation, would disprove the hypothesis and would also refute both 2026 claims.
No such zero is known.

Next criterion for this lane, in order:
1. A refereed publication of a human readable proof, or a refereed account certifying the formal proof and its statement fidelity.
2. General acceptance reported by independent experts who have read the argument, not only compiled it.
3. Clay moving the problem from Active to Solved after the 2 year rule.
Until all three hold, accounting stays solved 0, claims 0 in this lane, and the correct label is provisional machine verified claim.

Next local step, cost 0: build the statement fidelity checklist in section 6, item 1, and the first zero interval target, item 3, as separate files. No posting without exact approval.
