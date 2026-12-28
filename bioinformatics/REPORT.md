# Great Mysteries Lab lane 11: bioinformatics holdout test

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was used
for code and drafting. Public $0 local work, no posting. Solved 0, claims 0,
$0. No human genetic data was used.

## Blocker, stated plainly

No chromosome annotated DNA sequence file is already local in the lab
folders, so a real chromosome holdout cannot be run from local data alone.
The only local sequence data found was `../biology/real_yeast_uniprot.fasta`
and `../biology/real_yeast_proteins.tsv`: 500 reviewed Saccharomyces
cerevisiae S288c protein entries, non-human, UniProt CC BY 4.0 via an MIT
licensed repository (see `../biology/make_real_yeast.py`), with no chromosome
field. Two separate tests were run instead. Nothing below is a biological
discovery claim.

## A. Labelled synthetic DNA chromosome holdout

Synthetic only, not a real genome. 12 synthetic chromosomes, 150 windows of
400 bp each. Positive windows have 6 planted copies of motif TATAAA. Train:
9 chromosomes, background GC target 0.32 to 0.48, 1,350 windows. Held out:
3 chromosomes, background GC target 0.60, 0.63, 0.66 (outside the train
range), 450 windows, 228 positive. Model: 3-mer multinomial naive Bayes.
Seed 20261229. Code: `experiment.py`. Full numbers: `results.json`.

| Test | AUC | Balanced acc. | Accuracy | F1 | TP | FP | TN | FN |
|---|---|---|---|---|---|---|---|---|
| 3-mer, chromosome holdout | 0.9954 | 0.5000 | 0.4933 | 0.0000 | 0 | 0 | 222 | 228 |
| 3-mer, random window split | 0.7764 | 0.6845 | 0.6844 | 0.6858 | 155 | 74 | 153 | 68 |
| GC fraction only, chromosome holdout | 0.8743 | 0.5000 | 0.4933 | 0.0000 | 0 | 0 | 222 | 228 |

Controls on the chromosome holdout, 20 repeats each:

| Control | AUC mean | AUC sd | AUC min | AUC max | Empirical p, AUC at least observed |
|---|---|---|---|---|---|
| Train labels shuffled | 0.4869 | 0.1957 | 0.0480 | 0.8273 | 0.0476 (1 of 21, the minimum possible) |
| Sequences shuffled within window | 0.8976 | 0.0014 | 0.8948 | 0.8996 | 0.0476 (1 of 21, the minimum possible) |

Reading, with the traps named:

1. Ranking transfers, calibration does not. Holdout AUC is 0.9954, yet at
   posterior threshold 0.5 every held out window is called negative, so
   balanced accuracy is 0.5000 and F1 is 0. A threshold fitted on train
   chromosomes is worthless under this GC shift. Reporting AUC alone would
   have hidden a total decision failure.
2. Holdout AUC above the random split AUC (0.9954 against 0.7764) is an
   artefact of the design, not stronger learning: the AT rich motif stands
   out more against a GC rich background, and positives have lower GC.
3. Composition carries most of the signal. GC only reaches AUC 0.8743, and
   shuffled sequences, which keep composition and destroy motif order, reach
   mean AUC 0.8976. Motif order adds ranking signal above that, but a k-mer
   score here is largely a GC meter.
4. The shuffled label control is not tight around 0.5 under shift: sd 0.1957,
   range 0.0480 to 0.8273. Distribution shift amplifies random label
   correlations in this model, so a single shuffled run would be a misleading
   null. Twenty repeats is still small, and p cannot go below 1 of 21.

## B. Real yeast protein cluster holdout

Real local public non-human data. Label: the coarse mitochondrial keyword
label already in the local TSV, 48 positive of 500 proteins. Model: amino
acid 2-mer multinomial naive Bayes. Holdout: 20 percent of homology
clusters held out entirely, 98 test proteins, 7 positive, 402 train. Note:
491 clusters for 500 proteins, so clusters are near singletons and this
holdout is close to a random split. It is not a chromosome holdout.

| Test | AUC | Balanced acc. | Accuracy | F1 | TP | FP | TN | FN |
|---|---|---|---|---|---|---|---|---|
| 2-mer, cluster holdout | 0.7410 | 0.6429 | 0.8265 | 0.2609 | 3 | 13 | 78 | 4 |
| 2-mer, random split | 0.7482 | 0.5248 | 0.8400 | 0.1111 | 1 | 11 | 83 | 5 |

Controls on the cluster holdout, 20 repeats each:

| Control | AUC mean | AUC sd | AUC min | AUC max | Empirical p, AUC at least observed |
|---|---|---|---|---|---|
| Train labels shuffled | 0.5468 | 0.0752 | 0.4223 | 0.7127 | 0.0476 (1 of 21, the minimum possible) |
| Sequences shuffled within protein | 0.6885 | 0.0502 | 0.5573 | 0.7630 | 0.2381 (5 of 21) |

Reading: AUC 0.7410 beats all 20 shuffled label controls, but with only 7
positive test proteins this is fragile, and shuffled sequences reach mean
AUC 0.6885 with p 0.2381, so amino acid composition explains most of the
signal and 2-mer order is not established beyond composition. The keyword
label is also incomplete annotation, which depresses precision (13 false
positives against 3 true positives). No claim follows from this.

## Falsifier

The transferable motif signal reading is falsified if, on a pre-registered
untouched held out chromosome, 3-mer AUC is at or below the shuffled label
control maximum, or GC only matches or beats the k-mer model, or thresholded
balanced accuracy stays at 0.5 after a pre-registered calibration rule. The
yeast reading is falsified the same way against its shuffled controls, and
the shuffled sequence control already shows composition is the main driver
there.

## Next criterion

Obtain a licence clear public non-human genome with chromosome annotation
into the lab folder, pre-register one held out chromosome before fitting,
and require all of: AUC above 0.70, AUC above the shuffled label 95th
percentile from at least 100 repeats, AUC at least 0.05 above GC only, and
balanced accuracy above 0.60 under a calibration rule fixed before seeing
the held out chromosome. Until then: solved 0, claims 0, $0, no posting.

## Reproduce

`python3 experiment.py` in this folder rewrites `results.json`. Pure
standard library, deterministic seeds, about one minute on this machine.
