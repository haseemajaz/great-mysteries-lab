# Quantum physics lane report, Great Mysteries Lab

Date: 26 December 2026
Owner: Muhammad Haseem Ajaz
Status: local benchmark only. Nothing posted, submitted or sent by this lane.

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Quantum advantage claimed: no
- Money spent: $0
- Money earned: $0
- Verification level reached: Level 2 for the benchmark numbers below,
  meaning exact enumeration and independent checks agree. No new quantum
  algorithm, bound or advantage is claimed.

## Question

Does low-depth QAOA, run exactly and with its angles optimised per graph,
beat a simple classical MaxCut baseline on small random graphs? Short
answer: no. Depth helps QAOA a lot, but greedy construction plus local
search found the exact optimum on every graph tested, while the QAOA
expected cut stayed below the optimum at depths 1, 2 and 3.

## Literature check, 26 December 2026

QAOA on MaxCut. Farhi, Goldstone and Gutmann introduced QAOA in 2014 and
proved that depth 1 on 3-regular graphs always reaches at least 0.6924
of the optimum in expectation. Later work raised the 3-regular lower
bounds to 0.7559 at depth 2 and 0.7924 at depth 3. Those are worst-case
guarantees on one sparse graph family, and they sit below the classical
Goemans-Williamson guarantee of 0.87856 for general MaxCut. Sources:
https://arxiv.org/abs/1411.4028 and
https://arxiv.org/html/2401.06655v1

The picture is graph-family dependent. Li and coauthors, revised
8 February 2025, report constant-depth QAOA beating best-known classical
local algorithms by 0.3 to 5.2 percent on special low-girth additive
product graphs, with multi-angle QAOA adding 0.6 to 2.5 percent. That is
evidence for structured instances, not for random dense graphs. Source:
http://arxiv.org/abs/2410.04409v2

A pre-registered benchmark published 25 April 2026 compared
Goemans-Williamson with QAOA on random 3-regular graphs. It reports
Goemans-Williamson mean ratio about 0.93 to 0.945 at n = 8 to 24,
QAOA depth 1 about 0.689 to 0.728, and warm-started depth 5 about 0.881
to 0.913, with no quantum advantage observed. Source:
https://www.quantumoutpost.com/reality-check/maxcut-qaoa-vs-gw/

Second checkable claim, VQE accuracy. A December 2025 simulation
benchmark reports chemically motivated UCCSD VQE reaching chemical
accuracy, error at most 1.6 milli-Hartree, on H2, LiH, BeH2 and H2O in
noiseless or near-noiseless simulation, with accuracy held only up to
depolarising noise around 5e-4. Source:
https://www.k-dense.ai/examples/session_20251212_162938_43788a48ae9a/writing_outputs/final/vqe_benchmarking_paper.pdf

Peer-reviewed noise analysis in npj Quantum Information, 2024, is the
necessary counterweight: without error mitigation, even the best VQEs
studied need gate error probabilities around 1e-6 to 1e-4 for chemical
accuracy, improving to around 1e-4 to 1e-2 with mitigation on small
systems. So the honest statement is that VQE ansatze can represent the
right answer on small molecules, while hardware noise is the binding
constraint. Source:
https://www.nature.com/articles/s41534-024-00808-x?fromPaywallRec=false/https://arxiv.org/abs/2306.03227

## Method

Code: qaoa_maxcut.py. Results: results.json. Seed 20261226.

- Graphs: Erdos-Renyi G(n, 0.5), n = 8, 10, 12, 14, 8 graphs per size,
  32 graphs total. Mean edge counts 15.0, 23.375, 32.125 and 44.875.
- Simulator: exact NumPy statevector, no quantum library. A layer
  applies exp(-i gamma C), where C is diagonal with eigenvalue equal to
  cut size, then exp(-i beta sum X), starting from uniform superposition.
- Angles: optimised per graph and depth by COBYLA from 4 starts, 2
  schedule starts and 2 random starts, maximising the exact expected
  cut. No shot noise, no hardware noise. This is generous to QAOA.
- Classical baseline: greedy construction plus single-vertex-flip local
  search, and 200 random restarts of local search, best kept.
- Optimum: brute-force enumeration of all 2^n assignments.
- Approximation ratio: expected cut divided by optimum for QAOA, found
  cut divided by optimum for classical. These are not identical output
  types, and the report treats that difference explicitly below.

Exact checks:

- Single edge, depth 1, gamma = pi/2, beta = pi/8: expected cut exactly
  1.0. This check caught an angle-convention error in the first test
  draft, which used beta = pi/4 and got 0.5.
- Zero angles: expected cut 2.5 on a 5-edge test graph, half the edges,
  as the uniform state requires.
- Cut enumeration checked against an independent direct enumeration
  once per size, sorted cut multisets and maxima equal.
- Maximum state-norm error over all 96 optimised QAOA states:
  3.11e-15.

## Results

Mean approximation ratio by size, 8 graphs each:

| n | mean edges | classical | QAOA p=1 | QAOA p=2 | QAOA p=3 | classical optimum hits |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 15.000 | 1.0000 | 0.8027 | 0.8787 | 0.9231 | 8/8 |
| 10 | 23.375 | 1.0000 | 0.8342 | 0.8894 | 0.9203 | 8/8 |
| 12 | 32.125 | 1.0000 | 0.8321 | 0.8935 | 0.9236 | 8/8 |
| 14 | 44.875 | 1.0000 | 0.8252 | 0.8837 | 0.9127 | 8/8 |
| all | - | 1.0000 | 0.8235 | 0.8863 | 0.9199 | 32/32 |

Ranges over all 32 graphs: depth 1 ratio 0.7580 to 0.8678, depth 2
0.8473 to 0.9186, depth 3 0.8856 to 0.9435. Ratio improved strictly
with depth on all 32 graphs. QAOA expected cut beat the classical cut
on 0 of 32 graphs at every depth, because classical was already optimal.

Mean probability that one QAOA measurement returns an optimal cut:
depth 1: 0.0647, depth 2: 0.1788, depth 3: 0.2949. By size at depth 3
it falls from 0.5180 at n = 8 to 0.1161 at n = 14. So repeated sampling
from the depth 3 state would often find an optimum at these sizes, but
that ties the classical result at best, it cannot beat an optimum, and
the exact state used here is itself an exponential-size classical
simulation. Sampling success is not quantum advantage.

Runtime on the shared lab machine, wall clock and therefore only a rough
guide: classical mean 0.088 seconds per graph. QAOA angle optimisation
mean 1.00 seconds at depth 1, 5.40 seconds at depth 2 and 10.70 seconds
at depth 3, with mean objective evaluations 266, 847 and 1,173. Total
benchmark wall time 550.9 seconds under heavy CPU contention from the
other lanes. The scaling point stands regardless of contention: the
statevector doubles with each added vertex, the classical baseline does
not.

## Honest verdict

Where QAOA wins: nowhere in this benchmark. Where it ties: only in the
sampling sense, since its output distribution puts real probability on
optimal cuts, 0.2949 mean at depth 3, so best-of-many-samples can match
the classical optimum on these small graphs. Where it loses: expected
cut at every depth and size, runtime by orders of magnitude, and it
needed per-graph classical angle optimisation with an exact simulator
to get these numbers. Real hardware adds shot noise and gate noise,
which can only hurt the comparison at fixed depth.

What is genuinely encouraging: depth scaling is clean and monotone,
0.8235 to 0.8863 to 0.9199 mean ratio, and optimal-cut probability grows
about 4.6 times from depth 1 to depth 3. That is the algorithm working
as theory says. It is just not enough against a trivial classical
baseline on dense random graphs of this size, which matches the
literature above. The interesting frontier is structured instances
where classical local algorithms are weak, as in the low-girth work,
and that is where this lane should aim next rather than repeating
dense random graphs.

Limits: 32 graphs, one graph family, dense graphs that are easy for
local search, COBYLA angle optimisation may miss global angle optima,
no noise model, no Goemans-Williamson baseline in our own code yet, and
expected ratio versus deterministic cut is a generous-to-QAOA but still
imperfect comparison. None of these limits plausibly reverses the
verdict at n = 8 to 14.

## Failures recorded

- First self-check used the wrong mixer angle for the single-edge case
  and failed with expected cut 0.5. Fixed to beta = pi/8 under our
  exp(-i beta sum X) convention. Angle conventions are a real trap and
  Circuit Doctor should test them, see below.
- First simulator version applied the mixer by transposing the full
  tensor per qubit and was too slow under shared CPU. It was stopped
  partway and replaced with a butterfly slice implementation, then the
  benchmark was rerun from the same seed. The partial run is discarded,
  only results.json counts.
- Instance count was cut from 10 to 8 per size and optimiser starts from
  5 to 4 because of shared CPU contention. Stated here so the sample
  size is not oversold.

## Circuit Doctor connection

This benchmark is a ready-made Circuit Doctor fixture set:

1. Convention tests: single-edge QAOA must return expected cut 1.0 at
   gamma = pi/2, beta = pi/8 under the stated convention, and 0.5 at
   beta = pi/4. A circuit tool that cannot reproduce both is using a
   different convention or has a bug, and must say which.
2. Invariant tests: state norm 1 within 1e-12, probabilities sum to 1,
   zero angles give expected cut equal to half the edge count.
3. Baseline rule: any optimisation circuit claim must be scored against
   greedy plus local search and, where possible, brute-force optimum on
   small instances, with expected ratio and optimal-cut probability
   reported separately. Best-of-samples must never be compared against
   a single classical run without stating shot counts.
4. Regression numbers: the 32 seeded graphs in results.json, with
   optima, classical cuts and QAOA ratios at depths 1 to 3, can be
   replayed by any future simulator change.

## Next steps

1. Add a Goemans-Williamson style SDP baseline and simulated annealing
   at matched wall-clock budgets, so the classical side is state of the
   art, not just local search.
2. Move to structured instances: 3-regular and low-girth graphs where
   literature says QAOA has its best case, n up to 20 with the same
   exact checks, and pre-register the comparison before running.
3. Add shot noise and a simple depolarising noise model, and report how
   much depth survives realistic error rates.
4. Turn the fixture list above into Circuit Doctor regression tests.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for literature search, hypothesis generation, code, computation and
drafting. Haseem chooses the problems, sets the verification standard
and approves every claim. Errors are ours. We claim only the level of
verification stated.
