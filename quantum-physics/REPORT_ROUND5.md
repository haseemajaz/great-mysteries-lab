# Quantum physics round five, Great Mysteries Lab

Date: 27 December 2026
Owner: Muhammad Haseem Ajaz
Status: local benchmark only. Nothing posted by this lane.

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Quantum advantage claimed: no
- Money spent: $0
- Money earned: $0
- Verification level: Level 2 for benchmark numbers. Exact optimum
  and exact QAOA expectation at n = 24, exact analytic depth 1
  expectation at n = 60 and 90 against a best-known classical
  reference, all with independent checks. No new algorithm or
  bound claimed.

## Question

Round four QAOA lost on cubic graphs because classical heuristics
were already exact at n = 18 to 24. Round five asks the ordered
question: on weighted denser graphs, where does classical first
become measurably suboptimal, and does QAOA then close any of
that gap?

Short answer: classical suboptimality exists, but only at tiny
budgets or larger n, and QAOA expected cut is nowhere near it.
Local search with 200 restarts was exact on all 84 pilot instances
at n = 20 to 28. At n = 90 it fell below the best-known cut on
8 of 12 instances, mean normalised score 0.9964, so the gap is
real and small. QAOA depth 1 normalised score at the same sizes
was about 0.37, and depth 3 at n = 24 reached only 0.58 to
0.64 mean normalised by family. The classical gap and
the QAOA gap differ by two orders of magnitude.

## Definitions

Cut of an assignment is the sum of weights of edges crossing it.
Weights may be signed. Normalised score is
(value - random mean) / (reference - random mean), where random
mean is half the total weight, the expected cut of a uniform
random assignment, and reference is the exact optimum or the
best-known cut. Normalised 1 is the reference, 0 is random
guessing. This avoids raw ratios, which mislead for signed
weights. Classical local search is steepest descent from random
starts, stronger than the round four first-improvement sweeps.
Annealing is simulated annealing without a descent polish.

## Pilot screen: classical is exact at n = 20 to 28

Code: qaoa_round5.py pilot, weighted_solvers.c exact Gray-code
enumeration and classical heuristics. Results:
results_round5_pilot.json. Seed 20261229. Four families, positive
weights uniform on [0,1] and signed weights normal scaled by
1/sqrt(n p), at edge probabilities 0.5 and 0.3, n = 20, 24, 28,
84 instances total, exact optimum for every instance.

- Local search 10 restarts missed the optimum on 20 of 84,
  mean normalised score 0.9955.
- Local search 200 restarts missed on 0 of 84.
- Annealing 64 chains of 5,000 steps missed on 0 of 84.
- A single local search restart had mean normalised score 0.8817.
- The optimum basin is large: on average 450 to 1,100 of 5,000
  steepest-descent restarts landed exactly on the optimum.

Weighted and denser did not break classical at these sizes.
Signed weights at p = 0.3 were the hardest family for 10
restarts, 8 misses in 21 instances, and still exact at 200
restarts. A weak MILP formulation in HiGHS also failed to prove
optima at n = 32 to 50 within 45 seconds per instance, with
large dual gaps, so exact references beyond n = 28 use the
best-known route below instead. That MILP failure is a
formulation failure, not evidence about the instances.

## Large arm: classical suboptimal at n = 60 and 90, QAOA far behind

Fresh seed 20261237. Families positive dense, signed dense and
signed p = 0.3, n = 60 and 90, 4 instances per cell, 24 total.
Reference is best-known from local search 5,000 restarts and
annealing 256 chains of 20,000 steps, which agreed to floating
point noise on every instance. An independent iterated local
search, 5,000 perturbation iterations per instance, never beat
the best-known cut on any of the 24 instances
(results_round5_ils.json), which strengthens but does not prove
the reference. QAOA depth 1 expectation is exact by an analytic
formula derived for this round and validated against full
statevector on random signed instances to below 2e-15.

| family | n | local10 below | local200 below | mean local200 | mean QAOA p1 |
|---|---:|---:|---:|---:|---:|
| positive dense | 60 | 3/4 | 0/4 | 1.0000 | 0.2939 |
| positive dense | 90 | 4/4 | 1/4 | 0.9998 | 0.2697 |
| signed dense | 60 | 2/4 | 0/4 | 1.0000 | 0.4158 |
| signed dense | 90 | 4/4 | 3/4 | 0.9955 | 0.4103 |
| signed p=0.3 | 60 | 4/4 | 2/4 | 0.9972 | 0.4277 |
| signed p=0.3 | 90 | 4/4 | 4/4 | 0.9938 | 0.4217 |

Mean normalised scores are against best-known. Local search 200
restarts is measurably suboptimal at n = 90, below best-known on
8 of 12, worst normalised score 0.9799. That satisfies the
round five ordering condition: classical gap first, measured,
before any QAOA comparison. But the gap is at most about 2
normalised points, while QAOA depth 1 sits at 0.27 to 0.43,
roughly 57 to 73 points below best-known. QAOA depth 1 expected
cut beat local search 10 restarts on 0 of 24 instances. Signed
weights help QAOA relative score, 0.41 to 0.43 against 0.27 to
0.29 for positive dense, and hurt classical more, but the
ordering never comes close to flipping.

## Exact arm: depth 2 and 3 at n = 24

Fresh seed 20261230, positive dense and signed p = 0.3, 2
instances per family, exact optimum, exact QAOA expectation by
half-statevector simulation using global bit-flip symmetry
(qaoa_weighted.c, validated against brute-force statevector to
below 6e-12). Depth 1 by the analytic formula. Depth 2 and 3
angle budgets were 30 evaluations each, one Nelder-Mead start,
cut for shared CPU, so depth 2 and 3 scores are lower bounds.

| family | idx | optimum | local10 | QAOA p1 | QAOA p2 | QAOA p3 | p3 prob optimum |
|---|---:|---:|---:|---:|---:|---:|---:|
| pos dense | 0 | 51.4268 | 1.0000 | 0.3468 | 0.5053 | 0.5368 | 0.00181 |
| pos dense | 1 | 52.6692 | 1.0000 | 0.3398 | 0.5305 | 0.6156 | 0.00225 |
| signed p03 | 0 | 9.9279 | 1.0000 | 0.4571 | 0.5979 | 0.6554 | 0.00118 |
| signed p03 | 1 | 8.4694 | 1.0000 | 0.4210 | 0.5615 | 0.6323 | 0.00360 |

Mean normalised by family: positive dense p1 0.3433, p2 0.5179,
p3 0.5762. Signed p = 0.3 p1 0.4390, p2 0.5797, p3 0.6439.
Local search 10 restarts was exact on all 4 exact-arm instances,
mean local1 normalised 0.8978 positive and 0.7860 signed. QAOA
expected cut beat local10 on 0 of 4 at every depth. Depth helps
monotonically here, about 0.06 normalised points from p2 to p3
on signed weights, and signed weights score higher than positive
at every depth, but p3 is still about 0.36 to 0.42 normalised
points below the optimum classical already reaches.

## Honest verdict

The regime the lab asked for now exists in the record: weighted
denser instances at n = 90 where the round four classical budget
is measurably suboptimal against a best-known reference that
iterated local search could not improve. QAOA does not exploit
it. Expected cut at depth 1 is about 0.37 normalised where
classical is at 0.996, and depth 2 and 3 at n = 24 close only a
fraction of the distance from random to optimum. Sampling does
not rescue the comparison at these budgets either: the exact
probability of sampling the optimum at depth 3 on the first
exact instance was about 0.0018 per shot, so about 550 shots
for one expected hit, against a classical heuristic that is
exact with 200 restarts at that size. No quantum advantage is
claimed, and none is visible in this regime.

## Failures and limits recorded

- Pilot screening used steepest descent, stronger than round
  four local search. Classical budgets are therefore not directly
  comparable across rounds, and steepest descent is part of why
  the pilot found no misses at 200 restarts.
- Best-known at n = 60 and 90 is not a proved optimum. Gaps
  against it are lower bounds on the true classical gap, and
  QAOA normalised scores against it are upper bounds.
- Depth 2 and 3 angle budgets, 30 evaluations and one start,
  were cut under shared CPU with eleven other lanes running.
  One pilot depth 1 statevector optimisation took 247 seconds
  for 42 evaluations before the analytic formula replaced it.
  Exact-arm instance count is small, 2 per family.
- Depth 1 only at large n. Exact depth 2 expectation on dense
  graphs at n = 60 and 90 is not available to this lane, and no
  approximate tensor-network number is reported in its place.
- An early screening script had a constant offset error in
  classical cut values. It was caught, discarded and replaced by
  the C solvers, which were validated against brute force.

## Next steps

1. Depth 2 and 3 exact expectation at n = 28 to 32 with angle
   transfer from n = 24, budgets stated, to test whether the
   normalised score keeps rising with depth on signed weights.
2. QAOA with a classical local-search polish on sampled shots,
   counted honestly against the same number of classical
   restarts, at n = 90 signed p = 0.3 where classical misses.
3. Instances designed to deepen local optima, planted or
   bimodal weights, with the classical gap measured before QAOA
   runs, as this round established.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for code, computation and drafting. Haseem chooses the
problems, sets the verification standard and approves every claim.
