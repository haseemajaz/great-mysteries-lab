# Chemistry lane report, round 5, 27 December 2026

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

## What was tried

Round 4 next steps, both: quantum descriptors from an open tool, and
inhibitor-specific residual modelling. Same criterion fixed in round 3:
beat pairwise R2 0.5624 on the published leave-three-additives-out
split, withheld 2, 10, 12, and improve median R2 over the same 200
seeded sampled combinations, pairwise median 0.6459.

Quantum descriptors: GFN2-xTB single points via tblite, open source,
installed from PyPI into a local venv at $0, removed after the run.
GFN2-xTB is semi-empirical quantum chemistry, not DFT, labelled as
such. RDKit ETKDG and MMFF geometries, fixed seed, all 44 unique
components. Ten quantum features per component, energy per heavy
atom, HOMO, LUMO, gap, dipole norm, charge spread and extremes, mean
absolute N/O charge, charge standard deviation, plus ten RDKit
descriptors. Features cached in xtb_features_cache.json.

Residual model: pairwise prediction plus a structure ridge prediction
of the additive residual effect. Effects are cross-fitted, each
training additive effect is its mean residual under a pairwise model
trained without that additive, shrunk n/(n+50). Blend weight and
effect alpha chosen by inner leave-one-additive-out inside each
training set. Hurdle variant separates P(strong inhibitor, effect
below -8) from magnitude. Inner selection is slightly optimistic
because another additive effect was computed from a model including
the inner held-out rows. Outer test additives are never used.

## Criterion: NOT met

Published split, 540 test reactions:

- Pairwise ridge reproduction: R2 0.5624, MAE 13.683. Exact.
- Pairwise plus xTB additive: R2 0.1385, MAE 19.055. Much worse.
- Pairwise plus xTB all components: R2 0.1385, MAE 18.797.
- Residual effect, inner-selected alpha 1, weight 0.75: R2 0.2701.
  Predicted benzo[c]isoxazole effect +16.598, wrong sign and huge.
  True cross-fitted training effects range -20.447 to +10.669, and
  benzo[c]isoxazole is a strong inhibitor, so this is a catastrophic
  extrapolation from 19 training additives and 20 features.
- Residual hurdle, inner-selected alpha 1, weight 0.5: R2 0.3717.
- Ensemble pairwise plus xTB all: R2 0.3849.
- Published DFT histogram gradient boosting R2 0.576 still ahead.

Leave-one-additive-out pooled: pairwise 0.6137, xTB additive 0.5235,
xTB all 0.5255, residual 0.5755, hurdle 0.5847, ensemble 0.5852.
Every round 5 model is below pairwise and below round 4 RDKit
fingerprint model at 0.6433.

Sampled 200 combinations, median R2: pairwise 0.6459, xTB additive
0.5710, xTB all 0.5788, residual 0.6382, hurdle 0.6276, ensemble
0.6241. No model improves the median. Criterion not met on both
halves, stated plainly.

## Exploratory sensitivity, not a claim

Fixed alpha 1000, weight 0.5, chosen after seeing the alpha 1 failure,
so exploratory only: residual published R2 0.5581, median 0.6454.
Hurdle published R2 0.5684, above pairwise 0.5624 and near published
DFT 0.576, but median 0.6282 below pairwise 0.6459, LOAO 0.6093
below pairwise 0.6137. Strong regularisation turns catastrophe into
near-neutral. It does not meet the criterion and must not be quoted
as beating the published split without the post-hoc label.

## Failures recorded

1. First attempt in-sample residual effects were near zero because
   pairwise identity fits training additives. Predicted benzo[c]
   effect +0.934, published R2 0.5449. Fixed by cross-fitting.
2. First attempt uncentred descriptor blocks: published R2 0.1267.
   Centring did not rescue xTB features, 0.1385. The problem is the
   features and alpha 10 joint fit, not only centring.
3. Inner selection chose alpha 1 and generalised badly. Approximate
   inner selection with 19 points and 20 features is not trustworthy
   for alpha. Proper nested selection or fixed strong alpha is
   required next time, fixed before seeing test results.
4. First run killed at 44 minutes under shared CPU during LOAO.
   Gram cache plus feature cache cut the corrected run to about
   8 minutes.
5. GFN2-xTB descriptors as used here do not substitute for the
   published 120 DFT descriptors. One conformer, no solvent, no
   reaction-centre specific features, and joint ridge at alpha 10
   lets 20 to 80 quantum features overwhelm 645 pairwise terms on
   unseen additives.

## Honest reading

Round 4 RDKit fingerprints remain the best average extrapolator in
this lab, LOAO 0.6433 and median combination 0.6798, and still fail
the published inhibitor split. Round 5 quantum descriptors and
residual modelling, as implemented, are worse everywhere. The strong
inhibitor problem is not solved by generic quantum descriptors or by
a 19-point effect regression. No improvement claimed.

## Next step

1. Proper nested selection with fixed strong regularisation grid
   declared before the run, or Bayesian effect regression with
   uncertainty gating, correction only when predicted effect is
   confident.
2. Reaction-centre quantum features, N-O bond and ring atoms only,
   multiple conformers, solvent model, joined at high alpha so
   quantum features cannot dominate pairwise terms.
3. Combine round 4 fingerprint model with hurdle correction at
   fixed small weight, criterion unchanged.

## Files

- run_round5_benchmark.py, first attempt with failures recorded
- run_round5_fast.py, corrected checkpointed run
- round5_benchmark_results.json
- xtb_features_cache.json
- round5_run.log, round5_fast.log, round5_fast2.log
