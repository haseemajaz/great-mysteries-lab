# Chemistry lane report, 26 December 2026

## Accounting first

- Mysteries solved: 0
- Claims made: 0
- Money spent: $0
- Money earned: $0
- Public posts, submissions, outreach: none
- Data used for the demonstration run: synthetic, clearly labelled.
  No chemistry result is claimed yet.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for literature search, hypothesis generation, code and computation.
All statements, code and data needed to check the result are published
with this note. Errors are ours. We claim only the level of verification
stated. Current level: Level 1 tooling only, no scientific result.

## Safety boundary kept

Public data, prediction and screening only. No chemical weapons, no
dual-use synthesis routes, no client data, and no lab instructions for
hazardous work were used or produced.

## What the literature says, checked 26 Dec 2026

### Reaction yield prediction

The Buchwald-Hartwig high-throughput dataset from Ahneman, Estrada, Lin,
Dreher and Doyle (Science, 2018) remains the cleanest public benchmark:
3,955 reactions, four components combined combinatorially, 120 DFT
descriptors. A 2026 reconstruction reports histogram gradient boosting
at RMSE 6.07 percent yield and R2 0.953 on a random split, falling to
RMSE 17.60 and R2 0.576 when three additives are withheld entirely.
That gap is the whole lesson: random splits measure interpolation,
group hold-outs measure extrapolation to unseen chemistry.
Source: https://www.k-dense.ai/use-cases/buchwald-hartwig-c-n-coupling-yield-prediction

Random forest was the original strong baseline on this dataset, with
R2 about 0.92 on random splits in the original work, and tree ensembles
degrade more gracefully than linear models on unseen reagents.
Source: https://link.springer.com/article/10.1186/s13321-023-00715-x

USPTO patent reactions are far larger but far noisier: yields are
reported inconsistently, failed reactions are mostly absent, and
reported R2 on USPTO Suzuki data has been as low as 0.388 where the
same style of model reaches about 0.92 to 0.95 on high-throughput data.
The Open Reaction Database is the better structured route in: public,
CC-BY-SA, with reactants, reagents, conditions, outcomes and yields,
including high-throughput screens and the USPTO grant corpus.
Source: https://docs.open-reaction-database.org/en/latest/data.html

Reaxys is commercial and was not used. No paid data is needed for the
first real run.

### Synthesizability of predicted materials

Di Gianluca et al. (2026) tried to make 34 ternary compounds listed as
stable or nearly stable in OQMD, the Materials Project and Alexandria,
by arc melting. Only 8 formed the predicted structure or a polymorph
of it, and 3 of those were already in the literature. Three criteria
that need no new DFT separated the outcomes after the fact: predicted
site-disorder probability below 0.2, energy below the OQMD hull, and
dynamical stability. Eleven of 34 met all three, all 8 that formed
were among those 11, and none of the other 23 formed. The criteria
were found post hoc, have not been tested prospectively, and only one
synthesis route was tried, so not formed does not mean cannot be made.
Sources: https://arxiv.science/abs/2611.09671 and
https://molastria.com/read/chem-ml/frontier.en.html

Wider screening practice agrees on the ingredients and disagrees on
thresholds: energy above hull around 0.1 eV per atom and lowest phonon
frequency at or above -0.1 THz are common filters, but metastable and
phonon-unstable materials are sometimes still made, so these work as
scores, not as absolute laws.
Sources: https://www.nature.com/articles/s41467-025-61778-y?fromPaywallRec=false
and https://pmc.ncbi.nlm.nih.gov/articles/PMC9996807/

## Code built

Folder: `~/workspace/great-mysteries-lab/chemistry/`

- `yield_benchmark.py`: ingests reactants, reagents, product, yield and
  optional group. Removes exact duplicate reactions before splitting.
  Features are hashed character n-grams of reactants plus reagents only;
  the product string is not a feature. Models are train mean, ridge
  regression, and a bagged decision-tree forest in NumPy, because
  scikit-learn and RDKit are not installed in this environment.
  Splits are random 80/20 and leave-one-group-out. Metrics are MAE,
  RMSE, R2 and bootstrap 95 percent confidence intervals for MAE.
- `synthetic_reactions.csv`: labelled synthetic demonstration data,
  1,200 generated rows, 8 scaffold groups, hidden token effects.
- `benchmark_results.json`: full output of the demonstration run.
- `synthesizability.py`: scorecard with the three 2026 hard gates plus
  soft criteria for energy above hull, database agreement and route
  suitability. Missing fields lower confidence instead of being
  invented.
- `synthesizability_results.json`: worked scoring of five literature
  cases.

## Demonstration results, synthetic data only

1,187 rows used after removing 13 exact duplicates. Yield mean 66.3,
standard deviation 19.0. These numbers describe the synthetic
generator, not any real reaction.

Random 80/20 split, MAE in yield points:

- Mean baseline: 14.70, 95 percent CI 13.38 to 16.19
- Ridge: 10.42, CI 9.37 to 11.51, R2 0.491
- Bagged forest: 9.41, CI 8.54 to 10.32, R2 0.599

Leave-one-group-out, unseen scaffold groups, MAE:

- Mean baseline: 15.80, CI 15.17 to 16.43
- Ridge: 12.59, CI 12.08 to 13.09, R2 0.347
- Bagged forest: 11.71, CI 11.26 to 12.21, R2 0.433

The harness behaves as intended: group hold-out is harder than random
split, the forest beats ridge, and both beat the mean. That validates
the plumbing. It validates nothing about chemistry.

## Scorecard worked examples

- Passes all three hard gates: score 100, priority. In the 2026 study
  this class formed 8 times out of 11.
- Fails one hard gate: score about 65 to 71, borderline. In the study,
  none of the 23 outside the filter formed, so borderline means expert
  review, not optimism.
- LaNiSi3 and GdFeGe3 pattern, low disorder and below hull but
  dynamically unstable: borderline score, and in reality they separated
  into other phases. Dynamical stability is not optional.
- YCoSi3: predicted structure dynamically unstable, but a polymorph
  about 8 meV per atom higher is stable and formed. Lesson encoded in
  the scorecard notes: score polymorphs, not only the ground state.
- YCoSi: both competing structures dynamically stable, so phonons alone
  cannot say which forms. Confidence flag stays low when fields are
  missing, by design.

## Failures and limits, stated plainly

1. No real dataset was run. Downloading through exec scraping is
   forbidden in this workspace, so the demonstration is synthetic and
   no yield claim exists yet.
2. RDKit and scikit-learn are not installed. Hashed text features are a
   plumbing substitute, not chemical features. Morgan fingerprints plus
   descriptors are the correct next step.
3. The NumPy forest is slow: about 105 seconds for 1,187 synthetic rows
   across both splits. Fine for a benchmark, wrong for a large corpus.
4. The synthesizability criteria are post hoc from one study, one
   synthesis route, 34 targets. Treating them as a law would repeat
   the exact mistake the study warns about.
5. Yield datasets mostly lack failed reactions. Any model trained only
   on reported successes will be optimistic where it matters most.

## Exact dataset to fetch next, and how

First choice: Buchwald-Hartwig from the Doyle lab repository,
https://github.com/doylelab/rxnpredict , files `data_table.csv` and the
`yield_data` folder. Fetch only those files through the browser or an
approved download, not the full archive, which mirrors at about 763 MB.
Convert to reactants, reagents, product, yield, with group set to the
additive identity, so leave-one-group-out reproduces the published
unseen-additive test. Success bar fixed in advance: beat the mean and
ridge baselines on group hold-out, and report the random split only as
interpolation.

Second choice: one Open Reaction Database high-throughput dataset from
https://docs.open-reaction-database.org/en/latest/data.html , single
Parquet file from the Hugging Face mirror, converted with ord-schema.
Group by reaction class or scaffold.

## Next 14 days

- Days 1 to 2: fetch Buchwald-Hartwig files as above, record licence
  and provenance, convert to harness CSV.
- Days 3 to 4: install or vendor RDKit and scikit-learn if allowed, add
  Morgan fingerprint features beside hashed features, same splits.
- Days 5 to 7: run random, leave-one-additive-out and
  leave-one-ligand-out. Publish the table locally with confidence
  intervals, including where we lose to published numbers.
- Days 8 to 10: scorecard v2. Add polymorph handling and database
  disagreement, then score a public candidate list with all fields
  present so confidence is high.
- Days 11 to 12: failure analysis. Which reactions and materials does
  each filter get wrong, and is the error data, features or physics.
- Days 13 to 14: write the public working note with exact text for
  Haseem to approve, AI declaration attached, claiming only the level
  actually reached.
