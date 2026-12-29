# CASP: catalogue, rules and one synthetic metric check

Great Mysteries Lab lane. Public, $0, solved 0, claims 0. AI assistance
declared: Muse (Meta AI) used for search, code and drafting, Haseem directs
and approves claims. No entry, signup, submission, spend or outreach was
done. Public data prediction only, and in fact no prediction was made.
Checked 29 December 2026 (Asia/Karachi) by web search. No em dash is used.

## Verdict

Latest edition is CASP17 (2026), now closed. Registration opened 31 March
2026, targets ran late April to 31 July, modelling ended 31 August,
evaluation August to October, results went live 29 November, conference
Rome, Italy, 1 to 5 December 2026 at Hotel Quirinale. CASP is a blind
community assessment, not a prize list: no cash prize for winning was found.
Value for this lab is a public benchmark map plus metric literacy. The open
frontier is no longer single protein backbones. It is immune complexes,
RNA and nucleic acid complexes, ligands, stoichiometry, ensembles and
accuracy estimation.

## Categories in CASP17

1. Immune complexes: antibody-antigen, nanobody-antigen and T-cell receptor
   complexes, described by organisers as a major failure area for current
   deep learning, lacking co-evolutionary interface signal.
2. Organic ligand-protein complexes, for small molecule drug design.
3. Nucleic acids and complexes: non-homologous RNA/DNA and protein-nucleic
   acid complexes, with RNA Puzzles and RNA Kaggle coordination, shorter
   prediction window planned. Organisers state CASP16 and a later Kaggle
   challenge showed deep learning usually no better than classical methods
   for RNA, both failing badly without homologous structural information.
4. Conformational ensembles: discrete states, plus SAXS, NMR, FRET,
   cross-linking and cryo-tomography agreement.
5. Difficult proteins and complexes: membrane, viral or parasite origin,
   shallow alignments, recently evolved interfaces, large assemblies over
   1,000 amino acids with complex stoichiometry.
6. Accuracy estimation (QA): third party QA now for complex interfaces,
   self-assessment new for nucleic acids and protein-ligand complexes.

Protein targets were released in stage 1 without stoichiometry, then
re-released in stage 2 with experimental stoichiometry, with MassiveFold
AlphaFold based model sets provided after the server deadline in stage 2.
Target call rule of thumb: if AlphaFold3 already makes a high quality
model, it is likely not a CASP grade challenge. Target suggestions closed
10 July 2026, experimental coordinates were due 1 September 2026 and had
to stay confidential until after modelling.

## Target catalogue, CASP17 list rows

The public target list page (crawled 19 December 2026) shows 156 rows.
Rows are not 156 unique biological targets: v1/v2 versions, s0 subsets,
ensemble and hybrid duplicates of the same system all appear. At least
3 rows are marked cancelled (R2453 wrong sequence, T2396, T2397).

| Prefix | Meaning | Rows | Examples from the list |
| --- | --- | ---: | --- |
| A/E/W | Ensemble targets | 17 | A2445 group IIC intron RNA ensemble, E2375 HIV-1 envelope, E2446 to E2459 NMR, SAXS, FRET hidden states |
| H | Protein heteromers, many immune | 47 | H2319/H2321 astrovirus spike with antibody, H2324 T cell receptor 5 chains, H2354 hemagglutinin/antibody, H2441 NDM-1 with nanobody |
| M | Nucleic acid hetero-complexes | 10 | M2310/M2320 group II introns, M2415 U1 snRNP with ligand, M2435 METTL16/MALAT1 |
| R | RNA monomers/homomers, some with ligand | 52 | R2301 to R2309 designed RNAs and introns, R2350 to R2353 Tetrahymena ribozyme mutants, R2387 RNA-NAD+, R2390 RNA-NMN |
| T | Protein monomers/homomers, some ligand | 30 | T2342 spike ectodomain, T2409 to T2414 amidase, SETDB1, PIM and KIT kinase ligand complexes, T2461 designed protein cage |

Naming: T protein, H heteromer, R RNA, D DNA, M hybrid nucleic acid
complex, L ligand only. Type h is human, s is server only. Release
9:30 am Pacific, expiry 9:00 am Pacific on the listed date.

## Entry rules, eligibility, fees

- Participation open to all, per organisers. No country restriction and no
  Pakistan exclusion was found, so a Pakistan based group appears eligible
  on the published wording. This is an inference from "open to all", not a
  Pakistan specific confirmation, and no registration was attempted here.
- Prediction entry fee: none stated in the sources checked. Conference is
  separate and paid: early bird academic $950, regular from 11 September
  $1,350 academic and $1,750 industry, hotel $185 single or $215 double
  per night including breakfast and city tax. Conference registration
  later closed, oversubscribed. Lab spend remains $0.
- New in CASP17: submissions only through web form or server API, no email.
  Formats TS (coordinates), QA (accuracy), LG (ligand). Up to 5 models in
  TS and LG, 1 in QA, per team per target.
- Human expert groups: usually about 2 weeks per target. Server groups:
  fully automated, 72 hours from release, HTTPS POST endpoint, register
  before 14 April for connectivity dry run from 13 April.
- Methods abstract required in early September: no abstract means no
  assessor recognition and no conference talk.
- Assessors cannot predict in their relevant category. Participants must
  not contact assessors directly. CASP17 assessors named for immune
  complexes, difficult monomers/complexes, ligands, RNA and ensembles.
- Assessment by independent assessors, criteria based on previous CASP
  with possible new metrics, results and parseable numerical evaluation
  posted on the site, proceedings in a journal special issue (lately
  Proteins). Metrics seen in result tables include GDT_TS, LGA, lDDT,
  TM-score, MolProbity, CAD, FlexE, and DockQ style interface scores for
  complexes in assessor analyses.

## Legacy AlphaFold scores, the plateau in numbers

- CASP14 (2020), AlphaFold2 human entry: median domain GDT_TS 92.4,
  summed z score 244.0 against 90.8 for the next group, best of five
  GDT_TS over 70 for 87 of 92 domains and over 90 for 58 domains. Single
  protein backbone prediction largely reached experimental accuracy.
- CASP15 (2022): large gain in protein complex accuracy, per organisers.
- CASP16 (2024): organisers report over 100 groups, more than 120,000
  models, 150+ targets in five categories; the Proteins overview assesses
  101 experimental targets from 56 groups in 15 countries (category
  overlap explains the different counts). Monomer accuracy plateaued near
  experimental uncertainty, complexes still had room, RNA deep learning
  was notably unsuccessful and not superior to traditional approaches.
  CASP16 nucleic acid targets: 37 RNA, 1 DNA, 11 RNA multimers, 16
  nucleic acid-protein complexes, 6 nucleic acid-ligand complexes.
- AlphaFold3 at CASP16 (server benchmark, DeepMind did not enter as a
  normal group): average domain GDT_TS about 87 to 88, complex DockQ
  about 0.53 against about 0.46 for AlphaFold2 based methods, RNA TM-score
  about 0.46 to 0.48 against 0.55 for specialised Vfold, correct
  stoichiometry in only 34 percent of top ranked models over 41 targets.
  Better on easier targets, not clearly on harder ones.
- CASP17 early secondary reporting, provisional until assessor papers:
  hybrid pipelines beat single foundation models, physics guided docking
  (kozakovvajda, ClusPro) led immune complexes, SNU-CHEM-Server led
  ligands, Yang-Server multimers, Zheng-ICFold monomers. A December 2026
  preprint report says Nucleo ranked first of 103 groups on 17 RNA only
  targets, with 11 further RNA complexes scored, most RNA structures
  still not within experimental error. Treat all CASP17 winner claims as
  provisional and recheck against official leaderboards and Proteins.

## Exact computation run here: synthetic GDT-TS style and RMSD

Files: `check_gdt_rmsd_synthetic.py`, output `results.json`. Cost $0.
Labelled synthetic only: an invented 50 point helix, invented variants,
no CASP target, no sequence, no experimental structure, no prediction.
Metric: Kabsch optimal rigid fit (proper rotation), then RMSD and the
percent of points within 1, 2, 4 and 8 angstrom. GDT-TS style score is
the mean of those four percentages. Official CASP GDT_TS uses LGA
superposition search, so these numbers teach the formula and are not
comparable to leaderboard scores.

| Synthetic case | RMSD (A) | p1 | p2 | p4 | p8 | GDT-TS style |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Identical | 0.000 | 100 | 100 | 100 | 100 | 100.0 |
| Rigid rotation plus translation | 0.000 | 100 | 100 | 100 | 100 | 100.0 |
| Gaussian noise sigma 0.5 A, seeded | 0.797 | 78 | 100 | 100 | 100 | 94.5 |
| Gaussian noise sigma 2 A, seeded | 3.332 | 4 | 26 | 76 | 100 | 51.5 |
| Second half shifted 6 A in x | 1.519 | 40 | 78 | 100 | 100 | 79.5 |
| Mirror reflection in x | 3.231 | 12 | 36 | 68 | 100 | 54.0 |
| Z stretched 10 percent | 2.165 | 28 | 52 | 100 | 100 | 70.0 |

Lessons, exact for this synthetic set: rigid motion is free (score 100),
chirality errors are punished because Kabsch forbids reflection, and a
large local error (half shifted 6 A) can still score 79.5 after global
fit, which is why CASP also uses lDDT, TM-score, interface DockQ and
assessor inspection. Assertions in code verify identical and rigid cases
at RMSD 0 and GDT 100, mirror below 100. Solved claims from this: 0.

## Checkable dents at $0, ranked

1. Metric reproduction on public data: recompute GDT-TS style, RMSD and
   TM-score style values for a small set of already public CASP16/CASP17
   models against released experimental coordinates, compare with the
   official parseable tables, publish the delta table. Falsifier: a
   systematic mismatch beyond LGA versus Kabsch superposition effects.
2. RNA failure taxonomy: classify public CASP16 RNA targets by template
   availability and best TM-score, test the claim that no-homology targets
   fail for both deep learning and classical methods. Falsifier: a
   no-homology target with best TM-score over 0.75 in public tables.
3. Immune interface toy: synthetic antibody-antigen style two-body sets,
   exact DockQ style interface RMSD under controlled rotations, show why
   backbone GDT can look fine while interface score collapses.
   Falsifier: interface score staying high under a 10 degree interface
   rotation in the synthetic set.
4. Stoichiometry audit: from public CASP16/CASP17 tables, accuracy of
   predicted subunit counts by homomer versus heteromer. Falsifier:
   heteromer accuracy matching homomer accuracy in the public data.
5. Ligand pose toy: synthetic ligand RMSD and symmetry corrected RMSD,
   exact small cases where naive RMSD overstates error. Falsifier: a
   symmetric flip with naive RMSD below symmetry corrected RMSD.
6. QA calibration check: public QA predictions against realised GDT_TS,
   calibration curve by category, RNA and ligand self-assessment first.
   Falsifier: calibration slope near 1 in every category.
7. CASP18 readiness pack, paper only: server API format validator built
   and tested on synthetic TS files, no signup, no submission, until
   Haseem approves entry in a future edition. Falsifier: validator
   accepting a malformed synthetic file.

## Falsifier and next criterion

- Falsifier for catalogue and rules: official CASP17 assessor papers or
  leaderboard corrections changing counts, winners or fees, or a published
  country restriction, would update this report. Recheck CASP17 winner
  claims before any public use, they rest partly on secondary reporting.
- Falsifier for computation: rerun `python3 check_gdt_rmsd_synthetic.py`.
  Any failed assertion or changed seeded value breaks the table.
- Next criterion: dent 1 only if public model and coordinate files for at
  least 10 targets can be fetched at $0 without signup. If signup is
  required, stop and report, do not register. Success means a delta table
  with every recomputed score beside its official value and the
  superposition method difference stated per row.

## Sources

URLs copied verbatim from search and page results, checked 29 Dec 2026.

1. CASP17 home, categories, timetable, registration, assessors, Rome
   1 to 5 Dec 2026, results live: https://predictioncenter.org/casp17/
2. CASP17 target list, 156 rows, naming, deadlines:
   https://predictioncenter.org/casp17/targetlist.cgi?view=all&order=ASC&phase=2&assis_type=all&field=t.is_server_only
3. CASP17 format and submission rules, human 2 weeks, server 72 hours,
   5 models TS/LG, 1 QA: https://predictioncenter.org/casp17/index.cgi?page=format
4. CASP17 call for targets, immune, ligand, nucleic acid categories,
   AlphaFold3 rule of thumb, 10 July 2026 deadline:
   https://www.ebi.ac.uk/pdbe/news/call-targets-casp17-2026
5. CASP17 conference fees and hotel, message board:
   https://predictioncenter.org/news.cgi
6. CASP14 AlphaFold2 median GDT_TS 92.4, z 244.0 against 90.8, Proteins
   2021: http://onlinelibrary.wiley.com/doi/10.1002/prot.26257
7. CASP16 overview, plateau, RNA failure, 101 assessed targets, Proteins:
   https://onlinelibrary.wiley.com/doi/10.1002/prot.70076
8. CASP16 nucleic acid targets 37 RNA, 1 DNA, 11 multimers, 16 complexes,
   6 ligand complexes: https://pmc.ncbi.nlm.nih.gov/articles/mid/NIHMS2105475/
9. AlphaFold3 at CASP16, GDT about 88, DockQ 0.53, RNA TM 0.48, stoichiometry
   34 percent, secondary summary: https://lacuna.tiptreesystems.com/work/alphafold3-at-casp16
10. CASP17 RNA Nucleo first of 103 groups, 17 RNA targets, 11 complexes,
    preprint report 8 Dec 2026: https://ai4s.fyi/timeline/e/nucleo-rna-structure-model-casp17-first
11. CASP17 leaderboard secondary summary, immune, ligand, multimer leaders,
    provisional: https://www.linkedin.com/posts/serhii-vakal_casp17-structuralbiology-computationalchemistry-activity-7533219556895481857-HJ53
