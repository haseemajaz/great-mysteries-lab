# Computer science lane, round three: structure-aware hybrid branching

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting. Haseem chooses
the problems, sets the verification standard and approves every claim.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
No P versus NP claim is made or implied. This is a measured heuristic
result about our own solver, Level 2 on the lab ladder: independent
checks agree, exact statement below.

## The question, from round one

Round one finding: VSIDS activity branching alone solved 6 of 6 hard
random n=150 instances where static order solved 3, and timed out on
pigeonhole at 8 pigeons where static order needed 322 conflicts. The
success criterion was fixed in REPORT.md before this run: a
structure-aware hybrid solves at least as many as the better single
strategy on each family, tested prospectively on fresh seeds.

## The hybrid

The detector uses one feature, the fraction of pure-sign clauses,
clauses whose literals are all positive or all negative. Random
3-SAT mixes signs, so the fraction is 2/8 = 0.25 in expectation.
Pigeonhole and graph colouring encodings are built from pure-sign
clauses only, fraction 1.0. Threshold 0.6 was fixed from that theory
before the benchmark, not fitted to its instances. At or above 0.6
the hybrid runs static order, below it runs VSIDS alone. Phase
saving and restarts stay off in both branches, they added nothing in
round one. The hybrid therefore selects between the two parents per
instance, it does not blend them mid-search.

Measured feature values: random instances 0.211 to 0.279 pure-sign,
all routed to VSIDS. Pigeonhole 1.0 at every size, all routed to
static. The margin around the threshold is wide on these families.

## Verification, before any benchmark number

- 20 fresh random instances at n=18, ratio 4.26, decided by brute
  force enumeration: 15 SAT, 5 UNSAT. Static, VSIDS and hybrid all
  agreed with brute force on all 20.
- Pigeonhole with 5 pigeons brute forced UNSAT, all three
  configurations returned UNSAT.
- Every SAT answer in the benchmark was checked by evaluating the
  returned assignment on the original clauses. All passed.
- Where two configurations both solved an instance, statuses always
  agreed. Pigeonhole returned UNSAT or timeout, never SAT.
- Hybrid conflict counts exactly equal the chosen parent conflict
  counts on every solved instance, for example 2,213 on random
  instance 1 at n=150 and 322 and 1,794 on pigeonhole 8 and 10.
  That equality is the internal check that routing, not a changed
  search, produces the hybrid numbers.

## Benchmark, fresh seeds, 5 second timeout

Fresh seed base 20261227, round one used 20261226, no instance
repeats. Timeout counts as not solved.

Random 3-SAT at ratio 4.26:

| n | instances | static solved | VSIDS solved | hybrid solved | static median conflicts | VSIDS median conflicts |
|---|---:|---:|---:|---:|---:|---:|
| 150 | 10 | 7 | 8 | 9 | 334 | 561 |
| 200 | 8 | 1 | 1 | 1 | 455 | 260 |

Medians are over solved instances only and compare different sets.
At n=200 these fresh seeds were hard for everyone: 1 of 8 solved by
each configuration, the same instance.

Pigeonhole, UNSAT by theorem:

| pigeons | variables | static | VSIDS | hybrid |
|---:|---:|---|---|---|
| 6 | 30 | UNSAT, 50 conflicts | UNSAT, 140 conflicts | UNSAT, 50 conflicts |
| 8 | 56 | UNSAT, 322 conflicts | timeout | UNSAT, 322 conflicts |
| 10 | 90 | UNSAT, 1,794 conflicts | timeout | UNSAT, 1,794 conflicts |

Totals across all 21 benchmark instances: static 11, VSIDS 10,
hybrid 13 nominal, 12 after the timing correction below.

## Verdict on the criterion

Met on each family as recorded: random n=150 hybrid 9 against best
parent 8, random n=200 hybrid 1 against 1, pigeonhole hybrid 3
against best parent 3. Stated exactly, with the correction that
matters: the n=150 margin is timing luck, not search improvement.
On instance seed 20411230 the hybrid and VSIDS run the identical
search, 2,548 conflicts to SAT. The hybrid run finished in 4.31
seconds of wall time and the VSIDS run hit the 5 second timeout at
5.07 seconds, on shared CPU. Conflict counts say hybrid equals VSIDS
on random instances and equals static on pigeonhole, which is
exactly what a correct router should produce. The honest claim is
routing works on these families, not that the hybrid outsearches
either parent.

## Failures and limits

- Timeout enforcement is coarse, checked every 512 conflicts.
  Pigeonhole 10 static and hybrid returned UNSAT at 6.02 and 6.08
  seconds against a 5 second limit, the same overshoot seen in
  round one. Under a strict 5 second wall both would count as
  timeouts, and the pigeonhole criterion would rest on 8 pigeons.
  Conflict counts, 1,794 for both, are the stable comparison.
- The detector reads encoding style, not deep structure. A structured
  problem encoded with mixed-sign clauses would route to VSIDS, and
  a random-looking encoding of a symmetric problem could route
  wrong. Only two families were tested. Graph colouring routes to
  static by the same feature, pure-sign fraction 1.0, but was not
  benchmarked this round.
- n=200 random instances mostly timed out for every configuration
  in Python. Speed, not branching choice, is the wall there.
- Instance counts are small, 10 and 8 random, 3 pigeonhole. This is
  a small measured result about our solver, not a claim about SAT
  solvers in general. Competition solvers use far richer inprocessing
  and strategy selection.

## Next step

Test the router where it can fail: structured families with
mixed-sign encodings, for example crafted or industrial-style
instances, and harder graph colouring near its phase transition.
Add a mid-search fallback only if a family misroutes, switching
branching by conflict budget while keeping learnt clauses, with the
budget fixed in advance. Port the propagation loop to C if routing
holds, because Python speed binds at n=200 and above.

Files: solver.py with classify_instance and hybrid mode,
benchmark_round3.py, results_round3.json.
