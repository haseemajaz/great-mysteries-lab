# Notebooks and living trackers

Great Mysteries Lab, Haseem Ajaz. Public, $0, solved 0, claims 0. AI declared.
No posting, submission, outreach or spend in this lane. Verified by web search
29 Dec 2026. Dates below are source dates, not access dates.

## Catalogue

| Tracker | Field | Scale / count | Update cadence | Access $0? | Source, date, URL |
|---|---|---|---|---|---|
| Kourovka Notebook | Group theory | 21st edition 2026, 150 new problems, more than 500 authors over its life, archive of solved problems from earlier issues; 20th edition had 126 new problems | Every 2 to 4 years since 1965, plus frequent arXiv updates between editions: v38 3 Nov 2025, v45 3 Jul 2026, v46 1 Sep 2026, latest seen v50 2 Nov 2026 | Yes, arXiv free | Khukhro and Mazurov, arXiv:1401.0300, https://arxiv.org/abs/1401.0300v46 and full text https://arxiv.org/html/1401.0300v48 |
| Sverdlovsk Notebook | Semigroup theory | Count not verified in a current edition; problems numbered at least to 3.81 in citations | Wikipedia says first published 1965, updated every 2 to 4 years, but its own references stop at 1969, 1979 and 1989; no current edition found in search, so living status is unverified | Partly: citations and papers free, notebook itself not found free in English | https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_mathematics ; Shevrin and Sapir problem 3.81b solution paper 2023, https://www.mathnet.ru/php/archive.phtml?wshow=paper&jrnid=faa&paperid=4099&option_lang=eng |
| Dniester Notebook | Algebra, rings and modules, associative and nonassociative | Several hundred problems; 326 in the 3rd edition, more than one third solved by the 4th; 4th edition in three parts | 1969, 1976, 1983, 4th and last Russian edition 1993; English translation of the 1993 edition exists, a planned 5th bilingual edition had not appeared in sources found; not living as a tracker | English translation readable free at the mirrors found, quality and rights status not checked | Translators introduction, 4th edition 1993, https://docslib.org/download/12439610/dniester-notebook-unsolved-problems-in-the-theory-of-rings-and-modules and https://www.yumpu.com/en/document/view/15887313/dniester-notebook-unsolved-problems-in-the-theory-of-rings- |
| Erlagol Notebook | Algebra and model theory | Count not verified | Cited edition is a Russian PDF, Novosibirsk State University, 2018; no later edition or cadence found; treat as dormant until a newer source appears | Russian PDF cited as free, direct link not verified in search, English access not found | Cited in https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_mathematics |
| ProofAtlas Top 100 / Top 500 | All mathematics, computation, mathematical physics | Top 100 most famous, and a Top 500 ranked list; status notes covered 176 of 500 in a Nov 2026 summary, so most entries have no fresh status review | Living website; third update 23 Dec 2026 seen on rank 1 and rank 2 entries, other status reviews dated Sep to Nov 2026 | Yes, free website | https://www.proofatlas.ai/open-problems/famous/ and https://www.proofatlas.ai/open-problems/ ; method summary 25 Nov 2026, https://simpleprog.com/news/top-open-problems-in-mathematics-ranked-by-llm-assessed-importance-07582c48 |
| Wikipedia, List of unsolved problems in mathematics | All mathematics | Composite list, hundreds of entries plus a table of notable lists, for example Erdos problems at least 1221 with 570 unsolved as of 2026 in the version crawled 2 days before search | Continuously edited, dynamic list, completeness not guaranteed by its own disclaimer | Yes, free | https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_mathematics |
| OEIS conjectures, no single tracker | Integer sequences, all fields that produce sequences | No official conjectures tracker found; conjectures live inside entry comments, keyword hard marks sequences that cannot reasonably be extended, keyword bref marks very short sequences often conjectured complete; outside projects mine it, for example procedurally generated conjectures for more than 150000 entries at sequencedb, and an Oct 2026 Zenodo report settling 306 statements marked as conjectures in 262 entries | OEIS edited continuously; keyword pages updated within weeks of search; outside mining projects on their own schedules | Yes, OEIS free; outside projects free to read | https://oeis.org/wiki/User:Charles_R_Greathouse_IV/Keywords/difficulty and https://oeis.org/wiki/Dead and https://jonkagstrom.com/conjectures/index.html and https://zenodo.org/records/23112421 |

## Prestige, honestly

1. Kourovka is the only notebook here that is both prestigious and demonstrably
   alive in Dec 2026. Sixty years, named editors, an archive of solved
   problems, and a new 21st edition in 2026 with 150 new problems. It even marks
   problems where an AI system proposed an unconfirmed solution, which is
   exactly the lab honesty standard, seen in the 2026 preface.
2. Dniester and Sverdlovsk carry real historical prestige inside algebra:
   named problems from them, for example Shevrin and Sapir on a finitely
   presented infinite nil semigroup with x^9 = 0, were settled in journal
   papers in 2021 to 2023 and are still cited by notebook number. But neither
   is a living tracker on present evidence. Mining them means mining a frozen
   list whose status notes may be decades stale.
3. Erlagol is the weakest source here: one 2018 Russian PDF citation, no count,
   no cadence, no English text found. Prestige inside Novosibirsk model theory
   is plausible and unverified by this search. Do not build on it yet.
4. ProofAtlas is useful and current, with exact statements and dated status
   reviews, but its ranking is LLM assessed pairwise importance, stated by the
   site and summaries not to be expert consensus and not a forecast. Prestige
   borrowed from the problems, not earned by the ranking. Use it as an index,
   never as authority.
5. Wikipedia is the best free map and the worst authority: broad, current,
   and openly incomplete. Every entry needs its primary source checked before
   the lab touches it.
6. OEIS has genuine prestige as a database and no conjectures tracker as such.
   The opportunity is the gap: conjectures are scattered in comments, and
   outside miners in Oct 2026 were already settling hundreds of small ones
   with exact certificates. That is the most checkable surface in this report.

## Checkable dents at $0, ranked, and how the lab mines these

1. OEIS comment conjectures with finite certificates. Mine: take entries where
   a conjecture is a recurrence, closed form, congruence or identity between
   named sequences; test exact on all listed terms plus computed terms; a
   mismatch is a clean falsifier, a match is only evidence. This is proven
   fertile by the Oct 2026 report of 306 settled statements, which also means
   competition exists and speed and care both matter.
2. Kourovka finite and computational problems. Mine: filter the 21st edition
   for problems about finite groups, small order, exponent, subgroups or
   identities, where a counterexample would be a finite object a script can
   exhibit and a reader can recheck in seconds. Ignore infinite, profinite and
   classification dependent problems at lab scale.
3. ProofAtlas tail, not head. Mine ranks roughly 200 to 500 and the entries
   with no status review, where a problem may already be solved, misstated or
   reducible to a finite check. The dent is status hygiene: exact statement,
   primary source, dated verdict. Never work the famous head expecting a solve.
4. Wikipedia stale entry audit. Mine entries whose only citation is old;
   check whether a notebook, OEIS entry or paper has since settled or
   restated them. A documented correction trail is a real, modest dent.
5. Dniester and Sverdlovsk status archaeology. Mine one numbered problem at a
   time, trace citations forward from 1993 or 1989, and record solved, open or
   restated with sources. Translation and status work, not solving. Lower rank
   because sources are Russian, scattered and possibly paywalled.
6. Erlagol: no dent until a readable current text is located. First task is
   bibliographic only.

Mining rule for all of them: a target enters the lab queue only with an exact
statement copied from a primary source, a named falsifier, a computation that
runs free in minutes, and a status check dated the week work starts. Anything
else is reading, and reading is labelled reading.

## Small exact computation run

Code: check_small_groups.py. Output: results.json. Exact brute force only,
no claim beyond the finite cases listed.

- S3: order 6, exponent 6, nonabelian. S4: order 24, exponent 12,
  element orders 1, 2, 3, 4 with counts 1, 9, 8, 6.
- (Z/2)^3: order 8, exponent 2, abelian, and the pair check ab = ba holds for
  all 64 pairs, the finite shadow of the theorem that exponent 2 forces
  abelian.
- Q8: order 8, exponent 4, one element of order 2, six of order 4, nonabelian.
- Heisenberg group mod 2: order 8, exponent 4. Mod 3: order 27, exponent 3,
  all 26 nonidentity elements of order 3, nonabelian. Mod 5: order 125,
  exponent 5, all 124 nonidentity elements of order 5, nonabelian. So finite
  nonabelian groups of prime exponent exist for odd primes, which is why
  Burnside type questions are about infinite finitely generated groups, not
  about these finite checks. Nothing here touches the Burnside problem.
- Subgroups of S4 generated by at most 2 elements: 30 distinct closures,
  orders 1, 2, 3, 4, 6, 8, 12, 24. Reported as generated closures found, not
  as a classification proof.
- Sverdlovsk flavour, finite toy: of 19683 binary operation tables on
  3 elements, 113 are associative, and 3 are associative with a zero and
  x^3 = 0 for all x. The real Shevrin and Sapir problem needed an infinite
  finitely presented nil semigroup and was settled with x^9 = 0 in the
  literature. This count is a toy analogue only.

## Falsifier and next

Falsifier for this catalogue: a current Sverdlovsk or Erlagol edition, a 5th
Dniester edition, or an official OEIS conjectures tracker, dated after the
sources above, would overturn the dormant verdicts. Also falsifying: ProofAtlas
publishing expert reviewed rankings, which would raise its authority, or the
Kourovka arXiv record stopping, which would lower its living status.

Next, in order, all $0 and internal: one, extract finite computational
candidates from Kourovka 21st edition new problems with exact statements;
two, pick ten OEIS comment conjectures of certificate type and test them exact;
three, audit ten ProofAtlas tail entries for stale status. No posting,
submission or outreach without Haseem approval of exact text.
