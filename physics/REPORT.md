# Physics lane report, Great Mysteries Lab

Date: 26 December 2026
Owner: Muhammad Haseem Ajaz
Status: local calibration work only. Nothing published, submitted or sent.

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Money spent: $0
- Money earned: $0
- Verification level reached: Level 2 for the reproductions below, meaning
  independent checks agree. No new orbit, decoder or threshold is claimed.

## 1. Three-body figure-eight orbit

Method: equal masses, G = 1, Chenciner-Montgomery initial conditions
x1 = (0.97000436, -0.24308753), x2 = -x1, x3 = (0, 0),
v3 = (-0.93240737, -0.86473146), v1 = v2 = -v3/2. Integrated with scipy
DOP853 at rtol = atol = 1e-13 over the known period T = 6.32591398.
Code: three_body.py. Results: three_body_results.json. Plot: three_body.png.

Numeric results:

- Closure error after one period, full state norm: 7.54e-08
- Closure error, position part: 5.02e-08
- Closure error, velocity part: 5.63e-08
- Independent check at looser tolerance 1e-10: closure 6.09e-08, same order,
  so the residual is set by the 8-digit initial conditions, not the integrator.
- Energy: -1.2871419918, maximum absolute drift over one period 2.04e-12
- Angular momentum: 0 at start, maximum absolute value 2.70e-12

Stability scan: antisymmetric velocity kicks to bodies 1 and 2, so total
momentum stays zero, 10 magnitudes from 1e-04 to 0.50, 6 directions each,
integrated for 5 periods and classified by maximum radius and minimum pair
distance.

- Kicks up to 0.075: all 6 directions bounded and near-periodic over
  5 periods. Median maximum radius rises from 1.08 at kick 1e-04 to 1.30
  at kick 0.075.
- Kick 0.19: breakdown. Of 6 directions, 2 bounded near-periodic, 1 close
  encounter, 1 bounded wide, 2 escaped.
- Kick 0.50: 4 bounded wide, 2 escaped, none near-periodic.
- One-period closure grows in proportion to kick size for small kicks,
  median closure about 49.8 times the kick from 1e-04 to 0.011. That is a
  linear phase and shape response, not instant chaos: the orbit deforms
  and drifts in phase, but stays bounded until kicks near 0.1 to 0.2.

Honest reading: this reproduces a known orbit and maps where this family
of perturbations stops being gentle. It is not a new family and not a
stability proof. The classification thresholds are ours and coarse, the
horizon is only 5 periods, and only one perturbation family was scanned.

## 2. Quantum error correction decoder benchmark

Method: independent bit-flip noise, perfect syndrome measurement.
Repetition code, distances 3, 5, 7, 9, majority decoder, 40,000 Monte Carlo
trials per point, checked against the exact analytic logical rate.
Toric code, qubits on edges of a d by d torus, distances 3, 5, 7, vertex
syndromes, defect matching by exact branch-and-bound with a node cap and
greedy plus 2-opt fallback. A logical error is a residual cycle with odd
winding in x or y. Trials: 6,000 per point at d = 3 and 5, 3,000 at d = 7.
Code: qec_benchmark.py. Results: qec_results.json. Plot: qec_benchmark.png.

Repetition code, logical error rate at p = 0.05, exact values:
d = 3: 0.00725, d = 5: 0.00116, d = 7: 0.00019, d = 9: 0.00003.
Monte Carlo matched the analytic curve everywhere, maximum absolute
difference 0.00165 across all 16 points.

Toric code, logical error rate by physical error rate p:

| p | d = 3 | d = 5 | d = 7 |
|---|---:|---:|---:|
| 0.01 | 0.00000 | 0.00000 | 0.00000 |
| 0.03 | 0.02383 | 0.00450 | 0.00167 |
| 0.05 | 0.05833 | 0.03667 | 0.01867 |
| 0.08 | 0.14483 | 0.13700 | 0.11000 |
| 0.10 | 0.22767 | 0.22617 | 0.23100 |
| 0.12 | 0.30050 | 0.33550 | 0.37433 |

The curves cross near p = 0.09 to 0.10, the expected neighbourhood for a
matching decoder under bit-flip noise, and below the crossing larger
distance wins clearly, for example at p = 0.03 the logical rate falls by
about 14 times from d = 3 to d = 7. This is a sanity result, not a
threshold measurement: distances are small, trials are few, syndrome
measurement is perfect, and only bit flips are modelled.

Independent check: at d = 3, p = 0.05, exact enumeration of all 2^18 error
patterns gives logical rate 0.06127. Monte Carlo gives 0.05833 with
standard error 0.00303, inside 3 standard errors. The syndrome of every
correction was also verified against the defect set in testing, with zero
mismatches, and no single error at any distance caused a logical failure.

Connection to Circuit Doctor: this benchmark is exactly the kind of test
harness Circuit Doctor needs. A circuit that claims to implement error
correction should be scored the same way, syndrome checks first, then
logical error rate against physical error rate at several distances, with
an exact small case as a regression test. The repetition and toric curves
here can become Circuit Doctor fixtures, and the Urdu Quantum lesson can
explain the crossing point in plain language: below threshold, bigger
codes protect better, above it, they fail faster.

## Failures and limits

- First versions of both scripts were too slow under shared CPU and were
  stopped and rewritten leaner. The three-body scan was cut from 10 periods
  to 5 and from 120 kicks to 60.
- The first toric decoder used greedy matching above 12 defects and
  degraded badly at d = 7, logical rate 0.199 at p = 0.08. Exact
  branch-and-bound matching fixed it to 0.110, with greedy fallback in
  only 0.3 percent of trials at that point and 4.7 percent at p = 0.12.
  High p, large d points are still partly decoder-limited.
- Figure-eight closure is limited by 8-digit published initial conditions.
  A Newton refinement of the initial state is needed before claiming
  closure below 1e-08.
- No circuit-level noise, no measurement errors, no leakage, no correlated
  errors. Real thresholds will be worse.

## Next 14-day steps

1. Newton-refine the figure-eight initial conditions and period, target
   closure below 1e-12, then extend the stability scan to 50 periods and
   position perturbations, with a Lyapunov-style separation measure.
2. Reproduce one more known family, for example a Broucke or
   Henon-type orbit, with the same checker, so the pipeline is proven on
   more than one orbit before hunting for candidates.
3. Add measurement errors and repeated syndrome rounds to the toric
   benchmark, distance 3, 5, 7, 9, and a proper Blossom matching
   implementation so no point is decoder-limited.
4. Turn the QEC curves into Circuit Doctor regression fixtures with a
   short Urdu explanation draft for Haseem to approve.
5. Literature check before any candidate claim: compare any orbit or
   decoder number against published catalogues and state the exact
   difference, or park it.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for literature search, hypothesis generation, code and computation.
All statements, code and data needed to check the result are published with
this note. Errors are ours. We claim only the level of verification stated.
