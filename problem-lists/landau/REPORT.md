# Landau problems: catalogue and one exact count

AI declared: this report and code were produced with AI assistance for Great Mysteries Lab.
Date checked: 29 Dec 2026.
Scope: local files only. No posting, submission, entry, signup, spend, or outreach.
Accounting: solved 0, claims 0, cost 0 dollars.

## Headline

Landau listed four prime problems at the 1912 International Congress of
Mathematicians and called them unattackable at the present state of science.
Status count on 29 Dec 2026: total 4, open 4, solved 0, with partial results
for all 4. No current prize was found for any of the four.

Exact small computation: for 1 <= n <= 100000 inclusive, exactly 6656 values
of n make n^2+1 prime. Two independent primality methods agreed on every n.
The Bateman-Horn heuristic predicts 6609.15, so observed divided by predicted
is 1.0071. This finite count does not prove infinitely many such primes.

## Catalogue

| ID | Problem | Statement | Status | Best known result | Prize |
|---|---|---|---|---|---|
| L1 | Goldbach conjecture | Every even integer greater than 2 is the sum of two primes | Open | Verified to 4 x 10^18 by Oliveira e Silva, Herzog and Pardi, published 2014. Chen (1973): every sufficiently large even number is a prime plus a number with at most two prime factors. The weak ternary form, every odd number greater than 5 is a sum of three primes, was proved by Helfgott in 2013, but that does not settle the binary form. | No current prize found. Faber and Faber offered 1 million dollars from 20 Mar 2000 to 20 Mar 2002; it expired unclaimed. |
| L2 | Twin prime conjecture | Infinitely many primes p such that p+2 is prime | Open | Zhang (2013) proved infinitely many prime pairs with gap below 70,000,000. Maynard (2013) gave 600. Polymath8b (2014) reached gap at most 246 infinitely often, the last widely accepted published bound in sources checked. Smaller 2026 preprint claims were reported as not refereed or not completely independently verified, so they are not counted here. Gap 2 remains unproved. | No current prize found. |
| L3 | Legendre conjecture | For every positive integer n, a prime lies between n^2 and (n+1)^2 | Open | Baker, Harman and Pintz (2001): for large x, an interval of length x^0.525 near x contains a prime. The exponent 0.525 is still above the square root scale Legendre needs. A maximal prime gaps table is cited as showing the conjecture holds to at least n^2 = 2 x 10^19. Almost-prime versions exist, but an almost-prime is not a prime. | No current prize found. It is not a Millennium Prize Problem. |
| L4 | Primes of form n^2+1 | Infinitely many primes p such that p-1 is a perfect square | Open | Iwaniec (1978): infinitely many n with n^2+1 having at most two prime factors. Friedlander and Iwaniec (1998): infinitely many primes of form x^2+y^4, which does not cover y=1. Later work gives a largest prime factor of n^2+1 at least n^1.312 infinitely often; exponent 2 would give the conjecture. No single-variable polynomial of degree at least 2 is proved to give infinitely many primes. | No current prize found. |

Original order note: sources differ in listing order. Landau's 1912 order is
reported as n^2+1 primes, Goldbach, twin primes, then Legendre. The table
above uses the common modern order and keeps stable IDs L1 to L4 for this lab.

## Sources checked live on 29 Dec 2026

- Landau's problems, Wikipedia, stating as of 2026 all four are unresolved:
  https://en.wikipedia.org/wiki/Landau%27s_problems
- Landau's four problems survey, current to 26 Nov 2026, all four open on that
  date, published twin gap bound 246, interval exponent 0.525:
  https://secsig.org/research-library/mathematics/landaus-problems/
- Goldbach status page, status as of July 2026, verified to 4 x 10^18, Chen
  type result strongest unconditional partial result:
  https://goldbach.zheleznov.com/research/problem/
- Twin prime review, Zhang 2013, Maynard 600, Polymath8b 246 in 2014, and
  2026 preprints below 246 not refereed at review:
  https://math.observer/problems/twin-prime-conjecture/
- Legendre conjecture, Wikipedia, last updated 15 days before check in search
  result, Baker Harman Pintz interval and maximal gaps check:
  https://en.wikipedia.org/wiki/Legendre%27s_conjecture
- Primes of form n^2+1, research frontier as of 2026, Iwaniec 1978 and
  Friedlander and Iwaniec 1998:
  https://math.maclabs.studio/en/problems/landau-n-squared-plus-one
- Weak Goldbach, Helfgott first proof 2013:
  https://en.wikipedia.org/wiki/Goldbach%27s_weak_conjecture
- Goldbach prize history, Faber and Faber 2000 to 2002 unclaimed:
  https://mathworld.wolfram.com/GoldbachConjecture.html
- Bateman-Horn heuristic for t^2+1, constant factor 0.68640 times Li(N) in
  one normalisation, equal to 1.3728 times the integral used here:
  https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/1807/1807.08899v2.pdf

Unrefereed 2026 proof or bound claims found in search were not treated as
resolutions. Only a refereed proof, a verified counterexample, or a widely
accepted published theorem would change a status in this catalogue.

## Exact computation

Code: count_n2_plus_1.py
Output: results.json
Range: n = 1 to 100000 inclusive, exact and stated in advance in the code.

Method A: deterministic Miller-Rabin for integers below 2^64.
Method B: trial division by every sieve prime up to sqrt(n^2+1).
The two n lists were identical. Their SHA-256 hash, over the comma joined
decimal n list, is
c0446111d0e2a0027bcec5f0dd006eeda7dd33eb6b1b91c343bd2efa91bf2694.

Result: count 6656. First n values: 1, 2, 4, 6, 10, 14, 16, 20, 24, 26.
Last n values: 99960, 99976, 99984, 99994, 99996.
Largest prime found in range: 99996^2+1 = 9999200017.
Counts per block of 10000 n: 841, 718, 709, 684, 661, 639, 636, 625, 571, 572.
These sum to 6656.

Heuristic comparison: Bateman-Horn predicts
C x integral from 2 to 100000 of dt / log(t^2+1), with
C = 1.372813462818. Prediction 6609.1459. Observed minus predicted is
+46.8541. Observed divided by predicted is 1.007089. The excess is about
0.71 percent, well within the slow convergence expected for this heuristic.
It is evidence of consistency, not a proof and not a new result.

Sanity cross-check from sources: one checked source reported 6656 values of
n <= 10^5 giving a prime, matching this count exactly, and another reported
841 for n below 10^4, matching the first block here.

## Checkable dents, ranked, all 0 dollars

1. Extend the n^2+1 count to n <= 1000000 with the same two methods and a
   published hash in results.json. Checkable by rerun. Tests heuristic drift.
2. Count Iwaniec P2 values in the same range: n <= 100000 where n^2+1 has at
   most two prime factors, by exact factorisation. Compare P2 count with the
   prime count 6656. This measures how far the proved almost-prime world is
   from the prime world in a finite range.
3. Legendre minimum: sieve to (20000+1)^2 and report the minimum prime count
   between consecutive squares for n <= 20000, with the n attaining it.
   A zero would be a counterexample; none is expected.
4. Goldbach comet minimum: for even numbers up to 10^7, report the minimum
   number of Goldbach partitions beyond small cases and compare counts with
   the Hardy-Littlewood prediction. A zero would be a counterexample.
5. Twin prime count pi_2(10^8) by sieve, compared with the Hardy-Littlewood
   prediction using the twin prime constant. Finite consistency check only.
6. Bounded gap histogram: prime gaps up to 10^8, counts for each even gap
   up to 246. Shows which small gaps occur in range; it cannot prove any
   gap recurs infinitely often.

None of these dents can solve an infinitude problem. Items 3 and 4 could in
principle falsify their conjectures by counterexample. Items 1, 2, 5 and 6
can only test heuristics and code.

## Falsifier

For the computation: an independent rerun that finds any n in 1..100000 with
n^2+1 prime missing from the hashed list, or any listed n with n^2+1
composite, or a different count from 6656, falsifies the headline number.
For the catalogue: a refereed proof or verified counterexample for any of
L1 to L4 falsifies its open status. A finite search with no counterexample
does not falsify or prove any of the four.

## Next criterion

Next step is dent 2, the P2 count on the identical range, only after a clean
rerun of count_n2_plus_1.py reproduces count 6656 and the hash above. Success
criterion: P2 count computed by exact factorisation, cross-checked by a
second factorisation method, with prime count 6656 recovered as the subset
with exactly one prime factor. If the rerun hash differs, stop and fix the
code before any extension.

## Accounting

Total problems catalogued: 4. Open: 4. Solved: 0. Claims made: 0.
Partial results recorded: 4. Current prizes found: 0. Expired prizes: 1.
Money spent: 0 dollars. Money earned: 0 dollars.
Files: REPORT.md, catalogue.csv, count_n2_plus_1.py, results.json.
