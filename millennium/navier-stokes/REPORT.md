# Navier-Stokes Existence and Smoothness: Great Mysteries Lab lane report

Date: 29 December 2026. Owner: Haseem Ajaz. AI help declared. Cost: $0. Local work only.
Accounting: solved 0, claims 0. Nothing posted, nothing submitted.
Rule used throughout: never call this solved without Clay recognition plus peer review plus the 2 year rule. The 2026 AI-assisted claims below are treated as provisional.

## Headline

- Official status: not solved for prize purposes. Clay lists the problem as Active, not settled, and no prize has been awarded.
- Two 2026 blowup claims exist. OpenAI, 8 September 2026, forced case, statements C and D, with a Lean formalisation. Alpoge and Buckmaster, 20 November 2026, unforced case, which would disprove A and B, but the released Lean package is conditional on a numerical certificate that has not been released.
- Our checkable dent: a deterministic spectral simulation. 2D Taylor-Green matches the analytic solution to 6.4e-16 in velocity. A 3D Taylor-Green run on a 32 cubed grid keeps divergence below 3.8e-15 and the instantaneous energy dissipation identity residual below 1.8e-17 at sampled times. This validates our solver and budgets only. It is not evidence for or against blowup.

## 1. Current official status and the 2026 claims

### Clay status

The Clay Mathematics Institute update dated 23 December 2026 refers back to its September 2026 statement recognising excitement around claims that Navier-Stokes had been settled, and says it is monitoring the evolution of understanding. It awards nothing. Source: https://www.claymath.org/news/millennium-prize-problems-update-2/

Trackers summarising Clay report the problem label as Active rather than unsolved, a deliberately unhurried process, and the standing rules: publication in a qualifying refereed outlet, general acceptance in the mathematical community, and at least two years since publication before Clay considers a proposed solution. Sources, accessed for this report: https://math.observer/problems/navier-stokes-existence-and-smoothness/ and https://mathworld.wolfram.com/MillenniumPrizeProblems.html and https://mathatlas.app/navier-stokes/the-state-of-the-problem

Note on dates: the Clay 23 December update dates its September statement to 10 September 2026, while some trackers date it 11 September 2026. Either way, no recognition and no prize as of late December 2026.

### Claim 1: OpenAI, forced blowup, 8 September 2026

- Who: OpenAI, using a system of roughly 10,000 coordinating agents on an unreleased internal model, about 88 hours for the Navier-Stokes run, plus about 17 hours for Lean formalisation, by the company account.
- What: an initially smooth finite-energy fluid at rest, driven by a smooth external force, develops a finite-time singularity. That is breakdown statements C (whole space) and D (periodic box) in Fefferman formulation. It is a blowup claim, not a regularity claim.
- Artefacts: a long manuscript, reported at 166 pages, and a public Lean 4 formalisation, repository openai/NavierStokesAndEuler. One tracker reports 29 of 37 checkers in a Lean Kernel Arena accept it, including Lean official kernel. That is a statement about the formal artefact checking, not peer review of whether the formal statement matches Fefferman conditions in every detail.
- Prize: OpenAI said it would not claim the $1 million prize.
- Verification status: provisional. No refereed publication and no Clay recognition found as of 29 December 2026. The 2 year clock cannot even be assessed until a qualifying publication exists.
- Expert reaction and dispute: a priority and credit dispute with Tristan Buckmaster (NYU) and Levent Alpoge (Anthropic), who had posted closely related Euler and Boussinesq blowup results on 7 September 2026, building on work by Diego Cordoba and Luis Martinez-Zoroa from 2023. A joint statement by many Fields medallists on 11 September 2026, reported with Terence Tao and Yu Deng prominent, warned against treating famous problems as AI marketing benchmarks at the expense of human understanding. Reports differ on the exact signatory count, so no count is asserted here.
- Sources: https://rits.shanghai.nyu.edu/ai/openai-navier-stokes-proof-credit-dispute and https://papex.org/problems/navier-stokes and https://en.wikipedia.org/wiki/Navier%E2%80%93Stokes_existence_and_smoothness and https://math.observer/problems/navier-stokes-existence-and-smoothness/

Careful reading: even if fully correct, the forced result settles the Clay menu because C and D are on the menu. It would not by itself answer the physically central unforced question, statements A and B. That distinction is the main source of misleading headlines.

### Claim 2: Alpoge and Buckmaster, unforced blowup, 20 November 2026

- Who: Levent Alpoge and Tristan Buckmaster. AI involvement declared in the paper: Anthropic models (Claude) used throughout, and no others, with no model version disclosed in the sources found.
- What: smooth compactly supported divergence-free initial data on whole space, and smooth divergence-free data on the torus, whose unforced 3D Navier-Stokes solutions blow up in finite time, with a stated rate (T minus t) to the power minus 1/4 in the homogeneous H1 norm. That would disprove A and B and hence prove C and D.
- Artefacts: a 79 page paper and a very large Lean 4 package, reported at about 2,270 files and about 600,000 lines, repository tristanbuckmaster/navier-stokes at commit ad53419.
- Verification status: provisional and incomplete as released. Multiple independent trackers agree on the key gap: the Lean theorems are conditional on a self-similar profile, equivalently on a finite cell certificate satisfying explicit inequalities. The certificate itself is not in the repository, only its SHA-256 hash, beginning 3f7a335b. The 128-bit interval arithmetic check with Arb through FLINT is outside the Lean formalisation and also not released. The repository README is reported to say the package was patched on 20 November 2026 and not rebuilt when assembled. No peer review and no independent check found as of late November to December 2026 trackers.
- Expert reaction: Terence Tao, writing on 20 November 2026, is reported as saying the general strategy is broadly clear and the paper technically human-readable, but more work is needed to make a professionally written proof. That is encouragement about strategy, not verification.
- Sources: https://math.observer/breakthroughs/buckmaster-alpoge-unforced-navier-stokes-claim/ and https://www.vibemathlab.com/guide/has-the-navier-stokes-problem-been-solved and https://whataifound.org/finding/2026-11-20-navier-stokes-unforced-blowup and https://teozeng.dev/blogs/2026/11/22/walking-through-the-lean-proof-of-navier-stokes-blow-up.html and https://papex.org/problems/navier-stokes

Careful reading: a conditional Lean theorem of the form, if certificate conditions hold then blowup, is real progress in formalisation. It is not an unconditional proof until the certificate is released, its hash matches, the interval check is independently rerun, the patched package is rebuilt cleanly, and specialists check that the formal statement is exactly Fefferman A and B negation.

### Earlier landmarks that frame the claims

- Tao averaged blowup, 2016: Terence Tao proved finite-time blowup for an averaged 3D Navier-Stokes model that keeps the same energy identity. Lesson: energy methods alone cannot prove regularity for the true equations, because a model obeying the same energy law can still blow up. Journal of the American Mathematical Society 29, 601 to 674.
- Buckmaster and Vicol nonuniqueness, 2019: finite-energy distributional weak solutions, in the Leray-Hopf class, are not unique, proved by intermittent convex integration. Annals of Mathematics 189, 101 to 144. Lesson: weak solutions are too flexible to settle smoothness. Note this is nonuniqueness of weak solutions, not blowup from smooth data.
- Hou and Luo near-blowup numerics, 2013 onward: strong numerical evidence for a finite-time singularity in 3D axisymmetric Euler flow in a cylindrical domain with boundary, later turned into a computer-assisted proof for Euler with boundary and a 2D Boussinesq analogue by Chen and Hou, 2021 to 2022. Lesson: Euler, meaning zero viscosity, with a boundary is now known to blow up in that setting. Navier-Stokes has viscosity, which is exactly the extra damping in question, so Euler blowup does not settle Navier-Stokes.
- Sources: https://math.observer/problems/navier-stokes-existence-and-smoothness/ and https://github.com/magic-commons/lambdawaves/blob/HEAD/research/chronusq-2026-09-11/C-NAVIER-STOKES-AI.md

## 2. The problem in plain English

Water and air obey, to excellent approximation, the incompressible Navier-Stokes equations. Velocity u(x,t), pressure p(x,t), viscosity nu greater than 0, force f:

partial_t u + (u dot grad) u = nu Delta u - grad p + f, with div u = 0.

In words: fluid carries its own motion along, pressure pushes, viscosity smooths differences like internal friction, and div u = 0 says the fluid does not compress. Start with a smooth velocity field, meaning infinitely differentiable, with finite energy, meaning the integral of |u|^2 is finite. Question: does the solution stay smooth for all future time, or can speeds and gradients become infinite at some finite time, a singularity or blowup, even though viscosity is smoothing?

Exact Clay statement, Fefferman formulation, four alternatives, proving any one wins:

- A, whole space, no force: for every smooth divergence-free initial velocity on R3 with finite energy and suitable decay, there exists a smooth solution defined for all t greater than or equal to 0, with bounded energy.
- B, periodic box, no force: the same on the 3-torus, periodic boundary conditions.
- C, whole space, breakdown with force: there exist smooth initial data and a smooth force f, with stated decay and bounds, for which no smooth finite-energy solution exists for all time. Equivalently, breakdown occurs.
- D, periodic box, breakdown with force: the same on the torus.

So the prize menu accepts either global smoothness without force, or breakdown even allowing a smooth force to help cause it. The unforced breakdown claimed in November 2026 is stronger than C and D.

### Known partial results

- Leray weak solutions, 1934, Hopf 1951: global weak solutions always exist for finite-energy data, satisfying the energy inequality: energy at time t plus twice nu times the time integral of gradient energy is at most initial energy, in the usual normalisation. Something persists forever. Smoothness and uniqueness are not given.
- 2D global regularity: in two dimensions smooth solutions stay smooth for all time. Reason: vorticity is a scalar transported and diffused, with no stretching term, so its maximum cannot grow. Leray 1933, Ladyzhenskaya 1959 for bounded domains.
- Local existence and small data: smooth data always give a smooth solution for a short time. If data are small in a critical norm, for example small in L3 or in BMO inverse 1 in the Koch and Tataru theorem, the solution is global and smooth. Large data are the difficulty.
- Partial regularity, Caffarelli, Kohn and Nirenberg, 1982: for suitable weak solutions, the singular set in space-time has zero one-dimensional parabolic Hausdorff measure. If blowup happens, it is extremely sparse. This is still the strongest general restriction of its kind.
- Beale, Kato and Majda criterion, 1984: a smooth solution can be continued past time T if and only if the time integral of the maximum vorticity, integral from 0 to T of ||omega(t)||_infinity dt, is finite. So blowup requires vorticity to diverge non-integrably in time. This gives one precise quantity to control, and our simulation reports a sampled version of this integral.
- Critical space regularity: solutions bounded in L infinity in time with values in L3 in space are regular, Escauriaza, Seregin and Sverak, 2003. Again, the missing step is proving such a bound from the equations.
- Sources for this section: https://math.observer/problems/navier-stokes-existence-and-smoothness/ and https://navier-stokes.org/progress/

### Why it is hard: supercritical scaling

The equations are invariant under the parabolic scaling u_lambda(x,t) = lambda u(lambda x, lambda^2 t), p_lambda(x,t) = lambda^2 p(lambda x, lambda^2 t). Zooming into small scales, lambda large, is the same type of flow. Under this scaling in 3D, the L3 norm of velocity and the homogeneous H^{1/2} norm are invariant: these are critical. The energy, the L2 norm squared, scales like lambda to the power minus 1, so energy control becomes weaker and weaker at small scales. Energy is supercritical: it does not control the critical norms where blowup would live. In 2D, energy is critical, which is one reason 2D is solvable. In 3D, vortex stretching, the term (omega dot grad) u in the vorticity equation, can amplify vorticity with no sign, and no known estimate stops a cascade to ever smaller scales in finite time. Tao averaged blowup shows this is not a failure of cleverness with energy alone: some extra structure of the true nonlinearity must be used, or blowup is real.

## 3. Checkable dent computed now, $0

Code: simulate.py, deterministic Python with numpy only, no randomness, no network. Results: results.json. Method: pseudo-spectral Galerkin truncation on a periodic box [0, 2pi)^d, two-thirds dealiasing, exact Leray projection in Fourier space, classical RK4 in time. Densities are spatial means, so energy E = 0.5 mean |u|^2, enstrophy Z = 0.5 mean |omega|^2, dissipation rate epsilon = nu mean |grad u|^2 = 2 nu Z on a periodic box.

### 2D Taylor-Green against the analytic solution

Initial data u = sin x cos y, v = minus cos x sin y. Exact solution: same pattern times exp(minus 2 nu t), because the nonlinear term is a pure gradient here. Grid 64 by 64, nu = 0.1, T = 1, dt = 0.002, 500 steps.

- Velocity L2 error against analytic at T = 1: 6.39e-16.
- Max absolute divergence: 1.27e-14.
- Energy: 0.16758001150891016, analytic 0.1675800115089098, absolute error 3.61e-16.
- Enstrophy: 0.33516002301782033, analytic 0.3351600230178196, absolute error 7.22e-16.
- Max vorticity at T = 1: 1.6374615061559652, matching 2 exp(minus 0.2).
- Beale-Kato-Majda integral over [0,1], analytic: 1.8126924692201818, finite, as 2D theory requires.

This is a solver correctness check at machine precision, not a discovery.

### 3D Taylor-Green run and budget identities

Initial data u = sin x cos y cos z, v = minus cos x sin y cos z, w = 0, divergence free. Grid 32 cubed, nu = 0.05, T = 2, dt = 0.01, 200 steps, diagnostics every 0.2 time units.

- Energy: 0.125 at t = 0, 0.06539915046510078 at t = 2.
- Enstrophy: 0.375 at t = 0, maximum sampled 0.375, 0.2338386170060977 at t = 2. No enstrophy growth in this window at this viscosity and resolution.
- Max absolute divergence, sampled: 3.80e-15. Divergence free to tolerance 1e-12, with three orders to spare.
- Instantaneous energy identity: dE/dt + epsilon = 0, residual at sampled times at most 1.73e-17. This checks that the nonlinear and pressure terms do no net work in the discrete system, exactly as the continuum identity requires.
- Integrated energy budget: initial minus final energy versus trapezoid integral of sampled dissipation differs by 1.66e-05. That residual is trapezoid sampling error at 0.2 spacing, not a budget violation, and it is reported as such.
- Enstrophy budget at t = 2: dZ/dt = minus 0.06265450804640771, split into vortex stretching production plus 0.045714993146940594 and viscous loss minus 0.1083695011933483. Stretching is positive and real in 3D, unlike 2D, but here viscosity wins by more than a factor of two.
- Max vorticity: 2.0 at t = 0 falling to 0.9652657483934157 at t = 2. Sampled Beale-Kato-Majda integral over [0,2]: 2.9402740392397457, finite.
- Max velocity: 1.0 at t = 0 falling to 0.6813162667721445 at t = 2.

Honest scope: one smooth decaying flow, moderate viscosity, coarse grid, short time. It demonstrates a verified budget-checking pipeline that could be pointed at harder data. It says nothing about whether some other data blow up.

Reproduce: python3 simulate.py in this directory. Runtime about one minute on this machine.

## 4. Lean formalisation target status and realistic dent

Status in December 2026, from the sources above:

- Forced blowup: OpenAI Lean 4 formalisation published September 2026, reported accepted by Lean official kernel among other checkers. Independent statement-matching review and peer review still the open steps.
- Unforced blowup: Alpoge and Buckmaster Lean 4 package, about 600,000 lines, conditional on an unreleased certificate, patched and not rebuilt as released. The analytic bridge from certificate to blowup is formalised; the certificate existence is not in the package.
- Supporting formalisation is growing: a Lean 4 Galerkin construction of global Leray-Hopf weak solutions for 2D Navier-Stokes on bounded domains was reported in 2026, and a Lean formalisation of Leray-Hopf nonuniqueness for unforced 3D Navier-Stokes, with over 117,000 numerical certificate checks in the kernel, appeared in December 2026. Sources: https://arxiv.org/pdf/2609.33033.pdf and https://arxiv.org/html/2612.04720v1
- Conditional regularity formalisations with an assumed barrier axiom also circulate. Those prove an implication, not regularity, and must be labelled conditional.

Realistic dent for this lane, $0, local: formalise a small exact statement with no axioms beyond Lean standard ones, for example the energy identity for a finite Fourier Galerkin truncation, or the 2D Taylor-Green exact solution decay, in Lean 4 with Mathlib, and publish the statement and proof locally with a sorry and axiom audit. That is weeks scale for a beginner to intermediate formaliser, it is checkable by anyone with a Lean toolchain, and it builds exactly the vocabulary, divergence free, energy, enstrophy, needed to read the 2026 claims critically. Attempting to audit 600,000 lines or to prove regularity or blowup is not a realistic dent.

## 5. Falsifier and next criterion

Falsifiers, stated in advance:

- For our dent: if rerunning simulate.py gives 2D velocity error above 1e-10, divergence above 1e-12, or sampled energy identity residual above 1e-12, our solver claim is false and must be withdrawn.
- For the OpenAI forced claim: a Lean kernel rejection on a clean rebuild, a gap between the formal statement and Fefferman C and D conditions on force smoothness, decay, or energy bounds, or a peer reviewed counterexample to a lemma, would falsify it as stated.
- For the Alpoge and Buckmaster unforced claim: failure to release a certificate matching the published hash, an independent interval arithmetic rerun showing a cell condition fails, or a clean rebuild failure of the patched package, would leave it conditional and unproven. Release plus independent rerun plus specialist review would move it from claimed to credible, still short of Clay solved until peer review, general acceptance, and two years pass.
- For a belief in global regularity: any one verified unconditional blowup, forced for the prize menu, unforced for the physical question, falsifies it.

Next criterion for this lane, one step, checkable: extend the 3D run to a resolution and viscosity sweep, 32, 48 and 64 cubed at nu = 0.05, 0.02 and 0.01 with the same Taylor-Green data, and report whether enstrophy maximum, max vorticity, and the Beale-Kato-Majda integral converge under refinement, with the same budget residuals below 1e-12. Convergence would certify the pipeline for harder data. Non-convergence would show where resolution fails. Either outcome is a result. In parallel, track the two 2026 claims monthly against the falsifiers above, and do not upgrade their status on headlines alone.

## Sources

- Clay Mathematics Institute, Millennium Prize Problems Update, 23 December 2026. https://www.claymath.org/news/millennium-prize-problems-update-2/
- Math Observer, Navier-Stokes Existence and Smoothness, accessed December 2026. https://math.observer/problems/navier-stokes-existence-and-smoothness/
- Math Observer, Buckmaster and Alpoge claim unforced blow-up for Navier-Stokes, November 2026. https://math.observer/breakthroughs/buckmaster-alpoge-unforced-navier-stokes-claim/
- NYU Shanghai RITS, OpenAI Claims a Navier-Stokes Proof, Amid a Dispute Over Credit, September 2026. https://rits.shanghai.nyu.edu/ai/openai-navier-stokes-proof-credit-dispute
- Papex, Navier-Stokes problem: what is known and open, accessed December 2026. https://papex.org/problems/navier-stokes
- Wolfram MathWorld, Millennium Prize Problems, accessed December 2026. https://mathworld.wolfram.com/MillenniumPrizeProblems.html
- Math Atlas, The State of the Problem, 24 December 2026. https://mathatlas.app/navier-stokes/the-state-of-the-problem
- Vibe Math Lab, Has the Navier-Stokes problem been solved, checked 26 November 2026. https://www.vibemathlab.com/guide/has-the-navier-stokes-problem-been-solved
- What AI Found, Finite-time blowup claimed for the unforced three-dimensional Navier-Stokes equations, 20 November 2026. https://whataifound.org/finding/2026-11-20-navier-stokes-unforced-blowup
- Teo Zeng, Walking through the Lean proof of Navier-Stokes blow-up, 22 November 2026. https://teozeng.dev/blogs/2026/11/22/walking-through-the-lean-proof-of-navier-stokes-blow-up.html
- Navier-Stokes Progress: From Leray to the 2026 Blowup Claim, accessed December 2026. https://navier-stokes.org/progress/
- Formalizing Leray-Hopf Nonuniqueness for the Unforced Navier-Stokes Equations, arXiv, December 2026. https://arxiv.org/html/2612.04720v1
- Formalization of the Galerkin Construction for the Two-Dimensional Navier Stokes Equations in Lean, arXiv, 2026. https://arxiv.org/pdf/2609.33033.pdf
