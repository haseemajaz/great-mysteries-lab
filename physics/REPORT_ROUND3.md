# Physics lane report, round three, Great Mysteries Lab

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
  (Doedel et al. 2003, Galan et al. 2002). This round measures its
  linear stability. No new orbit and no new decoder claimed.

## 1. Floquet multipliers: stability is lost almost immediately

Method: monodromy matrix from analytic variational equations over
one period, DOP853 at rtol 1e-12, eigenvalues are the Floquet
multipliers. Code: round3_floquet.py. Results:
round3_floquet_results.json. Masses (1, 1, 1 + delta), period
6.3259188969. Most of the 12 multipliers are trivially 1 from
symmetries and conserved quantities. The nontrivial ones decide
stability: all on the unit circle means linearly stable, any with
modulus above 1 means perturbations grow by that factor per period.

| delta | max modulus | growth per period | e-folding periods | verdict |
|---:|---:|---:|---:|---|
| 0 | 1.0000002 | none | none | linearly stable |
| 0.00001 | 1.0000001 | none | none | linearly stable |
| 0.00003 | 1.0000000 | none | none | linearly stable |
| 0.001 | 1.318672 | 1.32x | 3.62 | unstable |
| 0.005 | 1.774596 | 1.77x | 1.74 | unstable |
| 0.01 | 2.175305 | 2.18x | 1.29 | unstable |
| 0.02 | 2.774246 | 2.77x | 0.98 | unstable |
| 0.03 | 3.203669 | 3.20x | 0.86 | unstable |
| 0.04 | 3.500946 | 3.50x | 0.80 | unstable |
| 0.05 | 3.683907 | 3.68x | 0.77 | unstable |

At delta 0 the nontrivial multipliers are two unit-circle pairs at
angles plus or minus 3.032 degrees and plus or minus 107.313
degrees, so the equal-mass figure-eight is linearly stable, as the
literature says. The small-angle pair is the one that kills
stability: its angle falls to 3.005 degrees at delta 0.00001 and
2.635 degrees at delta 0.00003, heading for a collision at angle 0,
after which it splits into a real reciprocal pair, 1.318672 and
0.758339 at delta 0.001. The other pair stays on the unit circle at
every delta, its angle falling from 107.313 to 61.380 degrees at
delta 0.05.

Where exactly is stability lost? Reliable shooting brackets it
between delta 0.00003 (stable, closure 2.2e-10) and delta 0.001
(unstable, closure 2.5e-10). Extrapolating angle squared linearly
from delta 0.00001 and 0.00003 puts the collision near delta
0.000097, about 1e-4. That is an order-of-magnitude estimate, not a
measurement. It is consistent with the literature statement that
the stable mass region is very narrow, about 1e-5 to 1e-4 in mass
difference. Shooting itself stalls in between: at delta 0.00005
both damped Newton and least squares hit a closure floor of 6.0e-05
and would not converge below it, which is what an ill-conditioned
Jacobian near a bifurcation looks like. The delta 0.0001 and 0.0003
rows in the JSON are flagged unreliable for exactly this reason and
are not used for any verdict.

Physical reading: the round two orbits at delta 0.001 to 0.05 are
genuine periodic solutions and genuinely unstable. At delta 0.05 a
generic perturbation e-folds in 0.77 periods, so the orbit is a
mathematical object, not a configuration nature would keep. Only
mass equality to about one part in ten thousand keeps the
figure-eight linearly stable in this direction.

Checks, all in the JSON: determinant of the monodromy matrix within
3.5e-12 of 1 at every delta, symplectic error in canonical
coordinates below 6.4e-10, reciprocal pairing error below 7.1e-12.
Independent implementation: finite-difference state transition matrix
at delta 0.01, eps 1e-6, agrees with the variational matrix to
3.8e-08 per entry and gives max modulus 2.17530525 against
2.17530523.

## 2. QEC: exact matching extended to distance 9

No Blossom library is installed here (no PyMatching, no networkx),
so matching remains exact integer programming via scipy HiGHS. That
is exact minimum weight, only slower than Blossom. Decoder
validation: on 200 random defect sets the integer-programming
matcher and branch-and-bound enumeration gave identical total
matching weights, worst difference 0.

Model unchanged: phenomenological noise, R = d noisy rounds,
q = p, final perfect round. Code: round3_qec.py. Results:
round3_qec_results.json. Greedy fallback fraction 0 at every point,
so every number below is exact-matching decoding.

| p = q | d = 3 | d = 5 | d = 7 | d = 9 | d9 trials |
|---:|---:|---:|---:|---:|---:|
| 0.01 | 0.00637 | 0.00050 | 0.00000 | 0.00000 | 1000 |
| 0.02 | 0.03200 | 0.01475 | 0.00700 | 0.00500 | 1000 |
| 0.025 | not run | not run | not run | 0.02000 | 1000 |
| 0.03 | 0.07950 | 0.07500 | 0.07350 | 0.06750 | 400 |

d = 3, 5, 7 columns are round two. Distance 9 continues the trend:
below the crossing near p = 0.03 larger distance still wins, at
p = 0.02 the rate falls from 0.03200 at d = 3 to 0.00500 at d = 9,
and at p = 0.03 d = 9 at 0.06750 plus or minus 0.01254 is still
below the smaller distances, suggesting the crossing sits slightly
above 0.03 at these sizes, consistent with the literature
phenomenological threshold near 3.3 percent. This is a consistency
check at small distances, not a threshold measurement. At p = 0.01,
d = 9 had zero failures in 1000 trials, so the rate there is below
about 0.003 at 95 percent confidence, not measured as zero.

Runtime is the limit: 0.36 to 0.62 seconds per trial at d = 9 under
shared CPU, mean 41 to 114 defects per trial. The first run timed
out at 1700 seconds during p = 0.03 and lost its completed rows;
the script now checkpoints after every row, and the JSON records
how the table was assembled. A real Blossom implementation remains
the right tool before d = 11 or circuit-level noise.

## Failures and limits

- Shooting does not converge between delta 0.00003 and 0.001, so
  the critical delta is bracketed and extrapolated, not measured.
  Pseudo-arclength continuation is the fix.
- Linear stability only. No nonlinear stability, no Lyapunov
  exponent, one mass direction (m3 heavier, m1 = m2).
- QEC is phenomenological noise, not circuit-level. Matching
  ignores degeneracy, so it is not maximum-likelihood decoding.
  Trial counts are modest and standard errors are reported.

## Next step

1. Pseudo-arclength continuation to measure the critical delta
   where the small-angle multiplier pair collides at 1.
2. Blossom matching, then circuit-level noise at d = 3, 5, 7, 9
   with an exact-enumeration check at d = 3.
3. Floquet multipliers as Circuit Doctor fixtures: delta 0 stable,
   delta 0.01 max modulus 2.175305, finite-difference agreement
   3.8e-08.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for literature search, hypothesis generation, code and
computation. All statements, code and data needed to check the
result are published with this note. Errors are ours. We claim only
the level of verification stated.
