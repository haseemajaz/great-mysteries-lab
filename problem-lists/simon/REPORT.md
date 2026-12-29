# Simon problems: catalogue and status at December 2026

Great Mysteries Lab lane. Public, $0, AI declared. Lab solved 0, claims 0.
No posting, submission, outreach or spend was done for this report.
This is a catalogue plus one toy computation. No Simon problem is claimed
solved, dented or disproved by this lab.

## What the list is

Barry Simon listed 15 problems on Schrodinger operators in
"Schrodinger Operators in the Twenty-First Century", written for the
Mathematical Physics 2000 volume, pages 283 to 288, and posted to the
mp_arc archive on 17 February 2000. It refined his 1984 list of 15
problems in mathematical physics, 13 of them on Schrodinger operators,
of which Simon counted five as solved by 2000, depending on counting.
Problems 1 to 8 are quantum transport and anomalous spectral behaviour.
Problems 9 to 13 are Coulomb energies. Problems 14 and 15 are leftovers:
continuity of the integrated density of states, and the one dimensional
Lieb-Thirring conjecture. Problems 11 and 12 are openly vague programmes
with no yes or no answer. Simon called Problem 1 the "big kahuna", said
he expected transport progress in his lifetime, and did not expect the
largest Coulomb problems to be solved in his lifetime.

Sources for this paragraph: SecSIG, status as of 26 November 2026,
crawled 28 December 2026, https://secsig.org/research-library/ideas/simon-s-problems/
and Wikipedia, crawled 4 December 2026, https://en.wikipedia.org/wiki/Simon_problems

## Counting rule used here

December 2026 status is easy to overstate, because autumn 2026 brought
several unrefereed AI related claims. This report therefore counts in
four separate bins and does not merge them:

- Refereed solved: 3 problems. Numbers 4, 5, 7.
- Solved in a widely cited preprint with no journal reference on the
  arXiv record found: 1 problem. Number 6.
- Claimed in unrefereed 2026 manuscripts, not counted as settled here:
  5 problems. Numbers 1, 2, 8, 9, 15.
- Open, partial or vague programme: 6 problems. Numbers 3, 10, 11, 12,
  13, 14.

Total 3 + 1 + 5 + 6 = 15. If every 2026 claim were later verified, the
settled count would rise to 9 and 6 would remain. That has not happened
in the sources checked. A Lean kernel check, where one exists, shows a
formal statement follows from its axioms. Whether that formal statement
matches Simon's question is a separate judgement, and refereeing is a
third thing again.

## Catalogue

| No. | Short name | Statement in one line | Status at Dec 2026 |
| --- | --- | --- | --- |
| 1 | Extended states | Anderson model, dimension at least 3, weak disorder: prove purely absolutely continuous spectrum in some energy interval. | Claimed, unrefereed. OpenAI manuscript dated 23 Sep 2026, released 6 Oct 2026, uniform disorder. Third party Lean formalisation reported 14 Oct 2026. Fan Yang and Jun Yin, 22 Dec 2026, describe it as established and adapt the method, while noting no complete human written exposition exists. No refereeing found. |
| 2 | Localisation in 2D | Anderson model in dimension 2: prove dense pure point spectrum at every disorder. | Claimed, unrefereed. Same OpenAI release, uniform disorder, every positive disorder. No Lean proof of the pure point claim found. Yang and Yin wording as for No. 1. Rests on the manuscript alone in sources checked. |
| 3 | Quantum diffusion | Where absolutely continuous spectrum exists in dimension at least 3, prove wave packet second moment grows linearly in time. | Open. Conditional on No. 1 and open even as a conditional statement. The No. 1 manuscript itself says it does not settle No. 3. |
| 4 | Ten Martini | Almost Mathieu operator, every nonzero coupling, every irrational frequency: spectrum is a Cantor set. | Solved, refereed. Avila and Jitomirskaya, Annals of Mathematics 170 (2009), 303 to 342. Puig (2003) had Diophantine frequency, noncritical coupling cases. |
| 5 | Critical measure zero | Almost Mathieu operator at coupling 2, every irrational frequency: spectrum has Lebesgue measure zero. | Solved, refereed. Avila and Krikorian, Annals of Mathematics 164 (2006), 911 to 940, arXiv 2003. Their Theorem 1.5 is identified as Simon Problem 5. |
| 6 | Subcritical absolutely continuous spectrum | Almost Mathieu operator, coupling strictly below 2, every irrational frequency: spectrum is purely absolutely continuous. | Solved in preprint. Avila, arXiv 16 Oct 2008, abstract states it settles Problem 6. SecSIG notes no journal reference on the arXiv record. Note: the Wikipedia table misstates this as coupling equal to 2. MathWorld and SecSIG give coupling below 2, used here. |
| 7 | Embedded singular continuous spectrum | Does a half line potential decaying pointwise faster than the Coulomb scale, of order |x| to the power -(1/2 + epsilon), exist with some singular continuous spectrum? | Solved, refereed. Kiselev, Journal of the American Mathematical Society 18 (2005), 571 to 603, arXiv 19 Nov 2001. Denisov (2003) had the L2 decay case, not pointwise. |
| 8 | Simon L2 conjecture | Dimension at least 2, weighted L2 condition on V finite: prove absolutely continuous spectrum of infinite multiplicity on [0, infinity). | Counterexample claimed, unrefereed. Becker and Yang, arXiv:2610.31637, submitted 22 Oct 2026, constructed with LLM assistance, pure point spectrum on (0, infinity) in every dimension at least 2, even with a stronger weight. No journal reference found. |
| 9 | Ionisation conjecture, weak form | Prove N0(Z) - Z is bounded as nuclear charge Z grows, where N0(Z) is the maximum number of electrons bound. | Claimed, unrefereed. OpenAI manuscript dated 24 Sep 2026 claims at most Z + C M electrons for M nuclei, which for M = 1 is this problem. Main bound not formalised in sources checked. Prior partial results: N0(Z)/Z tends to 1, N0(Z) at most Z + O(Z^(5/7)), explicit bound below 1.1185 Z plus lower order terms (Hundertmark, Pattakos and Schulz, 2025 preprint). |
| 10 | Ionisation energy asymptotics | Find asymptotics of E(Z, Z-1) - E(Z, Z) as Z grows. | Open in sources checked. No solution or 2026 claim for the asymptotics itself was found. The No. 9 claim, even if verified, is a bound, not this asymptotic. |
| 11 | Shell model | Make mathematical sense of the shell model of an atom. | Vague programme, no yes or no answer. Open as stated. |
| 12 | Molecular configurations | Is there a mathematical sense justifying current first principles techniques for molecular configurations? | Vague programme, no yes or no answer. Open as stated. |
| 13 | Existence of crystals | Ground state of some neutral nuclei and electrons system approaches a periodic limit as number of nuclei grows. | Open. Lewin, Comptes Rendus Physique 26 (2025), 369 to 380, still lists macroscopic Coulomb crystallisation as unproved. Short range classical crystallisation is a different theorem. |
| 14 | Continuity of integrated density of states | Prove integrated density of states k(E) is continuous in energy. | Partial, open in full generality. Wegner estimates give Lipschitz continuity for bounded density disorder in every dimension, and Holder or log-Holder results in several singular cases. Bernoulli disorder in dimension at least 2: log-Holder is the strongest global result cited, Holder continuity posed as open in an issue dated 19 Dec 2026. General bounded continuum case in dimension at least 4 listed as residue in a note with cutoff 27 Aug 2026. |
| 15 | Lieb-Thirring conjecture, 1D | Prove sharp Lieb-Thirring constants in dimension 1 for 1/2 < gamma < 3/2, namely the one bound state constant. | Claimed, unrefereed. OpenAI manuscript dated 23 Sep 2026 claims the full range, with a Lean formalisation of the scalar inequality described in the repository. Read and Schulz, arXiv:2609.10478 (2026), claim gamma = 1. Prior settled cases: gamma at least 3/2 in every dimension (Laptev and Weidl), gamma = 1/2 in dimension 1. |

## Sources, with dates

- Simon list and grouping, status as of 26 Nov 2026, crawled
  28 Dec 2026: https://secsig.org/research-library/ideas/simon-s-problems/
- List, statements, Avila Fields Medal note, crawled 4 Dec 2026:
  https://en.wikipedia.org/wiki/Simon_problems
- Statements and Nos. 4, 5, 7, 8 notes, crawled 26 Dec 2026:
  https://mathworld.wolfram.com/SimonsProblems.html
- Nos. 1 and 2 claims, Yang and Yin 22 Dec 2026, last verified
  28 Dec 2026:
  https://postcutoff.com/e/2026-10-06-openai-anderson-localization-2d-delocalization-3d/
- No. 8 counterexample, submitted 22 Oct 2026:
  https://arxiv.org/abs/2610.31637
- No. 9 claim and prior bounds:
  http://shoal.club/shoal/atomic-ionization-conjecture/blob/main/README.md
- No. 14 Bernoulli Holder question, 19 Dec 2026:
  https://github.com/OpenRSI-Foundation/physics-commons/issues/3862
- No. 14 general case residue, cutoff 27 Aug 2026:
  https://maths.wustep.me/problems/simon-ids-continuity/
- No. 15 claims and formalisation scope:
  https://openai-aftermath.mathnt.net/index.php?title=The_one-dimensional_Lieb%E2%80%93Thirring_conjecture&oldid=1330
- No. 13 still open, Lewin 2025, via note with cutoff 27 Aug 2026:
  https://maths.wustep.me/files/notes/lists/simon-problems.md

Caution on source quality: SecSIG, Postcutoff and the maths notes are
secondary trackers, not refereeing bodies. They are used here only to
date and locate claims. Journal items above (Annals, JAMS) are the
settled core. Everything dated autumn 2026 is treated as a claim.

## Prestige

No cash prize attached to the Simon list was found in sources checked.
Prestige is specialist and reputational, and it is high:

- Artur Avila won a Fields Medal in 2014 for work including solution of
  three Simon problems, among them the Ten Martini problem. The Ten
  Martini name comes from Mark Kac offering ten martinis for its
  solution. Source: https://en.wikipedia.org/wiki/Simon_problems
- Settled items appeared in Annals of Mathematics and Journal of the
  American Mathematical Society, top general mathematics journals.
- Problem 1 is the mathematical form of Anderson localisation versus
  extended states, dating to Anderson 1958 and scaling theory 1979.
  Simon called it the big kahuna. A verified solution would be a
  landmark in mathematical physics, with no prize cheque attached in
  sources checked.
- The list is explicitly modelled on Hilbert style problem lists, so
  solving one item is a durable career marker in spectral theory and
  mathematical physics, not a bounty.

Lab implication: prestige is real, money is $0, and verification by
experts is the whole game in December 2026. Any lab "dent" must be a
checkable artefact, not a claim.

## Toy computation run here: 1D Anderson Lyapunov exponent

Label: toy reproduction of a known result. No claim.

One dimensional Anderson localisation is settled mathematics: at any
nonzero disorder, states localise, seen as a positive Lyapunov exponent
gamma for transfer matrices. This is the easy dimension next to Simon
Nos. 1 to 3, and it proves nothing about dimensions 2 or 3. It is run
here only as a calibrated, reproducible dent in understanding.

Model: -psi_{n+1} - psi_{n-1} + V_n psi_n = E psi_n, V_n uniform on
[-W/2, W/2]. Transfer matrix [[V_n - E, -1], [1, 0]], determinant 1.
gamma is estimated by renormalised product growth. Code: compute.py.
Full numbers: results.json. Fixed seed 20261229, standard library only.

Exact checks, all pass:

- Clean W = 0, E = 0: gamma = 0.0 exactly, rotation matrix, norm kept.
- Clean W = 0, E = 3, outside band: numeric gamma 0.96242591,
  exact arccosh(1.5) = 0.96242365, absolute error 2.3e-06 at N = 100000.
- Determinant: max |det - 1| = 0.0 over 10000 samples.

Convergence at E = 0, gamma by chain length N:

| W | N = 10000 | N = 100000 | N = 1000000 | Block stderr at 1e6 | Localisation length 1/gamma at 1e6 |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.009506 | 0.009419 | 0.009735 | 0.000109 | 102.7 sites |
| 2 | 0.038886 | 0.039789 | 0.039056 | 0.000203 | 25.6 sites |
| 4 | 0.148219 | 0.157146 | 0.156874 | 0.000411 | 6.37 sites |

Weak disorder approximate check, off band centre to avoid the known
Kappus-Wegner band centre anomaly: E = 0.5, W = 0.5, numeric gamma
0.00277461 plus or minus 0.00005882, perturbation value
Var(V) / (8 sin^2 k) = 0.00277778, ratio 0.99886. Agreement within
block error, as expected for a reproduction.

Reading: gamma is positive and grows with W, localisation length
shrinks. That is the known 1D picture, reproduced. Falsifier for the
code would have been gamma at or below zero within error at W above 0,
or failure of any exact check. Neither happened.

Reproduce with: python3 compute.py, run inside this folder. It rewrites
results.json.

## Checkable dents at $0, ranked

Ranked by checkability per hour, not by prestige. All internal only
until Haseem approves exact public text. None is a solution claim.

1. Statement fidelity audit of the 2026 claims. For Nos. 1 and 15,
   line by line table: Simon statement, manuscript theorem, Lean formal
   statement, gaps in model, disorder law, energy interval, uniformity.
   Deliverable is a checklist a specialist could falsify in minutes.
   This is the highest value dent while refereeing is pending.
2. Finite approximant reproductions with exact checks, in the style of
   the toy above. Next candidates: almost Mathieu spectrum band measure
   versus coupling for rational approximants (Nos. 4 to 6 picture), and
   integrated density of states modulus for uniform versus Bernoulli
   disorder in finite volume (No. 14 picture). Labelled toy throughout.
3. Lieb-Thirring trial potential scan. Evaluate eigenvalue moment ratios
   for sech squared and perturbed potentials across gamma in (1/2, 3/2)
   with certified quadrature, compare with one bound state constant.
   A ratio above the conjectured constant, if certified, would be a
   real falsifier. Expected outcome is confirmation of the known
   optimiser, still a checkable artefact.
4. Ionisation bound arithmetic replay. Recompute the explicit constant
   chain in the 2025 bound below 1.1185 Z with interval arithmetic and
   hunt for slack. A verified smaller constant would be a finite dent.
   High effort, high care needed, rank below the audit.
5. Becker and Yang finite truncation check for No. 8. Numerically verify
   the weighted L2 integral is finite and small for a truncated lens
   potential, and inspect finite volume spectrum. Supports or troubles
   the construction, proves nothing about the infinite volume claim.
6. Catalogue maintenance. Re-run this status table monthly, moving items
   between bins only on journal acceptance, independent formal check
   with matching statement, or named specialist exposition. Cheap, and
   it stops stale claims hardening into lab folklore.

Explicitly not ranked: attempting Nos. 1, 2, 3, 9, 13 or 15 head on.
Those are Fields Medal and Annals scale, or already claimed by frontier
lab manuscripts awaiting refereeing. A $0 lab dent is verification and
reproduction, not a rival proof.

## Falsifier and next step

- Falsifier for the counts above: a refereed acceptance, or an
  independent check that a 2026 formal statement matches Simon's
  statement in model and quantifiers, for any of Nos. 1, 2, 8, 9, 15.
  On that evidence the item moves from claimed to settled and the
  counts change. A gap found in any manuscript moves it back to open.
- Falsifier for the toy: rerun compute.py. Any exact check failing, or
  gamma not positive at W above 0, kills the reproduction.
- Next step, one item: dent 1, statement fidelity audit for No. 1,
  since it has both a Lean formalisation and specialist engagement
  dated 22 Dec 2026, so sources exist to audit at $0. Then No. 15.
  No posting or outreach without Haseem approval of exact text.

Lab totals unchanged: solved 0, claims 0, $0.
