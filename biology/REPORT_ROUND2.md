# Great Mysteries Lab, biology round two

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for search, code and drafting, and is declared openly. Haseem is
the author and director. Muse is a declared tool, not an author.

## Accounting first

- Solved: 0
- Claims made: 0
- Money spent: $0
- Money earned: $0
- Public posts by this lane: 0, the parent declares
- Verification level reached: Level 1 at most, a computational
  benchmark on real data plus a literature ranked hypothesis. Nothing
  here is a discovery.

## Headline result

The harness now runs on real proteins, and real data is much harder
than the synthetic round one data, exactly as expected.

- Real yeast, homology cluster split: micro precision 0.2500, micro
  recall 0.1912, micro F1 0.2167, macro F1 0.1428, best Fmax sweep
  micro F1 0.2449 at threshold 0.20.
- Synthetic round one, homology cluster split: micro precision
  0.9742, micro recall 0.8630, micro F1 0.9153, macro F1 0.8931,
  Fmax 0.9212.
- The synthetic numbers were inflated by construction and must never
  be quoted as biology performance. The real F1 of 0.2167 is the
  honest floor for this simple composition plus dipeptide k nearest
  neighbour model on this small real set.

## Real data obtained

Source, obtained 26 Dec 2026 through the GitHub connector:

- Repository: dimiboeckaerts/ProteinLanguageWorkshop, MIT licence.
- File: uniprot_yeast.fasta, 325,012 bytes, SHA
  d5a7d1359e6c9d0e33f04f38a78e479d7540b7d1 as reported by the
  connector.
- Content: 500 reviewed UniProtKB/Swiss-Prot entries for
  Saccharomyces cerevisiae strain S288c, taxon 559292, a
  non-pathogen model organism. Sequences originally from UniProt,
  CC BY 4.0, attribution to the UniProt Consortium.
- Saved locally as real_yeast_uniprot.fasta in this folder.
- UniProt REST was also checked the same day by browser search and
  browser open. The endpoint
  https://rest.uniprot.org/uniprotkb/search?query=reviewed:true+AND+organism_id:559292&format=tsv&fields=accession,sequence,go_id,xref_interpro&size=500
  returned real reviewed yeast proteins with GO terms and InterPro
  cross references, confirming the route and licence, but browser
  text cannot be saved to a file through the allowed routes, and
  transcribing hundreds of sequences by hand would be error prone.
  That is why the GitHub connector file was used for the run.

Labels, stated plainly:

- These are not GO terms. GO labels could not be saved through the
  allowed routes, see failures below.
- Labels are 12 coarse function categories derived by fixed keyword
  rules from the UniProt protein name in each FASTA header, in
  make_real_yeast.py. The model sees sequence only, never the name,
  so there is no name leakage into features.
- Label counts across 500 proteins: mitochondrial 48, transferase
  35, transcription 24, kinase 21, transporter 21, nuclear 15,
  phosphatase 15, ribosomal 15, membrane 14, synthase 13,
  dehydrogenase 11, ATPase 10.
- Labelled proteins: 217 of 500. Unlabelled: 283. Unlabelled here
  means no keyword matched, not that UniProt knows nothing. Label
  incompleteness depresses precision, because some predicted
  functions are probably true but missing from the label set.
- Homology clusters: connected components at 3-mer cosine similarity
  at least 0.60, a homology proxy, not true families. Result: 491
  clusters, 10 similarity edges, largest clusters size 3, 3, 2, 2, 2,
  2, 2, only 16 proteins in multi-member clusters. This is a weak
  homology control. Lower thresholds were checked: 0.40 gives 481
  clusters and 29 proteins in multi-member clusters, still weak,
  because 500 random yeast proteins contain few close homologs.
  A real family split needs InterPro or Pfam family IDs, which come
  with the blocker download below.

## Real run numbers

Command: python3 baseline.py real_yeast_proteins.tsv --split cluster
--output results_real_cluster.json

- Rows total 500, labelled 217, unlabelled 283, reviewed 500.
- Train 154, test 63, zero cluster overlap asserted by the harness.
- k = 5, threshold 0.30.
- Micro precision 0.2500, micro recall 0.1912, micro F1 0.2167,
  macro F1 0.1428.
- Fmax sweep best: threshold 0.20, micro F1 0.2449.

Per label at threshold 0.30, precision, recall, F1, tp, fp, fn:

- ATPase: 0.0, 0.0, 0.0, 0, 1, 2
- dehydrogenase: 0.0, 0.0, 0.0, 0, 0, 1
- kinase: 0.0, 0.0, 0.0, 0, 9, 4
- membrane: 0.0, 0.0, 0.0, 0, 2, 3
- mitochondrial: 0.5, 0.1765, 0.2609, 3, 3, 14
- nuclear: 0.0, 0.0, 0.0, 0, 3, 8
- phosphatase: 0.0, 0.0, 0.0, 0, 1, 3
- ribosomal: 1.0, 0.5, 0.6667, 2, 0, 2
- synthase: 0.0, 0.0, 0.0, 0, 6, 2
- transcription: 0.5, 0.2, 0.2857, 2, 2, 8
- transferase: 0.0, 0.0, 0.0, 0, 0, 8
- transporter: 0.3333, 1.0, 0.5, 6, 12, 0

Hash split for comparison, leakage possible: train 168, test 49,
micro precision 0.2245, recall 0.2000, F1 0.2115, macro F1 0.1779,
Fmax sweep best 0.2839 at threshold 0.20. The hash split does not
flatter much here because close homologs are rare in this sample.

Reading of the result: composition carries some real signal for
ribosomal, transporter, mitochondrial and transcription proteins,
and almost none, at this sample size, for kinase, synthase,
transferase, phosphatase and dehydrogenase. Test counts per label
are tiny, 1 to 17 positives, so per label numbers are noisy. This is
a floor and a pipeline proof on real data, not a competitive method
and not a function discovery.

## Failures and routes that did not work

- CAFA5 on Hugging Face, AmelieSchreiber/cafa_5: train_sequences
  .fasta 97.3 MB and train_terms.tsv 119 MB, too large for browser
  transcription, and exec scraping is not allowed in this lane.
- CAFA5 on Kaggle: needs Haseem Chrome and account, parent route.
- emngarcia/cafa5 on Hugging Face: gated by access conditions.
- ARU-Bioinformatics/yeast-data-ai data/yeast_genes.csv: 2,010,502
  bytes, GitHub connector refused to display it as too large. Its
  build script shows the source is UniProt reviewed yeast, taxon
  559292, fields including subcellular location and transmembrane
  features, so it would be useful if downloaded in Chrome.
- Biopython test file Tests/UniProt/goa_yeast.gaf: real GO
  annotations, 101,564 bytes, 139 proteins, but only 3 accessions
  overlap the 500 yeast sequences, because it is an alphabetical
  subset. Not usable as labels for this set.
- BackofenLab/ML_LS_resources exercise FASTA: short human peptide
  fragments. Rejected, human data is out of scope for this lane and
  it is not a protein function dataset.
- Thesis protein dataset on GitHub: 1,499 reviewed sequences across
  many species including human and pathogens, no GO labels.
  Rejected for this lane.

## Tardigrade dark core candidates, ranked

Evidence source: Barahtjan, Arakawa and D'Angelo, Structural and
compositional organization of the conserved tardigrade dark proteome,
bioRxiv 15 Dec 2026, DOI https://doi.org/10.64898/2026.12.14.773776
Reader URL https://reader.openrxivlabs.org/content/10.64898/2026.12.14.773776v1
Checked by browser search 26 Dec 2026. This is a preprint, not peer
reviewed, and every number below is theirs, not ours.

Key facts: Hypsibius exemplaris has 20,832 proteins, 6,885 dark,
33.1 percent. Ramazzottius varieornatus has 9,918 dark of 22,940,
43.2 percent. Conserved dark core 1,898 proteins, split into 1,133
lower-disorder and 765 higher-disorder. All 39 lipid-pocket motif
candidates sit in the lower-disorder group. The higher-disorder
group holds the known CAHS effectors. Of 381 high-confidence
lower-disorder AlphaFold models, 148, 38.8 percent, had a confident
Foldseek match and 233, 61.2 percent, had none. Proteomic evidence:
267 conserved dark-core proteins by at least one peptide, 167 by two
or more peptides.

Ranking with the 8-axis rubric from HYPOTHESIS_TEMPLATE.md, each
axis scored 0 to 5, total out of 40. Axes: conservation, expression
evidence, structure signal, genomic context, phenotype data, novelty,
tractability, safety. Safety is also a gate: all candidates below
pass, tardigrades are non-pathogen and this is public annotation
only.

1. A0A1W0XAD0, TRID1 homolog, total 32 of 40.
   Conservation 5, expression 5, structure 2, genomic context 4,
   phenotype 4, novelty 4, tractability 3, safety 5.
   One of two closest H. exemplaris homologs of the H. henanensis
   radiation-induced disordered protein TRID1, 44 percent identity,
   in the conserved dark core, strongly induced at every dose,
   log2 fold change +2.2 at 500 Gy, adjusted p = 1.8 x 10^-225.
   Weakness: disordered, phase separation not inferred by
   predictors, function still unknown, expression data had no
   biological replication in the preprint reanalysis.
2. A0A9X6NC32, GLTP motif lipid-pocket candidate, total 30 of 40.
   Conservation 4, expression 2, structure 5, genomic context 3,
   phenotype 2, novelty 5, tractability 4, safety 5.
   The only one of 39 lipid-pocket candidates whose motif residues
   line a predicted cavity beyond the random-residue control by two
   standard deviations: fraction 0.91 against control mean 0.51,
   z = 2.7. Weakness: motif evidence only, co-folding in the
   preprint did not place lipids in motif pockets for the six
   candidates tested, and the authors warn candidates are not
   established lipid-binding proteins.
3. The 39 lipid-pocket candidate class, total 27 of 40.
   Conservation 4, expression 2, structure 4, genomic context 3,
   phenotype 2, novelty 4, tractability 3, safety 5.
   Family-balanced shortlist, AlphaFold mean pLDDT 70.6 to 90.0,
   median 80.0, 34 of 39 with at least one predicted transmembrane
   helix, 23 of 39 polytopic. Candidate chemistries: sterol or
   cholesteryl 13, fatty acid 7, tocopherol 5, secosteroid 4,
   sphingolipid 4, phosphoinositide 3, retinoid 3. Weakness:
   fpocket gave little independent support overall.
4. Higher-disorder polyampholyte class, 559 proteins, total 25 of 40.
   Conservation 4, expression 4, structure 1, genomic context 3,
   phenotype 3, novelty 4, tractability 2, safety 5.
   Contains all five known CAHS proteins and is preferentially
   induced under desiccation. Weakness: composition similarity to
   CAHS does not prove shared gelation mechanism, and disordered
   proteins are hard to assay cleanly.
5. Gly and low-complexity-rich class, 206 proteins, total 21 of 40.
   Conservation 3, expression 3, structure 1, genomic context 3,
   phenotype 2, novelty 4, tractability 2, safety 5.
   Weakness: low complexity sequence is the hardest signal for
   composition models and for clean experiments.

Named relatives kept for contrast: A0A1W0XAC4, 44 percent identity
TRID1 homolog, could not be tested for expression. A0A1W0WBI9, 39
percent identity paralog, down-regulated, a useful negative control
candidate. A0A1W0X1B3, a lipid candidate with genome-wide reciprocal
best hit.

## One concrete hypothesis

Hypothesis: A0A9X6NC32, a conserved tardigrade dark-core protein
with a GLTP, glycolipid transfer protein, motif, is a lipid transfer
protein that binds a glycosphingolipid or ceramide-like lipid in its
predicted cavity and transfers it between membranes.

Evidence for: it is in the conserved dark core, so it is retained
across tardigrade species. It carries a GLTP family lipid-pocket
motif from a screen where 22 of 27 curated motifs were recovered
above decoy expectation. It is the only candidate of 39 where motif
residues line a predicted cavity beyond random control by two
standard deviations, 0.91 against 0.51, z = 2.7.

Evidence against, stated before any test: motif matches are not
ligand assignments. In the preprint, Boltz-2 co-folding of six
candidates placed the lipid away from motif residues in five cases.
Most candidates are predicted membrane proteins, which complicates
soluble assays. No expression or phenotype evidence for this protein
is reported yet.

Killer experiment, safe and general, for a qualified lab with a
non-pathogen model protein: produce recombinant A0A9X6NC32 in a
standard yeast or bacterial expression host, purify it, and run a
fluorescent liposome lipid transfer assay with labelled
glycosphingolipid and ceramide donors, alongside three controls:
buffer only, a known GLTP family protein as positive control, and a
cavity mutant of A0A9X6NC32 with motif residues replaced. Measure
transfer rate and saturable binding. This lane does no lab work;
this is a pre-registered design only.

Pre-set thresholds, decided now:

- Support: transfer rate at least 3 times buffer background in at
  least 3 independent preparations, saturable binding with apparent
  Kd at most 10 micromolar, and the cavity mutant reduces transfer
  by at least 70 percent while remaining folded by a standard
  stability check.
- Kill: transfer rate below 1.5 times background, or no saturable
  binding up to 50 micromolar lipid, or the cavity mutant transfers
  as well as wild type. Any one of these rejects the GLTP-like
  transfer hypothesis for this protein, and the result is declared
  either way.
- Ambiguous zone between 1.5 and 3 times background: repeat once
  with a different labelled lipid, then decide by the same
  thresholds. No threshold moving after seeing data.

Cheaper first step before any lab: fetch the A0A9X6NC32 sequence and
AlphaFold model from public records, check conservation of motif
residues across tardigrade homologs, and check predicted membrane
topology. If motif residues are not conserved, downgrade the
hypothesis before spending anything.

## Blocker and next step

Blocker: real GO labels and family IDs at scale. The allowed routes
gave real sequences but not a savable GO label table.

One download in Haseem Chrome unblocks it, either of these:

1. UniProt TSV export, reviewed yeast with GO and InterPro:
   https://rest.uniprot.org/uniprotkb/search?query=reviewed:true+AND+organism_id:559292&format=tsv&fields=accession,sequence,go_id,xref_interpro&size=500
   Saved as a file, this gives accession, sequence, GO terms and
   InterPro family IDs for cluster splitting, CC BY 4.0.
2. CAFA5 training files from Kaggle, train_sequences.fasta and
   train_terms.tsv, for the full CAFA-style run.

Next step in this lane, no spend: when that file lands, rerun the
harness with GO labels and InterPro cluster split, report per label
numbers against the 0.2167 real floor above, then fetch public
records for A0A9X6NC32 and A0A1W0XAD0 and score motif conservation.
Until then, no biology claim of any kind.

## Files

- real_yeast_uniprot.fasta, 500 real reviewed yeast sequences.
- make_real_yeast.py, label rules and homology clustering, rerunnable.
- real_yeast_proteins.tsv, harness input, 500 rows, 217 labelled.
- results_real_cluster.json, cluster split metrics and predictions
  sample.
- results_real_hash.json, hash split comparison.
- REPORT_ROUND2.md, this file.

## AI declaration

AI assistance from Muse (Meta AI) was used for literature search,
data route checking, code and drafting. Muhammad Haseem Ajaz directed
the work, chose the target and set the verification standard. All
numbers above come from the saved files in this folder or from the
cited preprint, and failures are reported as failures.
