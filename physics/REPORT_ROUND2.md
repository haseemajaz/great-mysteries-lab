# Physics lane report, round two, Great Mysteries Lab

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
  independent checks. No new orbit family and no new decoder claimed.
  The unequal-mass orbits below belong to a family known since
  Doedel et al. 2003 and Galan et al. 2002, found again by our own
  continuation code. That is a pipeline proof, not a discovery.

## 1. Three-body: finer stability boundary

Method: same antisymmetric velocity kicks and same classification as
round one, 8 directions, 5 periods, magnitudes 0.075 to 0.19.
Code: round2_three_body.py. Results: round2_three_body_results.json.

| kick | near-periodic | wide | close | escaped | median max radius |
|---:|---:|---:|---:|---:|---:|
| 0.075 | 6 | 2 | 0 | 0 | 1.425 |
| 0.09 | 6 | 2 | 0 | 0 | 1.460 |
| 0.10 | 5 | 2 | 1 | 0 | 1.449 |
| 0.11 | 5 | 2 | 0 | 1 | 1.443 |
| 0.12 | 5 | 2 | 1 | 0 | 1.514 |
| 0.13 | 5 | 1 | 0 | 2 | 1.516 |
| 0.14 | 3 | 1 | 1 | 3 | 4.466 |
| 0.15 | 4 | 1 | 0 | 3 | 2.155 |
| 0.165 | 2 | 3 | 0 | 3 | 2.676 |
| 0.19 | 2 | 2 | 0 | 4 | 4.844 |

Reading: first escape at kick 0.11, first close encounter at 0.10,
majority no longer near-periodic at 0.14. The boundary for this
perturbation family over 5 periods sits near kick 0.11 to 0.14, not
at a single sharp value, and direction matters. Round one said all
6 of its directions were near-periodic at 0.075. With 8 different
directions, 2 of 8 are already wide at 0.075, so round one overstated
how gentle 0.075 is. Classification thresholds are ours and coarse,
horizon is only 5 periods.

## 2. Three-body: unequal-mass continuation by shooting

Equal-mass refinement first: symmetric parameters a = 0.97000405,
b = -0.24309087, c = -0.93241000, d = -0.86472815, period
6.3259188969, closure error 9.11e-11, down from 7.54e-08 in round
one. The residual is now integrator and least-squares tolerance,
not the 8-digit published initial conditions.

Continuation: masses (1, 1, 1 + delta), full-state Levenberg-damped
Newton shooting with analytic variational equations, centre of mass
and momentum fixed at zero, phase condition, weak period anchor.
Period stays 6.3259188969 at every step because the orbit rescales,
energy absorbs the change. That is the scaling freedom of the
Newtonian problem, not a coincidence.

| delta | closure error | energy | max radius | min pair distance |
|---:|---:|---:|---:|---:|
| 0.001 | 1.46e-10 | -1.287859 | 1.082 | 0.615 |
| 0.005 | 1.66e-10 | -1.290729 | 1.085 | 0.540 |
| 0.01 | 1.34e-10 | -1.294315 | 1.088 | 0.484 |
| 0.02 | 1.70e-10 | -1.301481 | 1.095 | 0.406 |
| 0.03 | 2.84e-10 | -1.308640 | 1.101 | 0.347 |
| 0.04 | 2.78e-10 | -1.315791 | 1.107 | 0.299 |
| 0.05 | 2.32e-10 | -1.322936 | 1.113 | 0.257 |

Angular momentum stayed below 2e-12 in magnitude at every step.
Initial states for every step are in the results JSON, so anyone can
reintegrate and check closure independently.

Novelty check, done before any novelty language: unequal-mass
figure-eight continuations are known. Galan et al. 2002 studied
figure-eight stability with unequal masses and Doedel et al. 2003
obtained periodic orbits from the figure-eight as one mass varies,
both cited in Li, Li and Liao's unequal-mass survey:
https://academic.oup.com/pasj/article/70/4/64/4999993?login=false&utm_id=97760_v0_s00_e0_tv4
The same literature notes the stable mass region of the figure-eight
is very narrow, about 1e-5:
https://ar5iv.labs.arxiv.org/html/2007.10184
So our delta up to 0.05 orbits are periodic solutions of a known
family, and most are probably linearly unstable. We have not computed
Floquet multipliers, so we claim existence by closure only, nothing
about stability. Next step is exactly that Floquet computation,
which decides whether any of these orbits is physically interesting.

Failures recorded: the round-one symmetric ansatz cannot close for
unequal masses, closure stuck near 0.009 at delta 0.001. Undamped
Newton shooting diverged to a trivial near-zero period. Finite
difference shooting was too slow under shared CPU. Damped Newton
with analytic variational equations is what worked.

## 3. QEC: measurement errors added, exact matching decoder

Model: phenomenological noise. R = d noisy syndrome rounds, data
qubits flip with probability p per round, syndrome bits misreported
with probability q = p, one final perfect round. Defects are
syndrome changes, matched in space-time. Matching is exact:
branch-and-bound for small defect counts, integer programming
(scipy HiGHS) above 16 defects, greedy only as a comparison.
Code: round2_qec.py. Results: round2_qec_results.json.
Trials: 8,000 at d = 3, 4,000 at d = 5, 2,000 at d = 7.

Logical error rate, exact matching, greedy fallback fraction 0 at
every point:

| p = q | d = 3 | d = 5 | d = 7 |
|---:|---:|---:|---:|
| 0.01 | 0.00637 | 0.00050 | 0.00000 |
| 0.02 | 0.03200 | 0.01475 | 0.00700 |
| 0.03 | 0.07950 | 0.07500 | 0.07350 |
| 0.05 | 0.23963 | 0.37575 | 0.52300 |

The three curves cross near p = 0.03, where all three distances give
about 0.075. Below the crossing larger distance wins clearly, at
p = 0.02 the rate falls from 0.03200 to 0.00700 from d = 3 to d = 7.
Above it larger distance fails faster. This matches the literature
phenomenological threshold near 3.3 percent for toric codes with
noisy repeated syndrome measurements:
https://arxiv.org/html/2605.17230
It is a sanity result at small distances, not a threshold
measurement. Standard errors are in the results JSON, largest
0.01117 at d = 7, p = 0.05.

Decoder improvement, same seed stream, exact matching against
greedy-only matching:

- d = 5, p = 0.03: exact 0.07750, greedy 0.24275. About 3.1 times
  lower logical rate.
- d = 7, p = 0.02: exact 0.00650, greedy 0.20050. About 31 times
  lower.

The first run of this benchmark used capped branch-and-bound with
greedy fallback and produced a fake picture: d = 7 worse than d = 5
at p = 0.01 and p = 0.02, greedy fallback up to 95 percent. That was
the decoder being the limit, not the code. Exact matching removed
the artefact and the crossing moved to the literature value. Any
future Circuit Doctor fixture must state the decoder exactly, or the
numbers mean nothing.

Independent check: d = 3, one noisy round, p = q = 0.03, exact
enumeration over all data-error and measurement-error distributions
gives logical rate 0.022504. Monte Carlo, 20,000 trials, gives
0.02230 with standard error 0.00104, inside 3 standard errors.

Where the decoder is still the limit: runtime, not accuracy. Exact
integer-programming matching at d = 7, p = 0.05 averaged 81.5
defects per trial and was slow under shared CPU. A real Blossom
implementation, for example PyMatching, is the right tool before
d = 9 or circuit-level noise. Matching also ignores degeneracy, so
it is not maximum-likelihood decoding.

Circuit Doctor fixture note: freeze these as regression fixtures.
Three-body: refined parameters, period 6.3259188969, closure below
1e-09, and the delta 0.05 initial state from the JSON. QEC: the
table above with exact matching named, the d = 3 exact enumeration
value 0.022504, and the greedy-versus-exact pair as a warning
fixture. A circuit claiming error correction should be scored
syndrome first, then logical rate against p at several distances,
with the decoder named in the score.

## Failures and limits

- Stability scan horizon is 5 periods and one perturbation family.
  No Lyapunov exponent and no Floquet multipliers yet.
- Unequal-mass orbits are a known family, probably mostly unstable,
  stability uncomputed. No novelty claimed.
- QEC is phenomenological noise, not circuit-level. No leakage, no
  correlated errors, no hook errors. Real thresholds will be worse.
- Exact matching by integer programming does not scale. Blossom
  matching is needed before larger distances.
- Shared CPU made every run slow. Trial counts are modest and
  standard errors are reported, not hidden.

## Next step

1. Floquet multipliers for the delta 0.001 to 0.05 orbits, to find
   where linear stability is actually lost.
2. Continue delta beyond 0.05 with smaller steps and watch minimum
   pair distance, already down to 0.257 at delta 0.05.
3. Circuit-level noise on the toric benchmark with a Blossom
   matcher, distances 3, 5, 7, 9.
4. Turn the fixtures above into Circuit Doctor regression tests.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for literature search, hypothesis generation, code and
computation. All statements, code and data needed to check the
result are published with this note. Errors are ours. We claim only
the level of verification stated.
