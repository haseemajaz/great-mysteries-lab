# Chemistry lane report, round 2, 26 December 2026

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Money spent: $0
- Money earned: $0
- Public posts, submissions, outreach by this lane: none. Parent declares.
- Data used this round: REAL Buchwald-Hartwig data, rebuilt from primary
  plate files. Round 1 synthetic numbers are not reused as results.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for literature search, hypothesis generation, code and computation.
All statements, code and data needed to check the result are published
with this note. Errors are ours. We claim only the level of verification
stated. Current level: Level 2 reproduction on real public data, no new
chemistry claimed.

## Safety boundary kept

Public data, prediction and screening only. No chemical weapons, no
dual-use synthesis routes, no client data, and no lab instructions for
hazardous work were used or produced.

## Real data obtained, and how

Source: doylelab/rxnpredict on GitHub, commit
57e15fdb7f7483c6bf3a601df69f6ac9e5af6965, MIT licence in
real_data/LICENSE.txt. Fetched file by file through the GitHub
connector on 26 Dec 2026. No exec scraping was used.

The processed data_table.csv is 1,246,868 bytes, too large for the
connector display, and a mirror CSV at 1,493,192 bytes has the same
problem. So the dataset was rebuilt from the 12 yield_data plate files
(108,147 to 128,636 bytes each) plus layout/Table_S1.csv,
layout/Table_S2.csv and the four smiles lists, following the repo
build_table.py logic: yield is product_scaled, location maps to plate
row and column, layout gives ligand, additive, base and aryl halide.

Rebuild check: 4,608 raw plate rows, 9 rows with NA location excluded
from mapping, 4,608 wells in the full table, and exactly 3,955
benchmark rows after excluding controls (no additive or no aryl
halide) and additive 7. That matches the published 3,955 reaction
benchmark count exactly. Yield mean 33.085, standard deviation 27.288,
minimum 0, maximum 100, 236 reactions at yield 0, none at exactly 100.
Components: 15 aryl halides, 4 ligands, 3 bases, 22 additives.

Files: build_real_dataset.py, buchwald_hartwig_real.csv,
buchwald_hartwig_all_wells.csv, buchwald_hartwig_provenance.json,
real_data/ with the fetched primary files.

## Real benchmark results

Models: train mean; ridge on one-hot main effects; ridge on main
effects plus all pairwise component interactions; ridge on hashed
SMILES character n-grams (round 1 harness features); bagged CART
forest on one-hot main effects. No RDKit, no scikit-learn, no DFT
descriptors in this environment. MAE and RMSE in yield points.

Random 80/20 split, test n 791:

- Mean: MAE 24.008, RMSE 28.143, R2 -0.0095
- Ridge main: MAE 11.445, RMSE 14.670, R2 0.7257
- Ridge pairwise: MAE 7.447, CI 6.976 to 7.898, RMSE 10.055, R2 0.8711
- Ridge hashed SMILES: MAE 17.577, RMSE 21.020, R2 0.4368
- Forest one-hot: MAE 12.139, RMSE 15.555, R2 0.6916

Random 5-fold pooled, n 3,955:

- Mean: MAE 23.359, RMSE 27.307, R2 -0.0014
- Ridge main: MAE 11.124, RMSE 14.308, R2 0.7251
- Ridge pairwise: MAE 7.360, CI 7.160 to 7.571, RMSE 10.052, R2 0.8643
- Ridge hashed SMILES: MAE 17.481, RMSE 20.877, R2 0.4147
- Forest one-hot: MAE 12.063, RMSE 15.556, R2 0.6750

Leave-one-additive-out pooled, all 22 additives, n 3,955. This is the
extrapolation test. The held-out additive was never trained on:

- Mean: MAE 23.533, RMSE 27.482, R2 -0.0143
- Ridge main: MAE 14.320, RMSE 18.344, R2 0.5481
- Ridge pairwise: MAE 12.808, CI 12.464 to 13.156, RMSE 16.960, R2 0.6137
- Ridge hashed SMILES: MAE 18.356, RMSE 21.881, R2 0.3570
- Forest one-hot: MAE 14.022, RMSE 18.238, R2 0.5533

Per-additive detail is in real_benchmark_results.json. Hardest
held-out additives for ridge pairwise: additive 13, MAE 25.764,
R2 -5.2933, yield mean 9.0; additive 10, MAE 20.806, R2 -1.1118.
Easiest: additive 22, MAE 7.707, R2 0.8442; additive 21, MAE 8.382,
R2 0.8243. Strongly inhibiting unseen additives are where the model
fails, which is chemically sensible and worth stating plainly.

## Where we stand against published numbers

Published comparison from round 1: histogram gradient boosting with
120 DFT descriptors, random split R2 0.953, RMSE 6.07, falling to
R2 0.576, RMSE 17.60 when three additives were withheld at once.

Our random R2 0.8643 pooled is below published 0.953. No surprise:
pairwise one-hot interactions are not DFT descriptors, and we claim
no improvement. Our leave-one-additive-out R2 0.6137, RMSE 16.960
looks close to the published unseen-additive numbers, but the tests
differ: we withhold one additive at a time, they withheld three at
once, which is harder. So the honest statement is: honest baselines
reproduced on real data, random-split performance below the published
DFT model, extrapolation gap confirmed in our own numbers, R2 falls
from 0.8643 random to 0.6137 unseen additive. No inflated claim.

Hashed SMILES features are weak here, R2 0.4147 random and 0.3570
unseen additive. Structure text alone, without RDKit fingerprints or
descriptors, does not carry the chemistry. That is a measured failure,
not a guess.

## Synthesizability filter, campaign consistency test

Prospective-style test, honestly labelled: the three hard gates were
found post hoc in Di Gianluca et al. 2026, so scoring other published
campaigns is a consistency check, not prospective validation. Only
aggregate facts from sources checked 26 Dec 2026 were encoded, missing
fields stayed missing. Code: synthesizability_round2.py, output
synthesizability_round2_results.json.

- Di Gianluca passes all gates: score 100, high confidence, formed
  8 of 11, 72.7 percent.
- Di Gianluca fails at least one gate: score 64.7, high confidence,
  formed 0 of 23, 0 percent.
- Gautier ABX 18-electron campaign: score 100, medium confidence,
  2 of 2 known gates passed, formed 15 of 16, 93.8 percent. This
  campaign was pre-filtered by family, large hull margin and mostly
  low disorder, and it formed at high rate.
- Narayan sulfide and selenide campaign: score none, low confidence,
  no gate fields in source, formed 0 of 15.
- Montoya oxide campaign: score none, low confidence, formed 0 of 6
  predicted structures. New compounds appeared in 1 of 6 systems, not
  the predicted ones.
- A-Lab corrected campaign: score 100 on 1 of 1 known gates, low
  confidence, formed 36 of 57, 63.2 percent, new to platform not
  necessarily new to science. The critique that many products were
  compositionally disordered variants is exactly the failure mode the
  disorder gate exists to flag.

Reading: pre-filtered campaigns formed at high rate, weakly filtered
campaigns at low rate, and disorder is the recurring trap. The pass
rate of the full three-gate filter on a fresh candidate list is still
unmeasured. That needs a public candidate list with disorder, hull
and phonon fields present, scored before outcomes are known.

Sources: https://hub.valency.io/works/W_stppb9ts_v1 and
https://molastria.com/read/chem-ml/frontier.en.html and
https://cy2ai.com/lab-in-the-loop/

## Failures and limits

1. No DFT descriptors, no RDKit, no scikit-learn. Our best model is
   pairwise interactions of component identity. It cannot generalise
   to a new ligand or aryl halide class at all, only to new
   combinations and, partially, unseen additives.
2. Hashed SMILES ridge is poor. Fingerprints or descriptors are
   required for structure-based extrapolation.
3. Leave-one-additive-out is easier than the published
   three-additive hold-out. Direct comparison would flatter us, so
   we do not make it.
4. Yield is product_scaled from the primary files, capped in source
   at 0 to 100. Rebuild matches the published row count exactly, but
   we did not diff against data_table.csv row by row because that
   file is too large for the connector. A browser download of that
   one file would close the check.
5. Synthesizability test is retrospective consistency, not
   prospective validation.

## Next step

1. Install or vendor RDKit and scikit-learn if allowed, add Morgan
   fingerprints and simple descriptors beside one-hot features, same
   splits, plus leave-three-additives-out to match the published test.
2. Browser-download data_table.csv once and diff the rebuild row by
   row. Expected identical yields for the 3,955 benchmark rows.
3. Score a fresh public predicted-materials list with all three gate
   fields present, record the pass rate and the ranked list with a
   hash, before any outcomes are known. That is the real prospective
   test.
