# Engineering (civil, mechanical, electrical): first attack

Accounting first: solved 0, claims 0, spent $0, earned $0, nothing posted.
AI assistance declared: Muse (Meta AI) used for code, computation and drafting
under Muhammad Haseem Ajaz direction. Toy models only. No safety signoff, no
design claim, nothing here is fit to build or energise.

## Why this lane, what is actually open

Two classic engineering calculations where exact checks exist, so a small lab
can verify itself instead of asserting:

1. Civil and mechanical: least volume truss (Michell problem). Ground structure
   method turns it into a primal and dual pair of linear programmes, global
   optimum guaranteed for the chosen ground structure, exact solutions known
   only for specific cases. Literature checked 27 Dec 2026: Bolbotowski,
   Lewinski and Sokol on Michell structures and ground structure LP duality;
   Sokol on large scale truss topology with selective active bars.
2. Electrical: AC power flow. Nonlinear, multiple solutions, Newton region of
   convergence can be fractal on stressed systems, DC approximation trades
   accuracy for speed and misses losses and voltage magnitudes. Literature
   checked 27 Dec 2026: Overbye, Cheng and Sun, comparison of AC and DC power
   flow models; PFDelta benchmark (NeurIPS 2025) on standardised power flow
   benchmarking as an open problem.

## Truss topology LP benchmark

Cantilever: left edge fully supported, unit downward load at right middle tip,
span to height ratio 2, equal tension and compression stress limit sigma = 1,
members allowed between nodes up to distance 2.01 grid units. Minimise volume
sum L_i |q_i| / sigma subject to equilibrium B q = f. Dual LP solved
independently: maximise f.y subject to |B^T y| <= L / sigma.

| grid | candidate members | active | volume | volume per load span | equilibrium residual | primal dual gap |
|---|---:|---:|---:|---:|---:|---:|
| 3x2 | 12 | 4 | 8.0 | 4.000 | 0 | 1.8e-15 |
| 5x3 | 49 | 13 | 16.0 | 4.000 | 4.4e-16 | 3.6e-15 |
| 9x5 | 195 | 31 | 32.0 | 4.000 | 6.7e-16 | 3.6e-15 |
| 13x7 | 437 | 70 | 48.0 | 4.000 | 1.0e-14 | 1.9e-13 |
| 17x9 | 775 | 97 | 64.0 | 4.000 | 3.3e-16 | 2.8e-14 |

Result: volume per unit load and span is exactly 4.000 at every refinement.
The coarsest ground structure already reaches the bound the finer ones cannot
beat, consistent with a dual feasible displacement field saturating at 4.
That is a checkable exact statement about this toy geometry, not a new
theorem: no literature claim is made, and the value is plausibly a known
Michell bound for this aspect ratio.

Honest limits: stress only. No buckling, no displacement limit, no self
weight, no joint cost, no multiple load cases, equal tension and compression
limits. Real design is governed by exactly the omitted constraints. Active
member count grows with refinement (4 to 97) at constant volume, so the LP
optimum is highly non unique in layout, a known degeneracy.

## AC power flow benchmark

Three bus toy grid, slack 1.0 pu, PQ loads 0.8 + j0.35 and 0.6 + j0.25 pu,
lines r/x 0.02/0.06, 0.03/0.09, 0.025/0.07 pu. Newton from flat start,
numeric Jacobian.

- Converged, max mismatch 2.4e-15 pu.
- Voltages: 1.0000, 0.9594, 0.9582 pu. Angles: 0, -0.0443, -0.0462 rad.
- Losses 0.03031 pu on 1.4 pu load, about 2.2 percent. Power balance
  residual at machine precision.
- DC approximation: max angle error 0.00535 rad (about 10 percent of the
  angle itself), voltage error 0.0418 pu by construction, losses invisible.
  Matches the literature warning in miniature: DC is close on angles, blind
  on voltage and losses.

Honest limits: one tiny unstressed case, flat start, no PV buses, no limits,
no contingencies. Nothing about solver speed or stressed convergence is
measured yet.

## Failure recorded

First run crashed: installed SciPy 1.11 result object has no eqlin_marginals
attribute. Fixed by solving the dual LP independently, which is a stronger
check anyway. Recorded, not hidden.

## Next criterion, fixed in advance

- Truss: add buckling style compression penalty or displacement constraint
  and show volume rises above 4.000 per load span by a measured amount, or
  vary aspect ratio and map volume per load span against the dual bound.
- Power flow: IEEE 14 bus style case from public data if obtainable through
  allowed routes, DC error table per bus, plus load scaling to the nose point
  where Newton fails, iteration count reported.
- Either result must keep exact checks: equilibrium residual, primal dual
  gap, power mismatch and balance, all printed.

Files: analysis.py, results.json in this folder.
