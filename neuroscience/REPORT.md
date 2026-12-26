# Neuroscience, first attack: balanced network irregular firing

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting.

## Accounting

Solved 0, claims 0, spent $0, earned $0. Nothing posted by this lane.
No human data, no genetic data, no medical claim. Simulation only.
Reproduction only, no new theory claimed.

## Open problems, literature checked 26 Dec 2026

Consciousness theories remain contested. The Cogitate Consortium
adversarial collaboration (Nature 642, 133-142, 2025, n=256, fMRI,
MEG, intracranial EEG) tested global neuronal workspace theory
against integrated information theory with preregistered divergent
predictions. Results aligned with some predictions of each and
substantially challenged key tenets of both: lack of sustained
posterior synchronisation against IIT, lack of offset ignition and
limited prefrontal representation against GNWT. No winner declared.
Neural coding open problems include how irregular, weakly correlated
cortical firing arises, how working memory is maintained, and how
population codes represent variables. This lane starts with the
checkable one: balanced excitation and inhibition.

## Phenomenon

Cortical neurons fire irregularly, CV near 1, despite thousands of
inputs whose sum should average out. Van Vreeswijk and Sompolinsky
balance theory, and Brunel (2000, J Comput Neurosci 8, 183-208),
explain it: strong recurrent inhibition cancels excitation on
average, mean input sits below threshold, fluctuations drive spikes.
Brunel phase diagram in inhibition strength g and external drive eta
has four regimes. Reference implementations state the asynchronous
irregular case g=5, eta=2 fires near 35 Hz.

## Model

Brunel LIF network at original size in C (brunel.c): NE=10,000,
NI=2,500, CE=1,000, CI=250 fixed in-degrees, J=0.1 mV, tau=20 ms,
theta=20 mV, reset=10 mV, refractory 2 ms, delay 1.5 ms, dt=0.1 ms,
T=2,000 ms, burn 500 ms. External Poisson drive approximated as
Gaussian increments with matched mean and variance, stated plainly.
Statistics: E and I rates, mean ISI CV of E neurons, population
Fano factor in 2 ms bins, pairwise correlation of 100 E neurons in
10 ms bins.

## Results

| regime | g | eta | rate E Hz | rate I Hz | CV E | Fano 2ms | pair corr |
|---|---:|---:|---:|---:|---:|---:|---:|
| synchronous regular | 3 | 2 | 333.33 | 333.33 | 0.0007 | 835.6 | 0.2447 |
| asynchronous irregular | 5 | 2 | 37.65 | 37.73 | 0.4194 | 134.9 | 0.0128 |
| synchronous irregular fast | 6 | 4 | 58.75 | 58.97 | 0.7916 | 506.4 | 0.0123 |
| synchronous irregular slow | 4.5 | 0.9 | 5.77 | 5.82 | 0.5947 | 405.2 | 0.0988 |

Verdict: regime ordering reproduced. Balanced case rate 37.65 Hz
matches the reference near 35 Hz, CV rises from 0.0007 clock-like to
0.4194, pairwise correlation falls from 0.2447 to 0.0128. Honest
limits: CV 0.42 is below the textbook near 1, and population Fano
stays far above 1 in every regime, so residual population
oscillation remains in our implementation, likely from the Gaussian
external approximation, fixed delay and finite size. We claim a
partial reproduction, not an exact one.

## Failures

First Python attempt at NE=2,000, CE=200, J=0.2, dt=0.5 ms
(balanced_network.py) gave AI parameters rate 60.1 Hz, CV 0.328,
Fano 28.0: too fast, too synchronous. Its mean-field Siegert solver
was also wrong, predicting 3.3 Hz, and is kept as a recorded
failure, not used in conclusions. Scaling down a balanced network
breaks balance, exactly as theory warns.

## Next step

Exact Poisson external drive and synaptic filtering in C, CV and
Fano against Brunel figure values, then a working-memory bump
attractor with drift statistics. Success criterion fixed in advance:
AI regime CV above 0.7 with pair correlation below 0.02 and Fano
below 10, or the discrepancy is reported as the result.
