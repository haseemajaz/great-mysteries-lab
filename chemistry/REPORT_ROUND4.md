# Chemistry lane report, round 4, 26 December 2026

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Money spent: $0
- Money earned: $0
- Public posts, submissions, outreach by this lane: none. Parent declares.
- Data: REAL Buchwald-Hartwig, 3,955 reactions, round 2 rebuild from
  doylelab/rxnpredict primary plate files, MIT licence.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for literature search, hypothesis generation, code and computation.
Current level: Level 2 reproduction and benchmark on real public data.
No new chemistry claimed. Errors are ours.

## Safety boundary kept

Public data, prediction and screening only. No chemical weapons, no
dual-use synthesis routes, no client data, no lab instructions.

## RDKit install: allowed and done at $0

RDKit 2026.09.3 and scikit-learn 1.10.0 were installed on 2026-12-26
from PyPI into a workspace venv (.venv-r4, 377 MB, local only, not
committed, removed after the run). No spend, no system change. The
round 3 blocker is cleared.

## Criterion fixed in round 3: NOT met

Success required both: beat pairwise ridge R2 0.5624 on the exact
published leave-three-additives-out split, and improve median R2 over
the same 200 seeded sampled combinations (pairwise median 0.6459).
True RDKit features improve the median and fail the published split.
Criterion not met, stated plainly.

## Published split, withheld additives 2, 10, 12, 540 test reactions

- Pairwise ridge, reproduction check: MAE 13.683, RMSE 17.879,
  R2 0.5624. Exact round 3 number reproduced.
- Pairwise plus RDKit additive Morgan fingerprint and descriptors:
  MAE 15.662, RMSE 19.941, R2 0.4557. Worse.
- Pairwise plus RDKit descriptors only: R2 0.5312. Worse.
- Inhibitor-aware descriptors interacted with ligand and base:
  R2 0.5028. Worse.
- RDKit structure only ridge: R2 0.3144.
- RDKit structure HistGradientBoosting, first attempt: MAE 14.61,
  RMSE 22.059, R2 0.3339. Mains plus additive RDKit HGB: R2 0.3083.
- Fixed 50/50 ensemble pairwise plus RDKit ridge: R2 0.5395.
- Published DFT histogram gradient boosting: R2 0.576, RMSE 17.60.
  Still ahead of every model here.

Per additive, RDKit fingerprint model: 5-phenylisoxazole R2 0.7682,
3,5-dimethylisoxazole R2 0.7725, benzo[c]isoxazole R2 -1.9053 with
MAE 25.777 against pairwise MAE 20.554. The fingerprint again
extrapolates the wrong effect for the strongly inhibiting additive,
now with true RDKit fingerprints, not hand-built ones. That closes
the round 3 question: the failure was not fingerprint quality.

## Leave-one-additive-out pooled: RDKit helps here

- Pairwise ridge: MAE 12.808, R2 0.6137.
- Pairwise plus RDKit additive: MAE 12.270, RMSE 16.298, R2 0.6433.
  Better than hand-built fingerprints at R2 0.6218 in round 3.
- Descriptors only: R2 0.5724. Inhibitor-aware: R2 0.5572.
- RDKit structure only ridge: R2 0.5872, up from hand-built 0.5657.

## Sampled leave-three-out combinations, same 200 as round 3

- Pairwise: median R2 0.6459, mean 0.5899, 67.5 percent above 0.576.
  Round 3 distribution reproduced exactly.
- Pairwise plus RDKit additive: median R2 0.6798, mean 0.6183,
  75.5 percent above 0.576. Median gain +0.0348, improved in
  65.0 percent of combinations.
- Ensemble pairwise plus RDKit ridge: median 0.6786, improved in
  74.0 percent of combinations, median gain +0.0267.
- Inhibitor-aware: median 0.5678, improved in only 19.5 percent.
  Measured failure, dropped.

Honest reading: true RDKit fingerprints give a real average gain in
leave-one-out and across sampled three-additive holdouts, and still
fail on the published split because that split contains the strong
inhibitor benzo[c]isoxazole. Average extrapolation improves, worst
case inhibition does not. No improvement over the published DFT
model is claimed.

## Synthesizability raw pool search

No accessible raw pool with all three gate fields in one file was
found. Details in synthesizability_round4_search.json. Summary:
the synthesizability repository List C source file is 112 hull
entries for the List C systems, not a raw pool. PhononBench has
133,838 generated structures with dynamical stability labels on
Zenodo, but no disorder or hull fields. Alexandria has hull
energies at multi-GB shard scale, per-entry disorder probability
not in the summary fields found. GNoME has energies only. The
discriminating three-gate test needs an approved Alexandria shard
download plus a disorder classifier, or PhononBench structures plus
hull and disorder computation. Round 3 consistency result stands,
discrimination still unmeasured.

## Failures and limits

1. Criterion not met: published split R2 0.4557 for the RDKit model
   against 0.5624 required, despite median combination gain.
2. Strong inhibitor extrapolation still fails with true fingerprints,
   descriptors, inhibitor-aware interactions and gradient boosting.
3. HGB fits were too slow under shared CPU: first attempt timed out
   at 2400s with published-split numbers printed and no results file.
   Final run checkpointed each stage, HGB evaluated on published
   split only, ensemble with HGB not computed.
4. Sampled combinations, not all 1,540, shared CPU limit.
5. No raw synthesizability pool with all three gate fields found.

## Next step

1. DFT or quantum descriptors for additives, the published model
   input class, computed with an open tool at $0 if feasible, same
   splits and criterion.
2. Inhibitor-specific modelling: predict additive effect sign and
   magnitude separately, or train on residual additive effects with
   structure, tested prospectively on held-out strong inhibitors.
3. Approved Alexandria shard download plus disorder classifier for
   the discriminating synthesizability test, or track outcomes of
   the 62 ranked round 3 entries against the recorded hash.

## Files

- run_round4_benchmark.py, run_round4_fast.py, round4_run.log
- round4_benchmark_results.json
- synthesizability_round4_search.json
