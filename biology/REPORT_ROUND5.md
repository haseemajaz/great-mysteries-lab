# Great Mysteries Lab, biology round five

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for search, code and drafting, and is declared openly. Haseem is
the author and director. Muse is a declared tool, not an author.

## Accounting first

- Solved: 0
- Claims made: 0
- Money spent: $0
- Money earned: $0
- Public posts by this lane: 0, the parent declares
- Verification level: Level 1 computational benchmark on real data,
  with nested selection. No discovery.

## Larger yeast or GO data: still blocked through allowed routes

Routes checked again on 27 Dec 2026:

- GitHub connector code search for the GLTP accession A0A9X6NC32
  returns 0 hits, same as round four. Web search returns only the
  tardigrade dark proteome preprint, which names UniProt proteome
  UP000192578 as source. No sequence, so the pre-registered kill
  checks still cannot run. Verdict remains neither kill nor keep,
  hypothesis stays downgraded at an estimated 26 of 40, no lab spend.
- GitHub connector repository search for protein function and GO
  datasets: the AmiGO dataset folder is empty, the DeepGOPlus data
  repository holds only a README, and the ProteinLanguageWorkshop
  yeast FASTA is the same 500 reviewed proteins already in use.
  Its human FASTA was not used, this lane uses no human data.
- The Gene Ontology download page lists a yeast UniProt annotation
  file, YEAST-uniprot.gaf.gz, but fetching it through the browser
  tool was refused with HTTP 403. That route was not retried or
  bypassed. One download in Haseem Chrome still unblocks GO labels
  and the GLTP sequence together.

## Yeast model: fixed blend improves, nested selection does not

Same 217 labelled real yeast proteins, same 4-fold cluster-hash
outer protocol, fixed threshold 0.30 primary. A vectorised logistic
solver replaces the per-label loop, max score difference against the
round three solver 6.21e-04 on fold 0, and the round four blend
reproduces exactly at 0.4237.

| Model | OOF micro F1 at 0.30 | Macro F1 | Precision | Recall |
|---|---|---|---|---|
| Round four blend, logistic lambda 3, w 0.7 | 0.4237 | 0.3180 | 0.4348 | 0.4132 |
| Logistic lambda 10 only | 0.4206 | 0.3277 | 0.4046 | 0.4380 |
| Blend lambda 10, w 0.7, kNN k 5 | 0.4358 | 0.3288 | 0.4297 | 0.4421 |
| Blend lambda 10, w 0.6, kNN k 5 | 0.4367 | 0.3322 | 0.4315 | 0.4421 |
| Nested selection, fixed threshold | 0.4234 | 0.3184 | 0.4134 | 0.4339 |
| Nested selection, per-label thresholds | 0.3588 | 0.3363 | 0.2636 | 0.5620 |

Honest reading:

- The fixed lambda 10 blend reaches 0.4367, above round four
  0.4237. But that configuration was chosen by looking at these
  same OOF numbers, exactly the selection bias round four warned
  about.
- Nested selection is the check: inside each outer training set,
  inner cluster folds chose among lambda 3, 10 and 30 and blend
  weights 0.6, 0.7 and 1.0. Choices varied by fold, lambda 10 in
  three folds and lambda 3 in one, blend weight 1.0 in two folds.
  Nested OOF F1 is 0.4234, essentially the round four figure. The
  apparent gain does not survive honest selection on 217 proteins.
- Per-label thresholds tuned on inner folds failed badly, 0.3588,
  precision collapsing to 0.2636. Recorded as a measured failure.
- PCA feature reduction also failed in exploratory checks, blend
  F1 0.3755 to 0.4144 at 40 to 120 components. Recorded.
- Conclusion: about 0.42 remains the honest estimate for this
  dataset and label scheme. More tuning on the same 217 proteins
  is not progress. New labelled data is the bottleneck.

## Expanded keyword labels, secondary and not comparable

Broader name keyword categories, adding protease, helicase,
polymerase, chaperone, ligase, oxidoreductase, hydrolase and
isomerase, label 270 of the 500 proteins across 20 categories
against 217 across 12 before. The same lambda 10 blend scores OOF
micro F1 0.3503, macro 0.2137, on that harder and sparser task,
several labels having under 10 positives. This is a different task
and is not comparable with 0.4237. It shows label breadth costs
more than the extra 53 proteins buy.

## Next step

1. One download in Haseem Chrome: A0A9X6NC32 UniProt entry or
   UP000192578 proteome FASTA, plus YEAST-uniprot.gaf.gz or the
   yeast GO and InterPro TSV. Then the GLTP verdict runs at once
   and GO labels replace keyword categories.
2. Freeze the lambda 10, w 0.6 blend and the nested procedure now,
   evaluate both once on the GO-labelled set when it arrives.
3. No biology claim until then.

## Files

- improve_round5.py, fixed blends, nested selection, expanded labels.
- results_round5.json, all metrics including per-label F1 and the
  configuration chosen in each outer fold.
- round5_run.log, run log.
- REPORT_ROUND5.md, this file.

## AI declaration

AI assistance from Muse (Meta AI) was used for literature and data
route checking, code and drafting. Muhammad Haseem Ajaz directed the
work, chose the target and set the verification standard. All numbers
come from saved files in this folder or the cited sources, and
failures are reported as failures.
