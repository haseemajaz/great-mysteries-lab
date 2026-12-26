# Computer science lane, round four: routing generalisation

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI) used for literature search,
hypothesis generation, code, computation and drafting. Haseem chooses
the problems, sets the verification standard and approves every claim.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
No P versus NP claim is made or implied. Level 2 on the lab ladder:
independent checks agree, exact statement below.

## The question

Round three: a pure-sign clause fraction detector routed random 3-SAT
to VSIDS and pigeonhole to static order, meeting its criterion on
those two families. Round four tests generalisation on harder
families the router was not built on, and adds a mid-search switch:
start with the routed strategy, switch branching once at 500
conflicts, keeping learnt clauses. Switch budget 500 and conflict
budget 4,000 were fixed before the run. Solved means decided within
4,000 conflicts, with a 20 second wall backstop. Fresh seed base
20261228, no instance repeats an earlier round.

Families: 3-colouring n=100 average degree 4.3, 4-colouring n=80
average degree 8.5, random 4-SAT n=55 ratio 9.88, random 5-SAT n=34
ratio 21.117, Tseitin grid formulas 4x4 and 5x5 with odd charge,
UNSAT by parity, a structured problem in mixed-sign encoding. Eight
instances per family, four Tseitin.

## Verification, before any benchmark number

- 21 small instances brute forced: 8 random 4-SAT n=16, 8 random
  5-SAT n=14, 4 small colourings, 1 Tseitin 3x3. 14 SAT, 7 UNSAT.
  Static, VSIDS, hybrid and switch all agreed with brute force.
- Every SAT model in the benchmark checked on the original clauses.
  All passed.
- Tseitin returned UNSAT or budget-exceeded, never SAT.
- Configurations never disagreed on status where both decided.
- Hybrid conflict counts exactly equal the routed parent on every
  instance both solved, confirming routing, not changed search.

## Results, solved within 4,000 conflicts

| family | pure-sign | routed | static | VSIDS | hybrid | switch |
|---|---:|---|---:|---:|---:|---:|
| colour3 n=100 | 1.000 | static | 8/8 | 8/8 | 8/8 | 8/8 |
| colour4 n=80 | 1.000 | static | 7/8 | 8/8 | 8/8 | 8/8 |
| random 4-SAT n=55 | 0.118 to 0.151 | VSIDS | 7/8 | 8/8 | 8/8 | 7/8 |
| random 5-SAT n=34 | 0.050 to 0.081 | VSIDS | 8/8 | 8/8 | 8/8 | 8/8 |
| Tseitin grid | 0.109 to 0.139 | VSIDS | 2/4 | 2/4 | 2/4 | 2/4 |

Totals: static 32/36, VSIDS 34/36, hybrid 34/36, switch 33/36.

Total conflicts on solved instances: colour3 static 209, VSIDS 175.
Colour4 static 4,392 over 7 solved, VSIDS 6,655, hybrid 6,569,
switch 6,606. Random 4-SAT VSIDS and hybrid 7,973, switch 3,773
over its 7 solved. Random 5-SAT static 10,971, VSIDS and hybrid
10,054, switch 10,691. Tseitin 768 for everyone, both 4x4 grids at
exactly 384 conflicts under every configuration.

## Verdict, stated exactly

Routing generalises in the weak sense: hybrid matched the better
parent on all five families, 34/36, never worse. But the families
barely separate the parents. Colour3 is easy for everyone, median
under 15 conflicts. Tseitin 5x5 defeats everyone within budget and
4x4 is identical under all strategies, so routing is untested there
in any discriminating way, a structured mixed-sign family routed to
VSIDS with no measurable cost or benefit. Random 4-SAT and 5-SAT
route to VSIDS and VSIDS is indeed the better or equal parent.

The one apparent routing failure is timing, not search. Colour4
seed0: static hit the 20 second wall at 21.7 seconds under shared
CPU, while hybrid, running the identical static search, finished in
5.6 seconds at 2,177 conflicts. On conflict counts static would
have solved it. Hybrid 8/8 against static 7/8 on colour4 is wall
clock luck, the same correction as round three.

Mid-search switching does not help and once hurts. Switch solved
33/36 against hybrid 34/36. On random 4-SAT seed2, VSIDS and hybrid
proved UNSAT at 3,874 conflicts, switch abandoned VSIDS at 500
conflicts and exceeded budget. Switching also added conflicts on
5-SAT, 10,691 against 10,054. Where switch solved fewer-conflict
instances, for example 4-SAT seed0 at 719 against 858, it still
solved nothing extra. A blind fixed-budget switch is a measured
failure. Any future switch needs a signal that the current strategy
is failing, not a clock.

## Failures and limits

- Wall backstop contaminated one result, colour4 seed0 static,
  recorded above. Conflict budget was meant to remove wall noise and
  mostly did, but Python speed under shared CPU still binds.
- Pilot runs before the benchmark found 3-colouring and planted
  colouring easy at every size tried, and Tseitin 5x5 and above
  beyond budget for both parents. Family sizes were chosen from
  pilots on different seeds. That is size calibration, not seed
  fitting, and it is stated here.
- Instance counts are small, 8 per family. This is a measured result
  about our solver, not about SAT solvers in general.
- The detector still reads encoding style. Tseitin shows a
  structured problem can route to VSIDS. It cost nothing here
  because neither parent could solve 5x5. A family where static
  wins and encoding is mixed-sign remains the untested failure mode.

## Next step

Find or craft a mixed-sign family where static order measurably
beats VSIDS, for example ordering or Ramsey style encodings, and
test routing there. Replace blind switching with a failure signal,
such as learnt clause quality or restart-free stagnation, fixed in
advance. Port propagation to C before larger instances, Python
speed is the binding limit.

Files: benchmark_round4.py, results_round4.json, solver.py updated
with max_conflicts budget and switch_at_conflicts.
