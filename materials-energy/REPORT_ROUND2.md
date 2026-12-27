# Materials and energy, round two

Accounting: solved 0, claims 0, spent $0, earned $0. Screening and
prediction only. Nothing posted by this lane.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting.

## What was done

Perovskite composition holdout, the round one next step. Data:
Perovskite_Stability_with_features.csv from the public GitHub repo
irfan786khan/Hybrid-RF-LSTM-Model, blob
51a2646e37e68b371d9192b9ca7f33bb89214837, sourced by that repo from a
Kaggle perovskite stability dataset. The underlying data licence is
not stated, so the CSV is not redistributed here. Its SHA256 is
ff50c0a35e63577b74336280971c808c8fb0fe00b2f008e6d9b5b857fa82f1e0.
1,929 compounds, 72 numeric features, target energy above hull in
meV per atom, mean 105.5, median 84.2, 13.1 percent exactly zero.

Honest scope limit: every row is an oxide perovskite, X site oxygen.
This is thermodynamic stability screening of oxide compositions, not
halide solar-cell device lifetime. It does not touch the perovskite
solar stability bottleneck from round one.

Model: ridge regression, lambda 10, standardised features, closed
form in numpy. Splits: random 5-fold, leave-one-B-site-element-out
(11 elements with at least 50 rows), leave-one-A-site-element-out
(6 elements). Two feature sets: all features, and all except
formation energy, which is close kin to the target and may not be
available for a truly new candidate without a DFT calculation.

## Results, raw target

| features | split | R2 | MAE meV/atom |
|---|---|---:|---:|
| all | random 5-fold | 0.7645 | 30.2 |
| all | B-site holdout pooled | 0.6604 | 37.2 |
| all | A-site holdout pooled | 0.5459 | 43.7 |
| no formation energy | random 5-fold | 0.5646 | 39.1 |
| no formation energy | B-site holdout pooled | 0.2679 | 52.2 |
| no formation energy | A-site holdout pooled | 0.0295 | 59.6 |

Composition holdout costs real accuracy, and removing formation
energy costs far more under holdout than under random split. Without
it, A-site extrapolation is near worthless pooled, R2 0.03, and
several B-site groups go strongly negative: Cr -4.46, V -3.37,
Zr -2.09, Ti -2.41. Even with all features, Ti holdout fails,
R2 -2.94, MAE 67.5 against mean baseline 61.2, and Ba A-site holdout
is R2 -0.04. Random-split numbers flatter this task, as in the
chemistry lane.

## Failures recorded

Log1p target transform, tried because the target is skewed with a
zero mass, extrapolates catastrophically under composition holdout:
A-site pooled R2 -741 with all features, MAE 133.2. Exponentiating
linear predictions outside the training composition family blows
up. Recorded, not used. A larger early-life battery set was not
obtained this round: CALCE states no licence and the accessible
mirrors carry only the same four CS2 cells, so no new battery claim.

## Verdict and next step

Candidate screening only. A ridge model can rank oxide perovskite
stability within known composition families, MAE about 30 meV per
atom, but unseen A-site or B-site chemistry needs formation-energy
class information or a model with composition-aware structure, and
even then Ti and Ba families fail. Next: gradient boosting or
kernel model under the same holdouts, halide perovskite device
stability data with composition groups, and Severson-style battery
features if a licensed larger set is reachable.
