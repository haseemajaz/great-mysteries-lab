# Quantum physics round three, Great Mysteries Lab

Date: 26 December 2026
Owner: Muhammad Haseem Ajaz
Status: local benchmark only. Nothing posted by this lane.

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Quantum advantage claimed: no
- Money spent: $0
- Money earned: $0
- Verification level: Level 2 for benchmark numbers, exact brute-force
  optimum and independent checks. No new algorithm or bound claimed.

## Question

Round one QAOA lost on dense random graphs, expected cut beat classical
on 0 of 32, depth 3 mean ratio 0.9199. Does QAOA compete on the
structured instances where literature gives it its best case, 3-regular
and girth-conditioned cubic graphs, against stronger classical
baselines, and how much survives shot and depolarising noise?

## Method

Code: qaoa_round3.py, reusing qaoa_maxcut.py. Results:
results_round3.json. Seed 20261227.

- Graphs: n = 10, 12, 14, 16, 3 per size per family, 24 total.
  Family A random connected 3-regular, mean girth 3.0. Family B
  connected 3-regular conditioned on girth at least 5, mean girth 5.0.
  Terminology note: the literature phrase is low-girth additive
  product graphs, a specific construction we did not reproduce. Our
  girth at least 5 family is the locally tree-like structured case.
- QAOA: exact statevector, depths 1 to 3, angles optimised per graph
  by COBYLA from 4 starts, exact expected cut. Generous to QAOA.
- Classical: greedy plus local search with 200 restarts, simulated
  annealing 3 runs of 20,000 steps, and Goemans-Williamson style SDP
  by Burer-Monteiro factorisation with 2,000 hyperplane roundings.
  No SDP solver was installed, so the SDP value is an estimate from a
  local factorisation method, not a certified upper bound.
- Optimum: brute-force enumeration of all 2^n assignments.
- Noise at depth 2: shot noise, 1,024 shots, 20 trials per graph,
  best-of-shots and optimum hit rate. Depolarising noise by Pauli
  trajectory simulation, 128 trajectories, n at most 14, per-qubit
  per-layer Pauli probability p in 0, 0.001, 0.01, 0.05, angles fixed
  from the noiseless optimum.

Exact checks: round one self-checks pass, single edge expected cut
1.0, uniform state half the edges. Cut enumeration checked against
independent direct enumeration. Depolarising at p = 0 reproduced the
exact expected cut to all printed digits in pre-flight, 12.95367272187807
both ways. Every graph verified 3-regular and connected, girth
computed by BFS.

## Results

Mean ratio to brute optimum, 12 graphs per family:

| family | greedy | annealing | GW rounded | QAOA p=1 | p=2 | p=3 |
|---|---:|---:|---:|---:|---:|---:|
| random cubic, girth 3 | 1.0000 | 1.0000 | 1.0000 | 0.7854 | 0.8610 | 0.9052 |
| girth at least 5 cubic | 1.0000 | 1.0000 | 1.0000 | 0.8109 | 0.8738 | 0.9160 |

Every classical method found the exact optimum on 24 of 24 graphs.
QAOA expected cut beat the best classical cut on 0 of 24 at every
depth, same as round one. GW SDP estimate averaged 1.0275 and 1.0349
times optimum, a sensible relaxation gap, and its rounding still hit
the optimum every time at these sizes.

Where QAOA competes better: girth at least 5 beats random cubic at
every depth, p=3 0.9160 against 0.9052, and mean optimal-cut
probability at p=3 is 0.3149 against 0.2454. The single best case is
Petersen, n=10 girth 5, p=3 ratio 0.9770. Structure helps QAOA as
theory suggests, by about 1 point of ratio here, nowhere near enough
to beat classical methods that are already exact at n at most 16.

Sampling: best of 1,024 shots at depth 2 hit the optimum in 100
percent of trials in both families, mean best ratio 1.0000. That ties
classical, with 1,024 quantum samples against classical runs that also
always succeed. It is not advantage, and the state sampled from was
computed by exponential classical simulation.

Noise, depth 2, mean ratio, n at most 14:

| p per qubit per layer | random cubic | girth at least 5 |
|---:|---:|---:|
| 0 | 0.8643 | 0.8791 |
| 0.001 | 0.8632 | 0.8771 |
| 0.01 | 0.8497 | 0.8645 |
| 0.05 | 0.7973 | 0.8141 |

Depolarising noise at 1 percent costs about 1.5 points of ratio, at
5 percent about 6.5 points. Depth 2 survives realistic error rates in
the sense of degrading gracefully, but it starts 12 to 14 points
behind exact classical, so noise is not the binding constraint at
these sizes. The algorithm gap is.

## Honest verdict

QAOA does not compete on expected cut at n = 10 to 16 on either
structured family, against any of three classical baselines, all of
which are exact here. It competes in exactly one sense: its output
distribution concentrates on optima enough that 1,024 samples always
contained an optimum at depth 2. Any future advantage claim from this
lane must come from sizes where classical methods stop being exact,
with matched budgets, and from the specific low-girth constructions
in the literature, not generic cubic graphs. That needs tensor-network
or hardware execution, not exact statevector, and is named as the
next step rather than implied.

## Failures and limits recorded

- Girth at least 5 duplicates: at each size the 3 sampled graphs gave
  identical ratios to 4 decimals, consistent with isomorphic copies,
  Petersen at n=10 is the unique case. Effective distinct girth
  instances are closer to 4 than 12. Family means are therefore
  indicative, not 12 independent samples. Random cubic graphs were
  distinct.
- First annealing draft crashed on NumPy boolean subtraction, caught
  in pre-flight, fixed, rerun. No results from the crashed draft used.
- Benchmark wall time 2,171 seconds under shared CPU contention from
  the other seven lanes. No checkpointing, a real process failure:
  a crash would have lost the run. Round four code must checkpoint.
- GW baseline is Burer-Monteiro local factorisation, not a certified
  SDP solve. Its rounded cuts are exact-checked against brute optimum,
  so the classical verdict does not depend on the SDP estimate.
- COBYLA angle optimisation may miss global angle optima. Generous
  starts were used, and monotone depth improvement held, but ratios
  are lower bounds on true QAOA performance at each depth.
- Depolarising model is per-layer Pauli noise after each layer, no
  readout error, no angle re-optimisation under noise.

## Circuit Doctor fixtures

1. Convention and invariant tests from round one still apply.
2. Noise regression: depolarising p = 0 must reproduce exact expected
   cut exactly, p = 0.01 and 0.05 depth 2 ratios in
   results_round3.json are replay fixtures with seed 20261227.
3. Baseline rule extended: optimisation claims must now beat greedy,
   annealing and GW rounding, and state shot counts. Best-of-1,024
   tying exact classical is a tie, never a win.
4. Duplicate-instance check: graph families must be deduplicated up
   to isomorphism before counting independent instances. This round
   failed that check in the girth family and says so.

## Next steps

1. Larger n with tensor-network simulation or angle transfer, where
   classical baselines stop hitting optimum, matched wall-clock.
2. Reproduce the actual low-girth additive product construction from
   Li and coauthors instead of generic girth conditioning.
3. Checkpointed runs, isomorphism deduplication, certified SDP if a
   solver becomes available.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for code, computation and drafting. Haseem chooses the
problems, sets the verification standard and approves every claim.
