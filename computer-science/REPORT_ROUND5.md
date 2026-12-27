# Computer science lane, round five: mixed-sign static wins and failure-signal switching

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI) used for literature search,
hypothesis generation, code, computation and drafting. Haseem chooses
the problems, sets the verification standard and approves every claim.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
No P versus NP claim is made or implied. Level 2 on the lab ladder:
independent checks agree, exact statement below.

## The question

Round four left the untested failure mode: a structured family where
static order measurably beats VSIDS but the encoding is mixed-sign,
so the pure-sign router picks VSIDS, the worse parent. It also left
blind switching at 500 conflicts as a measured failure, needing a
failure signal instead of a clock.

Pilot search over ordering principle, pebbling, sequential-counter
pigeonhole, binary pigeonhole, Tseitin expander and multiplier
families found two mixed-sign static-wins families. A pilot pebbling
generator bug, operator precedence in the child index, was caught,
discarded and not used. Pilot, unpermuted: ordering n=10 static
2,656 conflicts against VSIDS 4,195; sequential-counter pigeonhole
8 pigeons 7 holes static 505 against VSIDS 1,423, and 10/9 static
4,450 against VSIDS over 8,000.

Failure signal, fixed before the benchmark: after at least 500
conflicts, if the mean literal block distance of the last 100 learnt
clauses is at least 10.0, switch branching once, keeping learnt
clauses, restart from level 0. Pilot LBD windows at conflict 500
under VSIDS, different seeds and sizes: sequential-counter
pigeonhole 9/8 permuted 10.4 to 12.2, ordering natural n=10 12.64
and n=11 16.88, random 3-SAT n=150 5.26 and 6.25. Threshold 10.0
sits between the failing and healthy pilot regimes.

Families, fresh seed base 20261229, conflict budget 6,000, wall
backstop 25 seconds. Ordering natural n=8, 9, 10, 11 deterministic.
Ordering permuted n=9, eight relabellings with polarity flips.
Sequential-counter pigeonhole 9/8 eight permuted instances, 10/9
four permuted instances. Random 3-SAT n=150 ratio 4.267 control,
eight instances, where VSIDS is the right parent. Permuted instances
are isomorphic copies; variation is tie-breaking and order only.
Configurations: static, VSIDS, hybrid route only, blind switch at
500, signal switch. All three hybrid variants start routed.

## Verification, before any benchmark number

- 11 small instances brute forced: ordering n=4, sequential-counter
  pigeonhole 4/3 and 3/3, six random 3-SAT n=16, one permuted copy
  of each structured family. 5 SAT, 6 UNSAT. All five configurations
  agreed with brute force.
- Every SAT model checked on the original clauses. All passed.
- Ordering and pigeonhole returned UNSAT or budget-exceeded, never
  SAT. Configurations never disagreed where both decided.
- Hybrid conflict counts exactly equal the VSIDS parent wherever
  both solved, confirming routing, not changed search. Signal switch
  counts exactly equal VSIDS on every random and permuted ordering
  instance: the signal never fired there.

## Results, solved within 6,000 conflicts and 25 second wall

| family | pure-sign | routed | static | VSIDS | hybrid | blind | signal |
|---|---:|---|---:|---:|---:|---:|---:|
| ordering natural n=8 to 11 | 0.160 | VSIDS | 3/4 | 2/4 | 3/4 | 3/4 | 3/4 |
| ordering permuted n=9 | 0.255 | VSIDS | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 |
| seq-counter PHP 9/8 | 0.492 | VSIDS | 8/8 | 1/8 | 0/8 | 6/8 | 6/8 |
| seq-counter PHP 10/9 | 0.459 | VSIDS | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| random 3-SAT n=150 | 0.225 | VSIDS | 7/8 | 8/8 | 8/8 | 7/8 | 8/8 |
| total | | | 26/32 | 19/32 | 19/32 | 24/32 | 25/32 |

Total conflicts on solved instances. Ordering natural: static
3,979 over 3, hybrid 5,961, blind 5,008, signal 5,012. Ordering
permuted: static 4,755, VSIDS and signal 3,270, blind 3,309.
Sequential-counter 9/8: static 18,073 over 8, blind 14,757 over 6,
signal 16,059 over 6. Random: static 20,295 over 7, VSIDS and
signal 16,155 over 8, blind 18,529 over 7.

## Verdict, stated exactly

The routing failure mode is real and now measured. Sequential-
counter pigeonhole is mixed-sign, pure-sign fraction 0.492 after
polarity flips, routed to VSIDS, and static beats VSIDS 8/8 against
1/8. Ordering natural order is the second case: static 3/4 against
VSIDS 2/4, and at n=10 static needs 2,656 conflicts against hybrid
4,195. But ordering permuted reverses it: VSIDS total conflicts
3,270 against static 4,755. The static advantage there is the
natural variable order itself, destroyed by relabelling, and the
router is accidentally right. Encoding style alone does not decide
the better parent; variable order does, in that family.

Failure-signal switching works as designed on the control and
rescues most of the routing failure. On random 3-SAT the signal
never fired, signal equals VSIDS exactly, 8/8, while blind switching
again hurt, 7/8 and 2,374 extra conflicts. On sequential-counter
9/8 the signal fired on all six solved instances, at conflicts 500,
500, 500, 500, 544 and 667, solving 6/8 against hybrid 0/8. On
ordering natural it fired once, at n=10, cutting 4,195 to 3,246
conflicts, equal to blind there because the signal was already over
threshold at the first check. Signal total 25/32, best of the
routed configurations, one behind pure static 26/32, and unlike
static it does not lose the random family.

Conflict-only recount of the wall-killed sequential-counter rows,
rerun with a longer wall: signal perm0 solves at 2,797 conflicts,
switch at 599, window mean LBD at 500 was 9.71, just under
threshold; signal perm1 solves at 3,059, switch at 627, window
8.09. Blind perm1 and perm6 solve at 2,961 and 3,906. So on
conflicts alone both switch variants solve 8/8 of that family,
matching static, while VSIDS perm1 and perm6 exceed 6,000. The
as-run 6/8 figures are wall-bound, not conflict-bound.

## Failures and limits

- Wall backstop contaminated results again, worse than round four.
  Hybrid 0/8 against VSIDS 1/8 on sequential-counter 9/8 is wall
  luck on identical search, and ordering n=10 VSIDS hit the wall
  while hybrid, identical search, finished at 4,195 conflicts.
  Sequential-counter 10/9 solved 0/4 for everyone inside 25
  seconds and is uninformative at this Python speed. Conflict
  budget was the intended metric; the wall bound first.
- Signal threshold 10.0 was set from pilot windows. Two benchmark
  instances sat just under it at conflict 500, 9.71 and 8.09, and
  fired 99 and 127 conflicts late. A lower threshold would fire
  earlier there; whether it would false-fire on random instances
  is untested. Not retuned on benchmark data.
- Permuted instances are isomorphic copies. Eight permutations of
  one formula measure tie-breaking sensitivity, not eight
  independent problems. Ordering natural is four deterministic
  sizes, one instance each.
- Switched counts in results_round5.json undercount budget rows,
  where switch state was not recorded. The recount above covers
  the sequential-counter 9/8 rows only.
- This is a measured result about our solver, not SAT solvers in
  general. No P versus NP claim.

## Next step

Port propagation to C, or raise the wall and lower instance counts,
so the conflict budget binds and sequential-counter 10/9 becomes
informative. Test signal thresholds 8 and 9 on fresh seeds, fixed
in advance, checking false-fire rate on random families. Add a
detector feature for auxiliary-variable encodings, since
sequential-counter structure, not sign pattern, marked the static
family here.

Files: benchmark_round5.py, results_round5.json, round5_run.log,
solver.py updated with signal_switch, switch_at and LBD history.
