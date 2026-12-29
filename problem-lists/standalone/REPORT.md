# Standalone famous conjectures: catalogue and exact finite computations

Great Mysteries Lab, Haseem Ajaz. AI declared. Date of this catalogue:
29 December 2026. Public, $0 spent, solved 0, claims 0. No posting,
submission, outreach or spend was made for this lane.

Status check method: web search on 29 December 2026, sources and their
dates are given per problem. Several 2026 items below are preprints or
manuscript claims that had not completed peer review at the source date;
they are labelled as claims, not as established records.

Computation method: `compute.py` in this folder, output `results.json`.
Every number in the headline table was computed in that run and, where
stated, rechecked by an independent direct method inside the same script.
Finite verification is not a proof. No claim extends beyond the stated
range. Runtime was about 51 seconds in total on this machine.

## Headline numbers (this lab, exact, finite range only)

| Problem | Range computed | Headline result |
|---|---|---|
| Collatz | starts 1 to 10,000,000 | All reached 1. Longest total stopping time 685 steps at 8,400,511. Highest peak 60,342,610,919,632 at 6,631,675. 54 stopping time records, 38 peak records, mean stopping time 155.27 steps. |
| Goldbach | even N from 4 to 1,000,000 | Every even N has a prime partition. Comet maximum g(990,990) = 15,594 unordered partitions. Minimum for N at least 100,000 is g(100,094) = 570. Mean g over 100,000 to 1,000,000 is 3,658.91. |
| Twin prime | primes up to 10,000,000 | pi(10^7) = 664,579. Twin pairs pi2(10^7) = 58,980, largest pair (9,999,971, 9,999,973). Hardy-Littlewood prediction 58,753.82, ratio actual/predicted = 1.00385. Largest prime gap up to 10^7 is 154, first after 4,652,353. |
| Sum of three cubes | n 1 to 1,000, with \|x\|, \|y\|, \|z\| at most 500 | 649 of the 778 values of n not excluded mod 9 have a representation inside the bound; 68 of 78 up to 100. Missing inside the bound up to 100: 30, 33, 39, 42, 51, 52, 74, 75, 84, 87. The known huge representations of 33, 42 and 3 were verified in exact big integer arithmetic. |
| Lonely runner | k = 1 to 7 moving speeds (n = 2 to 8 runners), all speed subsets of {1..12} | All 3,222 gcd 1 speed sets passed the exact rational threshold test (3,301 subsets represented up to scaling). Hardest sets in the search for k = 4, 5, 6, 7 are the consecutive speeds 1..k, with exact ML = 1/(k+1), so the bound is tight and no set in the search beat the threshold downward. |

## 1. Collatz conjecture

Statement: iterating n to n/2 for even n and n to 3n+1 for odd n reaches
1 for every positive integer start.

Status at December 2026: open, no accepted proof. A December 2026 source
states the conjecture is unproven as of December 2026 and that every
start below 2^71 (about 2.36 x 10^21) was verified by David Barina's
project at Brno, reaching that bound on 15 January 2025, published in
The Journal of Supercomputing in 2025; an October 5, 2026 research check
reports the live frontier at n < 2075 x 2^60, about 2.3923 x 10^21.
Terence Tao (2019) proved almost all orbits, in logarithmic density,
attain almost bounded values. That is the strongest partial result of
its kind and is still far from every orbit.
Sources: https://computingskillset.com/interactive/collatz-conjecture-explorer/
and https://slyacademy.com/math/the-collatz-conjecture-current-research-and-approaches/

Our computation: ascending exact scan to 10^7. For odd n the orbit is
walked until it first drops below n, where stopping time and peak are
already known; even n reduces to n/2. All 54 stopping time records and
38 peak records were rechecked by direct uncached walks. Checkpoints:
max stopping time 118 at 97 (below 100), 178 at 871 (below 1,000),
261 at 6,171 (below 10,000), 350 at 77,031 (below 100,000),
524 at 837,799 (below 1,000,000), 685 at 8,400,511 (below 10,000,000).
This agrees with the published record values quoted in the sources
above, which is a cross check, not new territory: the verified frontier
is near 10^21, so 10^7 is a calibration exercise.

Prestige and prizes: no dedicated cash prize and not a Millennium
Problem. Prestige is cultural and historical; a proof would be famous
instantly, and the problem is a standard warning that simple statements
can be out of reach.

Falsifier: one start whose orbit provably never reaches 1, for example
a nontrivial cycle or a provably diverging orbit. No finite run of
verification, ours or Barina's, can falsify or prove it.
Next dent: none available to this lab beyond calibration. Record
hunting and verification at scale are already industrial. A real dent
would be theoretical, in the direction of Tao's almost all result.

## 2. Goldbach conjecture (binary, strong)

Statement: every even integer N > 2 is a sum of two primes.

Status at December 2026: open. Every even number up to 4 x 10^18 is a
sum of two primes (Oliveira e Silva, Herzog and Pardi, Mathematics of
Computation, 2014). The strongest unconditional partial result remains
Chen type (1973): every sufficiently large even N is a prime plus a
number with at most two prime factors. The ternary (weak) form, every
odd number above 5 is a sum of three primes, was proved by Helfgott in
2013; a November 2026 report says that proof has been formally
verified. December 2026 preprints claim improved Chen type exponents
(1+1.699998 on 2 December 2026 and 1+1.745928 on 3 December 2026 in
the source's notation); the source, last searched 14 December 2026,
labels them unreviewed claims, conditional on cited results, and not
Goldbach itself. The parity barrier in sieve methods is the named
obstruction.
Sources: https://bistroresearch.com/gallery/goldbach and
https://goldbach.zheleznov.com/research/problem/

Our computation: exact partition counts g(N), unordered p at most q,
for all even N to 10^6, by FFT convolution of the prime indicator.
Largest FFT rounding error was 8.2 x 10^-12, far below 0.5, and 200
seeded random counts plus the maximum and the top range minimum were
rechecked by direct prime enumeration, so the reported integers are
exact. Comet values: g(100) = 6, g(1,000) = 28, g(10,000) = 127,
g(100,000) = 810, g(1,000,000) = 5,402, maximum 15,594 at 990,990
(a highly composite N, as the comet picture predicts), minimum 570 at
100,094 among N at least 100,000. Every even N in range has g(N) at
least 1, consistent with verification to 4 x 10^18, and again only a
calibration at this scale.

Prestige and prizes: one of Landau's problems (1912), no dedicated
cash prize, not a Millennium Problem. The ternary form falling in 2013
shows the family is not untouchable, but the binary form sits behind
the parity barrier.

Falsifier: one even N with no prime partition. That is a finite,
checkable object, which makes Goldbach falsifiable in principle by
computation, unlike twin primes.
Next dent: comet statistics and explicit Chen type thresholds are
active, as the December 2026 preprints show. For this lab the honest
dent is reproducible partition data and formalisation of small cases,
not a proof attempt.

## 3. Twin prime conjecture

Statement: infinitely many primes p with p+2 prime.

Status at December 2026: open as of 21 November 2026 in the source
checked. Bounded gaps are the moving frontier: Zhang (2013) first
proved some gap at most 70,000,000 recurs infinitely often, Maynard
(2013) reached 600, Polymath8b (2014) reached 246, and 246 stood for
twelve years. In 2026 the bound moved repeatedly in manuscripts:
Stadlmann 240 (31 August 2026 preprint), Axiom Math 212 (3 September
2026, Lean certificate conditional on stated inputs), and OpenAI
claims of 186 and then 182 (September 2026, formal development
conditional on explicit axioms). Sources differ on which 2026 claim to
count as the record; none had completed ordinary peer review at the
source dates, and all are far from gap 2. Science News (11 September
2026) reports the sequence and notes Maynard won the Fields Medal in
2022 in part for prime gap work.
Sources: https://www.effortlessmath.com/blog/twin-prime-conjecture-explained/
, https://www.sciencenews.org/article/human-math-record-twin-primes-openai
and https://teorth.github.io/optimizationproblems/constants/88a.html

Our computation: exact sieve to 10^7. pi2(10^5) = 1,224 against
Hardy-Littlewood 1,248.71 (ratio 0.98021); pi2(10^6) = 8,169 against
8,248.03 (ratio 0.99042); pi2(10^7) = 58,980 against 58,753.82
(ratio 1.00385). The prediction used is
2 C2 times the integral from 2 to x of dt/(ln t)^2 with
C2 = 0.6601618158468696, integrated numerically to high accuracy.
The ratio crossing 1 between 10^6 and 10^7 is ordinary fluctuation
around the conjecture's prediction, not evidence for or against
infinitude. Gap 2 occurs 58,980 times among consecutive primes up to
10^7, matching pi2 at this boundary. Largest prime gap is 154, first
after 4,652,353.

Prestige and prizes: a Landau problem, no dedicated cash prize, not a
Millennium Problem. Prestige is very high and current: bounded gaps
were Fields Medal material in 2022 and the 2026 record race drew
national science press within days.

Falsifier: none finite. Only a proof that twin pairs are finite would
falsify it; no computation, however large, can. Conversely a proof of
infinitude is the resolution.
Next dent: the 2026 movement is in sieve numerics and optimisation of
admissible tuples, much of it machine assisted and conditional. A lab
dent would be independent checking of a claimed tuple or certificate,
which is concrete, finite and useful, rather than a new sieve.

## 4. Sum of three cubes

Statement: which integers n are x^3 + y^3 + z^3 for integers x, y, z,
negatives allowed. Cubes mod 9 are 0, 1, -1, so n congruent to 4 or 5
mod 9 is impossible. It is conjectured, not proved, that every other
n has a representation.

Status at December 2026: below 1,000, exactly seven allowed values
still have no known representation: 114, 390, 627, 633, 732, 921, 975
(sources dated November 2026 and a reference page updated in December
2026). History: 33 was found by Andrew Booker in 2019,
33 = 8866128975287528^3 + (-8778405442862239)^3 + (-2736111468807040)^3.
42, the last unsolved case below 100, was found by Booker and Andrew
Sutherland in September 2019 using the Charity Engine volunteer
network, over a million hours of aggregate compute:
42 = 80435758145817515^3 + (-80538738812075974)^3 + 12602123297335631^3.
The same programme found a third representation of 3 with 21 digit
entries, and representations for 165, 579, 795 and 906; the paper
appeared in PNAS in 2021. Finding 114 and a fourth representation of 3
are listed in Epoch AI's 2026 FrontierMath Open Problems collection,
per the November 2026 source. No prize amount was verified in this
check, so none is claimed here.
Sources: https://www.effortlessmath.com/blog/sum-of-three-cubes-42/
and https://mathworld.wolfram.com/CubicNumber.html

Our computation: exhaustive search with |x|, |y|, |z| at most 500 for
n from 1 to 1,000, via a pair sum table, keeping the representation
with smallest max(|x|,|y|,|z|); every representation found was
asserted to sum to n in exact integer arithmetic, as were the known
33, 42 and 3 representations above. Result: 649 of 778 allowed n up
to 1,000 found inside the bound, 129 missing inside the bound, and
68 of 78 allowed n up to 100 found. Missing inside the bound up to
100 are 30, 33, 39, 42, 51, 52, 74, 75, 84, 87, all of which are
known to need entries far larger than 500 (33 and 42 need 16 and 17
digit entries). The seven genuinely unsolved values below 1,000 are
of course also missing inside the bound. Missing inside a bound is
not evidence of impossibility; 33 was missing inside every bound
anyone had searched until 2019.

Prestige and prizes: popular prestige is high (42, Numberphile,
FrontierMath listing), mathematical prestige is moderate; it is a
Diophantine search problem where individual numbers fall to better
algorithms plus large compute.

Falsifier: for the general expectation, a proof that some allowed n
has no representation. For each individual open n such as 114, a
representation is a finite exact certificate that settles that case.
Next dent: this is the most concrete target of the five. The search
algorithm is published; the barrier is compute scale and search
design, not a known theoretical wall. A lab dent is a correct,
benchmarked implementation and honest bounds on what a given budget
covers, with no claim on 114 without a certificate.

## 5. Lonely runner conjecture

Statement: n runners with distinct constant speeds on a unit circle,
starting together; each runner is at some time at distance at least
1/n from every other. Equivalent form used here: for k moving speeds
v_1..v_k (n = k+1 runners), there is a time t with
min_i ||v_i t|| at least 1/(k+1), where ||.|| is distance to the
nearest integer. Speeds 1..k give ML exactly 1/(k+1), so the bound
cannot be improved.

Status at December 2026: open in general. Proved for up to 7 runners
by Barajas and Serra (2008), a record that stood until 2025. Then
computer assisted proofs moved quickly: 8 runners by Rosenfeld
(arXiv September 2025), 9 and 10 by Trakulthongchai (arXiv November
2025), with the November 25, 2026 source reporting those as published
in 2026 journals; 11 to 13 by Sungkawichai and Trakulthongchai
(2026 preprint, arXiv:2604.23906); and a September 2026 preprint by
Allikvere claiming 14 and beyond, reported as awaiting confirmation.
Tao (2018) proved a general lower bound a little above 1/(2k) and
reduced each fixed k to finitely many speed sets. The recent proofs
combine bounds on a minimal counterexample with sieving over speed
families, which is why cases are now falling yearly.
Sources: https://www.effortlessmath.com/blog/lonely-runner-conjecture/
and https://www.edgepedia.org/lonely-runner-conjecture

Our computation: exact rational arithmetic only for the verdicts.
For a speed set, the good times are the complement in [0,1] of open
bad intervals, a closed set; if it is nonempty it contains a bad
interval endpoint, so testing all endpoints (m plus or minus
1/(k+1))/v_i as exact Fractions is decisive for that set. All speed
subsets of {1..12} of size k = 1..7 (n = 2..8 runners) were covered:
sets with gcd above 1 have the same ML as their reduction by scaling
t, so 3,222 gcd 1 sets were tested directly, representing 3,301
subsets, and every one passed with an exact rational witness time.
Exact ML values were computed by candidate enumeration (peaks
(2m+1)/(2 v_i) and crossings p/(v_i+v_j), p/|v_i-v_j|; at a maximum
of the piecewise linear min function one of these must occur).
Float arithmetic was used only to rank sets by hardness inside the
search; the reported ML values are exact Fractions. Hardest sets for
k = 4, 5, 6, 7 in this bounded search are exactly the consecutive
speeds 1..k with ML = 1/(k+1), ratio to threshold exactly 1. This is
consistent with the conjecture and with sharpness, and proves
nothing beyond speeds at most 12, which is far inside the proved
range of 10 to 13 runners for all speeds.

Prestige and prizes: no dedicated prize, not a Millennium Problem.
Prestige is rising fast because the case by case frontier is moving
and the proofs are a model of certified computation; Quanta covered
the progress in March 2026 per the source above.

Falsifier: one explicit speed set with exact ML below 1/(k+1),
certified by exact rational interval covering. That is a finite
object, so the conjecture is falsifiable by a single counterexample,
and the recent literature also records that two strengthenings were
disproved in 2023 to 2026, which keeps falsification a live
possibility in form, if not in expectation.
Next dent: formalising the computer assisted case proofs, or
independent certificate checking, is concrete and finite. Extending
the runner count is active specialist work with large compute; a lab
dent is exact small case infrastructure, not a claim on n = 14.

## Dents ranked for this lab

Ranked by whether a small lab can make a real, checkable dent, not by
fame. Fame order would be roughly Goldbach and twin prime first,
Collatz next, then three cubes, then lonely runner.

1. Sum of three cubes. Individual targets (114 first) are finite
   certificates. Barrier is algorithm quality and compute budget,
   both measurable. Our bound 500 search is the baseline to beat
   honestly, with coverage stated per budget.
2. Lonely runner. Exact rational certificates and independent
   checking of case proofs are finite and useful, and the frontier
   is moving yearly, so checking capacity has value. No claim beyond
   checked sets.
3. Twin prime bounded gaps. The 2026 claims are conditional and
   machine assisted; independent verification of an admissible tuple
   or certificate is a real dent. A new bound is specialist sieve
   work.
4. Goldbach. Comet data and small case formalisation are doable;
   the conjecture itself is behind the parity barrier, and Chen type
   improvements are specialist analytic number theory, as the
   unreviewed December 2026 preprints illustrate.
5. Collatz. Verification is industrial (frontier near 10^21) and
   theory is Tao level. Our 10^7 scan is calibration only. No dent
   available here beyond correct records and clear labelling.

## What would change this catalogue

- A peer reviewed bounded gap bound below 246, or a checked
  certificate for 212, 186 or 182, replacing the claim labels above.
- A representation for any of 114, 390, 627, 633, 732, 921, 975,
  verified by exact cubing, which this lab can check in milliseconds.
- Peer review or refutation of the 11 to 13 and 14 plus lonely
  runner preprints.
- Any accepted proof or counterexample for Collatz or Goldbach, or a
  proof of infinitely many, or only finitely many, twin primes.
Until one of those arrives: solved 0, claims 0, and every number in
this folder is finite verification, labelled with its range.

Files: `compute.py` (all five computations, exact methods stated in
docstrings), `results.json` (full records, representations up to 100,
checkpoints, timings), this `REPORT.md`.
