# Physics lane report, round four, Great Mysteries Lab

Date: 26 December 2026
Owner: Muhammad Haseem Ajaz
Status: local work only. Nothing posted or submitted by this lane.
Parent agent declares workings publicly.

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Money spent: $0
- Money earned: $0
- Verification level: Level 2 reproductions and benchmarks with
  independent checks. The unequal-mass figure-eight family is known
  (Doedel et al. 2003, Galan et al. 2002). This round measures where
  it loses linear stability and benchmarks circuit-level noise.
  No new orbit and no new decoder claimed.

## 1. Critical delta: about 4.03e-5, not 9.7e-5

Round three bracketed stability loss between delta 3e-5 and 1e-3
and extrapolated about 9.7e-5 from the multiplier angle at delta
1e-5 and 3e-5. That extrapolation was wrong because the angle falls
much faster than angle-squared-linear far from the endpoint.

Pseudo-arclength continuation in the symmetric section
(round4_continuation2.py, analytic Jacobian, SVD Gauss-Newton,
DOP853 rtol 1e-12) converged at every point below with closure
below 1.2e-9:

| delta | deciding angle, degrees | verdict |
|---:|---:|---|
| 3.0000e-5 | 2.6354 | stable |
| 3.2000e-5 | 2.5398 | stable |
| 3.4599e-5 | 2.3694 | stable |
| 3.7978e-5 | 1.9705 | stable |
| 4.0173e-5 | 1.0016 | stable |
| 4.0297e-5 | 0.4100 | stable |

Beyond 4.0297e-5 no corrector converged: symmetric-section,
general-state (round4_branch.py) and eigenvector-perturbed shooting
all stall at closure floors between 7.7e-7 and 6.0e-5. The round
two orbit at delta 0.001 is asymmetric, so the symmetric branch
ends or bifurcates near here and the asymmetric branch was not
reached this round. Angle-squared fits give critical delta
4.03e-5 (last two points), 4.06e-5 (last three), 4.22e-5 (all
six). We report about 4.03e-5 to 4.1e-5 as an estimate, with a
hard stable point at 4.0297e-5 and the round three unstable point
at 1e-3. That replaces the round three estimate of 9.7e-5, which
is corrected here publicly. Mass equality to about 1 part in
25,000 keeps the figure-eight linearly stable in this direction.

Failures recorded: the full-state bordered system of
round4_continuation.py has smallest singular value 5e-13 from
redundant constraints and stalls; a multiplier-selection threshold
hid the 0.41 degree pair in one checkpoint and was corrected by
recomputation; analytic Jacobians were verified against finite
differences to about 2e-7 per column.

## 2. QEC circuit-level noise, d = 3 and 5

Model, one Pauli sector stated plainly: Z errors on edge qubits,
X-type vertex stabilisers, explicit extraction circuit with four
CNOTs per stabiliser in east, north, west, south order. Noise
probability p at every location: idle data flip, ancilla
preparation flip, measurement flip, and each CNOT fault split
equally among ancilla-only, data-only and both. An ancilla fault
propagates through the remaining CNOTs onto the remaining data
qubits, the hook error. R = d noisy rounds plus a final perfect
round, exact MILP matching, unweighted Manhattan space-time
distance. Hook correlations make that weighting suboptimal and it
was not reweighted. Code: round4_qec_circuit.py. Results:
round4_qec_results.json. Greedy fallback 0 everywhere.

| p | d = 3 logical | d = 5 logical |
|---:|---:|---:|
| 0.0005 | 0.01225 | 0.00000 |
| 0.0010 | 0.03025 | 0.00300 |
| 0.0015 | 0.04125 | 0.00550 |
| 0.0020 | 0.05375 | 0.01200 |
| 0.0030 | 0.08050 | 0.02450 |
| 0.0050 | 0.13425 | 0.07650 |

Trials 4,000 at d = 3 and 2,000 at d = 5; standard errors in the
JSON, largest 0.00594. Distance 5 beats distance 3 at every p
tested, so no crossing is seen up to p = 0.005 in this one-sector
model. That is not a threshold measurement: one sector, unweighted
matching, small distances, and p is per location across 72
locations per round at d = 3 and 200 at d = 5, so rates are not
comparable with the phenomenological p of rounds two and three.
Single hook faults can already cause logical errors at d = 3:
27 single-fault outcomes, total weight 9.0, are logical, which is
why the d = 3 rate is linear in p at small p instead of quadratic.

Independent check: d = 3, R = 1, p = 0.005 exact logical rate by
dynamic programming over all 72 fault locations is 0.04630,
against Monte Carlo 0.04615 plus or minus 0.00148 in 20,000
trials, inside 3 standard errors. A first exact run used a
translation-canonical decoder cache and gave a wrong 0.1077; the
direct state sum exposed it, the cache was removed, and the wrong
number is recorded in the JSON note rather than hidden.

## Failures and limits

- No converged orbit between delta 4.03e-5 and 1e-3 this round.
  Critical delta is an estimate from angle fits, bracketed below
  by a stable point, not a measured crossing.
- Linear stability only, one mass direction.
- QEC is one-sector circuit noise with unweighted matching.
  No d = 7, no reweighted decoder, no threshold claim.

## Next step

1. Branch switching with a properly bordered system to reach the
   asymmetric branch and measure the crossing directly.
2. Circuit noise at d = 7 with hook-aware reweighted matching,
   success criterion fixed before the run.
3. Critical delta and circuit rates as Circuit Doctor fixtures.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for literature search, hypothesis generation, code and
computation. All statements, code and data needed to check the
result are published with this note. Errors are ours. We claim only
the level of verification stated.
