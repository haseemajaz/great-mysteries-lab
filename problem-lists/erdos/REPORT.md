# Erdos problems catalogue, Great Mysteries Lab

Date: 29 December 2026 (sources read 28 to 29 December 2026).
Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
was used for search, synthesis, code and computation.

## Accounting first

- Mysteries solved by us: 0
- Public claims made by this lane: 0
- Money spent: $0. Money earned: $0.
- Posting, submission, outreach: none.
- This file is a catalogue and a ranked shortlist, plus one exact
  finite computation. Nothing here resolves any Erdos problem.

## 1. Catalogue scale, December 2026

Thomas Bloom launched erdosproblems.com on 28 May 2023 with just
over 200 problems. On 6 October 2026 he removed open and solved
labels and solved totals from the site and paused comments and
proof claims on individual problems, so December counts come from
the community database (Terence Tao and contributors, GitHub) and
from dated secondary counts of it, not from a site headline.
Statuses are provisional: the register itself warns that a problem
listed open may already be solved in the literature, which is
exactly what happened repeatedly in late 2025.

| Count | Value | As of | Source and definition |
|---|---:|---|---|
| Problems in catalogue | 1,221 | 26 Nov, 5 Dec and 28 Dec 2026 | Register total; unchanged since the 28 Sep 2026 snapshot |
| Solved statuses | 591 | 5 Dec 2026 snapshot; also 1, 7 and 14 Dec counts | Community database statistics history (proved, disproved, otherwise solved) |
| Solved rows in a row level read | 587 | 5 Dec 2026 | Same database read by problem row; 4 fewer than the statistics snapshot, a bookkeeping difference the counters themselves flag |
| Completely open | 570 | 5 Dec 2026 | Row level read; the gap to 1,221 is intermediate statuses, including open (Lean) |
| Open by subtraction | 630 | 1 Dec 2026 | 1,221 minus 591, as stated by the Math Fell ledger; this lumps intermediate statuses into open, so it does not contradict 570 |
| Open (Lean) | 50 | 5 to 7 Dec 2026 | Lean proof linked, still marked open because no human reader has signed off |
| Solutions formalised in Lean | 482 to 490 | 1 Dec (482) to 5 Dec (490) | Of the 591 solved statuses |
| Statements formalised in Lean | 1,114 of 1,221 | 28 Dec 2026 board | Formal Conjectures statements; a 5 Dec snapshot counted 1,028, so this stock is moving fast and definitions differ by counter |
| Problems carrying a prize | 114 | 26 Nov and 28 Dec 2026 | See section 2 |
| Open problems with a prize | 55 | 28 Dec 2026 board | Open, all kinds, prize filter; includes open (Lean) cases such as number 3 |
| Open, computable | 46 | 28 Dec 2026 board | Verifiable, falsifiable or decidable labels; a few carry site level closed or proved overlays from December Lean claims, so the shortlist in section 5 excludes those |

Growth context, with the same caution: solved statuses rose from
355 in August 2025 to 591 in December 2026, while the catalogue
itself grew from 992 to 1,221 over the snapshot series, and more
than half of the problems added later were already solved on the
day they entered. So the rise mixes new mathematics, rediscovered
literature, catalogue growth and status bookkeeping. It is not a
clean measure of AI solving power. The community AI contributions
wiki, frozen 30 June 2026, counted 69 distinct problems with a
full AI solution in some section, 18 of them with no significant
human help and no earlier paper, and it explicitly warns against
treating its tables as a leaderboard.

Sources: https://dlgt.io/blog/how-many-erdos-problems-has-ai-solved
(status as of 5 Dec 2026);
https://tecunningham.github.io/ai-discovery-data/math-erdos.html
(snapshots 31 Aug 2025 to 5 Dec 2026);
https://secsig.org/research-library/mathematics/erdos-problems/
(register read 26 Nov 2026);
https://www.erdosproblemaday.com/board?state=open&prize=1
(board as of 28 Dec 2026, pulled from the community database).

## 2. Prizes and prestige

Erdos attached cash prizes as a difficulty signal. Amounts were
not always consistent; the site shows the highest value on record.
The prizes page read 26 November 2026 lists 114 prize problems:
two at $10,000, one at $5,000, ten at $1,000, 32 at $500, 20 at
$250, 31 at $100 and 18 from $10 to $78. Total face value is
$59,733. The other 1,107 problems carry no prize.

Payment is not automatic. The Combinatorics Foundation, which
administers the prizes, requires the prize to be documented in a
publication of Erdos himself and the solution to be confirmed and
accepted by the mathematical community, at minimum publication in
a reputable peer reviewed journal with no earlier published
solution, and it may award all, part or none at its discretion.
No record was found in the November survey of a prize paid for an
AI generated solution. For this lab the honest valuation is:
prestige and a checkable public record first, cash a distant and
discretionary second, $0 expected.

Largest prizes still open on the 28 December board: number 142
at $10,000 (asymptotic formula for the largest cap free, that is
k term arithmetic progression free, subset of {1, ..., N}), number
3 at $5,000 (divergent reciprocal sum forces arbitrarily long
arithmetic progressions; marked open (Lean) after a September
2026 internal OpenAI model proof, so it is not a clean target),
and $1,000 problems including number 20 (sunflower), number 30
(Sidon), number 64 (Erdos-Gyarfas, our existing lane), number 592,
number 687 and number 1191. The other $10,000 problem, number 4
on large prime gaps, was proved in 2014.

## 3. AlphaProof Nexus check

Claim checked: Google DeepMind, "Advancing mathematics research
with AI-driven formal proof search", arXiv 2605.22763 posted
21 May 2026, published in Science volume 394, pages 234 to 239,
8 October 2026, DOI 10.1126/science.aej2213.

- Headline: the full agent autonomously resolved 9 of 353 open
  Erdos problems attempted, at a few hundred dollars of inference
  per problem, and proved 44 of 492 autoformalised OEIS
  conjectures. Proofs are Lean files, so each step is kernel
  checked against the formal statement.
- Precision that matters: the 9 are formal sub-questions from 7
  problem numbers, several in variant form: 12(i), 12(ii), 125
  (variant), 138 (variant), 152, 26 (Tenenbaum variant), 741(i),
  741(ii) and 846. "9 problems solved" overstates it; "9 formal
  statements closed" is the accurate version.
- The two questions open for 56 years are 12(i) and 12(ii), posed
  by Erdos and Sarkozy in 1970.
- Post hoc ablation: the basic agent, a bare LLM plus Lean
  compiler loop, also solved all 9, at higher cost on the hardest
  ones (125 and 138). The full agent was 2 to 5 times cheaper on
  those two and roughly half as cost efficient on the rest.
- Not all fully new or solely theirs: on erdosproblems.com,
  numbers 741 and 846 are credited to DeepMind and an internal
  OpenAI model independently.
- Rate: 9 of 353 is about 2.5 percent of the formalised open
  statements attempted, with a cap of 3,000 episodes per problem.
  Most of the catalogue was not attempted and most attempted
  statements stayed open.

Sources: https://postcutoff.com/e/2026-10-08-alphaproof-nexus-science-paper/
(last verified 22 Nov 2026);
https://halleywiki.com/blog/paper-reading/ai-agent/alphaproof-nexus-formal-proof-search/
(analyses arXiv v2, 8 June 2026, against the Science metadata).

## 4. Recent resolutions, graded by checking

- Oct 2025: GPT-5 "solutions" to 10 problems were literature
  finds, papers that already solved problems listed as open.
  Bloom called the announcement a dramatic misrepresentation.
  Lesson kept in this lab: literature check before any claim.
- Nov 2025: Sawhney, Sellke and others reported published
  solutions to 10 listed open problems, partial results for 10
  more, and an idea that helped settle number 848 with forum
  participants. Mostly search, some new mathematics with humans.
- Jan 2026: number 728, proof with GPT-5.2 Pro, Lean formalised
  by Harmonic's Aristotle, writeup arXiv 2601.07421, 12 to
  27 January 2026 versions. Close to autonomous, after the
  intended statement was clarified. Often called the first
  autonomous AI resolution; related earlier work was found later.
- Jan to Feb 2026: DeepMind Aletheia tried 700 open problems;
  of 200 graded candidate answers, 63 were technically correct
  and 13 meaningfully so (arXiv 2601.22401). A sober base rate.
- 20 May 2026: OpenAI announced a model disproof of number 90,
  the 1946 unit distance conjecture, checked and rewritten by
  nine outside mathematicians. The strongest recent case.
- May to Oct 2026: AlphaProof Nexus, section 3 above.
- Aug 2026: OpenAI said an unreleased model, Astra, solved
  numbers 146, 180 and 183, with human help on manuscripts and
  later Lean certificates. Quanta then counted 565 solved and
  652 open of 1,217.
- Sep 2026: Epoch AI FrontierMath Erdos benchmark, 68 hard
  problems chosen by Bloom, best model solved 2. Also September
  Lean claims on numbers 3 and 138 by an internal OpenAI model,
  still marked open (Lean) in December.
- 6 Oct 2026: Bloom froze labels, totals and comments. The same
  day OpenAI released hundreds of AI written manuscripts with
  claimed proofs for a few dozen Erdos problems, mostly without
  independent review at release.
- Nov to Dec 2026: Lean proofs on the Palomar registry settling
  Formal Conjectures statements, including number 510 (Chowla
  cosine counterexample) and number 60 (copies of C4), then in
  December numbers 757, 436, 643, 1132, 802, 398 (Brocard,
  17 Dec), 174 (24 Dec), 617 and 1020 (25 Dec). Kernel checked
  against formal statements; statement faithfulness and the
  mathematics still need human review, and several are explicitly
  unrefereed. This lab treats them as closed for shortlist
  purposes and as unconfirmed for prestige purposes.

Sources: https://cairn-commons.com/guides/erdos-problems-solved-by-ai
(25 Dec 2026); https://www.effortlessmath.com/blog/how-ai-solved-erdos-problems/
(sources checked 22 Nov 2026).

## 5. Existing lab state, stated exactly

From ~/workspace/great-mysteries-lab/mathematics/, rounds 1 to 5,
27 December 2026. Solved 0, claims 0, $0 throughout.

Erdos-Gyarfas, problem 64: does every finite graph with minimum
degree at least 3 contain a cycle of length a power of 2 (4, 8,
16, 32, ...)? Still open, $1,000 prize, falsifiable by one finite
counterexample graph. Lab annealing over cubic graphs, every
winner recounted by independent exact cycle counters that agree:
best lab graphs have c4 = c8 = 0 with c16 = 24 at n = 64,
c16 = 20 at n = 66 (the lab lowest at any size with c4 = c8 = 0,
improved from 62), c16 = 71 at n = 68 and c16 = 67 at n = 70.
c32 stays in the hundreds of thousands (207,366 at n = 66). A
counterexample needs c16 and c32 both zero. Not close, and the
reports say so. Context from December sources: a 72 vertex graph
avoiding cycles of length 4, 8 and 16 is the published record
shape (Tusar), with Garcia's lower bound of 24 vertices for
avoiding 4 and 8, and a September 2026 SAT result that any
counterexample has at least 24 vertices. Our n = 66, c16 = 20
graph is a search result inside that landscape, not a record
claim and not a theorem.

OEIS A352178: a(22) is the maximum number of power of two sum
pairs in a set of 22 distinct integers. Known lower bound 44 from
the consecutive odd set S = odds from -17 to 25. No 45 found.
Exact local optimality, proved by finite reduction plus exhaustive
enumeration with independent recounts: no improving swap of
k = 1, 2, 3, 4, 5 or 6 elements exists over all integers (best
deltas -1, 0, -1, -1, then gain bounds closing k = 5 and k = 6;
k = 6 enumerated all 82,598,880 six subsets of a 65 element
universe, maximum gain exactly 16, best delta -2). This is local
optimality only. It does not prove a(22) = 44; a better set
differing in 7 or more elements is not ruled out. Next exact
steps recorded in round 5: k = 7 with the same machinery, or
branch and bound aimed at a(22) itself.

## 6. Exact computation run for this catalogue

Problem 647, exact finite check. Code: exact_erdos647.py.
Data: results.json.

Question: tau(n) counts divisors of n. Is there n greater than 24
with max over m less than n of (m + tau(m)) at most n + 2?
Method: exact divisor counts by sieve to N = 5,000,000, prefix
maximum scan, independent trial division cross-check of tau for
all m up to 2,000 and for all 163,738 prefix record values of m.
All agree.

Result: no hit for 25 to 5,000,000. Smallest margin,
M(n) minus (n + 2), is 1, attained at n = 35 where the prefix
maximum is 38 at m = 30, tau(30) = 8. Runtime about 99 seconds.

Scope limit, plainly: December 2026 reports describe searches of
number 647 to 10^12 and beyond, so this run is a calibration and
a reusable exact checker, not new mathematics, not a bound
improvement and not a resolution. Its value to the lab is that
the shortlist rank 2 dent below starts from verified local code.

## 7. Shortlist: next 20 checkable problems, ranked

Ranking rule: a $0 dent must be possible on local compute with
exact checking (finite counterexample search, exact small case
enumeration, witness search, or a bound extension with a
certificate), the problem must still be open on the 28 December
2026 board with no closed or proved overlay, and lab skills
(graph annealing, exact enumeration, independent checkers) must
transfer. "Falsifier" is the finite object that would settle or
refute the stated direction; for verifiable problems the witness
settles it positively and a failed search settles nothing.
Recheck status and literature immediately before starting any
row; December moved fast.

| Rank | Problem | Statement gist | $0 dent | Falsifier or witness |
|---:|---|---|---|---|
| 1 | 64, $1,000, falsifiable | Min degree at least 3 forces a cycle of length 4, 8, 16, 32, ... | Continue from lab n = 66, c16 = 20 winner; bridge and block seeds, larger budgets, exact recounts | One min degree 3 graph with no power of 2 cycle, checked exactly |
| 2 | 647, 25 pounds, verifiable | Exists n over 24 with max_{m<n} (m + tau(m)) at most n + 2 | Exact checker built here; profile near misses and prime form families, sieve in C past 5,000,000 | One such n with its full prefix maximum certificate |
| 3 | 167, falsifiable, Tuza | At most k edge disjoint triangles implies triangle free after deleting at most 2k edges | Exact search on small graphs for ratio over 2, SAT or ILP with certificates | One graph needing more than 2k deletions, verified by exact optimisation |
| 4 | 19, $500, decidable | Edge disjoint union of n copies of K_n has chromatic number n | Exact colouring search for small n, symmetry breaking, certificate of lower bound | One such graph with chromatic number over n, plus colouring impossibility proof |
| 5 | 128, $250, falsifiable | Every induced subgraph on at least n/2 vertices over n^2/50 edges forces a triangle | Anneal triangle free graphs maximising the minimum half set density, exact recount | One triangle free graph meeting the density condition on every half set |
| 6 | 23, falsifiable | Triangle free graph on 5n vertices made bipartite by deleting at most n^2 edges | Exact small n maxima of bipartite deletion cost, blow up constructions | One triangle free graph needing over n^2 deletions, exact min cut certificate |
| 7 | 7, $25, verifiable | Covering system with all moduli odd and over 1, distinct | SAT and density bound reproduction, then push lcm exclusion with certificates; note a Nov 2026 Lean bound over 1.5 billion exists | One explicit odd covering system, checked residue by residue |
| 8 | 149, falsifiable | Strong chromatic index sq(G) at most 5/4 Delta^2 | Exact strong colouring on small max degree graphs, search for ratio over 5/4 | One graph with sq(G) over 5/4 Delta^2, exact colouring lower bound |
| 9 | 583, falsifiable | Connected graph on n vertices partitions into at most ceil(n/2) edge disjoint paths | Exact path partition numbers for small graphs, hunt for exceptions | One connected graph needing more paths, exact partition search |
| 10 | 628, falsifiable, Tihany | Chromatic number k, no K_k, a + b = k + 1, a, b at least 2, forces disjoint subgraphs of chromatic number at least a and at least b | Small k exact search over K_k free k chromatic graphs | One counterexample graph with exact chromatic numbers of all relevant subgraphs |
| 11 | 982, falsifiable | Convex n gon has a vertex with at least floor(n/2) distinct distances | Numeric optimisation over convex point sets minimising the maximum distinct distance count, exact rational candidates | One convex set where every vertex sees fewer, distances checked exactly |
| 12 | 1082, falsifiable | n points, no three on a line, determine at least floor(n/2) distinct distances | Search integer lattice and structured sets minimising distinct distances, exact count | One point set under the bound, exact distance multiset |
| 13 | 835, verifiable | Some k over 2: k subsets of {1, ..., 2k} coloured in k + 1 colours so every (k + 1) set sees all colours | SAT search for small k with symmetry breaking, certificate either way for that k | One explicit colouring for some k, checked over all (k + 1) sets |
| 14 | 743, falsifiable, tree packing | Trees T_2 to T_n, T_k on k vertices, pack edge disjointly into K_n | Exact packing search for small n and hard tree families | One tree family that does not pack, exact search certificate |
| 15 | 699, falsifiable | For 1 at most i under j at most n/2, some prime p at least i divides both binomial(n, i) and binomial(n, j) | Exact scan over n to large bounds, factorisation certificates for near misses | One triple (n, i, j) with no such prime, gcd factored exactly |
| 16 | 677, falsifiable | M(n, k) = lcm(n + 1, ..., n + k) never repeats for larger m at fixed k | Exact lcm comparison scan, prime power interval analysis | One equality M(m, k) = M(n, k) with m over n + k, integers printed |
| 17 | 287, falsifiable | Distinct unit fractions summing to 1 have a gap of at least 3 between consecutive denominators | Exact enumeration of Egyptian expansions with bounded denominators, gap statistics | One expansion of 1 with all gaps at most 2, exact rational sum |
| 18 | 307, verifiable | Finite prime sets P, Q with (sum 1/p)(sum 1/q) = 1 | Exact rational subset search over small primes, denominator obstruction analysis | Two explicit prime sets, product checked in exact rationals |
| 19 | 470, $10, verifiable | Exists an odd weird number: abundant, no subset of proper divisors sums to it | Sieve odd abundant candidates, exact subset sum per candidate | One odd weird number with divisor list and subset sum certificate |
| 20 | 114, $250, falsifiable | Monic polynomial degree n, length of {z : abs(p(z)) = 1} maximised by z^n minus 1 | Numeric optimisation for small n against the z^n minus 1 length, then exact candidate families | One monic polynomial beating it, length computed with certified quadrature |

Excluded on purpose: numbers 3 and 138 (open (Lean) claims),
398, 617, 1020, 375 (December closed or proved overlays), 364
(announced proof, unrefereed), 142 and 20 and 30 (prize prestige
high, no $0 exact dent), 1135 Collatz (no dent), 90, 728, 12,
125, 152, 26, 741, 846 (already resolved above).

## 8. Recommendation

One lane, in order: keep number 64 as the flagship because the
lab already holds verified graphs and checkers; run number 647
and number 167 as the two cheap exact side lanes because both
have finite certificates and reusable code; literature and status
recheck before any row is touched, given the October 2025 and
December 2026 lessons. Expected value stated honestly: solved 0
so far, prize $0 expected, the return is a checkable public
record if Haseem later approves declaring it.

## Files

- REPORT.md: this catalogue.
- exact_erdos647.py: exact sieve, prefix scan, trial division
  cross-check for problem 647.
- results.json: machine readable result of that run.

## AI declaration

Directed by Muhammad Haseem Ajaz. AI assistance from Muse
(Meta AI) was used for search, synthesis, code and computation.
Counts are dated and sourced above because the register no
longer publishes totals and December statuses moved weekly.
We claim only: the catalogue counts as sourced, the lab state as
recorded in its own reports, and the exact finite check in
section 6. Nothing solved, no claim made, $0 spent, $0 earned.
