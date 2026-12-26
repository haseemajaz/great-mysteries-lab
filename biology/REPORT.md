# Biology lane report, 26 Dec 2026

## Accounting first

Solved 0. Claims 0. Money spent $0. Money earned $0. Public posts 0.
Submissions 0. Outreach 0. No biology result is claimed yet. The only
numbers below come from a clearly labelled synthetic dataset, so they
prove the harness runs, nothing about real proteins.

AI declaration: Directed by Muhammad Haseem Ajaz. AI assistance from Muse
(Meta AI) was used for literature search, hypothesis generation, code and
drafting. All statements, code and data needed to check the result are in
this folder. Errors are ours. We claim only the level of verification
stated, which today is Level 1 tooling, no biological claim.

Safety scope held: public sequences and annotation only. No pathogen
engineering, no gain-of-function, no bioweapon adjacent work, no human
genetic data. Pathogen dark proteome papers found in search were noted
and deliberately excluded as targets.

## What the status check found

- The dark proteome is large. Estimates put dark proteins at about 14
  percent of archaeal and bacterial proteomes and 44 to 54 percent in
  eukaryotes and viruses, mostly unknown unknowns with unknown location
  and function. Source: https://en.wikipedia.org/wiki/Dark_proteome
- A concrete, safe, current target exists. In two tardigrade species, 33
  and 43 percent of proteins lack an InterPro cross-reference in UniProt,
  and the authors define a conserved dark core of 1,898 proteins from
  public AlphaFold models. Tardigrades are non-pathogen, famous for
  stress survival, and a conserved dark core is exactly our ranking
  rubric applied by someone else. Source:
  https://biorxiv.science/record/biorxiv%3A10.64898%2F2026.12.14.773776/structural-and-compositional-organization-of-the-conserved-tardigrade-dark-proteome
- CAFA is the field scoreboard. CAFA5 training data was 142,246 proteins
  with GO annotations validated by experimental evidence codes in UniProt
  version 2022_05, hosted with Kaggle. Source:
  https://pmc.ncbi.nlm.nih.gov/articles/PMC13142333/
- CAFA6 on Kaggle was scheduled October 2025 to June 2026 and has now
  closed, so there is no live challenge to enter today. The next edition
  is a watch item, and CAFA5 data is the training ground. Source:
  https://yanshouyu.github.io/public-datasets-for-machine-learning-in-life-science/
- InterPro is beginner friendly: the REST API is free with no
  authentication, and downloadable InterPro data is CC0. Source:
  https://heurekaskills.com/interpro/
- UniProt REST can return TSV with chosen fields, which matches our
  harness input shape. Source:
  https://www.zubairkhalid.com/knowledge/bioinformatics/interpro-tutorial-for-protein-domain-analysis

## What was built

`baseline.py`, pure Python standard library because scikit-learn is not
installed in this workspace and no install was attempted. It ingests a
protein TSV with accession, sequence, labels, reviewed flag, and optional
cluster and date columns. Split order: time split if dates exist,
homology-aware cluster group split if clusters exist, deterministic hash
split otherwise. Model: amino acid composition plus dipeptide composition,
cosine k-nearest neighbour label voting with k equal to 5. Metrics: per
label precision, recall and F1, micro and macro F1, and an Fmax sweep over
vote thresholds in the spirit of CAFA scoring.

`make_synthetic.py` generated 660 invented rows, 600 labelled across four
SYN-prefixed fake function classes and 60 unlabelled dark stand-ins, with
homology clusters and annotation years. Seed fixed at 20261226.

## Results, synthetic data only

Homology-aware cluster split, train 413, test 187, zero cluster overlap,
threshold 0.30: micro precision 0.9742, recall 0.8630, F1 0.9153, macro
F1 0.8931. Fmax sweep best micro F1 0.9212 at threshold 0.45. Weakest
class was the enzyme-like class, F1 0.7692, recall only 0.6579.

Time split, train 421, test 179: micro F1 0.9018 at threshold 0.30, Fmax
sweep best 0.9227 at threshold 0.65.

Hash split, train 464, test 136: micro F1 0.9164, Fmax best 0.9315. The
hash split flatters the model because related sequences leak across the
split, which is why it is only a fallback and a warning.

These F1 values near 0.92 are inflated by construction. Synthetic classes
have strong composition bias and motifs. Real CAFA performance is far
lower and far harder. Anyone quoting 0.92 as a biology result would be
lying, including us.

## Failures and limits, stated plainly

- No real dataset was obtained today. Downloading through exec would be
  scraping, which is forbidden, and Kaggle needs Haseem signed in through
  his own Chrome. So the demonstration is synthetic and labelled as such.
- scikit-learn is absent, so the baseline is k-nearest neighbour voting
  instead of logistic regression. That is acceptable for a floor, and the
  harness interface will not change when a stronger model is added.
- No GO hierarchy handling yet. Real CAFA scoring propagates annotations
  up the GO graph. Our per label metrics treat terms as independent.
- No homology transfer baseline yet, the BLAST-style method every real
  method must beat. Composition voting alone is a weak floor.
- Cluster split test size is uneven, 187 of 600, because cluster hashing
  is not stratified. Acceptable for a demonstration, fix before real data.
- Auto split prefers time over cluster. On real data we should report
  both, because CAFA is time-delayed by design and homology leakage is
  the other classic trap.

## Exact dataset to fetch next, and how

Route 1, preferred, CAFA5 training data. In Haseem Chrome, signed in to
Kaggle, open the CAFA5 competition data page and download the training
files, the protein sequences and the GO term annotations for the 142,246
experimentally annotated proteins. Verify the exact filenames on the page
before downloading. Then convert locally: join sequences to terms by
accession, write our TSV shape with labels as semicolon separated GO
terms, reviewed flag where available, and no date or cluster at first.
Run the harness unchanged. That gives the first real baseline number.

Route 2, no account needed, UniProt plus InterPro. In the UniProt query
builder, pick one non-pathogen model organism, filter to reviewed entries
with GO terms, and download TSV with accession, sequence and GO fields,
verifying field names in the builder. Separately pull InterPro entries
for the same accessions through the free REST API to build homology
clusters. This is smaller than CAFA5 but fully open and licence clean.

Route 3, the mystery target itself. The tardigrade conserved dark core of
1,898 proteins, from the December 2026 preprint above, once its protein
list is obtained from the paper supplement or rebuilt from UniProt and
AlphaFold public data. These are the unknown proteins our ranking rubric
would score first. No labels exist for them, which is the point: the
baseline trained on Routes 1 and 2 makes Level 1 candidate predictions,
and the hypothesis template turns the best one into a killable claim.

## Hypothesis work

`HYPOTHESIS_TEMPLATE.md` holds one testable hypothesis template with a
fictional worked example, the experiment that would kill it, and an eight
axis ranking rubric: conservation, expression evidence, structure signal,
genomic context, existing phenotype data, novelty, tractability, and a
safety gate that excludes rather than scores. Tie breaker is the cheapest
killer experiment, because a fast no beats a slow maybe.

## Next 14 days

- Days 1 to 2: fetch CAFA5 training data through Haseem Chrome, convert
  to harness TSV, record file sizes and row counts, no modelling yet.
- Days 3 to 4: first real baseline run, hash split only, then add GO
  hierarchy propagation so metrics match CAFA conventions.
- Days 5 to 7: build homology clusters from InterPro families, rerun with
  cluster split, report the leakage gap between hash and cluster scores.
- Days 8 to 10: add a homology transfer baseline, nearest neighbour by
  sequence identity proxy, and a logistic regression option if a library
  is available without spend. Beat the floor or say so.
- Days 11 to 12: score tardigrade dark core candidates with the ranking
  rubric, shortlist ten, write one full hypothesis with killer experiment.
- Days 13 to 14: literature check on the shortlist to confirm each is
  still unknown, freeze code and data versions, write report v2 with real
  numbers and the same accounting first.

Blocker: one manual download step by Haseem in his Chrome for CAFA5 data,
or approval to fetch UniProt and InterPro through their public APIs.
Everything else is local and $0.
