# Human Connectome and Whole-Brain Emulation Milestones

AI declared. Local only. No posting, submission, entry, signup, spend, or outreach.
No human genetic data used. Solved: 0. Claims: 0. Cost: $0.
Sources checked by web search on 29 Dec 2026. Dates below are source dates.

## Species and dataset catalogue

| System | Scope and status | Neurons or cells | Synapses | Date |
|---|---|---:|---:|---|
| C. elegans hermaphrodite | Whole animal, complete wiring diagram, later updated | 302 neurons total, 279 somatic neurons analysed in updated diagram | 6,393 chemical synapses, 890 gap junctions, 1,410 neuromuscular junctions in updated somatic diagram | White et al. 1986; update shared via WormAtlas |
| Drosophila melanogaster adult female | Whole adult brain, complete connectome, FlyWire | 139,255 neurons | About 54.5 million, abstract rounds to 5 x 10^7 chemical synapses | Nature, 2 Oct 2024 |
| Mouse, MICrONS | About 1 cubic mm visual cortex only, about 0.2 percent of mouse brain, not whole brain | More than 200,000 cells, neuron subset reported differently by source, about 75,000 with functional imaging | More than 523 million | Nature package, 9 Apr 2025 |
| Mouse, whole brain | No complete synapse-resolution whole-brain connectome in sources checked | About 70 million neurons, estimate | No measured whole-brain total in sources checked | Estimate, current status checked 29 Dec 2026 |
| Human, H01 | About 1 cubic mm temporal cortex only, not whole brain | About 57,000 cells | About 150 million | Science, 10 May 2024 |
| Human, whole brain | No complete synapse-resolution connectome | About 86 billion neurons | Order estimate 100 trillion, wide range in literature, often 10^14 to 10^15 | Estimate, current status checked 29 Dec 2026 |

Key distinction: cells are not neurons. MICrONS and H01 headline counts include
non-neuronal cells, so synapses per cell in the computation must not be read as
synapses per neuron.

## Milestones and roadmaps

1. 1986: first complete animal wiring diagram, C. elegans, 302 neurons.
2. 2008: Sandberg and Bostrom, Whole Brain Emulation: A Roadmap, Future of
   Humanity Institute Technical Report 2008-3. Three capabilities: scan,
   interpret into a model, simulate. Eleven levels of detail, from abstract
   modules to molecular and quantum levels. Spiking-network level estimated
   near 10^18 FLOPS, electrophysiology near 10^22 FLOPS in secondary summaries.
3. 2016 and 2018: Brain Preservation Foundation small mammal prize for rabbit
   brain, then large mammal prize for pig brain, aldehyde-stabilized
   cryopreservation, $80,000 purse for large mammal prize, announced
   13 Mar 2018. This was preservation of ultrastructure, not revival, and the
   foundation did not support offering it to human patients.
4. 2024: H01 human cortex fragment, 1.4 petabytes for about 1 cubic mm.
5. 2024: FlyWire whole adult fly brain, 139,255 neurons.
6. 2025: MICrONS mouse visual cortex, structure plus functional imaging of
   about 75,000 neurons, 1.6 petabytes.
7. 2025: State of Brain Emulation Report, cited in secondary summaries as a
   reassessment reorganising the roadmap into recording, connectomics, and
   simulation, with recording and data acquisition as binding constraints.
   Not independently verified from a primary copy in this lane.

Open specification problem: no agreed experimental answer to which physical
quantities must be copied, at which level, to reproduce a given brain function.
A wiring diagram alone does not give synaptic weights over time, neuromodulator
state, glial state, plasticity rules, or body and environment coupling.

## Data availability, no access taken

- FlyWire: complete dataset and Codex explorer described as freely available
  online in Nature summary. Secondary download guides list CC BY-NC 4.0 for
  FAFB tables. Verify licence and version before any use. No signup done here.
- MICrONS: resources available online, MICrONS Explorer for visualisation.
  Secondary guides list CC BY 4.0. Verify before use. No download done here.
- H01: all data and tools shared in an online resource by the authors, with
  proofreading tools. Volume is 1.4 petabytes, so tables or cutouts only.
- C. elegans: updated wiring diagram shared through WormAtlas.

Rule for next steps: public tables only, licence checked first, stop before
any signup, and never download petabyte volumes.

## Exact small computation

Code: compute.py. Output: results.json. Exact rational arithmetic on labelled
inputs. Approximations in inputs stay labelled, arithmetic on them is exact.

Results:
- Synapses per neuron: worm 6393/302 = 21.17; fly 54,500,000/139,255 = 391.37;
  human order estimate 100 trillion / 86 billion = 1,162.79.
- Synapses per cell, not per neuron: MICrONS 523,000,000/200,000 = 2,615;
  H01 150,000,000/57,000 = 2,631.58.
- Neuron ratios: fly/worm = 461.11; mouse/fly = 502.67; human/mouse = 1,228.57;
  human/fly = 617,572.08; human/worm = 284,768,211.92.
- Identity check passed in rationals: fly/worm times mouse/fly times
  human/mouse equals human/worm exactly.
- Naive human EM data from H01: 1.4 PB per cubic mm times 1,200,000 cubic mm
  equals 1,680,000 PB = 1,680 EB = 1.68 ZB, decimal units.
- Naive mouse EM data from MICrONS: 1.6 PB divided by 0.002 equals 800 PB
  = 0.8 EB.
- Linear proofreading at fly rate: 33 person-years for 139,255 neurons.
  At an assumed 2,000 work hours per person-year that is 28.44 minutes per
  neuron. Linear scaling gives 16,588 person-years for 70 million mouse
  neurons and 20,379,879 person-years for 86 billion human neurons.
- Bare synapse list at an assumed 16 bytes per synapse: fly 0.872 GB,
  human order estimate 1.6 PB. The list is small next to raw EM imagery.
  Bottleneck is acquisition and proofreading, not storing a finished edge list.

Note on proofreading minutes: one secondary source reports about 19 minutes
per neuron for fly proofreading. Our 28.44 uses 33 person-years and 2,000
hours per year. The gap is an accounting definition question, listed as a dent.

## Checkable dents, ranked, all $0

1. Proofreading accounting audit. Reconcile 33 person-years, about 19 minutes
   per neuron, and work-hour assumptions in one sensitivity table. Checkable
   from published numbers only. Success: one table showing which assumption
   set makes the figures agree, or proof they cannot all hold.
2. Synthetic graph error injection. Build a labelled synthetic directed graph,
   inject merge and split errors at set rates with a fixed seed, measure
   shortest path and reachability distortion. Checkable by rerunning code.
   This tests how much proofreading accuracy matters, without real brain data.
3. Resolution scaling table. Exact cubic scaling of EM data volume against
   voxel size for mouse and human volumes, using H01 and MICrONS as anchors.
   Success: formula plus table, with compression assumptions separated.
4. Definition reconciliation. Table of neuron, cell, synapse, connection, and
   edge definitions across worm, fly, MICrONS, and H01 headline counts, so
   ratios are not compared across unlike units. Success: every headline number
   tagged with its unit and inclusion rule.
5. WBE level evidence scorecard. For each Sandberg and Bostrom level, state
   what measurement would count as meeting it for fly, then mouse. Success:
   criteria written before looking at new claims, so claims can fail.
6. Motif summary comparison from published summary statistics only, no raw
   download. Success: only statistics with matching definitions compared.

## Falsifier

The linear proofreading extrapolation is falsified as a forecast if a
mouse-scale volume is reconstructed at fly-comparable accuracy with proofreading
effort per neuron at least ten times lower than the fly rate, measured with the
same accounting. The naive data scaling is falsified as a requirement if a
method recovers synapse-resolution connectivity at far lower data volume per
cubic mm at validated accuracy. Either result would be progress, not failure
of this catalogue, because the arithmetic is conditional on stated inputs.

## Next criterion

Do dent 2 next, synthetic graph error injection, one fixed seed, results.json
updated, before any public data download. Criterion to proceed to real public
tables: licence and version verified from the dataset home page, table size
under 1 GB, and no signup required. If signup is required, stop and report.

## Accounting

Solved: 0. Claims: 0. Spend: $0. Posting: none. Submission: none. Entry: none.
Signup: none. Outreach: none. Human genetic data: none. AI declared: yes.

## Sources

- C. elegans updated diagram, 302 neurons, 6,393 chemical synapses:
  https://arxiv.org/pdf/0907.2373
- FlyWire, Nature 2 Oct 2024, 139,255 neurons, over 50 million synapses:
  https://www.nih.gov/news-events/nih-research-matters/complete-wiring-map-adult-fruit-fly-brain
  and https://www.nature.com/articles/d41586-024-03029-6?error=cookies_not_supported&code=61ecbcf4-1e11-44f0-a8be-772385e060be
- MICrONS, Nature 9 Apr 2025, 200,000 cells, 523 million synapses, 1.6 PB:
  https://www.nih.gov/news-events/news-releases/scientists-map-unprecedented-detail-connections-visual-perception-mouse-brain
  and https://www.scientificamerican.com/article/biggest-brain-map-ever-shows-mouse-neurons-in-stunning-detail/
- H01, Science 10 May 2024, 57,000 cells, 150 million synapses, 1.4 PB:
  https://pmc.ncbi.nlm.nih.gov:443/articles/PMC11718559/
- Sandberg and Bostrom roadmap 2008, levels and FLOPS summaries:
  https://www.edgepedia.org/mind-uploading
  and https://neuronstudy.com/whole-brain-emulation-explained/
- Brain Preservation Prize, large mammal, Mar 2018, $80,000:
  https://www.brainpreservation.org/large-mammal-announcement/
- Data access routes and licences, secondary, verify before use:
  https://www.neuro-cause.com/connectome-downloads.html
