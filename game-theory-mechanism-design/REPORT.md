# Game theory and mechanism design, lane 12

Date: 29 December 2026. Local only, nothing posted.
Accounting: solved 0, claims 0, spent $0, earned $0.
AI help declared. This is a reproduction and exact check of known
theory, calibrated for later dents. No novelty is claimed.

## Exact equilibrium checks, small cases

All with exact Fraction arithmetic in analysis.py.

- Prisoners Dilemma, T=5, R=3, P=1, S=0: unique pure Nash (D, D),
  defection strictly dominant, (C, C) Pareto dominates the Nash
  outcome. Grim trigger sustains cooperation in the repeated game
  iff discount factor delta >= (T-R)/(T-P) = 1/2.
- Stag Hunt: two pure Nash, (Stag, Stag) payoff dominant and
  (Hare, Hare) risk dominant (deviation loss products 1 vs 9),
  mixed Nash plays Stag with probability 3/4.
- Matching Pennies and Rock Paper Scissors: no pure Nash, uniform
  mixed Nash verified by exact indifference.
- Public goods, N=4, multiplier r=3, cost 1: marginal private
  return r/N = 3/4 < 1, so defection strictly dominates, yet all
  contribute pays 2 each against 0 for all defect. The dilemma
  window is exactly 1 < r < N: efficiency needs r > 1, private
  incentive needs r > N.

## Cooperation phase diagram, spatial Prisoners Dilemma

Weak PD, T=b, R=1, P=S=0, payoff summed over 8 Moore neighbours,
36x36 torus, synchronous imitate-best-neighbour (ties keep own),
then mutation with probability mu. 250 steps, mean cooperation
averaged over the last 50, 4 seeds per cell, initial cooperation
0.5, seed 20261229.

Mean cooperation fraction:

| b | mu=0 | mu=0.001 | mu=0.01 | mu=0.05 |
|---|---|---|---|---|
| 1.0 | 0.935 | 0.992 | 0.920 | 0.737 |
| 1.1 | 0.939 | 0.900 | 0.826 | 0.625 |
| 1.2 | 0.896 | 0.821 | 0.689 | 0.475 |
| 1.3 | 0.911 | 0.757 | 0.652 | 0.396 |
| 1.4 | 0.560 | 0.459 | 0.521 | 0.157 |
| 1.5 | 0.665 | 0.326 | 0.251 | 0.050 |
| 1.6 | 0.106 | 0.212 | 0.010 | 0.050 |
| 1.7 | 0.000 | 0.001 | 0.010 | 0.051 |
| 1.8 | 0.000 | 0.001 | 0.010 | 0.050 |
| 1.9 | 0.000 | 0.001 | 0.010 | 0.049 |

Cooperation = 0.5 boundary in b, by linear interpolation:
mu=0 gives 1.529, mu=0.001 gives 1.386, mu=0.01 gives 1.408,
mu=0.05 gives 1.183. Honest caveat: the band b=1.4 to 1.6 is
chaotic and seed sensitive (largest seed standard deviation in
any cell is 0.385, one monotonicity violation in b), so these
boundary numbers are indicative, not sharp constants. Above
b=1.7 cooperation survives only at the mutation floor.

Mechanism: assortment. Final CC neighbour-pair fraction divided
by x^2 (1.0 under random mixing) rises from about 1.02 at b=1.0
to 1.50 at b=1.4, mu=0.01. Cooperators survive by clustering,
not by out-earning defectors head to head.

Update rule contrast, same game, synchronous Fermi imitation of
one random neighbour with noise K: spatial boundary falls to
b=1.152 at K=0.02, 1.078 at K=0.1, 1.042 at K=0.5, and
cooperation is 0 by b=1.2. The well-mixed control at the same
payoff scale is already near 0 at b=1.05 for every K tested
(b=1.0 itself is neutral drift). So spatial structure helps
under both rules, but the size of the cooperative region is a
property of the update rule, a mechanism design choice, not of
the payoff matrix alone.

## Auctions, first price vs second price

Symmetric independent private values, Uniform[0,1], risk neutral,
n bidders. Exact theory: second price truthful bidding is weakly
dominant (max deviation gain on an exact tenths grid is 0),
revenue E[second highest] = (n-1)/(n+1). First price Bayes Nash
bid is (n-1)/n times value (first order condition exactly zero
at that bid for n=2, 3, 5, 10), revenue (n-1)/n times E[max] =
(n-1)/(n+1). Revenue equivalence holds. Both allocate to the
highest value, so expected welfare E[max] = n/(n+1) and
efficiency ratio is 1 in both. Monte Carlo, 300,000 auctions per
n, identical value draws for both formats (paired):

| n | exact revenue | MC second | MC first | paired diff z | surplus var ratio SP/FP exact | MC | Gini |
|---|---|---|---|---|---|---|---|
| 2 | 1/3 | 0.33409 | 0.33356 | -1.42 | 4 | 3.998 | 0.500 |
| 3 | 1/2 | 0.50010 | 0.50038 | 0.83 | 9 | 9.007 | 0.667 |
| 5 | 2/3 | 0.66674 | 0.66680 | 0.24 | 25 | 24.983 | 0.800 |
| 10 | 9/11 | 0.81814 | 0.81823 | 0.56 | 100 | 99.381 | 0.900 |

Fairness and risk, where the formats actually differ:

- Ex ante symmetry is identical: each bidder wins with
  probability 1/n (largest Monte Carlo deviation 0.00088).
- Ex post concentration is identical: one winner holds all
  surplus, so the surplus Gini is (n-1)/n in both formats,
  matched exactly in simulation.
- Mean winner surplus is identical, 1/(n+1) in both.
- Variance is not identical. Second price winner surplus is the
  top spacing of n uniforms, variance n/((n+1)^2 (n+2)). First
  price winner surplus is Vmax/n, variance
  1/(n (n+1)^2 (n+2)). The ratio is exactly n^2, confirmed
  above. Seller payment variance ratio is exactly 2n/(n-1),
  Monte Carlo 3.999, 3.005, 2.503, 2.214 against exact 4, 3,
  2.5, 2.222.

Verdict: under the textbook assumptions the format choice buys
no mean revenue, no efficiency and no fairness in the symmetry
or Gini sense. It only reallocates risk: second price leaves
winner surplus and seller revenue far more variable, by a
factor that grows with n. That is the design lever, and it is
invisible if only mean revenue is reported.

## Falsifier

Any exact check failing, a paired auction revenue difference
beyond 4 standard errors, a surplus variance ratio off n^2 by
more than Monte Carlo error, or imitate-best cooperation at
b=1.3, mu=0.01 falling to the well-mixed level (near zero),
would falsify the implementation or the stated theory
conditions. None occurred in this run.

## Next criterion

Break revenue equivalence on purpose: risk-averse bidders
(CRRA) or asymmetric value distributions, pre-register the
predicted sign and size of the revenue gap, then test against
the paired-draw harness here. Spatial side: asynchronous
update and a scale-free network at matched mean degree,
comparing the cooperation = 0.5 boundary in b against the
1.39 to 1.53 band found here, with more seeds in the chaotic
band b=1.4 to 1.6 before quoting any boundary to two decimals.

## Files

- analysis.py, all exact checks, phase diagram and auction code
- results.json, full numbers including per-cell seed values
- REPORT.md, this file

Run time about 15 seconds, numpy only beyond the standard
library. Assumptions that would break the auction result if
relaxed: risk aversion, asymmetric or correlated values,
budget limits, collusion, entry costs. None are in this run.
