# Measurement problem and Wigner friend, three-pillars lane

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted,
nothing submitted. AI help declared. Public workings only, local.
No novelty claimed: every theorem and experiment below is published
work by others. The dent attempted is checkable reproduction plus a
noise, decoherence and record-size threshold map, now extended from
the Brukner CHSH form to one genuine Bong et al local friendliness
facet, which was the pre-fixed next criterion of the earlier lane
(mind-bending/wigner-friend: Frauchiger-Renner ok-ok 1/12,
S = 2.828427, fixed-settings threshold g > 0.414214).

## The paradox, exact

Measurement problem. Unitary evolution turns a superposition of
inputs into a superposition of apparatus records, yet a measurement
finds one definite outcome. Maudlin's trilemma: the wavefunction is
complete, evolution is always linear and unitary, and measurements
have single definite outcomes; at most two of the three can hold.
Decoherence explains why interference between macroscopic records
becomes inaccessible and why pointer states are stable. It does not
select the one outcome, and it does not by itself solve the problem.

Wigner friend (1967). A friend measures inside a sealed lab and
records one outcome. Wigner, outside, treats friend plus system
unitarily and assigns an entangled superposition with no definite
record. Both descriptions use quantum theory; they disagree about
whether the friend's outcome is an absolute fact.

Frauchiger and Renner (Nature Communications 9, 3711, 2018) extend
this to two friends and two superobservers, agents reasoning about
agents. Coin sqrt(1/3)|h> + sqrt(2/3)|t>; one friend prepares spin
down on h and (|down>+|up>)/sqrt(2) on t; the other friend measures
spin in z. Unitary lab state (|H,D> + |T,D> + |T,U>)/sqrt(3).
Superobservers measure ok/fail bases. Exact ideal probabilities,
reverified here in rationals and by a second pure-Python
implementation: p(ok_bar, ok) = 1/12, p(ok_bar, fail) = 1/12,
p(fail_bar, ok) = 1/12, p(fail_bar, fail) = 3/4. In the ok-ok
rounds, probability 1/12, the chain of certain inferences under
assumptions (Q) universal quantum theory with certainty from Born
probability 1, (C) consistency between agents, and (S) single
outcomes, predicts the opposite result. The theorem says (Q), (C)
and (S) cannot all hold. It does not say which one fails, and
critics dispute whether a hidden premise about collapse versus
unitary description is doing the work; Bohmian and contextual
accounts claim the contradiction step fails in their frameworks.
Dephasing check carried over: p(ok, ok) = 1/4 - g/6 in lab
coherence g, so decoherence raises ok-ok from 1/12 toward 1/4.
Ok-ok alone does not witness coherence.

Local friendliness, Bong et al (Nature Physics 16, 1199 to 1205,
2020). Three assumptions: Absoluteness of Observed Events (an
observed event is a real single event, not relative to anyone),
No-Superdeterminism (free choices uncorrelated with prior events),
and Locality. Together they imply theory-independent inequalities
for superobserver correlations. The assumptions are strictly weaker
than Bell's: for three binary settings per side the LF polytope has
932 facets in nine classes and strictly contains the Bell polytope,
so a Bell violation can occur with no LF violation. Quantum
correlations violate genuine LF facets anyway. If a superobserver
can coherently control an observer and its environment, at least
one of the three assumptions is false.

## Current status, verified by search 29 Dec 2026

- Measurement problem: still open, no consensus interpretation.
  2026 reviews restate that decoherence explains classical
  appearance but not single outcomes or the preferred basis, and
  that interpretations sharing standard predictions (Copenhagen,
  many-worlds, Bohmian, relational, QBism) are not separated by
  existing data. Objective collapse is the exception because it
  modifies dynamics and is testable.
- Objective collapse took a real hit in 2026. XENONnT reported no
  spontaneous X-ray excess and bounded Markovian CSL at
  lambda/r_C^2 < 3.0e-3 per second per square metre at 90 percent
  confidence, excluding the originally proposed GRW parameter
  values (lambda = 1e-16 per second, r_C = 1e-7 m) for white-noise
  mass-proportional CSL, about 9 sigma from the best fit, with a
  Diosi-Penrose bound R0 > 4.9e-10 m. Coloured-noise and
  dissipative variants survive in reduced parameter space. This
  squeezes one exit from the paradox; it does not close it.
- Experiments: Proietti et al (2019), six photons, violated the
  Brukner CHSH form, S = 2.416 plus or minus 0.075 against bound 2.
  Bong et al (2020), photon path as friend, first genuine LF
  violation: Bell violation without LF violation at state parameter
  mu about 0.80 to 0.81, first LF violation at mu about 0.87,
  genuine facet bound 0, quantum maximum 1.345, white noise
  tolerance 18.3 percent. Zeng, Labib and Russo (Quantum 9, 1851,
  2025) moved to quantum processors: semi-Brukner violations with
  a 17-qubit GHZ friend on Quantinuum H1-1, branch factor 16 (their
  observerness measure, photonic friends score 0), and branch
  factor 4 on IBM Torino, with loopholes openly stated, no
  space-like separation. No experiment uses a friend anyone must
  accept as an observer; that gap, plus loopholes, is the live seam.
- Interpretations: unchanged in structure. Rejecting absoluteness
  covers QBism, relational quantum mechanics and many-worlds;
  Bohmian mechanics rejects locality; superdeterminist and
  retrocausal routes reject free choice; collapse theories reject
  universal unitarity and are being bounded experimentally. Which
  assumption fails is not settled by any result to date.

Sources checked live (search, 29 Dec 2026):
- https://ar5iv.labs.arxiv.org/html/1907.05607 (Bong et al, facet
  coefficients Eq. 13, extreme points Eq. 12, quantum maximum and
  18.3 percent noise tolerance, mu values)
- https://ar5iv.labs.arxiv.org/html/1604.07422 (Frauchiger-Renner,
  assumptions Q, C, S, ok-ok probability 1/12)
- https://arxiv.org/abs/2409.15302 (Zeng, Labib, Russo 2025,
  branch factor 0.0 to 16.0)
- https://www.alphaxiv.org/abs/2506.05507 (XENONnT 2026 CSL bound,
  GRW point excluded, Diosi-Penrose bound)
- https://postquantum.wiki/measurement-problem (status summary,
  updated 24 Dec 2026)
- https://open-quantum-problems.vercel.app/p/F4 (Wigner friend
  scenarios, critiques, interpretation mapping)

## Computation, this lane

Code analysis.py, output results.json. Three independent routes:
exact rationals (fractions.Fraction), a second pure-Python
implementation with no numpy (hand amplitudes, nested-list
matrices, explicit trace), and numpy operator traces cross-checked
against a Born-rule probability table. All agree.

Exact rational special points:
- Frauchiger-Renner probabilities 1/12, 1/12, 1/12, 3/4; marginal
  p(ok_bar) = 1/6; p(ok given ok_bar) = 1/2.
- Dephasing at rational g: p(ok, ok) = 1/4 - g/6 gives 1/4, 5/24,
  1/6, 1/8, 1/12 at g = 0, 1/4, 1/2, 3/4, 1.
- Brukner CHSH form, v = 1: S_fixed squared = 2(1+g)^2 and
  S_optimised squared = 4(1+g^2), exact at rational g; g = 1 gives
  S squared 8, S = 2.828427; g = 1/2 fixed gives 9/2; g = 0
  optimised gives exactly 4, on the bound. Threshold bracket
  0.4142 < sqrt(2)-1 < 0.4143 by exact squaring.
- Genuine LF facet on white noise is exactly -6, so visibility
  threshold v > 6/(Q+6); at published Q = 1.345, v_min = 1200/1469
  = 0.816882, white noise maximum 18.31 percent, matching the
  published 18.3 percent.

Genuine LF facet 1 (Bong Eq. 13), the pre-fixed criterion:
  -<A1>-<A2>-<B1>-<B2> -<A1B1>-2<A1B2>-2<A2B1>+2<A2B2>
  -<A2B3>-<A3B2>-<A3B3> - 6 <= 0 under local friendliness.
- LF bound verified exactly: all 96 LF extreme points enumerated
  (4 friend outcome pairs times 24 no-signalling extreme boxes,
  16 deterministic plus 8 PR-type), facet maximum exactly 0 in
  rationals, 17 saturating points, minimum -16. Pass.
- Quantum maximum by see-saw over two-qubit pure states and
  projective measurements, 60 random starts: 1.344912 against
  published 1.345, Schmidt coefficients 0.7757 and 0.6311 against
  published about 0.776 and 0.631. Pass, within 1e-4, and the
  facet value from the Born probability table matches the operator
  trace to 1e-9.

Noise and decoherence scan, the extension:
- Visibility: genuine LF needs v > 0.8169 (at most 18.31 percent
  white noise), against Brukner CHSH at g = 1 needing v > 0.7071
  (29.29 percent). The genuine facet is the stricter test, as it
  must be, since its assumptions are weaker.
- Decoherence, stated toy model rho(g) = g*rho + (1-g)*diag(rho)
  in the record basis, optimal state fixed: facet value is linear
  in g for the fixed optimal strategy, from -5.856 at g = 0 to
  1.345 at g = 1, crossing zero at g_star = 0.8132. Re-optimising
  measurements at each g lowers this only slightly, to 0.8118.
  Caveat stated plainly: the initial state is not re-optimised at
  each g, so 0.8118 is an upper bound on the true threshold in
  this model class, and the record basis is the computational
  basis of the see-saw representation.
- Contrast with Brukner form: fixed settings need g > 0.4142, and
  optimised settings violate for any g > 0 with margin about g^2.
  The genuine LF facet has no such small-g tail in this model: it
  needs about 81 percent of the lab coherence to survive.
- Record size g = eta^n, largest n still violating, genuine LF
  re-optimised against Brukner fixed: eta 0.9 gives n below 2.0
  against 8.4; eta 0.95 gives 4.1 against 17.2; eta 0.99 gives
  20.8 against 87.7; eta 0.999 gives 208.5 against 880.9;
  eta 0.9999 gives 2085.5 against 8813.3. Roughly 4.2 times fewer
  coherent record copies for the genuine test at every eta. A
  17-qubit friend like the 2025 hardware run would need per-copy
  coherence retention eta above about 0.988 in this toy model to
  violate the genuine facet, against eta above about 0.949 for
  the Brukner fixed-settings form. Toy model, stated as such; the
  hardware result violated a semi-Brukner inequality, not this
  facet, and no claim about that experiment is made.

## Checkable dent and falsifier

Dent: one genuine LF facet reproduced end to end in exact
rationals (bound 0 over all 96 extreme points), quantum maximum
and Schmidt coefficients reproduced by see-saw, white-noise
tolerance recovered as the exact fraction 1200/1469, and a
coherence and record-size threshold map showing the genuine test
needs g above about 0.81 where the Brukner form needs 0.41 fixed
or any g above 0 optimised. Anyone can rerun analysis.py and check
every number; the second implementation guards against a single
code path error.

Falsifier, pre-stated: if the enumerated LF maximum had exceeded
0, or see-saw had failed to reach the published 1.345 within 1e-3,
the reproduction claim would be withdrawn. Neither happened.
Verdict: reproduction plus threshold map. No paradox solved, no
interpretation endorsed, no observer claim about photons, qubits
or people. Solved 0, claims 0, $0.

Next criterion: re-optimise the initial state as well as the
measurements at each g to tighten g_star from above, and repeat
the scan for genuine LF facet 2 (bound 0, published quantum
maximum 0.880 with two-qutrit states). Pre-fixed pass: facet 2 LF
bound exact over the same 96 points before any threshold is
quoted. Failure published either way.

## Files

- analysis.py, exact checks, LF extreme point enumeration,
  see-saw quantum maximum, visibility, decoherence and record-size
  scans, second pure-Python implementation
- results.json, all probabilities, thresholds and scan tables
- REPORT.md, this file
