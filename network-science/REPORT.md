# Network science, lane 6, first attack

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
AI assistance declared. Haseem is author and director, Muse is the
declared AI tool for code, computation and drafting.

## Question

How does network topology move the phase transition of threshold
contagion, and where does the Watts vulnerable node theory succeed
or fail at finite seed fraction?

## Setup, labelled synthetic

All data are synthetic, generated in benchmark.py. No public network
data were used. Model: Watts threshold contagion. A node activates
irreversibly when at least a fraction phi of its neighbours are
active. Seeds are a random 1 percent of nodes. n = 1,600, mean
degree 4 in every topology: Erdos Renyi G(n,m), Barabasi Albert
with 2 edges per new node, Watts Strogatz ring k = 4 rewired with
beta = 0.1, and a 40 by 40 torus grid of degree 4. phi from 0.05 to
0.50 in steps of 0.025, 25 repetitions per point. Global cascade
means final active fraction at least 0.5. Empirical phi_c is the
interpolated phi where P(global) crosses 0.5, so its resolution is
limited by the 0.025 grid.

Theory: a node is vulnerable if one active neighbour suffices,
degree k at most 1/phi. Watts (2002) predicts a giant vulnerable
component in the configuration model when the branching factor
S(phi) = sum_k k(k-1) p_k rho_k / mean degree exceeds 1, with
rho_k = 1 for vulnerable degrees. Theory phi_c below is the
largest phi with S above 1, from each sampled degree distribution.

## Exact checks

Queue closure code was checked against synchronous brute force on
8 small graphs (path, cycle, star, complete, 3 by 3 torus grid, and
small ER, BA, WS), enumerating every seed subset at phi in
{0.18, 0.25, 0.34, 0.5}: 116,736 cases, 0 mismatches, 0 fixed
point or seed containment failures, 0 monotonicity failures when
adding one seed.

## Results, phi sweep

Mean final active fraction, P(global) in brackets.

| phi | ER | BA | WS | grid |
|---:|---:|---:|---:|---:|
| 0.15 | 0.981 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) |
| 0.20 | 0.980 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) |
| 0.225 | 0.981 (1.00) | 0.554 (0.52) | 1.000 (1.00) | 1.000 (1.00) |
| 0.25 | 0.982 (1.00) | 0.514 (0.48) | 1.000 (1.00) | 1.000 (1.00) |
| 0.275 | 0.028 (0.00) | 0.034 (0.00) | 0.294 (0.20) | 0.011 (0.00) |
| 0.35 | 0.015 (0.00) | 0.020 (0.00) | 0.014 (0.00) | 0.011 (0.00) |

| topology | empirical phi_c | theory phi_c, S = 1 | S at phi 0.25 | excess over seeded vulnerable component at phi 0.25 |
|---|---:|---:|---:|---:|
| ER | 0.2625 | 0.20 | 0.958 | 0.831 |
| BA | 0.2375 | 0.20 | 0.845 | 0.454 |
| WS | 0.2656 | 0.25 | 2.298 | 0.279 |
| grid | 0.2625 | 0.25 | 3.000 | 0.000 |

Reading: the transition is sharp in ER (0.982 at phi 0.25 to 0.028
at 0.275, P(global) 1.00 to 0.00) and sharpest in the grid (1.000
to 0.011), because every grid node needs 1 neighbour up to phi
0.25 and 2 above it, and scattered seeds cannot nucleate growth
past a flat front. BA is the fragile topology despite its many
low degree nodes: at phi 0.225 and 0.25 it is bimodal, mean about
0.55 and 0.51 with sd about 0.47 and P(global) about 0.5, since
hubs need many active neighbours and can block spread. WS alone
keeps partial cascades above the regular threshold, mean final
0.25 to 0.29 at phi 0.275 to 0.325 with slow spread of 83 to 95
rounds against about 11 rounds at phi 0.20, then collapses to
0.014 at phi 0.35. Local clustering lets two active neighbours
reinforce each other, at the cost of speed. ER saturates near
0.98, not 1.00, matching the sampled degree histogram: 1.95
percent of ER nodes have degree zero and can only activate as
seeds.

Theory verdict: S = 1 locates the WS and grid transitions within
one grid step, but underpredicts ER and BA phi_c by about 0.06
and 0.04. The reason is measured, not guessed: at phi 0.25 the
seeded vulnerable component covers only 0.151 of ER and 0.060 of
BA, yet final cascades reach 0.982 and 0.514. The excess column
shows most spread there comes from stable nodes triggered by two
or more active neighbours once the 1 percent seed set and the
vulnerable component act together. The Watts condition is a
single seed, vulnerable only criterion. At finite seed fraction
it is a lower bound on cascade reach, not the full transition.

## Results, cascade window in mean degree

ER only, phi fixed at 0.18, seed fraction 0.005, 40 repetitions,
mean degree z swept. Theory S is the Poisson degree version.

| z | 1.0 | 1.5 | 3.0 | 5.0 | 6.0 | 7.0 | 8.0 | 12.0 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mean final | 0.063 | 0.587 | 0.940 | 0.993 | 0.998 | 0.632 | 0.014 | 0.006 |
| P(global) | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.625 | 0.00 | 0.00 |
| theory S | 0.981 | 1.402 | 1.942 | 1.325 | 0.907 | 0.572 | 0.339 | 0.028 |

The cascade window is reproduced: denser is not always more
contagious for a fractional threshold. Final size rises from
0.063 at z = 1 to 0.998 at z = 6, then collapses to 0.014 at
z = 8, because in a dense graph one active neighbour is too small
a fraction to move anyone. Theory puts the window at z from 1.03
to 5.76. The empirical lower P(global) crossing is near z = 1.25
on this coarse grid, close to theory. The empirical upper
crossing is near z = 7.2, about 1.4 above the theory edge, the
same finite seed, multi neighbour effect as in the phi sweep:
at z = 6, S = 0.907 predicts no giant vulnerable component, yet
every repetition still cascades to 0.998.

## Falsifier

The finite seed explanation makes a testable prediction. As seed
fraction shrinks toward a single seed and n grows, the empirical
upper window edge should move down toward the theory edge
z = 5.76, and ER and BA phi_c should move down toward 0.20. If
single seed runs at larger n still show P(global) above 0.5 at
z = 7, or ER phi_c still near 0.26, the explanation is falsified
and the theory is being misapplied. Separately, any mismatch in
the exact small graph checks would have invalidated the code;
there were none in 116,736 cases.

## Limits

Synthetic topologies only, one n, one mean degree in the phi
sweep, homogeneous threshold, random seeds, 25 repetitions per
point. Nothing here is a claim about real social, biological or
infrastructure networks.

## Next criterion

Seed fraction scaling at n = 1,600 and 6,400 with seed fractions
1/n, 0.001, 0.005, 0.01, 0.02: pass if P(global) at ER z = 7,
phi 0.18 falls below 0.10 for a single seed while z = 4 stays
above 0.30, confirming convergence toward the S = 1 edge. Then
one public real network against its degree preserving rewired
null, to isolate clustering from degree distribution.

Files: benchmark.py, results.json.
