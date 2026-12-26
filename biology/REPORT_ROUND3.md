# Great Mysteries Lab, biology round three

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
  plus literature evidence review. No discovery, no function claim.

## Headline: real yeast model improved, honestly

Same data, same homology cluster split as round two (train 154,
test 63, zero cluster overlap), same 12 keyword labels, sequence only.

Round two reference: micro F1 0.2167 at threshold 0.30, macro F1
0.1428, test Fmax sweep 0.2449. Reproduced exactly by the base model
in improve_round3.py, which validates the comparison.

Round three, test split at fixed threshold 0.30 unless stated:

| Model | Micro F1 | Macro F1 | Test sweep | Honest CV-tuned |
|---|---|---|---|---|
| Base kNN (round two) | 0.2167 | 0.1428 | 0.2449 | 0.2733 |
| Rich kNN k=5 | 0.4324 | 0.3941 | 0.4324 | 0.3441 |
| Rich kNN standardised | 0.3624 | 0.2658 | 0.3960 | 0.3204 |
| Logistic base, per label | 0.3129 | 0.2497 | 0.3284 | 0.3204 |
| Logistic rich, per label | 0.3699 | 0.2914 | 0.3743 | 0.3590 |
| Centroid rich | 0.1650 | 0.1582 | 0.1659 | 0.1655 |

Honest CV-tuned means per-label thresholds chosen by 4-fold CV inside
train only, then applied once to test. Test sweep is optimistic and
never the headline.

How to read this without fooling ourselves:

- The single test split flatters rich kNN. Its train CV micro F1 is
  only 0.2920, and its honest CV-tuned test F1 is 0.3441, not 0.4324.
  The 0.4324 is a fixed-threshold result on one small test set
  (63 proteins, 68 label instances), reported because the threshold
  was fixed in round two, but it is not a stable estimate.
- The robust comparison is 4-fold cluster-hash out-of-fold over all
  217 labelled proteins, threshold 0.30: base kNN 0.2713, rich kNN
  0.3320, rich kNN standardised 0.3748, logistic rich 0.4082. The
  improvement survives every fold rotation, so it is real for this
  dataset and label scheme. Logistic rich is the best honest model:
  out-of-fold 0.4082 against base 0.2713, macro 0.3101 against 0.1964.
- Still weak in absolute terms. Precision at honest thresholds is
  0.23 to 0.28. This is a floor raised, not a competitive method.
  Competitive protein function prediction uses protein language
  models, homology transfer and structure, and GO labels, none of
  which this lane has yet.

What drove the gain, ablation at threshold 0.30 on test:

- Scalars only (15 features: length, hydrophobicity mean and spread,
  charge, composition classes, hydrophobic window maxima) with kNN:
  F1 0.3946. Most of the rich kNN gain is these physicochemical
  scalars, especially hydrophobic window signal, which separates
  membrane, transporter and mitochondrial proteins.
- Rich without scalars, kNN: 0.2794. AAC only kNN: 0.2714.
  AAC plus dipeptide frequencies kNN: 0.2256. Grouped dipeptide
  only: 0.2302. Termini only: 0.2411.
- Logistic uses composition better than kNN: logistic rich without
  scalars 0.3497, logistic scalars only 0.2782. The two model families
  extract different signal, which is why logistic rich wins overall
  out-of-fold.
- Caveat on raw-scale rich kNN: scalar magnitudes dominate cosine
  similarity by accident of scaling. Standardising features gives a
  lower test number (0.3624) but a higher out-of-fold number
  (0.3748 against 0.3320), so standardised is the defensible kNN.
- Centroid and rank ensemble did not help: centroid 0.1650, ensemble
  sweep 0.3553 below logistic rich sweep 0.3743. Recorded as failures.

Per label, rich kNN at 0.30: ribosomal F1 1.0000 (4 of 4),
transporter 0.8571, mitochondrial 0.5641, synthase 0.5000,
dehydrogenase 0.4000, membrane 0.4000, transcription 0.3750,
transferase 0.3000, nuclear 0.2000, kinase 0.1333, ATPase 0,
phosphatase 0. Test positives per label are 1 to 17, so single
proteins swing these numbers. Kinase, ATPase and phosphatase remain
near zero for every model tried: composition does not carry their
signal at this sample size.

## GO-labelled data: still blocked, exact reasons

Routes tried this round through the GitHub connector and browser:

- UniProt REST reviewed yeast TSV with GO IDs and InterPro was
  re-verified live by browser open on 26 Dec 2026. It returns real
  GO terms and InterPro cross references for 500 proteins. Blocker
  unchanged: browser text cannot be saved to a file through allowed
  routes, and transcribing 2,264 lines by hand is error prone.
  One download in Haseem Chrome unblocks it, URL in REPORT_ROUND2.md.
- LMC1103/protein-function-prediction-deepgoplus: README confirms
  CAFA5 data comes from Kaggle, no data files in repo.
- andrewdalpino/CAFA5, described as the CAFA5 dataset repo: the
  dataset folder contains only a .gitignore. Data is gitignored,
  notebooks expect ./dataset/train/train_terms.tsv locally.
- chenh9313/Yeast_GoTerm: scripts only, README is one line.
- goa_yeast.gaf copies on GitHub (biopython, DNALinux/biosamples)
  are the same alphabetical subset as round two, 3 accession overlap
  with our 500 sequences. Not usable.
- CAFA5 solution repos (55 found) ship code and notebooks, data
  stays on Kaggle.

Conclusion: no GO-labelled table is obtainable through allowed
routes today. The blocker is one file download in Haseem Chrome,
either the UniProt TSV or CAFA5 Kaggle training files. Until then
labels remain keyword categories, stated plainly in every report.

## A0A9X6NC32 GLTP hypothesis: evidence deepened, and weakened

Sources checked 26 Dec 2026: the tardigrade dark proteome preprint
full text (Barahtjan, Arakawa and D'Angelo, bioRxiv 15 Dec 2026,
DOI 10.64898/2026.12.14.773776, not peer reviewed), and GLTP family
literature (Nature 2004 structure, HET-C2 fungal GLTP, human GLTP
tryptophan study).

Evidence for, unchanged: conserved dark core member, GLTP motif hit,
and the only candidate of 39 whose motif residues line a predicted
cavity beyond random control (fraction 0.91 against control mean
0.51, z = 2.7). Candidates have AlphaFold mean pLDDT 70.6 to 90.0,
median 80.0, so the fold model is probably broadly right.

Evidence against, strengthened this round:

- The GLTP label is not unique. 37 of 39 candidates match more than
  one recovered lipid-pocket family, and 12 were retained through
  more than one family. The preprint states family names are
  best-matching atlas labels, not ligand assignments, and per-protein
  calls use a size-matched decoy null only. A0A9X6NC32 may match
  other families too; the supplementary table needed to check is not
  indexed in accessible text.
- Topology argues against a classic GLTP. Known GLTPs are soluble,
  about 209 amino acids, cytosolic, amphitropic, no transmembrane
  helices. The candidate set is 87 percent predicted to have at
  least one transmembrane helix and 59 percent polytopic, against
  34 and 9 percent of other screened models. If A0A9X6NC32 is among
  the polytopic majority, it is not a soluble transfer protein and
  the hypothesis needs reframing as a membrane lipid-handling
  protein, or it is a motif false positive driven by hydrophobic
  cavity geometry in membrane folds. The preprint itself notes the
  transmembrane enrichment may partly reflect which folds the motif
  screen can match.
- Cavity support is weak in general: fpocket gave little
  independent support across candidates, and Boltz-2 co-folding of
  six candidates placed the lipid on motif residues in none of them
  (5 of 6 zero contact, 1 of 6 one residue of 19). A0A9X6NC32 was
  not among the six co-folded, so it has no co-fold evidence either
  way.
- No per-protein public record was found: searches for the accession
  return only the preprint. Length, transmembrane count, pLDDT,
  homolog list and motif residue identities for this protein are in
  supplementary tables not accessible as text through allowed routes.
  Homolog evidence at class level: motif residues are more conserved
  than the rest of the protein in all three comparison species
  (+4.9 to +8.8 percentage points), significant only in
  H. henanensis, and ortholog folds are broadly conserved (median
  TM-score 0.78). Whether A0A9X6NC32 is in the 14-candidate
  all-positive subset is not stated in accessible text. That subset
  list names CYP51, SCP2, CETP, START/CERT1, tocopherol-transfer,
  vitamin-D-receptor, RXR and LXR motifs, not GLTP, which suggests
  A0A9X6NC32 is probably not in it.

What a real GLTP must show, from family literature, as pre-registered
checks for when the sequence is fetched: length near 200 to 250
amino acids for a standalone GLTP domain, all-alpha two-layer fold,
a sugar headgroup recognition centre with Asp, Asn, Lys, Trp and His
equivalents (HET-C2 numbering Asp66, Asn70, Lys73, Trp109, His147),
a hydrophobic tunnel for ceramide chains, and a membrane interaction
surface rich in Trp, Tyr and Lys. Known GLTPs transfer
glycosphingolipids specifically, not ceramide, sphingomyelin,
phosphatidylcholine or cholesterol, so the round two killer
experiment should weight glycosphingolipid donors first and treat
ceramide transfer as a specificity control, not a success criterion.
That corrects round two, which listed ceramide as a co-primary donor.

Revised standing: hypothesis downgraded from 30 of 40 to an estimated
26 of 40 (structure 5 to 4, novelty 5 to 4, tractability 4 to 3)
until three cheap checks are done: fetch the sequence and AlphaFold
model, count predicted transmembrane helices, and check recognition
centre residues and motif conservation across homologs. If it is
polytopic or lacks the recognition centre, kill the GLTP transfer
hypothesis before any lab spend and reclassify as a membrane
lipid-pocket candidate. The killer experiment thresholds from round
two stand unchanged for the soluble case.

## Next step

1. One download in Haseem Chrome: UniProt yeast TSV with GO and
   InterPro, or CAFA5 Kaggle files. Then GO labels, InterPro family
   cluster split, logistic rich as the model to beat, out-of-fold
   protocol fixed in advance.
2. Fetch A0A9X6NC32 sequence and AlphaFold model through an allowed
   route, run the three cheap checks above, declare the verdict
   either way.
3. No biology claim until then.

## Files

- improve_round3.py, models, ablation and 4-fold protocol, rerunnable.
- results_round3.json, all metrics including per-label and thresholds.
- round3_run.log, run output.
- REPORT_ROUND3.md, this file.

## AI declaration

AI assistance from Muse (Meta AI) was used for literature search,
data route checking, code and drafting. Muhammad Haseem Ajaz directed
the work, chose the target and set the verification standard. All
numbers come from saved files in this folder or the cited sources,
and failures are reported as failures.
