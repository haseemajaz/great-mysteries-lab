# Yang-Mills Existence and Mass Gap: Great Mysteries Lab lane report

User: Haseem Ajaz. Date: 29 December 2026. Cost: $0. Local public work only.
No posting. No submission. AI help declared.
Accounting: solved 0, claims 0. Nothing in this report is a solution claim.

Rule used throughout: never call this solved without Clay recognition plus
peer review plus the Clay two year rule. All 2026 claims below are treated
as provisional.

## Headline

Clay still lists the full problem as Unsolved, checked 23 December 2026 by
the status source below, and the Clay problem page itself was read on
28 December 2026. The big 2026 movement is on the existence half only:
an AI produced Lean construction was positively assessed on 10 November 2026
under a stated existence criterion. The mass gap, uniqueness of the
infinite volume limit, and a Wilson loop area law are explicitly not
established by that assessment. A later December 2026 conditional mass gap
preprint is author claimed and conditional, not independently verified here.

Our own checkable dent is a small deterministic SU(2) lattice toy. It checks
the code against exact limits and shows area law behaviour at one coupling,
but its correlator has no clean effective mass plateau. It proves nothing
about the continuum theory.

## 1. Official status and 2026 claims, verified 29 December 2026

### Clay official position

- Clay problem page, read 28 December 2026: quantum Yang-Mills is the
  foundation of most of elementary particle theory, its mathematical
  foundation is still unclear, the mass gap has been found by experiment and
  confirmed by computer simulations, but it has not been understood
  theoretically. Source: https://www.claymath.org/millennium/yang-mills-the-maths-gap/
- Status tracker dated 23 December 2026: Clay lists the full problem as
  Unsolved; the October construction received a positive assessment under a
  specified existence criterion; the positive physical mass gap remains open.
  Source: https://yangmills.qft.org/research/status/
- Clay rules, revised 26 September 2018: before Clay considers a proposed
  solution it must be published in a qualifying outlet, at least two years
  must have passed since publication, and it must have received general
  acceptance in the global mathematics community.
  Source: https://www.claymath.org/millennium-problems/rules/

So even a correct future proof would not be called solved by us on
announcement. It would need qualifying publication, two years, general
acceptance, and Clay recognition.

### 2026 AI assisted claims

| Claim | Date | What is claimed | Mass gap? | Verification status |
|---|---|---|---|---|
| OpenAI existence construction, shepherded by a group chaired by David Gross | Announced 26 October 2026; Lean assessment 10 November 2026 | A relativistic QFT satisfying the Wightman axioms arises as a scaling limit of 4D Wilson lattice gauge theory, for any simple compact gauge group, under the group stated existence criterion | No. Explicitly not proved. Uniqueness of infinite volume limit also not proved | Provisional but serious: clean Lean rebuild, axiom audit and Comparator checks reported; group says it does not yet fully understand the proof; no Clay recognition; no qualifying peer reviewed publication identified |
| Alpoge and Sussman, Claude assisted | Posted 9 November 2026; Lean added 20 November 2026 in secondary reports | Construction at short distances, extending Balaban programme, about 1,400 pages | No progress reported | Provisional. Secondary summaries of Quanta reporting on 9 December 2026 say long distance uniqueness and mass gap remain open |
| MathePhysics, Peev and Dogra | Public from 10 November 2026 | Continuum limits of renormalised Wilson loop correlations on a 4D torus, finite box, weak coupling | Not claimed | Provisional and weaker for Clay: finite volume torus is not R4, and a 25 November 2026 summary says not yet independently verified |
| Shabir et al conditional mass gap | 23 December 2026 author story; arXiv preprint | Conditional proof that a gap bound at fixed physical scale persists to the continuum, with Lean archive claimed by authors | Conditional only; authors say tasks remain for a fully unconditional proof | Provisional. Author written Science X Dialog story, not independent verification. Lean claims are author claims until rebuilt and statement audited by others |

Sources for the table:

- Yang-Mills group assessment, 10 November 2026, based on Lean code submitted
  in late October 2026: in their judgment it proves a Wightman QFT can be
  constructed as a scaling limit of 4D Wilson lattice gauge theory for any
  simple compact gauge group; it does not prove uniqueness of the infinite
  volume limit or a mass gap; clean rebuild, axiom audit and Comparator check
  passed; they do not claim to fully understand the proof yet.
  https://raw.githubusercontent.com/yang-mills-group/YM/main/docs/assessment-1.pdf
- Status summary with the same scope limits and the 23 December 2026 Clay
  Unsolved check: https://yangmills.qft.org/research/status/
- Claims table as of 25 November 2026, including MathePhysics finite torus
  scope and verification state:
  https://www.vibemathlab.com/guide/has-the-yang-mills-mass-gap-been-solved
- Secondary summary of Quanta reporting dated 9 December 2026: short distance
  construction done in the AI proofs, long distance step incomplete, neither
  construction makes progress on the mass gap.
  https://explainx.ai/blog/ai-yang-mills-partial-solution-quanta-what-is-proved-what-is-not-december-2026
- Conditional claim author story, 23 December 2026:
  https://phys.org/news/2026-12-ai-conditional-proof-yangmills-mass.html

Reading rule: a Lean kernel check proves the formal statement that was
encoded, subject to definitions matching the intended problem. It does not
by itself prove that the encoded statement is the Clay statement, and it
does not replace peer review, general acceptance, or Clay recognition.

## 2. The problem in plain English, and the exact statement

Plain English: the strong force is described by Yang-Mills theory. Its
classical waves would travel at light speed, like light itself, so naively
there should be massless particles and a long range force. In reality the
strong force is short range and its lightest pure glue particle, a glueball,
is heavy. The problem asks for a rigorous mathematical construction of the
quantum theory in four dimensional spacetime, and a proof that every
excitation above empty space costs at least some fixed positive energy.
That minimum energy is the mass gap.

Exact Clay statement, Jaffe and Witten official description: prove that for
any compact simple gauge group G, a non-trivial quantum Yang-Mills theory
exists on R4 and has a mass gap Delta greater than 0. Existence includes
establishing axiomatic properties at least as strong as those cited in the
official description, meaning Wightman axioms in Minkowski space or
Osterwalder-Schrader axioms in Euclidean space, with reconstruction between
them. The Hamiltonian H, with vacuum energy normalised to 0, must satisfy:
spectrum of H is contained in {0} union [Delta, infinity), for some
Delta greater than 0, with finite supremum of such Delta. The vacuum is
Poincare invariant and unique up to phase in the official formulation.
Example groups: SU(2) and SU(3). SU(3) is the strong force group. U(1),
electromagnetism, is not simple and is excluded: free light has no gap.
Official description PDF: https://www.claymath.org/wp-content/uploads/2022/06/yangmills.pdf

Key words unpacked:

- Non-trivial: the theory is not just empty space or a free field in disguise.
  It must interact, with short distance behaviour matching asymptotic freedom.
- Exists on R4: infinite volume, continuum, no lattice spacing left. A finite
  box or a finite lattice is a regulator, not the target.
- Mass gap: no states at all with energy strictly between 0 and Delta.
  Equivalently, correlations of local observables decay at least like
  exp(-C times distance) for any C below Delta. A mass parameter in a
  gauge fixed propagator does not count. The gap is about physical,
  gauge invariant states.

## 3. Known partial results

- Finite lattice existence is easy by comparison. On a finite lattice the
  Wilson theory is a finite dimensional integral over compact link variables
  with Haar measure. It exists, and the Wilson action has reflection
  positivity, which is the Euclidean route to a Hilbert space and a transfer
  matrix. The hard part is removing the regulator: lattice spacing to 0 and
  volume to infinity, in the right order, with uniform control.
- Strong coupling lattice regime: at fixed lattice spacing and small beta,
  cluster and character expansions give confinement style area law decay and
  a lattice mass gap. This is a statement about the regulated theory. As the
  spacing shrinks, beta must grow by asymptotic freedom, leaving the regime
  where those expansions converge. A gap in lattice units that shrinks to 0
  at the right rate is exactly what a physical gap looks like, so the real
  task is a uniform bound in physical units, not positivity at one spacing.
- Two and three dimensions: stochastic quantisation constructions exist in
  finite volume. Chandra, Chevyrev, Hairer and Shen renormalised the 2D and
  3D stochastic Yang-Mills heat flow so the dynamics is gauge covariant in
  law and projects to a Markov process on gauge orbits. Review: Chevyrev,
  Journal of Mathematical Physics 63, 091101, 2022.
  https://arxiv.org/pdf/2202.13359
  These are super-renormalisable dimensions. Four dimensions is the marginal,
  renormalisable case, and the methods do not directly extend.
- Asymptotic freedom: Gross and Wilczek, and independently Politzer, 1973.
  The one loop beta function coefficient for pure SU(N) makes the coupling
  shrink at short distances. This tells us how to take the continuum limit,
  beta to infinity as spacing to 0, and it explains why the mass scale is
  invisible in perturbation theory: a physical mass behaves like
  exp(-constant / g^2), whose Taylor series at g = 0 is identically zero.
  Background source: https://mathatlas.app/yang-mills/asymptotic-freedom
- Lattice glueball numbers, numerical evidence: Morningstar and Peardon,
  1999, pure SU(3) gauge theory, anisotropic lattices, spacings 0.1 to 0.4 fm:
  lightest glueball m(0++) = 1730(50)(80) MeV, m(2++) = 2400(25)(120) MeV,
  with 13 glueballs below 4 GeV. This is strong numerical evidence for a gap
  near 1.7 GeV in pure SU(3), after continuum and infinite volume
  extrapolation by numerical methods. It is not a proof: extrapolations,
  scale setting, and finite volume corrections are controlled numerically,
  not bounded rigorously for the full spectrum.
  https://arxiv.org/pdf/hep-lat/9901004
- Four dimensional phi^4 triviality, the warning example: Aizenman and
  Duminil-Copin, Annals of Mathematics 194, 2021, proved scaling limits of
  critical 4D Ising and lambda phi^4 lattice models are Gaussian. A continuum
  limit can exist and still be trivial. For Yang-Mills, asymptotic freedom
  points the other way, but non-triviality of any constructed limit still has
  to be proved, for example through the stress tensor, operator product
  expansion, or trace anomaly behaviour. This is part of what the 2026
  existence assessment examines.
  https://annals.math.princeton.edu/2021/194-1/p03

## 4. Why it is hard: the barriers

1. Continuum limit. Infinitely many short distance degrees of freedom must be
   controlled uniformly as spacing goes to 0. Balaban renormalisation group
   programme is the classical route; the 2026 AI constructions build on it.
2. Infinite volume limit and uniqueness. Taking volume to infinity may give
   different limits along different subsequences, or a mixture of phases.
   The 2026 assessment extracts a subsequence and component theories.
   Equality of all phases is open. Without uniqueness, which theory has the
   gap is not even pinned down.
3. Infrared control, the mass gap itself. Short distance construction does
   not bound long distance correlations. A gap needs uniform exponential
   decay of correlations in physical units, for all local gauge invariant
   observables, in the same limit. Clustering with no rate is not enough:
   a theory can cluster and still have arbitrarily light excitations.
4. Triviality risk. As phi^4 shows, a limit can collapse to a free field.
   The construction must prove it is genuinely interacting Yang-Mills, not
   Gaussian noise with the right symmetries.
5. Reflection positivity and reconstruction. Euclidean correlations must
   satisfy Osterwalder-Schrader axioms, especially reflection positivity, so
   they reconstruct to a relativistic quantum theory with positive norm
   states, a Hamiltonian, and a spectrum in which a gap can even be stated.
   Approximations that break reflection positivity break the bridge.
6. Gauge invariance. Physical states are gauge invariant. Gauge fixed
   quantities can show a mass like scale while the physical spectrum is
   something else. Every estimate must survive projection to gauge invariant
   observables.

## 5. Our checkable dent, computed now, $0

Code: lattice_su2_toy.py. Output: results.json. Deterministic seed 20261229.
numpy only. Runtime about 2.5 minutes on this machine.

Setup: SU(2) Wilson lattice gauge theory, lattice 4 x 4 x 4 x 8, periodic,
direction 3 is time. Links stored as unit quaternions, so (1/2) Tr U is the
scalar part. Action S = beta sum over plaquettes (1 - (1/2) Tr U_p),
beta = 4 / g^2. Metropolis proposals left multiply a link by a random SU(2)
element with angle drawn from a centred normal distribution. Updates are
vectorised over fixed direction and fixed site parity subsets. Links in one
subset never appear in each other staples, so the vectorised update is exact.

Exact checks built in:

- Detailed balance: proposal angle density is even, so q and its inverse are
  proposed with equal density. Metropolis acceptance min(1, exp(-dS)) then
  satisfies detailed balance for exp(-S).
- Staple delta S against full action recomputation, 30 random trials:
  maximum absolute error 1.23e-12. The fast update computes the same action
  change as the definition.
- Link unitarity: maximum deviation of link norm from 1 is 2.22e-16.
- Beta 0 exact limit: plaquette expectation is exactly 0. Measured
  0.000624 plus or minus 0.000590 block standard error, consistent with 0.

Results, 500 measurements each at beta 0.8 and 2.2 after thermalisation,
block standard errors from 20 blocks:

| Quantity | beta 0.8, strong coupling | beta 2.2, intermediate |
|---|---|---|
| Plaquette mean | 0.195720 plus or minus 0.000384 | 0.569187 plus or minus 0.001634 |
| Acceptance rate | 0.750 | 0.438 |
| Wilson loop 1x1 | 0.195591 | 0.568390 |
| Wilson loop 1x2 | 0.038546 | 0.339812 |
| Wilson loop 2x2 | 0.001080 | 0.135216 |
| Wilson loop 2x3 | 0.000329 | 0.055627 |
| Area law fit sigma, lattice units | 1.319, R squared 0.955 | 0.461, R squared 0.998 |
| Slice correlator C(1)/C(0) | 0.00165 | 0.1108 |
| Effective mass from C(0), C(1) | 6.41, noise dominated | 2.20, no plateau, see below |

Strong coupling comparison at beta 0.8: series P = beta/4 - beta^3/96 plus
higher order lattice terms gives 0.194667. Measured 0.195720. Difference
0.001054, which is 2.74 block standard errors and about 0.54 percent. The
leading coefficient beta/4 is exact, since at beta 0 the derivative of the
plaquette mean is Var((1/2) Tr U_p) = 1/4 for SU(2). The residual is the
expected size of omitted higher order terms at beta 0.8, so the code passes
this check at truncation accuracy, not at exact equality. At beta 2.2 the
same series gives 0.439, far from 0.569, as it must: the series is a strong
coupling expansion and beta 2.2 is outside its useful range.

Wilson loop area law at beta 2.2: log W against area for areas 1, 2, 2, 3, 4, 6
fits a line with slope -0.461 and R squared 0.998. That is area law behaviour
on this small lattice, consistent with confinement style decay at fixed
spacing. At beta 0.8 the fit is poorer, R squared 0.955, because the larger
loops are near the noise floor.

Correlator decay at beta 2.2: spatial plaquette slice operator connected
correlator C(dt) for dt 0 to 4 is
8.51e-4, 9.43e-5, 3.41e-5, 2.71e-5, 5.61e-6.
It decays, but successive effective masses are about 2.20, 1.02, 0.23, then
up again. There is no plateau. A cosh fit over dt 1 to 3 gives m = 0.721 in
lattice units, but with this shape that number is a fit artefact, not a
measured glueball mass. We do not claim a mass gap extraction from this toy.
At beta 0.8 the correlator falls to noise immediately, as expected when the
lattice mass is large.

Toy limits, plainly: one small lattice, spatial extent 4, so R = 2 loops
already reach half the box. One spacing per beta, no continuum extrapolation,
no infinite volume extrapolation, SU(2) not SU(3), pure gauge, no fermions,
no rigorous error bounds, autocorrelations handled only by blocking. This
dent checks that our lattice code obeys exact limits and reproduces known
qualitative behaviour. It is not evidence for or against the Clay statement
beyond that sanity level, and it makes no continuum claim.

## 6. Lean formalisation target status and a realistic dent

Status: the frontier moved in 2026. The OpenAI existence construction is
already a large Lean artefact: the assessment reports a clean rebuild of
9,470 modules, an inventory of 250,319 declarations with no project axioms
and no sorryAx references, and Comparator checks against independently
formulated targets. Rebuilding or imitating that at our scale is not a
realistic dent, and copying its statement without understanding the
definitions would add nothing.

Realistic dent for this lab, in order:

1. Statement skeleton with no sorry: define, in Lean, a finite lattice SU(2)
   or SU(3) Wilson measure, plaquette observable, and reflection positivity
   for one time reflection on a small finite lattice. Prove positivity for
   observables supported on one side. This is finite dimensional and
   checkable, and it is the exact bridge concept the continuum theory needs.
2. Mass gap definition target: formalise the spectral statement
   spectrum(H) contained in {0} union [Delta, infinity) for a self adjoint
   Hamiltonian, and prove the elementary equivalence with exponential decay
   of correlations for a finite dimensional transfer matrix toy. Finite
   dimension makes the gap automatic and computable, which teaches exactly
   why the continuum uniform bound is the whole difficulty.
3. Comparator style discipline: any future claim we record must ship with a
   pinned statement file, an axiom audit showing only standard axioms, and a
   clean rebuild log. No sorry, no extra axioms, definitions reviewed against
   Jaffe and Witten wording.

Criterion for calling the Lean dent done: clean build from scratch, axiom
audit printed, zero sorry, and the statement file readable in one sitting.

## 7. Falsifier and next criterion

Falsifiers for our toy, stated before any rerun:

- If a rerun with a different seed puts the beta 0 plaquette more than
  5 block standard errors from 0, or the staple delta S check fails above
  1e-9, the code is wrong and all numbers are withdrawn.
- If the beta 0.8 plaquette moves outside 0.1957 plus or minus 0.004 on a
  larger lattice at the same beta, our strong coupling comparison or update
  is wrong, since finite volume effects at beta 0.8 should be tiny.
- If log Wilson loop against area at beta 2.2 on a larger lattice is not
  approximately linear for areas up to 6, the area law reading was a small
  volume artefact.
- The correlator plateau criterion already failed on this lattice. Any future
  mass number from this lab must show at least three successive effective
  masses agreeing within errors before it is reported as a mass.

Next criterion, the smallest step that would count as progress for this lane:
rerun at beta 2.2 and beta 2.4 on 6 x 6 x 6 x 12 with a smeared spatial
plaquette operator, and test whether m / sqrt(sigma) is stable between the
two couplings within errors, with a visible effective mass plateau. Stable
dimensionless ratio under change of spacing is the lattice shadow of a
physical mass. Unstable ratio means we are measuring lattice artefacts.

For the Clay lane itself, the next criterion is external: watch for
qualifying peer reviewed publication of any 2026 construction, independent
rebuilds, and any uniform infrared estimate on the same family of theories.
Until then: existence half positively assessed but provisional, mass gap
open, Clay Unsolved, solved 0, claims 0.

## Files

- REPORT.md, this file.
- lattice_su2_toy.py, deterministic toy code, seed 20261229.
- results.json, full numerical output including Wilson loops, correlators,
  fits, and exact check values.

## Source list with dates

- Clay Mathematics Institute, Yang-Mills and the Mass Gap problem page,
  read 28 December 2026. https://www.claymath.org/millennium/yang-mills-the-maths-gap/
- Jaffe and Witten, Quantum Yang-Mills Theory, official problem description.
  https://www.claymath.org/wp-content/uploads/2022/06/yangmills.pdf
- Clay Millennium Prize rules, revised 26 September 2018.
  https://www.claymath.org/millennium-problems/rules/
- Yang-Mills group, Validation of the OpenAI Yang-Mills construction,
  10 November 2026. https://raw.githubusercontent.com/yang-mills-group/YM/main/docs/assessment-1.pdf
- Status tracker, 23 December 2026. https://yangmills.qft.org/research/status/
- Claims summary, 25 November 2026.
  https://www.vibemathlab.com/guide/has-the-yang-mills-mass-gap-been-solved
- Secondary summary of Quanta reporting, 9 December 2026.
  https://explainx.ai/blog/ai-yang-mills-partial-solution-quanta-what-is-proved-what-is-not-december-2026
- Shabir et al conditional claim author story, 23 December 2026.
  https://phys.org/news/2026-12-ai-conditional-proof-yangmills-mass.html
- Morningstar and Peardon, glueball spectrum, 1999.
  https://arxiv.org/pdf/hep-lat/9901004
- Chevyrev, Stochastic quantisation of Yang-Mills, 2022.
  https://arxiv.org/pdf/2202.13359
- Aizenman and Duminil-Copin, marginal triviality, Annals of Mathematics,
  2021. https://annals.math.princeton.edu/2021/194-1/p03
- Asymptotic freedom background. https://mathatlas.app/yang-mills/asymptotic-freedom
