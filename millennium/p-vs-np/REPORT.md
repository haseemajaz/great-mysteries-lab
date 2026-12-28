# P versus NP: Great Mysteries Lab Millennium lane

Owner: Haseem Ajaz. Date of this report: 29 December 2026.
Accounting: solved 0, claims 0, cost 0 USD. AI help declared.
Local public work only. Nothing posted, nothing submitted.
This report does not claim a solution. A solution would only count after
publication in a qualifying outlet, general acceptance by the mathematical
community, at least two years passing, and a Clay Mathematics Institute
decision. All 2026 AI-assisted claims below are treated as provisional.

## Headline

P versus NP is open. Clay still lists it as unsolved in December 2026
checks. The large 2026 AI-assisted results nearby, claimed refutations of
the Exponential Time Hypothesis and claimed proofs that VP is not VNP,
do not settle P versus NP, by the labs' own statements and by outside
summaries. Our checkable dent is exact and small: a complete minimum
formula size classification of all 256 Boolean functions of 3 variables,
exact counts up to formula size 5 for 4 variables, and a deterministic
DPLL solver verified against brute force on 21 structured SAT instances
covering 22,996,032 assignments in total.

## 1. Official status and 2026 claims, checked 29 December 2026

### Clay status

- The official problem statement is Stephen Cook's "The P versus NP
  problem" for the Clay Mathematics Institute:
  https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf
- Secondary checks of Clay's own pages in December 2026 agree it is
  listed unsolved, with no prize awarded and no serious full claim:
  status summary dated 25 December 2026,
  https://cairn-commons.com/guides/millennium-prize-problems-status-2026
  and a review dated 5 December 2026,
  https://dlgt.io/blog/millennium-prize-problems-solved
- Clay's rules, in force since 2018 in the summaries above: no direct
  submissions; a claimed solution must be published in a qualifying
  outlet, at least two years must pass, and the solution must gain
  general acceptance before Clay considers a prize. A December 2026
  Clay update, reported 23 December 2026 in the 25 December summary,
  says the principles of correctness and broad acceptance still hold,
  so no award for any 2026 claim is possible before late 2028.

### 2026 AI-assisted claims near P versus NP

All items below are provisional: manuscripts and Lean files are public
in the reports cited, but none is cited there as refereed, and human
expert checking was incomplete at the dates given.

1. Exponential Time Hypothesis (ETH) refutation claims, OpenAI and
   Anthropic independently, released 26 to 27 October 2026. Claimed
   3-SAT algorithms in time 2 to the o(n), with Lean formalisations of
   stated, sometimes narrower, scope. Status at 26 November 2026:
   expert examination under way, no verdict. Even if fully correct,
   this does not settle P versus NP: ETH is stronger than P not equal
   NP, so refuting ETH leaves both P = NP and P not equal NP possible,
   and the claimed running times are still superpolynomial.
   Sources: review dated 26 November 2026,
   https://secsig.org/research-library/mathematics/p-vs-np-neighbours/
   and guide dated 8 December 2026,
   https://blog.prompt20.com/posts/p-vs-np-ai/
2. VP not equal VNP claims (Valiant's algebraic analogue), Anthropic and
   OpenAI independently, 23 November 2026, with OpenAI follow-ups
   24 November 2026. Lean formalisations reported; Anthropic's own
   summary says, in words quoted by several reports, "This does not
   settle P vs NP", and notes no human mathematician had checked the
   proof at writing and that Lean checks the formal statement written
   down, not that the statement matches the intended problem. Status
   at 1 to 8 December 2026: independent Lean rechecks reported by some
   summaries, human verdict still pending, not refereed. Algebraic
   circuits over a field are a different model from Boolean circuits
   and Turing machines, so this would not settle the Clay problem
   even if fully verified.
   Sources: https://www.datacamp.com/blog/p-vs-np-ai-rumor
   (status as of 1 December 2026) and the 8 December 2026 guide above.
3. Smaller neighbours in the same autumn wave: claimed refutations of
   the 3SUM and APSP hypotheses (5 October 2026, human co-authors
   Alman and Vassilevska Williams, Lean formalised), a claimed Unique
   Games proof (6 October 2026), and lattice cryptography papers
   (30 November 2026) reported as not practically threatening deployed
   encryption. None settles P versus NP. Source: 26 November 2026
   review above.
4. A Lean repository claiming P = NP itself (FibonacciAi/pnp-lean,
   2026, found in search 29 December 2026) is unverified: no refereed
   publication, no Clay listing change, no independent expert verdict
   found. A kernel check proves the definitions written in that
   repository, and the whole question is whether those definitions
   match Cook's Clay formulation and whether hidden assumptions enter
   through them. Treat as an unexamined claim, not evidence.
   Source: https://www.rishit.co.in/api/browser/career-github-com-team-envision-alpha/github.com/FibonacciAi/pnp-lean
5. Rumours in late November and December 2026 that AI had secretly
   solved P versus NP or broken encryption are reported as rumours
   with no public evidence; agency statements on 2 December 2026 said
   recent advances are not an immediate widespread threat to affected
   encryption. Source, dated 5 December 2026:
   https://www.cleartextreport.com/did-ai-solve-p-vs-np-and-break-encryption-what-officials-say/

Barrier status in 2026: the three classical barriers below still stand
as theorems. The 2026 algebraic and algorithm results do not by
themselves show a Boolean P versus NP argument evading them; a living
review published 12 December 2026, updated 19 December 2026, tracks
exactly that question:
https://pequalsnp.watch/articles/three-barriers-relativization-natural-proofs-algebrization/

## 2. The problem in plain English, and exactly

Plain English: some problems are easy to check but seem hard to solve.
Given a finished Sudoku grid, checking it takes seconds; finding it can
take search. P versus NP asks: is checking always as easy as finding,
in a precise sense? If a yes answer always has a short certificate that
a computer can verify quickly, can a computer always find the answer
quickly too, without being handed the certificate?

Exact statement, following Cook's Clay formulation. Fix a finite
alphabet Sigma with at least two symbols; Sigma star is the set of
finite strings over it; a language is a subset of Sigma star.

- P is the class of languages L such that some deterministic Turing
  machine accepts exactly L and runs in time bounded by a fixed
  polynomial in the input length, on every input.
- A checking relation R is polynomial-time if the language of coded
  pairs w#y with R(w, y) is in P.
- NP is the class of languages L such that there is a natural number k
  and a polynomial-time checking relation R with, for every w:
  w is in L if and only if there exists y with length of y at most
  (length of w) to the k, and R(w, y) holds. Here y is the certificate.
- Problem statement: does P = NP?

It is trivial that P is contained in NP: a checker can ignore the
certificate and solve the problem itself. The open direction is
whether NP is contained in P. The answer does not depend on the
alphabet size, as long as it is at least 2, because fixed alphabets
encode into binary efficiently. Most experts believe P is not NP, but
belief is not proof, and Cook's survey notes it is consistent with
present knowledge that satisfiability might have a fast algorithm.

## 3. Known partial results

- Cook-Levin (Cook 1971, Levin independently): Boolean satisfiability,
  SAT, is NP-complete. Every NP problem reduces to SAT in polynomial
  time, so one polynomial-time SAT algorithm would prove P = NP, and
  a superpolynomial lower bound for SAT would prove P is not NP.
- Karp (1972): 21 familiar combinatorial problems, including clique,
  vertex cover, Hamiltonian cycle and graph colouring, are NP-complete.
  Thousands more followed. NP-completeness is everywhere, which is
  evidence of hardness but not proof: all of them could still, as far
  as anyone has proved, be in P.
- Ladner (1975): if P is not NP, then NP contains problems that are
  neither in P nor NP-complete. Factoring and graph isomorphism are
  candidates for that intermediate zone; neither is known NP-complete
  and neither is known in P (factoring is in BQP on a quantum computer,
  which does not settle the classical question).
- IP = PSPACE (Lund, Fortnow, Karloff, Nisan 1990; Shamir 1990):
  problems solvable with polynomial memory are exactly those with
  interactive proofs where a randomised verifier interrogates a prover.
  A landmark non-relativizing result, obtained by arithmetization,
  turning logic into low-degree polynomials.
- PCP theorem (Arora, Lund, Motwani, Safra, Sudan, Szegedy 1992;
  Arora and Safra 1992): NP = PCP(log n, O(1)). Every NP proof can be
  rewritten so a randomised verifier reading only constantly many bits
  of it, using logarithmically many random bits, is convinced. This
  gives hardness of approximation: for many problems, even getting
  close to the optimum is NP-hard.
- Circuit lower bounds: every problem in P has polynomial-size Boolean
  circuits, so proving SAT needs superpolynomial circuits would prove
  P is not NP. Exponential lower bounds are known for restricted
  models: monotone circuits (no NOT gates, Razborov 1985) and
  constant-depth circuits (AC0, Hastad 1986 and others). For general
  circuits, the best explicit lower bound reported by 2022 is only
  about 3.1n gates for n inputs (Li and Yang), barely above trivial.
  Nobody can yet prove an explicit NP function needs even, say, 10n
  gates in general. That gap is the heart of the difficulty.
- Williams (2011, journal 2014): NEXP is not contained in ACC0,
  polynomial-size constant-depth circuits with AND, OR, NOT and
  modular counting gates. The method turns a slightly faster
  satisfiability algorithm for ACC0 circuits into a lower bound,
  "algorithms imply lower bounds". It is the standard example of a
  technique evading all three barriers below, but for a weaker class
  than P, so it does not settle P versus NP. It does show the barriers
  are walls with doors, not a proof of impossibility.

## 4. Why it is hard: the three barriers

A lower bound proof must rule out every possible algorithm, including
ones nobody has invented. Three theorems show that whole families of
proof techniques cannot do that. Any successful proof, in either
direction, must avoid all three traps at once.

### Relativization: Baker, Gill and Solovay (1975)

An oracle is a black box that answers membership in some fixed language
in one step. Give every machine the same oracle and ask the question
again. Baker, Gill and Solovay built one oracle A with P relative to A
equal to NP relative to A, and another oracle B with P relative to B
not equal to NP relative to B. Plainly: there are worlds with a magic
helper where checking equals finding, and worlds where it does not.
Any proof technique that treats machines as black boxes and keeps
working unchanged when a helper is attached would give the same answer
in both worlds, so it cannot decide our world. Classical
diagonalisation, the technique behind the halting problem and the time
hierarchy theorems, relativizes. A P versus NP proof must look inside
the machine's actual computation, not just simulate it.

### Natural proofs: Razborov and Rudich (1994, journal 1997)

The circuit route tempts: find a property of Boolean functions that is
easy to test from a truth table, that many functions have, but that no
function with small circuits has. Razborov and Rudich showed that if
strong pseudorandom functions exist, as modern cryptography assumes,
then no such "natural" property can separate NP from polynomial-size
circuits. Plainly: a simple, common, easy-to-spot mark of hardness
would also be a tool for telling pseudorandom functions apart from
truly random ones, breaking the encryption that relies on nobody being
able to do that. So either strong pseudorandomness fails, which would
itself be a revolution in cryptography, or the proof of P is not NP
must use a property that is rare, or hard to test, unlike almost every
circuit lower bound known before 1994.

### Algebrization: Aaronson and Wigderson (2008, journal 2009)

Arithmetization broke the first barrier: IP = PSPACE is proved by
replacing Boolean formulas with low-degree polynomials over a finite
field, and that proof does not relativize. Aaronson and Wigderson
asked whether it survives a stronger helper: give one side an oracle A
and the other side a low-degree polynomial extension of A. Known
arithmetization results, including IP = PSPACE, still hold in that
model, yet both P = NP and P not equal NP remain possible there.
Plainly: turning logic into algebra is powerful, but not powerful
enough; a proof that only uses that trick, however cleverly, still
cannot separate P from NP. The successful proof must be
non-relativizing, non-naturalizing and non-algebrizing at once.
Williams' ACC0 result is the proof of concept that such techniques
exist; scaling it from ACC0 to general circuits is the open climb.

## 5. Checkable dent computed now: exact formula sizes and verified DPLL

Code: dent.py in this folder. Results: results.json in this folder.
Run: python3 dent.py (about 4 seconds, 0 USD). Every number below is
exact, deterministic and asserted in code; a failed assertion stops
the run instead of printing a wrong table.

### 5a. Minimum Boolean formula size, exhaustive

Model, stated exactly: basis AND, OR, NOT. Leaves are literals
(x1, not x1, and so on) and constants 0 and 1, each costing 0. Each
gate costs 1. Formula size is the number of gates in the tree; unlike
a circuit, a formula cannot reuse a subcomputation for free, which is
exactly why parity is expensive here. A truth table is a bit mask;
the enumeration builds, for each k, the exact set of functions whose
minimum formula size is k, by the recurrence: size k formulas are NOT
of a size k-1 formula, or AND/OR of formulas of exact sizes a and b
with a + b + 1 = k. This is exhaustive, so absence from all sets up to
k is a proof of a lower bound of k+1, for these small n.

Results for n = 3, complete classification of all 256 functions.
Exact count by minimum size 0 to 9:
8, 24, 64, 30, 80, 32, 0, 16, 0, 2. The counts sum to 256, asserted.
Cumulative counts: 8, 32, 96, 126, 206, 238, 238, 254, 254, 256.
So no function needs size 6 or 8 as its minimum, and exactly 2
functions need the maximum, size 9: parity of 3 variables (output 1
exactly when an odd number of inputs are 1) and its complement.
Majority of 3 needs size 4, with witness
((x1 AND x2) OR (x3 AND (x1 OR x2))). Every witness printed in
results.json is verified by direct evaluation on all inputs.

Results for n = 4, up to size 5, out of 65,536 functions.
Exact counts by minimum size 0 to 5: 10, 48, 256, 940, 2048, 5248.
Cumulative: 10, 58, 314, 1254, 3302, 8550. So only 8,550 of 65,536
functions, about 13 percent, have formula size at most 5, and 56,986
functions provably need formula size at least 6 in this model.
Parity of 4 and majority-at-least-3 of 4 are both absent up to size 5,
so each needs size at least 6; AND of 4 needs exactly 3, witness
(x1 AND (x2 AND (x3 AND x4))).

Reading, honestly: this is a counting shadow of the real problem.
Small formulas are rare because there are not many of them, which is
the same counting idea behind Shannon's 1949 bound that most functions
need large circuits. It proves lower bounds only for tiny explicit
functions in a restricted model. It says nothing about SAT, nothing
about polynomial versus superpolynomial growth, and nothing about
P versus NP. Its value is that every step is checkable by rerunning
one file.

### 5b. DPLL versus brute force on structured SAT families

A deterministic DPLL solver with unit propagation, branching on the
smallest-numbered variable in the remaining clauses, trying True then
False, counting search nodes and decisions exactly. Families:
pigeonhole formulas (pigeons = holes + 1, always unsatisfiable),
random 3-SAT at clause-to-variable ratio 4.26 with fixed seeds 1, 2, 3
(the hardest typical regime), and implication chains, satisfiable and
with the final variable negated (unsatisfiable by unit propagation
alone). Every instance answer is verified by exact brute force over
all assignments, computed bit-parallel: clause masks over all
assignments are ANDed and the popcount is the exact number of
satisfying assignments. Satisfying assignments returned by DPLL are
also checked clause by clause.

21 instances, all verified. Total brute force assignments checked:
22,996,032. Total DPLL nodes: 393. Highlights from results.json:
pigeonhole with 5 pigeons and 4 holes, 20 variables, 45 clauses,
unsatisfiable, 0 solutions among 1,048,576 assignments, DPLL 103 nodes;
node counts 3, 17, 103 for 2, 3, 4 holes show the expected growth of
this family for plain DPLL, which is why pigeonhole formulas are a
classic hard case for resolution-based solvers. Random 3-SAT at
22 variables: seeds 1 and 2 satisfiable with exactly 12 and 2
solutions, seed 3 unsatisfiable with 0 solutions among 4,194,304
assignments, DPLL 95 nodes. Implication chains up to 22 variables are
settled in 1 node with 0 decisions, unit propagation doing all the
work, against 4,194,304 brute force assignments.

Reading, honestly: structure is everything at small scale. The same
solver is instant on chains, works harder on random instances near the
phase transition, and grows fast on pigeonhole. None of this is
evidence about worst-case polynomial time; it is an exact, rerunnable
picture of why "SAT seems hard" and "SAT is provably hard" are
different statements.

## 6. Lean formalisation target

Status found 29 December 2026:

- Mathlib has Turing machine models (TM0, TM1, TM2, FinTM2) and a
  definition of polynomial-time computability,
  Turing.TM2ComputableInPolyTime, but no settled complexity class
  library: P, NP and NP-completeness are not standard Mathlib content.
- The Formal Conjectures project (google-deepmind/formal-conjectures)
  states P not equal NP in Lean, in
  FormalConjectures/Millennium/PvsNP.lean, with P, NP, coNP defined
  from TM2ComputableInPolyTime and bitstring encodings. The statement
  exists; the proof is the open problem, marked as a conjecture.
  Summary: https://prove2.me/missions/P_vs_NP
- A Mathlib issue dated 15 February 2026 proposes step counting and
  P/NP classes on the TM1 model, including a proved P contained in NP
  in that model, as a contribution discussion, not merged library
  content at the time of the issue:
  https://github.com/leanprover-community/mathlib4/issues/35366

Realistic dent, in order, each compiling with no sorry and only the
three standard Lean axioms:

1. In the Formal Conjectures definitions, prove P is contained in NP
   and P is contained in coNP. Small, but it forces the definitions
   to be understood exactly, which is the same audit the unverified
   2026 P = NP repository claim needs.
2. Prove SAT is in NP in those definitions: exhibit the verifier
   relation and polynomial certificate bound for a fixed CNF encoding.
3. Prove polynomial-time many-one reductions compose (transitivity)
   and that NP is closed under them, the plumbing Cook-Levin needs.
4. Stretch: a Cook-Levin fragment, the tableau encoding for one fixed
   verifier shape, or diagonalisation giving the time hierarchy
   separation P strictly contained in EXP in the TM2 model.

Criterion for calling any of these done: lake build passes, no sorry,
print axioms shows only propext, Classical.choice and Quot.sound, and
the statement is checked line by line against Cook's formulation
above. A formalised statement with mismatched definitions is the main
failure mode, as the 2026 claims show.

## 7. Falsifier and next criterion

Falsifiers:

- For the dent: rerun python3 dent.py. Any assertion failure, any
  count differing from results.json, any witness failing evaluation,
  or any DPLL answer disagreeing with brute force falsifies the
  tables in section 5. The classification claim for n = 3 also falls
  if anyone exhibits a formula of size at most 8 for parity of 3 in
  the stated cost model, or a function of 3 variables absent from the
  cumulative count of 256.
- For the status section: a Clay page listing P versus NP as solved,
  a refereed publication of a proof with general acceptance, or a
  verified definition audit of a 2026 claim would falsify "open and
  provisional". Until the two year rule and Clay decision are met,
  the correct label stays provisional even then.

Next criterion, one step, in order:

1. Extend the exact formula enumeration to n = 4 up to size 7 or 8
   with the same recurrence and assertions, and report the exact
   minimum size, or improved lower bound, for parity of 4 and
   majority of 4. Success means the run finishes locally at 0 USD,
   counts are exact, and witnesses verify by evaluation.
2. Then the Lean step 1 above, P contained in NP in the Formal
   Conjectures definitions, with the axiom check as the gate.

Accounting restated: solved 0, claims 0, cost 0 USD, AI help declared,
nothing posted, nothing submitted.
