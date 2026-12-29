# Hilbert's 23 Problems: catalogue and one exact finite check

Great Mysteries Lab lane. Owner: Haseem Ajaz. Date of this report: 29 December 2026.
AI help is declared: this report and its code were drafted with AI assistance.
Money spent: 0 dollars. Solved by this lab: 0. Claims made by this lab: 0.
No posting, submission, outreach, or spend was done for this report.

## Short verdict

David Hilbert published 23 problems in 1900. He presented ten of them
(1, 2, 6, 7, 8, 13, 16, 19, 21, 22) at the Paris International Congress of
Mathematicians on 8 August 1900, and the complete list of 23 was published
later, with an English translation in 1902. A withdrawn 24th problem on proof
simplicity was found in his notes by Ruediger Thiele in 2000 and is not counted
in the 23.

There is no single agreed scorecard, because several entries admit more than
one reading. The count below uses one stated convention so that the buckets
sum to 23. Each whole-numbered problem gets one primary bucket, even when a
subpart would fall in another bucket. Subpart detail is in the table notes.

| Bucket | Count | Problems |
| --- | ---: | --- |
| Solved by consensus | 10 | 3, 7, 10, 11, 14, 15, 17, 18, 19, 21 |
| Partially solved or interpretation dependent | 6 | 1, 2, 5, 6, 8, 13 |
| Open | 5 | 9, 12, 16, 20, 22 |
| Too vague to call solved or unsolved | 2 | 4, 23 |
| Total | 23 | 1 to 23 |

Counting warning: other tallies differ, and the difference is mostly labelling,
not new mathematics. For example, problem 6(a) on probability is resolved
while 6(b) is interpretation dependent, and problem 8 mixes a November 2026
Riemann hypothesis claim with the still open Goldbach and twin prime
conjectures. Some sources also call 15, 18, 20, 21, or 22 largely or classically
settled under a narrower reading. This report follows the consensus list in
the Wikipedia table as crawled on 27 December 2026, checked against a
26 November 2026 status review, and flags the disputed readings in the table.

## Catalogue

| No. | Problem in brief | Primary bucket | Key result and what remains |
| ---: | --- | --- | --- |
| 1 | Continuum hypothesis: no cardinal strictly between the integers and the reals | Partial / interpretation | Goedel (1940) and Cohen (1963): independent of Zermelo-Fraenkel set theory with or without choice, if that theory is consistent. No consensus that independence closes Hilbert's question. |
| 2 | Consistency of the axioms of arithmetic | Partial / interpretation | Goedel (1931): arithmetic cannot prove its own consistency from inside. Gentzen (1936): consistency follows from well-foundedness of ordinal epsilon-zero. Whether that meets Hilbert's finitary demand is disputed. |
| 3 | Scissor congruence of equal-volume polyhedra | Solved | Dehn (1900): no. Equal volume does not imply dissection into matching polyhedral pieces. |
| 4 | Geometries where straight lines are shortest paths | Too vague | Precise versions have partial results, for example Pogorelov on flat metrics. The statement as a whole has no agreed solved or unsolved verdict. |
| 5 | Continuous groups without assumed differentiability | Partial / interpretation | Gleason, Montgomery, Zippin, Yamabe (early 1950s): yes for a topological group that is also a manifold. The related Hilbert-Smith conjecture for group actions remains open. |
| 6 | Axiomatise physics, starting with probability and mechanics | Partial / interpretation | 6(a) Kolmogorov axioms (1933) resolved probability. 6(b) limits from atomistic mechanics to continua: a March 2025 paper by Deng, Hani, and Ma claims a classical derivation and was in peer review in the sources checked. A full axiomatisation of physics is not settled. |
| 7 | Transcendence of a to the power b for algebraic a not 0 or 1 and irrational algebraic b | Solved | Gelfond and Schneider (1934): yes, transcendental. Example: 2 to the power square root of 2. |
| 8 | Prime numbers: Riemann hypothesis, Goldbach, twin primes, prime ideals | Partial / interpretation, with open parts | See the prize section. A Lean formalisation claiming the Riemann hypothesis and Dirichlet L-function generalisation was posted by Levent Alpöge on 20 November 2026, with a Lean community statement of confidence reported on 21 November 2026. Goldbach and twin primes remain open. The Dedekind zeta reading depends on how much is demanded. |
| 9 | Most general reciprocity law in any number field | Open | Artin reciprocity (1927) settles the abelian case. Non-abelian class field theory, often read through the Langlands programme, remains largely conjectural. |
| 10 | Algorithm to decide solvability of a Diophantine equation in integers | Solved | No such algorithm. Davis, Putnam, and Robinson (1961) plus Matiyasevich (1970), the MRDP theorem: Diophantine sets are exactly the recursively enumerable sets. Variants over the rationals are a separate question. |
| 11 | Quadratic forms over number fields | Solved | Hasse (1924), later Witt (1937): local-global classification and solvability over number fields. Finer integral questions can still be studied, but the problem as catalogued is resolved. |
| 12 | Extend Kronecker-Weber to abelian extensions of any number field | Open | Cases are known, including complex multiplication for CM fields and Brumer-Stark unit work by Dasgupta and Kakde for totally real fields. No general explicit construction is accepted. |
| 13 | Solve the general septic using functions of two variables | Partial / interpretation | Kolmogorov and Arnold (1957): continuous functions of many variables decompose into two-variable continuous functions, so the continuous reading fails as an impossibility claim. The algebraic-function reading remains unresolved. |
| 14 | Finiteness of certain invariant rings | Solved | Nagata (1958 to 1959): no in general, by counterexample. Zariski had proved yes in low cases, and later work made the bounds sharp. |
| 15 | Rigorous foundation of Schubert enumerative calculus | Solved | Modern intersection theory and Chow ring presentations are treated by experts in the sources checked as settling it, with work running to about 2020. Some reviews still label it interpretation dependent. |
| 16 | Topology of real algebraic curves and limit cycles of planar polynomial vector fields | Open | Oval arrangements are classified up to degree 7 and open at degree 8. Each planar polynomial system has finitely many limit cycles (Ilyashenko 1991, Ecalle 1992), but no effective uniform bound H(n) is known, even the finiteness of H(2) in the uniform sense is not settled in the sources checked. |
| 17 | Nonnegative forms as sums of squares | Solved | Artin (1927): yes, a nonnegative rational function is a quotient of sums of squares, with later bounds on the number of terms. |
| 18 | Space groups, anisohedral tilings, densest sphere packing | Solved | Bieberbach (1910) on space groups, Reinhardt (1928) on anisohedral tiles, Hales (1998) on equal sphere packing, later machine checked. A tetrahedron packing reading is narrower and is flagged by some reviews as not the same claim. |
| 19 | Are variational solutions necessarily analytic | Solved | De Giorgi (1957) and Nash independently: yes for regular problems. |
| 20 | General boundary value problems | Open | Twentieth century elliptic theory solved many cases. The general statement in the catalogue source remains unresolved, while some summaries call it largely resolved. |
| 21 | Linear differential equations with prescribed monodromy | Solved | Plemelj (1908): yes for regular singularities. Bolibrukh (1989): no in general for the stricter Fuchsian system formulation. Both readings now have answers. |
| 22 | Uniformisation by automorphic functions | Open | Uniformisation for Riemann surfaces is classical (Poincare, Koebe). The broader analytic relations statement remains unresolved in the catalogue source. |
| 23 | Further development of the calculus of variations | Too vague | Hilbert set this as a general call to develop a field. Much was done, but there is no definite statement to mark solved. |

## Prize and prestige

Hilbert attached no prize fund to the list. In the sources checked, the reward
was prestige: the admiration of Hilbert and of mathematicians generally, and
in some cases major honours followed, for example Paul Cohen received the
Fields Medal in 1966 for work on problem 1.

The one direct money overlap is problem 8(a). The Riemann hypothesis is also
one of the seven Clay Mathematics Institute Millennium Prize Problems announced
on 24 May 2000, each with a 1,000,000 dollar prize. Goldbach and twin primes
are not Clay Millennium problems, and no Hilbert-list prize for them was found
in the sources checked.

Status of that prize as of December 2026, stated carefully:

1. On 20 November 2026, Levent Alpöge posted a Lean formalisation claiming a
   proof of the Riemann hypothesis in a Dirichlet L-function generalisation.
2. Sources checked report a Lean and Mathlib community certification or
   statement of full confidence on 21 November 2026. A Lean check shows a
   formal statement follows from the proof assistant axioms. It does not by
   itself show the formal statement captures the intended problem, and the
   catalogue source notes no natural-language proof paper had appeared.
3. Clay still listed the problem as Active in checks dated 23 November 2026,
   and a Clay statement dated 4 December 2026 was reported as calling the
   announcement historically significant without awarding the prize.
4. Clay rules adopted 26 September 2018 require, before consideration:
   publication in a qualifying refereed outlet, at least two years after that
   publication, and general acceptance, followed by Clay review. Clay does
   not accept direct submissions.

So the honest December 2026 line is: a formally checked claim exists and is
being taken seriously, the prize has not been awarded, and problem 8 as a
whole is not closed because Goldbach and twin primes remain open. This lab
makes no claim to have verified the Lean proof.

## One exact computation done here: Hilbert 8(b) in a finite range

Files in this folder:

- `check_hilbert8_primes.py` : the computation, standard library only.
- `results.json` : its output, written by running the script.

Method: sieve of Eratosthenes to LIMIT = 20000, then three exact cross-checks.
First, sieve primality is compared with independent trial division for every
integer from 0 to 20000. Second, for every even n from 4 to 20000, all
unordered prime pairs p + q = n with p at most q are counted, and the first
witness pair is rechecked by trial division and by p + q = n. Third, every
twin prime pair is rechecked by trial division and by q - p = 2. All
arithmetic is exact integer arithmetic. No floating point result is used in
any verdict.

Results, valid only inside the stated range:

| Quantity | Value |
| --- | ---: |
| Even n checked for Goldbach, 4 to 20000 | 9999 |
| Goldbach failures in range | 0 |
| Total unordered Goldbach representations counted | 1437831 |
| Minimum representations for one even n | 1, at n = 4, 6, 8, 12 only in range |
| Maximum representations for one even n | 571, at n = 18480 |
| pi(20000), primes at or below 20000 | 2262 |
| Largest prime at or below 20000 | 19997 |
| Twin prime pairs with upper member at or below 20000 | 342 |
| Largest twin pair in range | 19991 and 19993 |

Example first witnesses: 100 = 3 + 97, 1000 = 3 + 997, 20000 = 3 + 19997.

No claim beyond the range: this does not prove Goldbach, does not prove
infinitely many twin primes, and says nothing about zeta zeros. Finite checks
of this kind are already known far beyond 20000, so the value here is a
reproducible, exactly checked baseline for the lab, not a new record and not
a dent in the proof problem. Cost: 0 dollars.

## Checkable dents at 0 dollars, ranked

Ranked by checkability per unit of effort for a small lab, not by fame. A dent
means a small artefact a sceptic can verify without trusting the author. It
does not mean progress toward a full solution unless stated.

1. Finite certificates with exact rechecking (problem 8(b), done above).
   Extend only with a new method, a new statistic, or a much larger verified
   range with an independent second implementation. Re-running known ranges
   is practice, not a dent.
2. Bounded Diophantine witness certificates (problem 10 variants). For a
   named equation family, publish either an exact integer witness or an exact
   proof of no witness inside a stated box, with the search code. This
   illustrates the semi-decidable side of MRDP honestly: a witness settles
   yes, an empty box settles nothing in general. Watch the rational-numbers
   variant, where a 2026 manuscript was mentioned in one review and was not
   verified here.
3. Precise-reading formalisations of the vague entries (problems 4, 6, 20,
   22, 23). Write two or three exact modern statements for each, prove or
   cite which are settled, and show where readings separate. Checkable as
   definitions plus cited theorems, and it stops false solved counts.
4. Explicit small-field class field data (problem 12). For one small totally
   real field, compute the predicted units or class field data and verify the
   defining relations exactly in algebraic number arithmetic. Specialist
   work, but a single verified example is a real artefact.
5. Reciprocity examples (problem 9). Verify an Artin reciprocity instance
   end to end for a named extension, then state exactly which non-abelian
   step has no analogue. Teaching-grade dent, not new theory.
6. Degree 8 oval configurations (problem 16(a)). A new realisable
   configuration needs an explicit polynomial plus rigorous topology
   verification. Genuinely open territory, high difficulty, low success odds.
7. Limit cycle lower bounds (problem 16(b)). An explicit polynomial system
   beating a known lower bound H(n), with rigorous enclosure of each cycle,
   would be a real dent. This is research level and should not be promised.

Not recommended as lab dents: claimed proofs of Goldbach, twin primes, or the
Riemann hypothesis by elementary means, and any use of the November 2026 Lean
claim as if the lab had checked it. Both fail the checkability test at lab
scale.

## Falsifier and next criterion

What would change this report:

1. Bucket counts change only on accepted evidence, not announcements. For
   problem 8(a), that means a qualifying refereed publication of the Riemann
   hypothesis proof, survival of scrutiny, and general acceptance, with the
   Clay two-year clock as the public marker. Even then, problem 8 stays
   partial while Goldbach and twin primes are open.
2. Goldbach is falsified by one even n above 2 with a complete, exactly
   checked list showing no prime pair sums to n. Twin primes and the
   Riemann hypothesis have no finite falsifier of that simple kind in
   general, which is why finite success above proves nothing beyond range.
3. Problems 9, 12, and 16 move only on peer-accepted theorems for the general
   statement, or on a verified new configuration or bound for a stated
   subcase of 16. Problems 4 and 23 never move as stated; only a named
   precise reading of them can be solved.

Next criterion for this lane: do dent 2 or dent 3 next, one artefact, exact
checks, 0 dollars, and stop and report if the artefact cannot be verified by
re-running code or by a cited theorem. No escalation to a solved claim without
outside acceptance evidence of the kind in item 1.

## Sources

Accessed 29 December 2026. Dates below are the dates shown by the sources.

1. Hilbert's problems, Wikipedia. Page crawled 27 December 2026. Consensus
   list, table of statuses, 1900 presentation, withdrawn 24th problem, and
   the November 2026 Lean claim note.
   https://en.wikipedia.org/wiki/Hilbert%27s_problems
2. Hilbert's 23 problems, 126 years on, SecSIG. Statuses as read
   26 November 2026. No single scorecard warning, interpretation labels,
   2025 problem 6 preprint, November 2026 Riemann claim.
   https://secsig.org/research-library/mathematics/hilberts-problems/
3. Hilbert's 23 Problems: Which Are Solved in 2026, Effortless Math. Checked
   November 2026. Independent status table used as a cross-check.
   https://www.effortlessmath.com/blog/hilberts-23-problems/
4. Hilbert's Problems, Wolfram MathWorld. Updated about 6 days before access.
   Ten problems presented in Paris, interpretation dependence, November 2026
   Lean proof note.
   https://mathworld.wolfram.com/HilbertsProblems.html
5. Hilbert's eighth problem, Wikipedia. Three-part structure of problem 8 and
   the 20 November 2026 announcement.
   https://en.wikipedia.org/wiki/Hilbert%27s_eighth_problem
6. Hilbert's tenth problem, Wikipedia. MRDP theorem, Matiyasevich 1970,
   Davis, Putnam, and Robinson.
   https://en.wikipedia.org/wiki/Hilbert%27s_tenth_problem
7. Riemann Hypothesis Prize, Effortless Math. Rules and status checked
   23 November 2026. Clay listing Active, qualifying publication plus two
   years plus general acceptance.
   https://www.effortlessmath.com/blog/riemann-hypothesis-prize/
8. Clay Mathematics Institute: Why the Riemann Prize Must Wait, LTC Online.
   Clay statement dated 4 December 2026, 2018 rules, no award yet.
   https://ltcconline.net/clay-mathematics-institute-riemann-prize-rules/
