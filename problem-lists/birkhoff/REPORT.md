# Birkhoff problems: lattice theory and universal algebra

AI declared. Local only. Public lane, $0 spent, no posting, submission, entry, signup, or outreach.
Solved by this lane: 0. Claims made: 0. Date checked live: 29 Dec 2026.

## 1. What the list actually is

There is no single fixed Birkhoff list with a prize attached. It is a growing list inside
Garrett Birkhoff, Lattice Theory, American Mathematical Society Colloquium Publications.

| Edition | Year | Unsolved problems stated | Source note |
|---|---|---:|---|
| First | 1940 | 17 | MacTutor review extract: a list of seventeen unsolved problems at the end |
| Second, revised | 1948 | 111 | Birkhoff preface: of the 17 in the first edition, 8 had been essentially solved; 111 unsolved problems in the second edition |
| Third | 1967 | 166 | Publisher and Google Books description: a list of 166 unsolved problems, many still open |

So the 1940s list asked about here is best read as 17 problems in 1940, replaced by 111 in
1948. The often quoted 166 belongs to 1967, not to the 1940s. This run did not retrieve the
full item by item text of the 111 or the 166, so the catalogue below is by landmark problem
and theme, with status. It is not a claim of exhaustive item coverage.

Prizes: no prize, reward, or bounty attached to the Birkhoff list, or to the finite lattice
representation problem, was found in the searches run on 29 Dec 2026. Treat prize value as
$0 unless a primary source is produced later.

## 2. Catalogue of landmark problems and descendants

| Problem | Origin | Status on 29 Dec 2026 | Notes |
|---|---|---|---|
| Word problem for free lattices | Birkhoff era, 1940 list period | Solved | Whitman, Free lattices, Annals of Mathematics 42 (1941), 325 to 330, gave an explicit free lattice construction and decision condition |
| Birkhoff representation of finite distributive lattices | Birkhoff 1937, in the book from 1940 | Solved theorem | A finite distributive lattice is the lattice of down sets of its join irreducibles. Checked exactly below for n up to 5 |
| Congruence lattice of an algebra is algebraic | Birkhoff and Frink, 1948 | Solved theorem | Con A is complete and every element is a join of compact elements |
| Every algebraic lattice is Con A for some algebra | Birkhoff and Frink problem | Solved | Gratzer and Schmidt, 1963. The algebra may be infinite |
| Every finite distributive lattice is Con L for a finite lattice L | Dilworth, about 1940, as an exercise in Birkhoff 1948 | Solved | First published proof Gratzer and Schmidt, 1962. Funayama and Nakayama, 1942: Con of any lattice is distributive, so distributivity is necessary |
| Dilworth congruence lattice problem: is every distributive algebraic lattice Con L for some lattice L | Dilworth, 1940s | Solved, negative | Wehrung, 2007, counterexample with aleph omega plus 1 compact elements. Ruzicka, 2008, improved the bound to aleph 2 compact elements. True at or below aleph 1 compact elements |
| Word problem for free modular lattices | Birkhoff, 1950 congress: estimated one of the two most difficult unsolved problems in lattice theory | Solved, negative | Freese, 1980: unsolvable on 5 or more generators. Herrmann later settled 4 generators, also unsolvable. Dedekind, 1900: 3 generators give a finite lattice |
| Finite lattice representation problem: is every finite lattice Con A for some finite algebra A | Universal algebra descendant of the congruence questions above | Open, with a 2026 claim not yet verified here | Palfy and Pudlak, 1980: equivalent to being an interval in the subgroup lattice of a finite group. DeMeo, 2012: all lattices with at most 7 elements representable except possibly one. Wolfram MathWorld, updated about a day before this check, reports OpenAI 2026 announcements of a nonrepresentable finite lattice and undecidability, with the central argument left unresolved in a 2026 review and the claims outside the formal check. That is an announcement, not a verified solution in this lane. One low authority source also reports the 7 element exception resolved in 2026; not verified here |
| Automorphism realisation size bound f(N) | Unsolved problem in Birkhoff 1948, exercise 10.4 form: smallest algebra whose automorphism group is a given group with N elements | Partial, status not verified in this run | Frucht, 1938 and 1948, is cited by Birkhoff. Do not quote a current bound without a fresh primary check |
| Enumeration of lattices by size | Computational descendant | Partial, computational | OEIS A006966 unlabeled lattices: n = 0, 1, 2, ... gives 1, 1, 1, 1, 2, 5, 15, 53, 222, 1078, 5994, 37622, and further terms are listed. Modular lattices OEIS A006981 and distributive lattices have their own sequences. No closed form is claimed |
| Remaining 111 and 166 list items | 1948 and 1967 | Mixed, many open per publisher description | Item by item audit needs the book text. That is a library task, not a $0 web task done here |

## 3. Exact finite checks run

Code: check.py. Output: results.json. Method: for n = 1 to 5, enumerate all
3^(n choose 2) pair states (less, greater, incomparable), keep transitive orders, keep
orders where every pair has a unique meet and join, then canonicalise under all n!
permutations for unlabeled counts. Named lattices and congruence lattices are computed
directly from their order relations and set partitions. All checks are exact and finite.
None of them proves or disproves any open problem.

### Enumeration, n = 1 to 5

| n | Pair states | Labeled lattices | Unlabeled | Distributive | Modular | Modular not distributive | Nonmodular | Complemented |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 1 |
| 2 | 3 | 2 | 1 | 1 | 1 | 0 | 0 | 1 |
| 3 | 27 | 6 | 1 | 1 | 1 | 0 | 0 | 0 |
| 4 | 729 | 36 | 2 | 2 | 2 | 0 | 0 | 1 |
| 5 | 59049 | 380 | 5 | 3 | 4 | 1 | 1 | 2 |

Unlabeled counts 1, 1, 1, 2, 5 match OEIS A006966 at n = 1 to 5. Distributive counts
1, 1, 1, 2, 3 and modular counts 1, 1, 1, 2, 4 match the sequences quoted in the sources
below. At n = 5 the two nondistributive lattices are exactly the diamond M3, which is
modular, and the pentagon N5, which is the only nonmodular one. That is the finite shadow
of the Dedekind and Birkhoff forbidden sublattice criteria.

### Named lattices, identity violations over all ordered triples

| Lattice | Elements | Distributive violations | Modular violations | Complemented | Congruences |
|---|---:|---:|---:|---|---:|
| Chain of 5 | 5 | 0 | 0 | No | 16 |
| Boolean B2 | 4 | 0 | 0 | Yes | 4 |
| Boolean B3 | 8 | 0 | 0 | Yes | 8 |
| M3 diamond | 5 | 6 | 0 | Yes | 2, so M3 is simple |
| N5 pentagon | 5 | 2 | 1 | Yes | 5 |
| Divisor lattice of 60 | 12 | 0 | 0 | No | Not computed, size guard |
| Partition lattice Pi4 | 15 | 522 | 12 | Yes | Not computed, size guard |

### Birkhoff representation check

For every labeled distributive lattice with n up to 5 (1, 2, 6, 36, 240 of them at
n = 1 to 5), the map sending x to the set of join irreducibles below x was a bijection
onto the down sets of the join irreducible poset. Failures: 0 at every n.

### Congruence lattice check

For every unlabeled lattice with n up to 5, all congruences were enumerated from set
partitions, and Con L was tested for distributivity over all ordered triples of
congruences. Maximum distributive violations in Con L: 0 at every n. Congruence counts
at n = 5, over the 5 unlabeled lattices, were 2, 5, 8, 8, 16. This is consistent with
Funayama and Nakayama 1942 and is not a proof of it.

## 4. Checkable dents, ranked, all $0 and local

1. Independent n = 6 and n = 7 enumeration. Reproduce unlabeled 15 and 53, distributive
   5 and 8, modular 8 and 16, by a second method, for example canonical augmentation
   instead of pair states. Calibration value high, novelty low, fully checkable.
2. Small subgroup interval catalogue. Enumerate subgroups and subgroup lattice intervals
   for small finite groups, list which lattices of size up to 7 occur as intervals.
   Directly touches the Palfy and Pudlak form of the finite lattice representation
   problem. Any interval found is a certificate anyone can recheck.
3. Congruence certificates for small distributive lattices. For each distributive lattice
   up to size 8, exhibit a finite lattice L with Con L isomorphic to it, as an explicit
   table. Finite case of Dilworth, made machine checkable.
4. Minimal identity separators. Search small lattices for the smallest lattice separating
   named identities, modular against distributive first, then Arguesian type identities.
   Output is a table plus a violation triple.
5. Whitman condition implementation. Implement the free lattice word problem decision
   test and verify it against brute force term evaluation in all lattices up to size 5.
6. Audit the 2026 finite lattice representation claim at statement level only. Read the
   formal statement and the review, record exactly which parts are machine checked and
   which are not. No submission, no contact, no claim.

## 5. Falsifier

This report is wrong, and must be corrected, if any of these is shown: a primary source
attaches a prize to the Birkhoff list; the 17, 111, or 166 counts are misstated for their
editions; an independent rerun of check.py gives different counts; a lattice with n up to 5
has a nondistributive congruence lattice; or the 2026 finite lattice representation claim
passes specialist peer review, in which case its status changes from open with an
unverified claim to solved negative, and the catalogue row must be rewritten.

## 6. Next criterion

Proceed to dent 1 or 2 only if the output is a certificate a third party can recheck from
the files alone, with exact counts and a stated search bound. Stop and report instead if
the next step needs the physical book text, a paid source, an account, or any contact with
a person or platform. Novelty must be checked against OEIS and the literature before any
word stronger than calibration or catalogue is used, and public wording needs exact text
approval first.

## 7. Accounting

Money spent: $0. Money earned: $0. Solved: 0. Claims: 0. Submissions, postings, entries,
signups, outreach: none. Files: REPORT.md, check.py, results.json in this folder.
AI use declared in this report and in results.json.

## 8. Sources checked live on 29 Dec 2026

- MacTutor, Birkhoff books, 17 problems in 1940 and 111 replacing them in 1948:
  https://mathshistory.st-andrews.ac.uk/Extras/Birkhoff_books/
- Birkhoff, Lattice Theory revised edition 1948, full text, preface counts 17, 8 solved, 111:
  https://archive.org/stream/in.ernet.dli.2015.166886/2015.166886.Lattice-Theory-Revised-Edition_djvu.txt
- Google Books, Lattice Theory, 1940, 1948, 1967 editions and 166 problems:
  https://books.google.com/books/about/Lattice_Theory.html?id=0Y8d-MdtVwkC
- Bulletin of the AMS, January 1973, review of the 1967 third edition:
  https://www.projecteuclid.org/journals/bulletin-of-the-american-mathematical-society/volume-79/issue-1/Book-Reviews/bams/1183534284.pdf
- Congruence lattice problem, Dilworth, Wehrung 2007, Ruzicka 2008:
  https://en.wikipedia.org/wiki/Congruence_lattice_problem
- Wehrung, A solution to Dilworth congruence lattice problem, Advances in Mathematics 2007:
  https://hal.science/hal-00016422v5/document
- Wolfram MathWorld, Finite Lattice Representation Problem, including the 2026 claim status:
  http://mathworld.wolfram.com/FiniteLatticeRepresentationProblem.html
- Freese, Directions in lattice theory, free modular lattice word problem:
  https://math.hawaii.edu/~ralph/Preprints/jonsson.pdf
- OEIS A006966, number of lattices on n unlabeled nodes:
  https://oeis.org/A006966
- Unlabeled lattices on at most 15 nodes, counts and cover relation files:
  https://profiles.shsu.edu/mem037/Lattices.html
