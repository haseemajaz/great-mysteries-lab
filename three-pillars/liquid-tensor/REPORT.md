# Liquid Tensor Experiment

Great Mysteries Lab, three-pillars lane. Public, $0, local only.
No posting, no submission, no spend. AI declared.
Solved 0, claims 0, $0. Nothing here is a new proof.

Verified live by browser.search on 29 Dec 2026 (PKT). Sources below.

## Headline

The Liquid Tensor Experiment is complete and was completed years ago.
It is not an open problem. Its value for this lab is as a calibration
case: a frontier theorem whose author doubted his own proof, checked
end to end by a proof assistant, with the doubt resolved and a few
small imprecisions in the notes found and named.

## History

- Dustin Clausen and Peter Scholze developed condensed mathematics
  from about 2018, a framework replacing topological spaces by sheaves
  on profinite sets, so that algebraic structures with topology form
  well behaved abelian categories with a good tensor product.
- Their Analytic Geometry lecture notes (2019/20) built liquid real
  vector spaces. The main theorem, Theorem 9.1 in the notes, says
  roughly: for real numbers 0 < p' < p <= 1, a profinite set S and a
  p-Banach space V, the Ext groups Ext^i(M_{p'}(S), V) vanish for all
  i >= 1, where M_{p'}(S) is the space of p'-measures on S.
- In December 2020 Scholze publicly challenged the formalisation
  community, on Kevin Buzzard's blog, to machine check it. He said he
  had lingering doubt about the hard estimates and suspected normal
  refereeing would not examine that part closely.
- Johan Commelin led the Lean effort, with Adam Topaz contributing
  much of the homological algebra and condensed mathematics, sixteen
  other named contributors, and continuing mathematical support from
  Scholze himself.

## How the formalisation proceeded

- By 14 January 2021 Commelin had formalised the statement of
  Theorem 9.4, the technical core about normed groups, which contains
  the hard estimates and uses no condensed mathematics itself.
- On 28 May 2021 the proof of Theorem 9.4 was completed in Lean.
  Scholze reported that the part he had been unsure about was now
  verified and his doubts about the main proof were resolved, though
  the full challenge was perhaps half done. Nature reported this
  milestone on 18 June 2021 and Quanta Magazine on 28 July 2021.
- The team followed the lecture notes lemma by lemma, typed directly
  into Lean 3 on top of Mathlib, formalising supporting material that
  did not yet exist in the library: Breen-Deligne resolutions, normed
  group completions, Mackey functors and condensed abelian categories.
  One search source gives about 80,000 lines; treat the exact count as
  source dependent, the order of magnitude is tens of thousands.
- Along the way formalisation found small slips, for example around
  quotient norms where an infimum need not be a minimum, a hypothesis
  in Lemma 9.6, and imprecision around Proposition 8.17. Commelin
  also found a completely explicit replacement object for the
  Breen-Deligne resolution, simplifying a delicate step.
- The whole statement was proved on 14 July 2022, announced by the
  Lean community on 15 July 2022, about a year and a half after the
  challenge. The work was finished at ICERM during a Lean workshop.

## Lesson for formal verification

1. A proof assistant can certify frontier research mathematics, not
   only textbook material, within a reasonable time, by following the
   author's own notes. That was the open question in 2020.
2. The bottleneck moved. Stating the theorem precisely in Lean was
   itself an early milestone, weeks before any proof. Kernel checking
   settles whether the proof proves the stated statement. It does not
   settle whether the stated statement is the intended theorem. That
   statement fidelity step stays human.
3. Formalisation is not passive transcription. It found slips,
   simplified a step, answered a question in the notes about growth
   of constants, and fed new material back into Mathlib.
4. Trust is layered: small kernel, no unverified axioms beyond the
   standard ones, a statement short enough for a specialist to read,
   and a public repository anyone can recheck.

## Current status, and 2026 AI claims (provisional)

- The experiment itself: complete since 14 July 2022. Condensed
  mathematics has continued since, for example Clausen and Scholze
  applying it to complex geometry. Nothing about the 2022 result is
  pending.
- AI proof generation in 2026: live search returns very large claims,
  for example AI formalisations of Fermat's Last Theorem, the Riemann
  hypothesis and other famous problems, tens of thousands of
  AI generated Lean paper formalisations released with an explicit
  expect mistakes warning, and independent kernel replays of some
  releases. All such 2026 claims are recorded here as provisional
  only. Search results are not peer review, a compiling file is not
  statement fidelity, and this lab makes no claim that any of them is
  correct. The pattern worth keeping is the audit pattern: independent
  kernel replay, no sorry placeholders, a readable statement, and
  named human checkers.
- Contrast with 2022: the Liquid Tensor Experiment was human
  mathematicians assisted by Lean 3 tactics, not a large language
  model. It is the calibration anchor against which later AI claims
  should be measured.

## Lean blocker, stated plainly

Lean is not available on this machine. Rechecked 29 Dec 2026:
which lean lake elan returned nothing, lean and lake are command not
found, and there is no ~/.elan/bin. So no Lean theorem was proved
here, and nothing in this folder should be read as Lean checked.
Installing Lean is a separate step needing approval for the install
route and disk use; it was not done in this $0 local lane.

## Computation: exact finite analogue (not Lean)

analysis.py, results in results.json. All assertions passed.

1. Profinite inverse limit lim Z/2^n for n = 1 to 12, the truncated
   2-adic integers. Profinite sets are the test objects of condensed
   mathematics, so this is the finite shadow of that input.
   Checked exactly: projection compatibility at every level, minus
   one equals 2^n - 1 and squares to 1, every odd residue is a unit
   mod 2^n with inverse verified, every projection fibre has size
   exactly 2, and a compatible square root of 17 exists at every
   level, for example x = 279 with 279^2 = 17 mod 4096, one of 4
   roots at that level.
2. Ext^1 over Z for cyclic groups, by brute force cokernel of
   multiplication by n on Z/m. Order equals gcd(n, m) for all
   n, m from 1 to 12. For example Ext^1(Z/6, Z/10) has order 2 and
   Ext^1(Z/6, Z/5) has order 1, the zero group. So Ext vanishing is
   false in the naive finite analogue and true in the liquid theorem
   only because of its analytic hypotheses. That contrast is the
   point of the toy.
3. Ext^1(Z/n, Q) vanishes because multiplication by n on Q is
   surjective, checked exactly with fractions. Divisibility is one
   simple mechanism that kills Ext; liquid modules are a far deeper
   analytic version of good behaviour.

## Checkable dent

Done: a rerunnable exact toy, python3 analysis.py, that makes the
profinite input and the Ext output concrete and shows where vanishing
fails without hypotheses.

Next dent, in order, each needing its own approval where noted:
1. Install Lean 4 with elan and Mathlib (approval for install), then
   prove and kernel check one small theorem, for example that
   Ext^1(Z/6, Z/5) vanishes or a statement about Z/2^n projections,
   and record the exact statement beside the toy result.
2. Read the actual Lean statement liquid_tensor_experiment from the
   project repository and write a statement audit: each hypothesis,
   what it excludes, and one finite example per hypothesis from the
   toy. That is the human fidelity step this report argues matters.
3. Only then consider AI generated Lean attempts, judged by kernel
   replay plus statement audit, never by compilation alone.

## Sources (live search, 29 Dec 2026)

- https://invarians.org/wiki/Lean_theorem_prover/History/The_Liquid_Tensor_Experiment
- https://novumindex.org/entries/liquid-tensor-experiment-lean-2022
- https://secsig.org/research-library/ideas/liquid-tensor-experiment/
- https://teoyujie.org/essays/mathematics-reading-list/half-a-year-of-the-liquid-tensor-experiment-amazing-developm/
- https://yurekami.github.io/blog/2026/analytic-geometry-scholze-clausen/
- https://vwulf.github.io/ettuge/FP/lean-ai-formalization.html
- https://www.anishprashun.me/blog/deepmind-formal-papers-28000-lean-4-ai-verification
- https://tsnmedia.org/sutherland-openai-lean-checks/

The 2026 AI sources are cited as provisional claims found in search,
not as established results.
