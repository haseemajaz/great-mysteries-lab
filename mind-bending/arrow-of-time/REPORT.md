# Arrow of time, lane 14: entropy rises both ways from a low middle

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
AI help declared. Public workings, local only.
Source idea: IDEAS.md item 3, reversible laws plus low-entropy boundary.

## Question
If the law is exactly reversible and we condition only on a
low-entropy state in the middle of time, do typical histories have
higher entropy toward the past and toward the future? If yes, one
arrow needs a boundary condition, not an irreversible law.

## Exact model
HPP lattice gas on a 4 by 4 torus, four velocity channels per site
(east, west, north, south), P = 6 particles. One step is collide
(head-on pairs rotate 90 degrees), then stream one site. Collide is
an involution and streaming is a permutation, so the step is a
permutation with an exact inverse. Particle number is conserved.

Macrostate: nL = particles in the left half. Each half has 32 slots
(8 sites times 4 channels), so Boltzmann macro entropy in nats is
S(nL) = ln[C(32, nL) C(32, 6 - nL)]. Values by nL 0 to 6:
13.717, 15.679, 16.697, 17.018, 16.697, 15.679, 13.717.
Fine-grained entropy is constant under the permutation; only this
macro entropy can rise. That distinction is the point.

Conditioning: nL = 6 at t = 0, all particles compressed in the left
half, uniform over all C(32, 6) = 906,192 microstates in that
macrostate. That is 1.209% of all C(64, 6) = 74,974,368 microstates
with 6 particles. Every conditioned history was evolved exactly
forward and backward. No sampling anywhere.

Checks, all pass: conditioned count exact, all nL = 6 and total = 6
at t = 0, inverse of step and step of inverse are identity on all
906,192 states, collide is an involution, step image all distinct,
particle number conserved at every t in both directions.

## Results, exact counts out of 906,192 histories
Forward and backward marginal counts are identical at every t, as
expected from the reflection plus velocity-reversal symmetry of the
conditioned set. The joint both-directions count is the nontrivial
number.

| t | rise each way | fraction | rise both ways | fraction | rise neither | mean S each way |
|---|---|---|---|---|---|---|
| 1 | 771,568 | 0.8514 | 638,792 | 0.7049 | 1,848 | 15.911 |
| 2 | 896,392 | 0.9892 | 888,864 | 0.9809 | 2,272 | 16.654 |
| 3 | 849,940 | 0.9379 | 794,464 | 0.8767 | 776 | 16.373 |
| 4 | 512,360 | 0.5654 | 512,216 | 0.5652 | 393,688 | 15.381 |
| 5 | 846,184 | 0.9338 | 786,936 | 0.8684 | 760 | 16.318 |
| 6 | 877,880 | 0.9688 | 863,104 | 0.9525 | 13,536 | 16.523 |
| 7 | 778,884 | 0.8595 | 660,224 | 0.7286 | 8,648 | 15.993 |
| 8 | 275,328 | 0.3038 | 251,960 | 0.2780 | 607,496 | 14.559 |

S(0) = 13.717 nats. At t = 2, mean S = 16.654 nats in each
direction, a gain of 2.937 nats, close to the uniform-over-all-
microstates mean of 16.555 nats and near S max 17.018. Histories
with S above S(0) at t = -2, -1, +1 and +2 all four: 626,136,
fraction 0.6910. For comparison, 97.58% of all 6-particle
microstates have S above S(0) by pure counting.

Criterion for this run: at t = 2, each-direction rise fraction and
joint fraction above 0.90, mean gain above 2 nats each way.
Passed: 0.9892, 0.9892, 0.9809, gain 2.937 nats.

Falsifier: typical conditioned histories fail to rise away from the
low-entropy boundary. Not triggered at t = 1 to 3. It is triggered
in spirit at t = 8, where only 30.38% each way and 27.80% both ways
are above S(0). That dip is finite-size recurrence: on a width-4
torus the gas wraps around and partly recompresses, with smaller
dips at t = 4. The two arrows exist between the boundary and the
recurrence time, which is exactly the honest small-system picture.

## Verdict
Reproduction in an exact interacting toy, not a solution. The law
has no arrow; the conditioned low-entropy middle creates two
statistical arrows, one toward each time direction. A single arrow
like ours then needs the low state placed at one end, the Past
Hypothesis move. Why such a boundary exists is untouched. Limits:
tiny torus, one coarse-graining (left count only), uniform measure
over the conditioned macrostate assumed, HPP gas is not real
thermodynamics. Novelty risk stays high, as IDEAS.md said.

## Next criterion, fixed before the next run
Widen the torus to 4 rows by 8 columns, same P = 6, conditioned
count C(64, 6) = 74,974,368 histories, exact chunked enumeration,
no sampling. Pass only if joint both-directions rise fraction is
above 0.95 at t = 2, 3 and 4, and the t = 4 recurrence dip seen
here is absent (each-direction fraction above 0.90 at t = 4).
Failure gets published as failure.

## Files
- arrow_of_time.py, exact enumeration, reruns in about 24 seconds
- results.json, all counts, distributions, checks and criterion
