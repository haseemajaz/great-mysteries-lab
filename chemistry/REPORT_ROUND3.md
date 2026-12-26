# Chemistry lane report, round 3, 26 December 2026

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Money spent: $0
- Money earned: $0
- Public posts, submissions, outreach by this lane: none. Parent declares.
- Data: REAL Buchwald-Hartwig, 3,955 reactions, round 2 rebuild from
  doylelab/rxnpredict primary plate files, MIT licence. Fresh
  synthesizability list from a public repository, details below.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for literature search, hypothesis generation, code and computation.
Current level: Level 2 reproduction and benchmark on real public data.
No new chemistry claimed. Errors are ours.

## Safety boundary kept

Public data, prediction and screening only. No chemical weapons, no
dual-use synthesis routes, no client data, no lab instructions.

## Leave-three-additives-out, the published test matched exactly

Round 2 withheld one additive at a time and refused direct comparison
with the published unseen-additive number. This round runs the exact
published split. The withheld additives are 5-phenylisoxazole (2),
benzo[c]isoxazole (10) and 3,5-dimethylisoxazole (12), chosen in the
published reconstruction to span high, medium and low additive yield.
Train 3,415 reactions, test 540, test yield mean 29.025. Published
model: histogram gradient boosting on 120 DFT descriptors, R2 0.576,
RMSE 17.60.

Our models on the identical split, MAE and RMSE in yield points:

- Train mean: MAE 23.924, RMSE 27.434, R2 -0.0303
- Ridge pairwise, round 2 best, no structure: MAE 13.683,
  RMSE 17.879, R2 0.5624
- Pairwise plus additive fingerprint: MAE 16.345, RMSE 20.642,
  R2 0.4167
- Structure only, fingerprints and descriptors, no identity:
  MAE 18.109, RMSE 21.987, R2 0.3382
- Pairwise plus Tanimoto kernel additive effect: MAE 13.712,
  RMSE 17.910, R2 0.5609. Wider bandwidth: R2 0.5635.

Honest comparison: our best, R2 0.5624 and RMSE 17.879, is close to but
below the published DFT model at R2 0.576 and RMSE 17.60, on the same
540 test reactions. That is a reproduction-grade result with far weaker
features, not an improvement, and we claim none. The gap is small
because this split is dominated by one additive: benzo[c]isoxazole
alone has R2 -1.0517 and MAE 20.554 for the pairwise model, while
5-phenylisoxazole is R2 0.7874 and 3,5-dimethylisoxazole R2 0.728.
Strongly inhibiting unseen additives remain the failure mode, exactly
as round 2 found and as the published work reports.

Sampled distribution: 200 seeded random leave-three-out combinations
of the 1,540 possible, including the published one. Pairwise model R2
median 0.6459, mean 0.5899, 10th percentile 0.3873, 90th percentile
0.7462, minimum -1.3736, median RMSE 16.374, 67.5 percent of
combinations above R2 0.576. So the published split is harder than the
typical three-additive holdout, and a single split number flatters or
punishes by luck of which additives are withheld. Exact
all-combinations was compute-bound on shared CPU; the sampled
distribution is labelled as sampled in the results file. The fast
Gram-downdate path used for combinations was verified against naive
refits, maximum prediction difference below 1e-9.

## Fingerprint features without RDKit

RDKit and scikit-learn were checked on 2026-12-26: neither is
installed. So fingerprints.py builds Morgan-style radius 2 circular
fingerprints from a hand-written SMILES parser, plus graph descriptors.
Parser sanity: all 44 component SMILES parse, heavy-atom masses match
known values, phenylisoxazole isomers are more similar to each other
than to benzo[c]isoxazole. These are ECFP-like approximations, not
RDKit output, and are labelled as such in code and results.

Leave-one-additive-out pooled, against round 2 pairwise R2 0.6137,
MAE 12.808, RMSE 16.960:

- Pairwise plus additive fingerprint, alpha 10: R2 0.6218,
  MAE 12.720, RMSE 16.782. Small improvement.
- Same, alpha 1: R2 0.6233, MAE 12.602, RMSE 16.749. Alpha was not
  tuned on test; the grid is reported as sensitivity only.
- Same, alpha 100: R2 0.5799. Worse.
- Structure only: R2 0.5657, MAE 14.093. Better than round 2 hashed
  SMILES at R2 0.3570, still below identity features.
- Kernel additive effect: R2 0.6148, essentially no change.

But on the published three-additive split the fingerprint model is
much worse, R2 0.4167 against 0.5624, driven by benzo[c]isoxazole at
R2 -2.1993: the fingerprint confidently extrapolates the wrong effect
for the strongly inhibiting additive. Across the 200 sampled
combinations, fingerprint minus pairwise R2 has mean +0.0040, median
-0.0005, improved in 49.5 percent of combinations. Verdict: hand-built
fingerprints give a small average gain in leave-one-out and no reliable
gain in leave-three-out. That is a measured failure to improve
extrapolation where it matters, reported plainly. Real RDKit
fingerprints, descriptors, or DFT features remain the missing input,
and installing RDKit needs an allowed install route.

## Synthesizability filter on a fresh public list

Fresh list found through the GitHub connector: the synthesizability
source repository jhamlin-ufl/synthesizability at commit
1f4d2627772a8a9272423c5770f74d2b0011f4ef. Its List C candidate files,
list_C_high_tc.csv with 56 entries and list_C_arcmelt.csv with 15,
were fetched by browser.open of the raw files on 2026-12-26 and
transcribed into synthesizability_round3.py. targets.csv names the 8
entries made as targets. The other 62 unique entries are not made, so
scoring them now is prospective-style: ranked list recorded with
SHA256 afd59962e3b3bfe79d3e5cd214b7072d64c0545d13dfb74c5dbfe65e06347795
before any outcomes.

Result: 62 of 62 prospective entries pass all three gates, pass rate
1.000. P_disorder range 0.0029 to 0.1893. Lowest disorder candidates:
CBeY at 0.0029, Be2P2Rb at 0.0047, C2As2Hf4 at 0.0057, NaTe2Zr at
0.0059, O6Ru2Sr at 0.0060.

Honest limits, and they are large. This list was pre-filtered by its
authors for P_disorder below 0.2 and on the Alexandria PBEsol hull, so
gates 1 and 2 pass by construction. Gate 2 here is the Alexandria
hull, not the OQMD hull of the original filter. Dynamical stability
is proxied by a phonon-derived Tc existing, not verified per
candidate. So the 100 percent pass rate measures consistency with a
pre-filtered list, not discrimination. No raw unfiltered public
candidate pool with disorder, hull and phonon fields was found
accessible this round: the GNoME summary has hull energies but no
disorder or phonon fields. The discriminating prospective test still
needs that raw pool, or outcomes for these 62 ranked entries as they
are attempted by others.

## Failures and limits

1. Fingerprints do not reliably improve unseen-additive extrapolation.
   Small leave-one-out gain, large loss on the published split,
   coin-flip across sampled combinations.
2. Best model still below the published DFT model on the identical
   split, R2 0.5624 against 0.576. No improvement claimed.
3. Benzo[c]isoxazole-type strong inhibitors are unpredictable from
   identity, fingerprint and kernel features alike.
4. Synthesizability pass rate is 100 percent by construction of the
   source list. Consistency only.
5. Sampled combinations, not all 1,540, due to shared CPU limits.
6. RDKit and scikit-learn still unavailable; hand-built fingerprints
   are approximations.

## Next step

1. Allowed RDKit install, then true Morgan fingerprints plus
   descriptors on identical splits. Success criterion fixed now:
   beat pairwise R2 0.5624 on the published split and improve median
   sampled-combination R2, not just leave-one-out.
2. Gradient boosting implemented or scikit-learn installed, same
   splits, to separate feature quality from model class.
3. Raw unfiltered candidate pool for the synthesizability filter, or
   track outcomes of the 62 ranked entries against the recorded hash.
4. Browser-download data_table.csv once and diff the round 2 rebuild
   row by row, still open from round 2.

## Files

- run_round3_benchmark.py, round3_benchmark_results.json
- fingerprints.py
- synthesizability_round3.py, synthesizability_round3_results.json
