# Quantum physics round four, Great Mysteries Lab

Date: 26 December 2026
Owner: Muhammad Haseem Ajaz
Status: local benchmark only. Nothing posted by this lane.

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Quantum advantage claimed: no
- Money spent: $0
- Money earned: $0
- Verification level: Level 2 for benchmark numbers, exact optimum
  and exact QAOA expectation with independent checks. No new
  algorithm or bound claimed.

## Question

Round three QAOA lost on structured cubic graphs at n = 10 to 16,
expected cut beat classical on 0 of 24, because every classical
baseline was already exact. At n = 18 to 24, does the classical
heuristic stop being exact, and does QAOA depth 2 or 3 close the
gap to the best-known cut?

Short answer: no on both counts for cubic MaxCut at these sizes.
Classical local search with only 200 restarts was still exact on
8 of 8 graphs, and QAOA expected cut beat best classical on 0 of 8
at both depths.

## Method

Code: qaoa_round4.py, qaoa_lightcone.c, classical_exact.c.
Results: results_round4.json, checkpoint
results_round4_checkpoint.jsonl. Seed 20261228.

- Graphs: n = 18, 20, 22, 24, one graph per size per family, 8
  total. Random connected cubic, and connected cubic conditioned
  on girth at least 5. Deduplication by Weisfeiler-Lehman hash
  within family and size, fixing the round three duplicate failure.
  One graph per cell is a small sample, stated plainly.
- Best-known reference: exact optimum by Gray-code enumeration in
  C, classical_exact.c, validated against brute-force enumeration
  at n = 10 and 14, optimum and optimum count both matching.
- Classical: local search with 200 restarts, local search with
  5,000 restarts, and longer annealing, 256 parallel chains of
  20,000 steps, against round three annealing at 3 runs of 20,000.
- QAOA: exact expected cut by per-edge lightcone subgraphs in C,
  Nelder-Mead angle optimisation, 2 starts. Depth 2 budget 120
  evaluations, depth 3 budget 48, except the first instance which
  ran at 160 and 82 before budgets were cut for shared CPU. Ratios
  are therefore lower bounds on true QAOA performance at each
  depth, and the depth 3 budget is the main limit.
- Checkpointing: each finished instance appended to the checkpoint
  file and resumed on restart. The run was restarted three times
  under shared CPU contention and resumed from checkpoint each
  time, with graph hashes verified against the checkpoint.

Exact checks: round one self-checks pass. Lightcone expectation
against full statevector at n = 14, depth 3, difference
4.8e-14. C lightcone evaluator against Python lightcone on a
7-point simplex at n = 14, best values agreed to 12 decimals.
Exact optimum against brute force as above.

## Results

| family | n | optimum | local 200 | anneal | QAOA p=2 | QAOA p=3 |
|---|---:|---:|---:|---:|---:|---:|
| random cubic | 18 | 25 | 25 | 25 | 0.8258 | 0.8710 |
| random cubic | 20 | 27 | 27 | 27 | 0.8401 | 0.8787 |
| random cubic | 22 | 28 | 28 | 28 | 0.8749 | 0.9089 |
| random cubic | 24 | 33 | 33 | 33 | 0.8217 | 0.8573 |
| girth at least 5 | 18 | 24 | 24 | 24 | 0.8470 | 0.8795 |
| girth at least 5 | 20 | 28 | 28 | 28 | 0.8079 | 0.8432 |
| girth at least 5 | 22 | 29 | 29 | 29 | 0.8549 | 0.8860 |
| girth at least 5 | 24 | 32 | 32 | 32 | 0.8470 | 0.8783 |

QAOA columns are expected cut ratio to exact optimum.

Mean ratio by family:

| family | classical best | QAOA p=2 | QAOA p=3 | p=3 gap, edges |
|---|---:|---:|---:|---:|
| random cubic | 1.0000, 4 of 4 exact | 0.8406 | 0.8790 | 3.44 |
| girth at least 5 | 1.0000, 4 of 4 exact | 0.8392 | 0.8718 | 3.62 |

Mean ratio by size, both families: p=2 0.8364, 0.8240, 0.8649,
0.8343 at n = 18, 20, 22, 24. p=3 0.8753, 0.8609, 0.8975, 0.8678.
No size trend in the gap. The n = 22 pair was simply easier for
QAOA, and one graph per cell means size means are indicative only.

Annealing mean best equalled the optimum on every graph, all 256
chains averaged at optimum. Longer annealing had nothing left to
find. The premise that classical heuristics stop being exact at
n = 18 to 24 is false for cubic MaxCut with these budgets. That
regime needs much larger n, denser graphs, or weighted instances,
and is named as the next step rather than assumed.

Structure no longer helps measurably here: girth at least 5 mean
p=3 ratio 0.8718 against random cubic 0.8790, within one-graph
noise, and the girth n = 20 graph gave the worst p=2 ratio of the
round, 0.8079, likely an angle optimisation local optimum under
the reduced budget.

## Honest verdict

QAOA depth 2 and 3 expected cut loses to exact classical on 8 of
8 larger graphs, gap about 3.5 edges at depth 3, ratio about
0.87 to 0.88. Scaling n from 16 to 24 changed nothing because
classical MaxCut heuristics on cubic graphs are still exact at
trivial budgets. Any future advantage claim from this lane needs
instances where classical is measurably suboptimal first, shown
against an exact or best-known reference, then QAOA at matched
budget. Until then the honest statement is that QAOA works as
theory says and loses.

## Failures and limits recorded

- One graph per size per family. Family and size means are
  indicative, not statistical estimates.
- Angle budgets cut mid-round for shared CPU, 160 and 82
  evaluations on the first instance, 120 and 48 after. Depth 3
  ratios are lower bounds, and at least one graph, girth n = 20,
  looks angle-limited.
- First C evaluator allocated a 2^24 state buffer per thread per
  evaluation and was far too slow. Fixed with thread-local reuse.
  A 3,000 second timeout killed one run at n = 24, checkpoint
  resume recovered all finished instances, none recomputed.
- Wall time per instance ranged 59 to 1,171 seconds under eight
  lanes sharing CPU. Times are not comparable across instances
  and no timing claim is made.
- Weisfeiler-Lehman hash deduplication is not a certified
  isomorphism test. With one graph per cell it only guards the
  generation stream, it does not prove distinctness across cells.
- No shot sampling this round, so no best-of-shots tie is claimed.
  Expected cut only.

## Next steps

1. Instances where classical is suboptimal first: weighted cubic,
   denser random graphs, or cubic n well beyond 24 with
   best-known cuts from long annealing, gap measured before QAOA
   runs.
2. Larger angle budgets and more starts at depth 3, or angle
   transfer from smaller graphs, with the budget stated per graph.
3. The actual low-girth additive product construction from the
   literature, still not reproduced.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for code, computation and drafting. Haseem chooses the
problems, sets the verification standard and approves every claim.
