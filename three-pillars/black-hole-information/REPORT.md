# Black Hole Information: Paradox, Status, and a Checkable Toy

Great Mysteries Lab, three-pillars lane. Public, $0, local only. No posting,
no submission, no spend. Solved 0, claims 0, $0. AI declared.
This report reproduces known results in a toy model. It makes no black
hole claim and solves nothing.

## 1. The paradox, stated exactly

Start with matter in a pure quantum state, form a black hole, let it
evaporate completely. Three statements, each well supported in its own
domain, cannot all be true:

1. Unitarity. Quantum evolution is unitary, so a pure initial state ends
   pure. If only radiation remains, the final radiation state is pure and
   its fine-grained (von Neumann) entropy is 0.
2. Hawking semiclassical emission. Quantum field theory on the classical
   evaporating background gives radiation that is thermal mode by mode,
   each outgoing quantum entangled with an interior partner. Tracing out
   the interior, the radiation entropy grows monotonically, roughly in
   proportion to the Bekenstein-Hawking entropy already lost,
   S_BH = A / (4 G_N) in Planck units. Naive end point: a mixed final
   state with entropy of order the initial S_BH, or larger by the
   blackbody entropy flux factor 4/3. That contradicts statement 1.
   This is Hawking's 1970s information paradox.
3. Finite black hole state count. If the remaining black hole has about
   exp(S_BH) microstates and the joint black hole plus radiation state
   stays pure, then the radiation entropy can never exceed the entropy
   of the smaller side. Once S_BH has fallen below the accumulated
   radiation entropy, the radiation entropy must start falling. Page
   (1993) drew the consequence: unitary evaporation forces the radiation
   entropy to rise, peak near the Page time (roughly when half the
   initial entropy has been radiated, not half the lifetime), then fall
   back to 0. That curve is the Page curve.

So the contradiction is sharp: statement 2 says the entropy curve only
goes up; statements 1 and 3 together say it must come down. Something in
the semiclassical picture must fail, but for a large black hole the
horizon curvature is tiny, so local physics there was expected to be
ordinary. That tension is the whole problem.

The firewall sharpening (Almheiri, Marolf, Polchinski, Sully, 2012) makes
it a trilemma after the Page time. Unitarity requires a late outgoing
quantum B to be entangled with the early radiation R, so that the total
entropy can fall. A smooth horizon (equivalence principle, vacuum for a
freely falling observer) requires B to be entangled with its interior
partner B'. Monogamy of entanglement forbids B from being maximally
entangled with two independent systems at once. AMPS argued one of
unitarity, the equivalence principle, or semiclassical field theory near
the horizon must give way, and floated a high-energy firewall at the
horizon. The firewall remains controversial; a common current view is
that the hidden false assumption is exact locality in quantum gravity,
so the interior partner is not an independent system from the radiation
after the Page time. That view is not settled for all physicists.

## 2. Current status (verified by live search, 29 Dec 2026)

Established in controlled models, open in general:

- Island formula and replica wormholes (2019 to 2020). Penington, and
  Almheiri, Engelhardt, Marolf and Maxfield, computed the radiation
  entropy with the quantum extremal surface prescription
  S(R) = min over islands I of ext [ Area(partial I) / (4 G_N)
  + S_bulk(R union I) ]. Early on the empty island wins and Hawking's
  growing entropy is recovered. After the Page time a nonempty island
  inside the black hole wins, the entropy tracks the shrinking S_BH,
  and the Page curve comes out. Replica wormholes, connected saddles
  joining the replica copies in the gravitational path integral, are the
  mechanism behind the island term. Cleanest settings: JT gravity
  coupled to a nongravitating bath, and AdS black holes coupled to a
  reservoir.
- Interpretation. After the Page time, part of the interior lies in the
  entanglement wedge of the radiation. The interior degrees of freedom
  are not microscopically independent of the exterior radiation. That is
  exactly the locality assumption the AMPS argument needed, now failing
  in a calculable way inside those models, with no firewall required
  there.
- Still open. (a) A microscopic account for one evaporating
  four-dimensional, asymptotically flat black hole, including an
  explicit feasible decoder that recovers information from the
  radiation. (b) Uniqueness of the replica contour and the analytic
  continuation n to 1 in full generality. (c) How far islands extend
  beyond models with a bath or AdS boundary, though recent work argues
  islands also appear with massless gravitons and no external reservoir,
  including radiation at null infinity in asymptotically flat spacetime.
  (d) The end point of evaporation, singularity, and whether the smooth
  horizon survives in the full theory rather than in models.
- Provisional claims. Live search also surfaced recent low-authority
  pages claiming full resolutions. None was relied on here. Any such
  claim stays provisional until it survives peer review and reproduces
  the Page curve, the island limit, and the AMPS constraints in a stated
  model.

Sources used: island status assessment
https://blackhole.org/research/semiclassical-information/island-calculations-meaning/
, apologia for islands https://arxiv.org/html/2506.04311v1 , firewall
summary https://en.wikipedia.org/wiki/Firewall_(physics) , problem
overview https://math.observer/problems/black-hole-information-problem/
, island formula notes https://adscft.org/course/entanglement-geometry/islands-and-information/

## 3. Computation: extended reproduction toy

Code: analysis.py, output: results.json, same folder.
Reuse: extends ~/workspace/great-mysteries-lab/mind-bending/page_curve_demo.py
(same Haar random pure state bipartition, same Page 1993 average entropy
formula, same island min leading order). Extensions: larger dimension,
continuous island toy with Page time, second implementation recount.

Part A, Haar bipartition at total dimension D = 65536 (demo used 4096),
17 splits from 1 x 65536 to 65536 x 1, 30 to 60 trials per split, exact
von Neumann entropy from Schmidt coefficients. Results:

- Endpoints exactly 0 at both ends, as unitarity requires.
- Peak at the equal split 256 x 256: mean 5.045105 nats, Page formula
  5.045186 nats, island min leading order log 256 = 5.545177 nats.
- Max absolute difference from the Page formula over all splits:
  0.000332 nats. Symmetry between mirror splits: max difference
  0.000462 nats.
- Peak deficit log d minus Page(d, d) approaches 0.5 nat as d grows
  (checked d = 4, 16, 64, 256, 1024). The island min formula is the
  leading order; the exact random state sits half a nat below it at the
  peak. That finite size correction is a concrete, checkable number.

Part B, island toy in continuous time. S(t) = min(S_rad_thermal(t),
S_BH(t)), with Hawking mass loss giving S_BH(t) = S0 (1 - t/tau)^(2/3),
S0 = 100 nats, tau the total evaporation time.

- Entropy flux factor alpha = 1 (crude equal split): Page time at
  t/tau = 0.646447, S_BH at Page time = 0.5 S0, peak entropy 50 nats,
  naive Hawking final entropy 100 nats, island curve ends at 0.
- Alpha = 4/3 (blackbody entropy flux): Page time at t/tau = 0.568041,
  S_BH at Page time = 4/7 S0 = 0.571429 S0, peak 57.1429 nats, naive
  final 133.3333 nats, island curve ends at 0.
- Bisection Page times match the analytic solution to below 1e-9.
  Lesson kept explicit: Page time is about half the entropy, and in
  these toys 57 to 65 percent of the lifetime, because evaporation
  accelerates as the hole shrinks. Quoting "halfway" without saying
  half of what is a common error.

Part C, second implementation recount. Entropy recomputed from
eigenvalues of the reduced density matrix instead of Schmidt singular
values: max difference 1.07e-14. Page formula recomputed via harmonic
numbers H_mn - H_n - (m-1)/(2n): max difference 8.88e-16. All checks
pass; the script asserts them and writes results.json.

## 4. The checkable dent

What this lane can honestly dent, in order:

1. Done here: a reproducible, independently recounted Page curve plus
   island min toy with exact endpoints, exact peak location, the half
   nat peak deficit, and analytic Page times for two flux factors.
   Anyone can rerun analysis.py and falsify every number above.
2. Next dent, not done: replace the Haar bipartition with a dynamical
   toy (random circuit evaporation or a small SYK style model) and
   measure how the exact entropy deviates from min(S_rad, S_BH) as a
   function of S0, testing whether the deviation scales like the half
   nat constant, like 1/S0, or like log S0 corrections. That scaling is
   where toy models can still teach something about corrections to the
   island formula.
3. Explicit non-goals: no claim about real four-dimensional black
   holes, no decoder, no resolution of the firewall question. Those
   remain open in the literature as stated in section 2.

Solved 0, claims 0, $0. AI declared.
