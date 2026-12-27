# Physics lane report, round five, Great Mysteries Lab

Date: 27 December 2026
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
  branch structure directly and benchmarks a hook-aware decoder
  weighting. No new orbit and no new decoder claimed.

## 1. Branch structure measured: fold at +4.031e-5, pitchfork at -1.211e-4

Round four stalled at delta = 4.0297e-5 and could not say whether
the symmetric branch folded, bifurcated, or ended. The stall had
two causes, both fixed here: the scaling degeneracy (period free)
made the bordered Jacobian singular, and DOP853 shooting was too
slow under shared CPU to take small steps. Round five uses a
reduced general parametrisation (centre of mass and momentum zero
by construction, fixed period, phase and rotation conditions,
pseudo-arclength, analytic Jacobian) with a C RK4 flow, state
transition matrix and delta sensitivity (round5_flow.c, 16,000
steps). Key points were verified independently with DOP853 at
rtol 1e-12: closures 9.5e-13 to 1.8e-11, multipliers agree to the
digits shown below.

Positive delta is a fold. Continuing past the round four endpoint,
delta reaches a maximum and turns back:

| point | delta | deciding angle | max modulus |
|---|---:|---:|---:|
| last stable | 4.03006e-5 | 0.0723 deg | 1.00002 |
| first unstable, after fold | 4.03001e-5 | 0 | 1.00439 |
| unstable symmetric | 4.00045e-5 | 0 | 1.02262 |
| unstable symmetric | 1.27650e-5 | 0 | 1.08417 |

Angle-squared fit on the stable side gives critical delta
4.0311e-5, (lambda - 1) squared fit on the unstable side gives
4.0316e-5, maximum delta observed 4.03006e-5. We report the fold
at delta = 4.031e-5, replacing the round four estimate of about
4.03e-5 to 4.1e-5 with a measured crossing. The unstable symmetric
branch continues to negative delta (max modulus 1.183 at
delta = -1.81e-4). Eigenvector perturbation at the fold returns to
the symmetric orbit (asymmetry below 1e-12): no asymmetric branch
leaves the fold.

Negative delta is a pitchfork. The stable symmetric branch
continued to negative delta loses stability where the deciding
angle reaches zero, and the symmetric branch continues unstable:

| point | delta | deciding angle | max modulus |
|---|---:|---:|---:|
| stable symmetric | -1.10944e-4 | 1.0565 deg | 1.00000 |
| last stable | -1.15944e-4 | 0.7481 deg | 1.00000 |
| first unstable symmetric | -1.20944e-4 | 0 | 1.00136 |
| unstable symmetric | -1.80943e-4 | 0 | 1.04857 |

Three fits agree: angle squared -1.2111e-4, (lambda - 1) squared
-1.2123e-4, asymmetry squared on the asymmetric branch -1.2082e-4.
Pitchfork at delta = -1.211e-4. So the stable symmetric
figure-eight exists for delta roughly between -1.211e-4 and
+4.031e-5, a window of width 1.61e-4 in the third mass, and the
two ends are different bifurcations.

The asymmetric branch connects to the pitchfork, not the fold.
Continued backward from the round two orbit at delta = 0.001
(asymmetry 0.173, max modulus 1.319), asymmetry falls smoothly:
0.092 at delta = 1.91e-4, 0.055 at delta = -8.3e-6 (interpolated
0.057 at delta = 0), 0.019 at delta = -1.074e-4, reaching the
symmetric branch at the pitchfork. It is unstable everywhere
measured (max modulus 1.031 to 1.319). Branch switching works at
the pitchfork: perturbing the symmetric point at
delta = -1.10944e-4 along the deciding eigenvector by 0.01 to
0.04, either sign, converges at fixed delta to the asymmetric
orbit with asymmetry 0.01630 and max modulus 1.02663, matching
the continued branch. A first switch attempt on the wrong side of
the pitchfork (delta = -1.259e-4, where no asymmetric orbit
exists) returned to the symmetric orbit and is recorded in the
code history of this round.

Failures recorded: the first round five corrector (period free,
DOP853) timed out at 280 s with smallest singular value 8e-13;
one asymmetric continuation step jumped onto the near-symmetric
branch past the pitchfork and was identified by its asymmetry
floor of 0.0009, then discarded in favour of the refined fits.

## 2. QEC d = 7 with hook-aware reweighted matching

Same one-sector circuit model as round four. The reweighted
decoder builds a space-time graph with edge weights minus log
probabilities of the single-fault mechanisms producing exactly
that defect pair, enumerated from the fault locations: spatial
per-edge probability 5p/3, temporal 7p/3, diagonal hook 2p/3
(south direction only, from the east, north, west, south CNOT
order). Pair cost is the Dijkstra shortest path, correction is
the xor of mechanism error sets along the path, matching is exact
MILP in both decoders, and both decode identical fault
realisations (paired). Four and six defect hook hyperedges are
not represented; their probability mass is about 21 percent of
the total single-fault mass at d = 7 and is reported in the JSON.

Criterion fixed before the run: pooled d = 7, p = 0.002 and
0.003, reweighted failures fewer than unweighted, and d = 7
reweighted rate below d = 5 at both p. Criterion met.

| d | p | trials | unweighted | reweighted | discordant u-only / r-only |
|---:|---:|---:|---:|---:|---:|
| 5 | 0.002 | 2000 | 0.01200 | 0.01050 | 4 / 1 |
| 5 | 0.003 | 2000 | 0.02550 | 0.01900 | 15 / 2 |
| 7 | 0.001 | 2000 | 0.00050 | 0.00000 | 1 / 0 |
| 7 | 0.002 | 2000 | 0.00400 | 0.00250 | 3 / 0 |
| 7 | 0.003 | 1000 | 0.02100 | 0.00700 | 15 / 1 |
| 7 | 0.005 | 500 | 0.07000 | 0.04600 | 16 / 4 |

Pooled d = 7 criterion points: 29 unweighted failures against 12
reweighted in 3,000 paired trials. The gain grows with p, as
expected when hook correlations matter more. This is not a
threshold measurement: one sector, small distances, hyperedges
ignored.

Independent check: every single fault decoded deterministically.
At d = 3 both decoders fail on exactly the 27 logical mechanisms
of round four (weighted factor 9.0); at d = 5 and d = 7 neither
decoder fails on any single fault (400 and 784 mechanisms). The
first QEC run timed out at 1,500 s during d = 7, p = 0.003;
checkpointed rows were kept and that point was rerun at 1,000
trials, p = 0.005 at 500, stated in the JSON.

## Failures and limits

- Branch results are numerical continuation, not proof. Critical
  deltas are fit estimates bracketed by converged points.
- Linear stability only, one mass direction (m3 = 1 + delta,
  m1 = m2 = 1).
- QEC is one-sector circuit noise, hyperedge hook mechanisms
  ignored in the weighting, no threshold claim.

## Next step

1. Two-parameter continuation: stability window in (m2, m3) to
   map the fold and pitchfork curves.
2. QEC hyperedge-aware decoding or correlated matching at d = 7,
   criterion fixed before the run.
3. Critical deltas and circuit rates as Circuit Doctor fixtures.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for literature search, hypothesis generation, code and
computation. All statements, code and data needed to check the
result are published with this note. Errors are ours. We claim only
the level of verification stated.
