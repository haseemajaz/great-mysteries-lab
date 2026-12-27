# Neuroscience round two: exact Poisson drive

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting.

## Accounting

Solved 0, claims 0, spent $0, earned $0. Nothing posted by this lane.
No human data, no genetic data, no medical claim. Simulation only.
Criterion from round one: not met. The discrepancy is the result.

## Change made

Round one approximated external Poisson drive as Gaussian voltage
increments with matched mean and variance. Round two
(brunel_round2.c) draws the exact Poisson count of external events
per neuron per time step by inverse CDF and applies count times J.
Everything else is unchanged: NE=10,000, NI=2,500, CE=1,000, CI=250,
J=0.1 mV, tau=20 ms, theta=20 mV, reset=10 mV, refractory 2 ms,
delay 1.5 ms, dt=0.1 ms unless stated. External events inside one
step are applied as one jump at that step, the same discretisation
as recurrent delivery, stated plainly.

Sampler check: at eta=2, lambda=2 events per step, measured count
mean 2.0000 and variance 2.0004 over the recorded draws, as Poisson
requires. At dt=0.05 ms, lambda=1, mean 1.0000, variance 1.0002.

## Results, asynchronous irregular regime g=5, eta=2

| run | rate E Hz | CV E | Fano 2 ms | Fano 10 ms | pair corr |
|---|---:|---:|---:|---:|---:|
| round 1 Gaussian, seed 1 | 37.65 | 0.4194 | 134.9 | not recorded | 0.0128 |
| Poisson seed 1 | 37.79 | 0.4250 | 160.0 | 74.6 | 0.0094 |
| Poisson seed 2 | 37.41 | 0.4254 | 151.7 | 80.2 | 0.0109 |
| Poisson seed 3 | 37.63 | 0.4209 | 139.4 | 73.4 | 0.0140 |
| Poisson seed 1, T=6,000 ms | 37.56 | 0.4295 | 148.3 | 72.7 | 0.0117 |
| Poisson seed 1, dt=0.05 ms | 37.75 | 0.4317 | 169.8 | 78.8 | 0.0101 |

Criterion fixed in advance: CV above 0.7, pair correlation below
0.02, Fano below 10. Verdict: pair correlation passes in every run,
CV fails in every run, Fano fails in every run by more than an
order of magnitude. Exact Poisson drive changes almost nothing:
CV 0.4194 to 0.4250 on the same seed. The Gaussian approximation
was not the cause. Halving dt and tripling run length also change
almost nothing, so time discretisation and short samples are not
the cause either.

Other regimes, Poisson, seed 1, same protocol: synchronous regular
g=3, eta=2, rate 333.33 Hz, CV 0.0007, Fano 845.8, pair corr
0.2601. Synchronous irregular fast g=6, eta=4, rate 58.62 Hz,
CV 0.8015, Fano 546.1, pair corr 0.0127. Synchronous irregular
slow g=4.5, eta=0.9, rate 5.50 Hz, CV 0.5954, Fano 234.0, pair
corr 0.0599. Regime ordering still reproduced.

## Why the criterion was wrong for these parameters

We evaluated Brunel diffusion-approximation mean field directly
(meanfield_round2.py, fixed-grid quadrature, no simulation data).
Self-consistent fixed point at g=5, eta=2: rate 35.99 Hz, mean
input mu=22.00 mV, fluctuation sigma=5.30 mV, predicted ISI
CV=0.5316. Mean input sits above threshold 20 mV, so firing is
partly mean driven, not purely fluctuation driven, and theory
itself does not predict CV above 0.7 here. Our simulation rate
37.6 Hz is close to the 36.0 Hz fixed point. Simulation CV 0.42
is below the mean-field 0.53, consistent with residual population
synchrony from fixed delay, delta synapses and finite size, which
also inflates population Fano: pair correlation near 0.01 across
10,000 neurons mathematically gives population count variance far
above independent firing. Fano below 10 would need pair
correlation roughly below 0.001 at this population size.

So round one wording, CV near 1 and Fano near 1 as the AI
signature, was a textbook simplification that does not hold at
Brunel original parameters in our implementation or in his mean
field. Corrected here, not hidden. What is reproduced: balanced
rate near 35 to 38 Hz, weak pair correlation, regime ordering.
What is not: textbook irregularity statistics.

## Failures

Criterion failed, recorded above. A first mean-field attempt with
nested adaptive quadrature was too slow under shared CPU and was
replaced by fixed-grid quadrature. No other failures hidden.

## Next step

Two honest options, criterion fixed before running either.
One: alpha synapses with tau_syn=0.5 ms as in the NEST Brunel
variant, plus delay heterogeneity as a labelled model change, test
whether CV rises toward mean-field 0.53 and Fano falls, without
claiming original Brunel parameters. Two: move to the working
memory bump attractor and leave AI statistics as a documented
discrepancy. Success criterion for option one: CV at least 0.50
with pair correlation below 0.02, or the gap is reported again.
