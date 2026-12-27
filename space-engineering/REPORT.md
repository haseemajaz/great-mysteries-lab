# Space engineering, first attack

Accounting: solved 0, claims 0, $0 spent, $0 earned, nothing posted.
AI help declared. Author and director: Muhammad Haseem Ajaz.
Two-body point-mass gravity, impulsive burns, coplanar only. No
perturbations, no finite burn, no plane change, no ephemeris. This is
preliminary trajectory arithmetic, not mission design.

## Literature

Lambert's problem: given two position vectors and time of flight, find
the connecting Keplerian orbit. Standard modern solver is Izzo 2015
(Lancaster-Blanchard variable, Householder iteration), used in ESA
pykep and poliastro. The older universal-variable form (Bate, Mueller
and White; Vallado; Curtis) iterates on z with Stumpff functions C(z)
and S(z), series near z = 0 to avoid cancellation at the parabolic
boundary. Hohmann transfer is optimal among two-impulse coplanar
circular transfers (Barrar 1963). Bi-elliptic three-burn transfer
(Sternfeld 1934) beats Hohmann only above radius ratio about 11.94 in
the infinite-apoapsis limit, and for any sufficiently large apoapsis
above about 15.58, at large time cost.

Sources checked 27 Dec 2026: satkit.dev/guide/lambert (Izzo
algorithm), getnexusedu.com orbital mechanics Lambert and bi-elliptic
lectures, astronomy-celestial-mechanics.com bi-elliptic essay. Numbers
below are our own computation, not copied.

## Method

Universal-variable Lambert solver in analysis.py: Stumpff series for
|z| below 1e-6, scan bracket then bisection on time of flight, Lagrange
f and g for velocities. First bracket attempt failed: very negative z
gives y below 0 and hyperbolic overflow, recorded and fixed by scanning
for the feasible sign change. Exact checks are independent RK4
propagation (20,000 steps) of the Lambert departure state to the arrival
point, plus specific energy and angular momentum conservation, plus
analytic Hohmann and bi-elliptic formulas from vis-viva.

## Results

Lambert verification, 60 random Earth transfers, radii 6,600 to
50,000 km, transfer angle 0.3 to 2.8 rad, time of flight 0.4 to 1.8
times the Hohmann-scale half period:

- Max arrival position error vs RK4: 1.18e-8 km. Mean 1.22e-9 km.
- Max arrival velocity error: 1.17e-12 km/s.
- Max energy drift 5.20e-13 km2/s2, max angular momentum drift
  1.41e-9 km2/s. These are RK4 integration errors, not solver errors.
- All 60 elliptic, z from 1.04 to 13.19.

Hyperbolic branch, short time of flight, 8,000 to 12,000 km at 100
degrees: time factors 0.15 and 0.25 give z = -3.03 and -1.45, positive
specific energy 166.8 and 32.2 km2/s2, RK4 arrival error below
6e-11 km. Solver handles both branches.

Transfer optimisation, analytic:

- LEO 6,778 km to GEO 42,164 km Hohmann: dv 2.398 + 1.457 =
  3.854 km/s, time 5.29 h. Textbook value reproduced.
- Lambert at 170 degrees, same time of flight: total dv 3.949 km/s,
  worse than Hohmann 180 degrees, as theory requires.
- Earth to Mars heliocentric Hohmann: dv 2.945 + 2.649 km/s,
  time 258.9 days. Patched-conic escape and capture not included.
- Bi-elliptic crossover computed by root finding: radius ratio
  11.9388, matching literature 11.94. Hohmann dv peak at ratio
  15.582, normalised dv 0.5363, matching literature 15.58.
- Ratio 20 example, 7,000 to 140,000 km: Hohmann 4.035 km/s in
  27.5 h. Bi-elliptic via 700,000 km: 3.893 km/s in 27.8 days.
  Saving 141.9 m/s, time cost about 24 times longer.

Porkchop-lite grid, LEO to GEO Lambert total dv over transfer angle
90 to 170 degrees and time factor 0.7 to 1.5: best cell 170 degrees,
factor 1.0, 3.949 km/s. Short angle or long time both cost heavily,
up to 9.77 km/s at 90 degrees factor 1.5. Grid is coarse and arrival
geometry is fixed-radius only, so this is a sanity surface, not an
optimised window search.

## Honest verdict

Reproduction only. Solver verified to integration precision, classical
thresholds 11.94 and 15.58 recovered numerically, no new trajectory,
no optimality claim beyond the classical coplanar impulsive class.
Real mission design needs perturbations (J2, third body, drag), finite
burns, plane change, and ephemeris targeting, none attempted here.

## Next criterion

Izzo multi-revolution Lambert with the same RK4 verification, then a
patched-conic Earth-Mars porkchop over departure date with phase angle,
criterion fixed in advance: minimum total dv cell must beat the
Hohmann 5.594 km/s heliocentric sum after escape and capture accounting,
or the grid is reported as not beating it.

Files: analysis.py, results.json.
