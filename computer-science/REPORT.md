# Computer science lane, first attack: a verified SAT solver

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting. Haseem chooses
the problems, sets the verification standard and approves every claim.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
No P versus NP claim is made or implied. This is a verified baseline
plus one measured heuristic finding, Level 2 on the lab ladder:
independent checks agree, literature checked, exact statement below.

## Literature check, 26 Dec 2026

- P versus NP is still unsolved. The Clay Mathematics Institute lists
  it as an unsolved Millennium Prize Problem, and no accepted proof
  exists in either direction. It stays on the shelf in this lane:
  reading and formalisation practice only, no near claim expected.
- State of the art SAT solving is conflict-driven clause learning,
  CDCL, with watched literals, activity based branching, restarts,
  inprocessing and proof production. Kissat and CaDiCaL, from Armin
  Biere and collaborators, lead the SAT Competition. Search results
  read on 26 Dec 2026 report CaDiCaL-SC2025 winning the UNSAT
  category and AE-Kissat-MAB the SAT category at SAT Competition
  2025, with the virtual best solver at 347 of 400 benchmarks. Our
  Python solver is not competitive with those C and C++ systems and
  does not pretend to be. It is a measurement instrument.
- Random 3-SAT at clause to variable ratio about 4.26 is the phase
  transition: satisfiability probability near one half and empirically
  the hardest instances. That is the benchmark regime used here.

Sources read: MathWorld Millennium Prize Problems page, the SAT
Competition 2025 solver descriptions for CaDiCaL, Gimsatul, IsaSAT
and Kissat, and random 3-SAT phase transition papers. Full URLs are
in the lane working notes held by the parent agent.

## What was built

One CDCL engine in Python, solver.py, with two watched literals, unit
propagation, 1UIP conflict analysis, clause learning, backjumping,
learnt clause reduction keeping glue clauses of LBD at most 3, and
two configurations sharing the engine so the comparison is honest:

- Baseline: static variable order by occurrence, fixed majority
  phase, no restarts.
- Improved bundle: VSIDS-style activity branching with decay 0.95,
  phase saving, Luby restarts with base 100 conflicts.

Ablation flags switch each of the three components on alone.

## Verification, before any benchmark number

- 30 random 3-SAT instances at n=18, ratio 4.26, decided by brute
  force enumeration of all 262,144 assignments with NumPy: 21 SAT,
  9 UNSAT. Both configurations agreed with brute force on all 30.
- Pigeonhole with 5 pigeons, 20 variables, brute force UNSAT. Both
  configurations returned UNSAT.
- Every SAT answer in every benchmark below was checked by evaluating
  the returned assignment on the original clauses. All passed.
- Pigeonhole instances are UNSAT by theorem. Any solved pigeonhole
  run below returned UNSAT, never SAT.
- Timeout counts as not solved, never as UNSAT. Timeout was 5 seconds
  per instance, checked every 512 conflicts, so a few runs overshot
  the limit before stopping. Times are on shared CPU and noisy.

## Random 3-SAT at ratio 4.26

| n | instances | baseline solved | improved solved | baseline median time s | improved median time s | baseline median conflicts | improved median conflicts |
|---|---:|---:|---:|---:|---:|---:|---:|
| 50 | 20 | 20 | 20 | 0.013 | 0.016 | 26.5 | 32 |
| 100 | 10 | 10 | 10 | 0.253 | 0.317 | 184 | 258 |
| 150 | 6 | 3 | 4 | 0.466 | 3.190 | 334 | 2,318 |
| 200 | 4 | 0 | 1 | none solved | 1.487 | none solved | 1,573 |
| 250 | 3 | 0 | 0 | none solved | none solved | none solved | none solved |

Medians are over solved instances only, so the n=150 and n=200 rows
compare different instance sets and must not be read as speed ratios.
The honest reading: at n=50 and n=100 both solve everything and the
bundle is slightly slower with more conflicts. At n=150 and n=200
combined, baseline solved 3 of 10 and the bundle solved 5 of 10. At
n=250 neither solved any of 3 in 5 seconds. Python speed, not the
algorithm family, is the wall: competition solvers in C solve random
instances of this size routinely.

## Structured instances

Pigeonhole, pigeons into one fewer hole, UNSAT by theorem:

| pigeons | variables | clauses | baseline | improved |
|---:|---:|---:|---|---|
| 6 | 30 | 81 | UNSAT, 0.006 s, 50 conflicts | UNSAT, 0.085 s, 145 conflicts |
| 8 | 56 | 204 | UNSAT, 0.103 s, 322 conflicts | timeout |
| 10 | 90 | 415 | UNSAT, 2.901 s, 1,794 conflicts | timeout |
| 12 | 132 | 738 | timeout | timeout |

Graph colouring, 6 instances, 90 to 180 variables: both
configurations solved all 6 and agreed on every status, 2 SAT and
4 UNSAT. Times were all under 0.1 s. These instances were too easy
to separate the configurations.

## Ablation: which component does what

Same 5 second timeout. Pigeonhole 8 and 10, and the 6 random n=150
instances above.

| variant | pigeonhole 8 | pigeonhole 10 | random n=150 solved |
|---|---|---|---:|
| baseline | UNSAT 0.210 s | UNSAT 5.128 s | 3 of 6 |
| VSIDS only | timeout | timeout | 6 of 6 |
| phase saving only | UNSAT 1.301 s | timeout | 3 of 6 |
| restarts only | UNSAT 0.676 s | timeout | 3 of 6 |
| full bundle | timeout | timeout | 4 of 6 |

## The finding, stated exactly

Activity based branching, VSIDS alone, solved all 6 hard random
n=150 instances where the static baseline solved 3, and it destroyed
pigeonhole performance, timing out at 8 pigeons where the baseline
needed 322 conflicts. Phase saving and restarts added nothing on
these instances and phase saving alone raised conflict counts on
several random instances. The full bundle was worse than VSIDS alone
on random instances, 4 of 6 against 6 of 6.

Interpretation, labelled as interpretation: random instances reward
following recent conflicts. Pigeonhole is highly symmetric, and
activity branching breaks the symmetry in a way that makes the
learnt clauses less reusable. A heuristic that detects structure and
switches branching strategy is the checkable dent for round two.
This is a small measured result about our solver, not a claim about
SAT in general, and the instance counts are small.

## Failures

- Neither configuration solved any n=250 random instance in 5 s.
- The improved bundle timed out on pigeonhole 8 and 10.
- Graph colouring instances were too easy to be informative.
- Timeout overshoot: checking every 512 conflicts let one run reach
  about 10 s against a 5 s limit, because each conflict was expensive
  with a large learnt clause database.
- Times vary between repeats on shared CPU. Pigeonhole 10 baseline
  measured 2.901 s in the benchmark and 5.128 s in the ablation,
  same 1,794 conflicts. Conflict counts are the stable metric.

## Next step

Round two: a structure aware hybrid. Detect symmetry or high clause
overlap and fall back to static order, otherwise VSIDS. Test
prospectively on fresh seeds fixed in advance: random n=150 and
n=200, pigeonhole 8 to 12, and harder graph colouring near its own
phase transition. Success criterion fixed now: hybrid solves at
least as many as the better single strategy on each family. Also
port the propagation loop to C if the hybrid holds, because Python
speed is the binding constraint at n=250.

Files: solver.py, benchmark.py, results.json, ablation_results.json.
