# Testable function hypothesis template for an unknown protein

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for drafting. Public sequences and annotation only. No pathogen
engineering, no gain-of-function, no human genetic data.

## The template

Copy this block for one protein at a time. A hypothesis that cannot be
killed by an experiment is not a hypothesis, it is a story.

- Protein: accession, organism, length, reviewed or unreviewed.
- Why unknown: no GO term, no InterPro entry, name says hypothetical or
  uncharacterised, checked on this date in this database release.
- Evidence table, one row per signal: conservation across species,
  predicted structure confidence, pocket or active-site-like geometry,
  domain of unknown function membership, genomic neighbours, co-expression,
  existing knockout or phenotype data, sequence motifs. Each row states
  the source and whether it supports or opposes the hypothesis.
- Hypothesis, one sentence, falsifiable: "Protein X binds Y" or "Protein X
  catalyses reaction Z" or "Protein X is required for process W under
  condition C". Vague claims like "plays a role in stress" are banned.
- Prediction that follows: a measurable number, for example binding
  affinity range, activity above a stated threshold, growth defect under
  a stated condition, localisation in a stated compartment.
- The experiment that would kill it: the cheapest test whose negative
  result ends the hypothesis. Name the control, the positive control,
  the threshold decided in advance, and who could run it. We have no lab,
  so this is a proposal for a collaborator, never a claim we tested it.
- Alternative hypotheses: at least two, and what evidence separates them.
- What we claim today: Level 0 or Level 1 on the lab verification ladder.
  A computational prediction is a candidate, never a function.

## Worked example, fictional placeholder

This example uses an invented protein so nobody mistakes it for a result.

- Protein: EXAMPLE0001, a yeast-like fungus, 214 amino acids, unreviewed.
- Why unknown: no GO term and no InterPro entry in the checked release.
- Evidence: conserved in 40 fungal species with no bacterial match,
  predicted structure confidence high over 80 percent of the chain, a
  pocket lined with histidine and cysteine, neighbours in the genome are
  two sugar transporters, expression rises when glucose is removed.
- Hypothesis: EXAMPLE0001 binds a sugar phosphate and is required for
  growth when glucose is replaced by that sugar.
- Prediction: purified protein binds the candidate ligand with measurable
  affinity, and a deletion strain grows at least 30 percent slower than
  wild type on that sugar but normally on glucose.
- Killer experiment: deletion strain growth assay on both sugars, with
  wild type and a known transporter deletion as controls. If the deletion
  grows normally on both, the hypothesis is dead. If binding is absent in
  a thermal shift assay with a positive control ligand, the binding half
  is dead.
- Alternatives: it is a structural protein with a coincidental pocket, or
  it binds a different metabolite. Ligand screening separates these.
- Claim today: Level 1 candidate only.

## Ranking: which unknown protein is worth studying first

Score each candidate 0, 1 or 2 on each axis. Study the highest total first.
A protein that is famous but untestable loses to a boring protein with a
clean killer experiment.

1. Conservation: present across distant species, so evolution kept it.
   Score 2 if conserved across kingdoms, 1 within one group, 0 singletons.
2. Expression evidence: RNA or protein detected, so it is real and made.
   Score 2 with protein-level evidence, 1 RNA only, 0 gene model only.
3. Structure signal: confident predicted fold with a pocket, cleft or
   interface. Score 2 for both, 1 for fold only, 0 disordered throughout.
4. Genomic context: neighbours or co-expression point at a pathway.
   Score 2 for a clear pathway hint, 1 weak hint, 0 none.
5. Existing phenotype data: knockout, mutant or GWAS-style signal already
   in public data. Score 2 for a specific phenotype, 1 vague, 0 none.
6. Novelty: truly dark, no InterPro entry and no close characterised
   homologue. Score 2 fully dark, 1 domain of unknown function, 0 already
   annotated by homology, in which case it is not our target.
7. Tractability: size, solubility and organism make a test cheap for a
   collaborator. Score 2 small and soluble in a model organism, 0 huge,
   membrane-bound and no genetic system.
8. Safety and ethics: non-pathogen, no human genetic data, no dual-use
   concern. This is a gate, not a score. Fail means excluded, full stop.

Tie breaker: the protein whose killer experiment is cheapest and fastest
for a real lab wins, because a fast no is worth more than a slow maybe.
