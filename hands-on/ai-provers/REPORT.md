# AI provers: verified proof, claimed proof, and a toy proof-tree search

Great Mysteries Lab, hands-on ai-provers lane. Local only, $0, no posting,
no spend, no signup. AI declared. Solved 0, claims 0.

This report separates three things that headlines often merge:

1. A formal proof object that a small kernel checked.
2. A claim that the formal statement matches the intended informal problem.
3. A claim that the problem was open, new, and solved by the named system.

Only item 1 is settled by the kernel. Items 2 and 3 need human audit of
the statement, the definitions it uses, the axioms it depends on, and the
prior literature. That distinction runs through every system below.

## 1. Lean 4 and Mathlib: the substrate

Lean 4 is a dependently typed programming language and proof assistant.
Mathlib (mathlib4) is its community maintained, monolithic mathematics
library: one library, designed so that algebra, analysis, topology,
number theory, geometry, probability and the rest share definitions and
can be combined in one proof, rather than living in incompatible islands.

Size, with dates, because it grows daily and counts depend on method:

- The project statistics page, updated 2026-12-28 02:07 UTC, listed
  147,192 definitions, 301,322 theorems, and 772 contributors.
  Source: https://leanprover-community.github.io/mathlib_stats.html
- A September 2026 summary by Lean creator Leonardo de Moura reported
  280,000+ formalized theorems, 2.4M+ lines of Lean, 750+ contributors,
  1,500+ type classes and 20,000+ instances, consistent with the
  statistics page trajectory.
  Source: https://leodemoura.github.io/static/svil-palo-alto-2026/
- Counts include automatically generated declarations, so theorem count
  is not a count of human interesting theorems. Line counts likewise
  mix proof, definitions, tactics and documentation.

Why Mathlib matters for AI provers: it is both the lemma library a
prover can cite and the training corpus. A tactic step that applies a
Mathlib lemma imports decades of checked work in one move. It also
defines the vocabulary in which a statement must be expressed, so a
problem whose concepts are absent or awkward in Mathlib is hard to even
state, before any proving starts.

Status: verified infrastructure. Every Mathlib declaration passed the
Lean kernel when built. That does not certify that a definition matches
the textbook concept of the same name. Definition audit is human work,
done by Mathlib review, and it is part of why the library is trusted.

## 2. AlphaProof and IMO 2024: verified formal proof, human formalisation

AlphaProof is Google DeepMind's AlphaZero inspired reinforcement
learning agent for Lean. Announced 25 July 2024. Peer reviewed account:
Hubert et al., Nature, published online 12 November 2025, DOI
10.1038/s41586-025-09833-y.
Source: https://www.nature.com/articles/s41586-025-09833-y.pdf?error=cookies_not_supported&

Exact result at IMO 2024:

- AlphaProof solved P1, P2 and P6, three of the five non-geometry
  problems, including P6, described as the hardest problem, solved by
  only five human contestants.
- AlphaGeometry 2, a separate geometry system, solved P4.
- P3 and P5, both combinatorics, were not solved.
- Total 28 of 42 points, inside the silver medal range, one point below
  the 29 point gold threshold. This is a medal equivalent score, not an
  awarded medal.
- Caveats stated in the sources: humans formalised the problems into
  Lean (and into AlphaGeometry's language) first, and AlphaProof used
  multi-day computation against the contestants' 4.5 hours per paper.

How it learns: a pretrained language model proposes tactic steps in
Lean. Reinforcement learning, AlphaZero style tree search, trains on
millions of autoformalised problems (the Nature paper reports roughly
80 million formal problems derived from roughly 1 million natural
language statements). The reward is grounded: Lean either accepts the
finished proof or it does not. At test time it also uses test-time
reinforcement learning on synthetic variants of the target problem.

Verified versus claimed: the three AlphaProof solutions are formal Lean
proofs of the formalised statements, kernel checked, and the score was
assessed by human IMO medallists. That is strong. It is not a claim
that the system read the English paper and solved it unaided in exam
conditions. Formalisation and compute budget were supplied by humans
and infrastructure.

## 3. AlphaProof Nexus, Erdos and OEIS 2026: provisional reading

AlphaProof Nexus is a later DeepMind framework in which a frontier
language model (reported as Gemini 3.1 Pro) writes Lean proof sketches
in a loop with the Lean compiler, using compiler errors as feedback,
with evolutionary search over sketches and the original AlphaProof
available as a subgoal tool. Preprint arXiv:2605.22763, posted
2026-05-21, revised 2026-06-08. Reported as published in Science on
2026-10-08, volume 394, pages 234 to 239, DOI 10.1126/science.aej2213.
Sources: https://aiwiki.ai/wiki/alphaproof_nexus and
https://www.nands.ai/a/google-deepmind-s-alphaproof-nexus-solves-9-open-erd-s-problems

Reported results:

- 9 of 353 formalised open Erdos problems from the Formal Conjectures
  repository solved autonomously by the full agent, two said to have
  been open for 56 years, at a per problem inference cost of a few
  hundred dollars.
- 44 of 492 autoformalised OEIS conjectures proved, with manual review
  reported for correct formalisation and prior openness.
- Post hoc, a basic agent (language model plus Lean compiler loop, no
  evolution, no AlphaProof) also solved all nine Erdos problems, at
  higher cost on the hardest. AlphaProof alone in tree search mode
  solved none of the nine. So the headline system name and the causal
  ingredient are not the same thing. The compiler feedback loop is
  doing much of the work.
- Search was capped (reported as 3,000 episodes per problem), successes
  concentrated where Mathlib is mature and problems decompose, and the
  authors report failure modes including difficulty hidden in a single
  sorry in a helper lemma and hallucinated literature lemmas in
  sketches. A finished proof with no sorry and only standard axioms is
  exactly what removes those failure modes, which is why the audit
  below matters.

Provisional status, as instructed for this lane: treat the 9 and 44 as
reported, peer reviewed claims whose Lean proof objects, if public and
sorry free, verify item 1 above. Items 2 and 3 still need independent
checking per problem: does the Formal Conjectures statement faithfully
encode the Erdos problem as catalogued, was it genuinely open and not
already known or a trivial variant, and does the proof depend only on
standard axioms. Inference cost also excludes problem selection,
formalisation of the 353 statements, and human review. Nothing in this
lane rechecked those statements, so solved remains 0 here.

General warning from this search: late 2026 search results contain
many extraordinary formal proof claims (whole famous conjectures at
tens of millions of lines). Line count is not evidence. The audit
questions above, plus a clean kernel recheck from exported proof terms,
are the evidence. This report relies on none of those claims.

## 4. DeepSeek-Prover V1, V1.5, V2: open weight whole proof generation

DeepSeek-Prover is an open weight family for Lean 4 theorem proving.
Unlike AlphaProof's tactic by tactic tree search, these models mainly
generate a whole proof (or proof sketch with subgoals) as text, sample
many candidates, and keep any candidate Lean accepts.
Source: https://aiwiki.ai/wiki/deepseek_prover

- V1, arXiv 2024-05-23. 7B model fine tuned on roughly 8 million
  synthetic Lean 4 statement and proof pairs from competition
  mathematics. On Lean 4 miniF2F test (244 problems) it reported
  46.3 percent pass@64 and about 50.0 percent at very large sample
  counts, ahead of the then GPT-4 baseline and prior tree search.
- V1.5, August 2024. Adds reinforcement learning from proof assistant
  feedback (RLPAF) and RMaxTS, a Monte Carlo tree search variant with
  intrinsic reward for exploring diverse tactic states. Reported
  63.5 percent on miniF2F.
- V2, 2025-04-30. A 671B mixture of experts model (plus a 7B variant).
  DeepSeek-V3 decomposes a hard goal into subgoals recursively, the
  prover fills them, and GRPO reinforcement learning trains on Lean
  verified outcomes. Reported 88.9 percent on miniF2F test at
  pass@8192 with chain of thought, and 49 of 658 PutnamBench problems
  originally, later revised to 47 of 658 after two solves of
  misformulated statements were withdrawn. That revision is the
  statement gap in action, handled correctly by withdrawal.

Verified versus claimed: each counted solve is a Lean accepted proof of
the benchmark's formal statement. The benchmark supplies the formal
statement, so these numbers measure proving given formalisation, not
reading and formalising a problem end to end. Pass@8192 also means
thousands of samples per problem. It is a capability measure under a
large sampling budget, not single attempt reliability.

## 5. Rocq (formerly Coq) and Isabelle: the other two poles

Rocq Prover. Developed at Inria from 1984, named Coq from 1989 or 1991
depending on the milestone counted, rename to the Rocq Prover announced
2023-10-11 and completed with Rocq 9.0 on 2025-03-12. Logic: Calculus
of Inductive Constructions, a dependently typed theory like Lean's.
Language: Gallina. Tactics build a proof term, the Qed command hands it
to a small kernel that type checks it. Verified programs can be
extracted to OCaml, Haskell or Scheme. Landmark use: the CompCert
verified C compiler. Role today: deep software and hardware
verification, programming language metatheory, and mathematics where
dependent types and extraction matter. Its libraries are more
fragmented than Mathlib, which is one reason recent AI prover work
concentrates in Lean.
Source: https://en.wikipedia.org/wiki/Coq_(software)

Isabelle. A generic proof assistant; Isabelle/HOL, classical higher
order logic, is the dominant instance. No dependent types in the Lean
or Rocq sense. Instead: readable structured proofs in Isar, and very
strong automation. Sledgehammer sends a goal plus heuristically chosen
library facts to external automated theorem provers and SMT solvers,
then reconstructs any found proof inside Isabelle so the LCF style
kernel still checks it. Counterexample tools (Nitpick, Quickcheck)
help kill false lemmas early. The Archive of Formal Proofs is a
refereed, continuously checked library, reported at 837 entries by
502 authors as of 2024-07-15 and growing since. Role today: software
and protocol verification at scale, and mathematics where classical
logic plus automation beats dependent type expressiveness.
Sources: https://www.edgepedia.org/isabelle-proof-assistant and
https://link.springer.com/article/10.1007/s11245-025-10184-6

Lesson for AI provers: the kernel idea is common. What differs is the
logic, the library, the automation surface a model can call, and how
much training data exists in that language. Lean currently wins on
library unity and data. That is an ecosystem fact, not a proof that
its logic is uniquely correct.

## 6. Liquid Tensor Experiment: human formalisation at the frontier

Peter Scholze publicly challenged the formalisation community on
2020-12-05 to machine check the main theorem of liquid vector spaces
from Clausen and Scholze's condensed mathematics: for 0 less than p'
less than p at most 1, a profinite set S and a p-Banach space V, the
Ext groups Ext^i of p' measures on S into V vanish for all i at least 1.
He had lingering doubts about a subtle part of his own proof.

Outcome: the technical core (Theorem 9.4) was verified by June 2021,
resolving Scholze's doubts. The full experiment was completed on
2022-07-14, announced by the Lean community, led by Johan Commelin
with continuous support from Scholze. It was done in Lean 3, by humans,
with tactic automation, not by an AI prover.
Source: https://leanprover-community.github.io/blog/posts/lte-final/

What it proved beyond the theorem: frontier research mathematics,
only a couple of years old, could be formalised in reasonable time by
following the author's notes, and formalisation fed back into the
mathematics (a cleaner explicit replacement for a non-explicit
resolution step, and clarity on why an estimate works). It is the
calibration anchor for statement work: expressing the target precisely
was itself an early milestone, weeks before any proving.

## 7. The machinery, plainly

Kernel checking. Tactics, elaborators, language models and search are
all untrusted helpers that propose a proof term. A small kernel then
checks that the term has the claimed type under a fixed set of typing
rules. This is the de Bruijn criterion: trust rests on a small checker,
the axioms listed by an axiom audit (in Lean, print axioms), the
statement as written, and the hardware and software running the
checker. A buggy or hallucinating proposer wastes time. It cannot, by
itself, make the kernel accept a false statement. Standard Lean axioms
are propext, Classical.choice and Quot.sound. A proof depending on
sorry, or on an extra axiom smuggled in as a hypothesis, is not a
finished proof, and the audit is how you tell.
Source: https://www.leanmath.ai/learn/c/c-kernel-trust-boundary

Tactic state. At any moment the prover faces a list of open goals, each
a context of hypotheses plus a target, written Gamma proves T. A
tactic transforms one goal into zero or more new goals, or fails.
AlphaProof style systems treat the tactic state as the game state and
the tactic as the move. Whole proof generators instead emit an entire
tactic script at once and let Lean accept or reject it whole, which is
simpler but gives sparser feedback.

Proof tree search. Each tactic choice branches. Depth is proof length,
branching is the number of plausible tactics and arguments at each
state, and the tree is astronomically larger than any budget. Search
is therefore the art of not exploring: deduplicate states already seen,
prune, order moves by a learned policy (which tactic looks promising),
and estimate position quality with a learned value function (how likely
this state leads to a proof). Breadth first search guarantees a
shortest proof and wastes the most nodes. Depth first search is cheap
per path and can vanish down a wrong branch. Real systems blend them.

Monte Carlo tree search. AlphaZero style search repeats four steps:
select a path down the tree balancing exploration and exploitation
(upper confidence bound on visit counts and average reward), expand a
new node, evaluate it with the value network (instead of a random
rollout, in AlphaProof), and back up the result. Reinforcement learning
then trains policy and value on the search outcomes, with reward only
for kernel verified proof. DeepSeek-Prover V1.5's RMaxTS is a cousin:
tree search over tactic states with a reward bonus for visiting novel
states, to escape the loop where the model repeats familiar tactics.
Nexus style agents replace much of this with language model sketches,
compiler error feedback, and evolutionary selection over whole proof
attempts. Same skeleton, different move generator.

Autoformalisation. Translating informal mathematics into a formal
statement (and sometimes a formal proof sketch) automatically. It is
how AlphaProof built millions of training problems, and how OEIS
conjectures became Lean goals. It is also the weakest link.
Source: https://arxiv.org/html/2511.03108

The statement formalisation gap. Lean checks that the formal statement
was proved. It cannot check that the formal statement means the
informal problem. Failure modes, all observed in real benchmarks:
wrong quantifier or domain (natural numbers instead of integers, so
negatives vanish), contradictory hypotheses (anything follows, proof
is vacuous), a simplified special case, natural number division
silently truncating, a definition that does not match the textbook, or
a conclusion weakened until it is trivial. The miniF2F revisited study
(arXiv 2511.03108, November 2025) found discrepancies in more than half
of miniF2F problems, corrected over 300 statements into miniF2F-v2, and
saw prover scores drop on corrected statements (for example
DeepSeek-Prover-V2-7B from 73.4 percent on the original test split to
64.4 percent on the corrected split, in their evaluation). End to end
autoformalise then prove pipelines scored far below either component
alone. Moral: always ask who checked the statement, and how.

## 8. Toy experiment: exact proof-tree search with independent checker

Code: proof_search.py. Data: results.json. Run: python3 proof_search.py
in this directory. Deterministic, standard library only, seconds.

System: expressions over variables a, b and constants 0, 1, 2, built
from addition and multiplication. Sixteen named rewrite rules:
commutativity, associativity both directions, add zero, multiply by
one, multiply by zero, distributivity both directions, factoring both
directions, doubling x+x to 2*x, and undoubling. A state is one
expression. A tactic is a rule applied at one subterm position. The
goal is to rewrite the start expression into the target expression.
Every rule is a true identity of commutative rings, so any found path
is a real proof inside this toy system, and the checker confirms it.

Three searches, same successor generator:

- BFS with a visited set. Guarantees shortest proof.
- Greedy best-first with a heuristic value estimate (symmetric
  difference of subterm multisets between state and goal) and a visited
  set. The toy analogue of policy and value guidance: fallible, fast,
  never trusted.
- Brute force DFS baseline. Fixed tactic order, no visited set, no
  heuristic, depth capped at the BFS proof length. Blind enumeration
  of tactic sequences until the first proof.

Independent checker: check_proof shares no code with the successor
generator. Given only the start, the goal, and a list of (rule,
position, claimed result) steps, it re-derives each step by pattern
matching the rule against the actual subterm, rejects rules that do
not apply, rejects claimed results that do not match, and requires the
final state to equal the goal exactly. This is the kernel role in
miniature. A tamper test corrupts the first rule name of each found
proof. The checker rejected every corrupted proof.

Exact results (nodes expanded means states whose successors were
generated; nodes generated counts successor states examined, and BFS
and greedy stop as soon as the goal is generated or reached):

| Goal | BFS proof length | BFS expanded | Greedy length | Greedy expanded | Brute force expanded |
| --- | --- | --- | --- | --- | --- |
| a*(b+0)+0 = a*b | 2 | 3 | 2 | 2 | 3 |
| (a+b)*(a+b) = a*a + (2*a)*b + b*b | 8 | 441 | 9 | 301 | 49,437 |
| a*b + a*a = a*(b+a) | 1 | 1 | 1 | 1 | 1 |
| a+b = a*b (false, control) | none | 2 | not run | not run | 5, none found |

Reading the square of sum row, the only non-trivial goal:

- BFS found a shortest proof, 8 steps, expanding 441 nodes and
  generating 3,341 successor examinations. Proof: distribute, commute,
  distribute, distribute, reassociate twice, double a*b + a*b to
  2*(a*b), reassociate to (2*a)*b. Full step list in results.json.
- Greedy best-first expanded only 301 nodes but returned a 9 step
  proof. Guidance trades optimality for speed, exactly as in real
  provers, and the checker does not care: both proofs verify.
- Brute force DFS expanded 49,437 nodes and generated 379,884
  successors before finding an 8 step proof. BFS expanded about
  0.89 percent as many nodes (441 over 49,437), a factor of about 112.
  The entire gain comes from the visited set: the rewrite graph has
  many paths to the same expression, and blind enumeration re-expands
  them exponentially, while graph search expands each distinct state
  once. Branching at the start state was only 4, yet depth 8 blind
  enumeration still costs tens of thousands of nodes. Real tactic
  branching is far larger, which is why learned guidance exists.
- The false control a+b = a*b: BFS expanded 2 states ((a+b) and
  (b+a), then every successor was already visited) and correctly
  reported no proof. Brute force expanded 5 nodes to its depth cap,
  also none. No search can prove a false identity here because every
  rule preserves value, and the checker would reject any fabricated
  path regardless.
- Sanity check, not a proof: start and goal agreed on all 49 integer
  grid points a, b in -3 to 3 for each proved identity. The proof is
  the rewrite path plus checker, not the grid.

What the toy does and does not show. It shows, exactly and
reproducibly, the core loop of AI proving: state, tactic menu, search
with deduplication and guidance, and a small independent checker that
makes the search method irrelevant to correctness. It does not show
lemma invention, definition unfolding, induction, or statement
formalisation, which are where real proving difficulty lives. The toy
rules were handed to the search. In Lean, choosing which of 300,000
Mathlib lemmas to apply, with which arguments, is the branching factor
that policy networks exist to tame.

## 9. Bottom line for the Lab

- Kernel checked formal proof is real and now routine at olympiad
  level and, reportedly, on selected open problems. Trust the proof
  object after an axiom audit and a clean recheck.
- Never transfer that trust automatically to the headline. Audit the
  statement against the informal problem, audit openness and novelty
  against the literature, and ask what compute and human formalisation
  were supplied.
- The open weight DeepSeek line shows sampling plus Lean feedback
  already buys most of the benchmark gains. The Nexus result, if it
  holds under audit, shows compiler feedback loops with a frontier
  model buy more than specialised tree search alone on those problems.
- Mathlib scale is the moat and the bottleneck. Problems inside its
  vocabulary fall first.
- Solved 0, claims 0 in this lane. The toy identities are exercises
  with exact counts, not discoveries.

## Sources, all accessed via browser.search on 2026-12-29

- Mathlib statistics, updated 2026-12-28:
  https://leanprover-community.github.io/mathlib_stats.html
- De Moura, Scaling Lean for AI, September 2026 figures:
  https://leodemoura.github.io/static/svil-palo-alto-2026/
- Hubert et al., AlphaProof, Nature, published online 2025-11-12:
  https://www.nature.com/articles/s41586-025-09833-y.pdf?error=cookies_not_supported&
- AlphaProof Nexus summary, arXiv:2605.22763 (2026-05-21, revised
  2026-06-08), Science 2026-10-08 reported:
  https://aiwiki.ai/wiki/alphaproof_nexus
- DeepSeek-Prover family summary, V1 2024-05-23, V1.5 August 2024,
  V2 2025-04-30: https://aiwiki.ai/wiki/deepseek_prover
- miniF2F revisited, arXiv:2511.03108, November 2025:
  https://arxiv.org/html/2511.03108
- Rocq rename and foundations:
  https://en.wikipedia.org/wiki/Coq_(software)
- Isabelle and Sledgehammer:
  https://www.edgepedia.org/isabelle-proof-assistant
- Liquid Tensor Experiment completion, 2022-07-14:
  https://leanprover-community.github.io/blog/posts/lte-final/
- Lean kernel and trust boundary:
  https://www.leanmath.ai/learn/c/c-kernel-trust-boundary
