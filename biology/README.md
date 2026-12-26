# Biology lane: dark proteome function annotation

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for literature search, code and drafting. Public sequences and
annotation only. No pathogen engineering, no gain-of-function, no
bioweapon adjacent work, no human genetic data.

## Files

- `baseline.py`: CAFA-style baseline harness, pure Python standard library.
  Ingests a protein TSV, splits by time or homology cluster, predicts with
  composition plus dipeptide k-nearest neighbour voting, reports per label
  precision, recall and F1 plus an Fmax threshold sweep.
- `make_synthetic.py`: generates the clearly synthetic demonstration set.
  Labels carry a SYN prefix so they can never be mistaken for real GO terms.
- `synthetic_proteins.tsv`: 660 invented rows, 600 labelled, 60 unlabelled.
- `results_cluster.json`, `results_time.json`, `results_hash.json`: harness
  output for the three split modes on the synthetic set.
- `HYPOTHESIS_TEMPLATE.md`: one testable hypothesis template with a killer
  experiment, plus the ranking rubric for unknown proteins.
- `REPORT.md`: accounting, findings, failures and next steps.

## Run it

```bash
python3 make_synthetic.py
python3 baseline.py synthetic_proteins.tsv --split cluster --output results_cluster.json
python3 baseline.py synthetic_proteins.tsv --split time --output results_time.json
```

## Real data format

Same TSV shape with real data: accession, sequence, labels as semicolon
separated GO terms, reviewed true or false, cluster as a homology family
id if available, date as annotation year if available. The harness needs
no change to run on real data. See REPORT.md for the exact dataset route.
