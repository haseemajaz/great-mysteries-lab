# FrontierMath (Epoch AI) - Great Mysteries Lab problem-lists lane

AI declared. Solved 0. Claims 0. Spend $0. Local only.
No signup, no entry, no submission, no outreach, no purchase.
Checked 29 Dec 2026 (PKT) via live search. Primary Epoch pages read in full
for Open Problems; Tiers 1-4 counts and scores are Epoch data as reported
27 Dec 2026 by secondary trackers, because the Epoch leaderboard itself was
not fetched in this lane. Treat scores as dated 27 Dec 2026, not live today.

## Catalogue

### FrontierMath Tiers 1-4 (known-answer benchmark, v2)
- Version 2 released 12 June 2026. It corrected 135 problems and removed 12,
  after errors were found in 42 percent of the original 350 problems.
  Do not compare v1 and v2 scores directly.
- Current size: 338 problems. Tiers 1-3: 295 (10 public, 285 private).
  Tier 4: 43 (2 public, 41 private). Only 12 of 338 are public.
- Tier 1: olympiad and advanced undergraduate level, computation allowed.
  Tier 2: advanced graduate, expert may need a day or more.
  Tier 3: early PhD research style, specialist busy for days.
  Tier 4: research level, written by professors and postdocs, short research
  project scope, still one verifiable answer each.
- Original set: more than 60 expert mathematicians, original unpublished
  problems across most major branches. Typical problem takes a researcher
  hours, upper end days.
- Answer format: model submits a Python function `answer` returning an
  integer or symbolic object. Scoring runs it with a 30 second limit.
  Harness limits reported: 1,000,000 tokens per problem, forced submission
  at 660,000 tokens, Python tool available while solving.
- Verification: automatic and exact, 1 point or 0, no partial credit.
  Problem requirements: originality, automated verifiability, guess
  resistance (under about 1 percent by guessing), verification and solution
  scripts tractable in under about a minute. Each problem peer reviewed by
  at least one mathematician for statement, solution, verifier, difficulty.

### Latest model scores (Epoch runs, private sets, as of 27 Dec 2026)
- Tiers 1-3 v2: 1st Claude Fable 5.2 (max) 95.1 percent (plus/minus 1.3).
  Tied 2nd GPT-6.3 Astra (max) and GPT-Ada (max) 94.4 percent.
  Tied 4th GPT-6.1 Sol (max) and GPT-6 Astra (max) 93.7 percent.
  Best Google model reported: Gemini 4 Neon (xhigh) 91.2 percent.
  That is 14 of 285 private problems left at the top.
- Tier 4 v2: five models at 100 percent on the 41 private problems, all at
  max effort: Claude Fable 5.2, GPT-6.3 Astra, GPT-Ada, GPT-6.2 Astra,
  GPT-6.1 Sol. Tier 4 is effectively saturated at the frontier.
- History for scale: under 2 percent at launch (Nov 2024), o1 14.7 percent
  (Dec 2024), o4-mini 36.1 percent (Apr 2025), GPT-5 55.4 percent
  (Aug 2025), GPT-5.2 Pro 74.0 percent (Dec 2025), then 95.1 percent
  (Nov 2026), all on the v2 re-run basis where stated.
- Caveat: scores are Epoch-run on a private set. Outsiders cannot reproduce
  them. Always cite tier, version, and private-set basis.

### FrontierMath: Open Problems (unsolved research suite)
- Pilot released 27 Jan 2026 with 14 problems, supported by Schmidt
  Sciences. Expanded during 2026: about 49 to 50 listed by late Nov 2026.
  Counts move as problems are added, solved, retired, or withdrawn, and
  trackers disagree by date: 22 Nov 2026 report said 49 listed, 5 solved by
  AI and 5 by humans with AI; 27 Dec 2026 report said 49 listed, 14 solved
  (8 by AI, 6 by humans with AI). Use the dated figure, never a bare count.
- Notability tiers (separate from Tiers 1-4): Moderately Interesting
  (posed 10 plus years ago, worked on by 2 plus independent teams), Solid
  Result, Major Advance, Breakthrough. Editorial board: Thomas Bloom,
  Daniel Litt, Dan Romik (Epoch FAQ, read 29 Dec 2026).
- Only problems with a custom programmatic verifier are included. Verifier
  may give strong numerical evidence rather than full proof in some cases.
  Epoch estimates at least 10 percent and probably under 40 percent of the
  problems may be unsolvable as stated. No percentage score is reported for
  individual systems; solved problems are retired.
- Epoch testing: frontier systems around release, mainly Anthropic, OpenAI,
  Google flagships. Launch scaffold (July 2026): Python tool, command line,
  web search, 1,000,000 token output budget per sample, 4 runs per problem.
  A verifier pass is recorded on the problem page; headline count increments
  only after mathematician confirmation.
- Human solution route stated by Epoch: email math@epoch.ai with the
  solution formatted exactly as the problem page requests, Epoch runs the
  verifier. This lane did not contact them and will not without approval.

### FrontierMath: Erdos (adjacent suite, for completeness)
- 68 conjectures posed or studied by Paul Erdos, all open in Aug 2026,
  formalised in Lean. Official protocol reported: one attempt per problem,
  $300 budget and 72 hours per attempt, offline papers and computer algebra,
  no internet, proof checked by Comparator. Top reported 27 Dec 2026:
  GPT-Ada (max) 36.8 percent, GPT-6.3 Astra (max) 30.9 percent.
  This is a model evaluation protocol, not a public human entry route.

## Access, eligibility, fees, contamination

- Tiers 1-4 access: private. Epoch can evaluate models and publish results.
  Epoch cannot share questions and answers with other parties without written
  permission from OpenAI, which commissioned and owns the core problems.
  Public access is the 12 sample problems only. There is no public entry,
  no human leaderboard, and no signup route found in sources checked.
- Open Problems verifier access: available for purchase by any party,
  uniform and non-exclusive, fee amount not published in sources checked.
  Inquire at math@epoch.ai. As of July 2026 launch, OpenAI was the only
  purchaser. Buyers must notify Epoch and the contributor of any verifier
  success; joint publication rights apply. Open Problems is owned solely by
  Epoch and developed independently of OpenAI; pilot supported by Schmidt
  Sciences.
- Eligibility, Pakistan: no country eligibility rule, and no Pakistan
  exclusion, was stated in any source checked. The barrier is not
  nationality on the published terms. The barriers are: private set,
  paid verifier access with unpublished price, and frontier-model scale
  compute. Verdict for this lane at $0: no lawful free entry exists to take.
  Reading public samples and building our own replica pipeline is the $0
  route. Any email, purchase inquiry, or submission needs Haseem approval
  first and is out of scope here.
- Contamination rules and controls: problems original and unpublished,
  majority private precisely to prevent training contamination. OpenAI has
  access to most Tiers 1-3 problems and solutions up to the Dec 2024
  version except 53 randomly held-back solutions; Tier 4 holdouts also
  reported (20 of 50 in v1 terms). Epoch states a no-training understanding
  for the funder; critics note this was verbal and disclosure came late
  (Epoch clarification 23 Jan 2025). For our lane: never train on, copy, or
  republish their problems. Our demo problems below are original.
- Fees summary: public samples free. Verifier access fee unpublished.
  Erdos official runs cost Epoch $300 per problem attempt in model budget.
  Nothing here is free to enter as a competitor.

## Checkable dents at $0, ranked

Our own replica-style verified problem pipeline, not their problems.
Ranked by checkability per hour of work.

1. Verifier-first problem factory (done in miniature below): write original
   construction problems where checking is exact and cheap, solving is hard,
   guessing is infeasible. Dent: a reusable local benchmark format with
   pass and near-miss fail demos for every problem.
2. Near-miss falsifier suite: for each problem, auto-generate perturbed
   candidates (flip one entry, shift one mark, off by one in a digit) and
   require the verifier to reject all of them. Dent: catches verifier bugs
   and misspecification, the exact failure Epoch warns about.
3. Difficulty calibration log: record human and model time, token use, and
   solve rate per original problem, tier-style. Dent: honest difficulty
   labels instead of vibes, comparable across our own sets only.
4. Warm-up variant method: pair each hard problem with a known-solution
   variant of the same shape, as Epoch does to test verifiers. Dent: proves
   the verifier can say yes before anyone trusts its no.
5. Public-sample study notes: solve the 12 public samples locally, timed,
   without publishing answers. Dent: calibrates what Tier 1 to 4 difficulty
   feels like. Needs care: do not redistribute their material.

## Exact small computation run

Code: verifier_demo.py. Output: results.json. Three original problems,
each with an independent exact verifier, one passing candidate, and
perturbed failing candidates. No partial credit.

1. GML-FM-01, 8-mark Golomb ruler, length at most 34, all 28 differences
   distinct. Pass candidate [0,1,4,9,15,22,32,34] accepted.
   3 near misses rejected. Verify time under 1 ms.
2. GML-FM-02, Pell equation x^2 - 61 y^2 = 1 with 10^9 < x < 2x10^9.
   Pass candidate [1766319049, 226153980] accepted.
   3 near misses rejected, including off-by-one in x and in y.
   Verify time under 1 ms.
3. GML-FM-03, Hadamard matrix order 12, H H^T = 12 I, entries plus/minus 1,
   Paley construction generated in code. Accepted.
   2 single-entry flips rejected. Verify time under 1 ms.

Result: all_demos_exact true. Every pass accepted, every near miss rejected.

Honesty note: these are known-answer construction problems in the style of
the benchmark, at far below Tier 4 difficulty. Solving our own demo proves
nothing about FrontierMath. Solved count for FrontierMath remains 0.

## Falsifier

This lane's pipeline claim fails if any one of these happens on re-run:
a perturbed candidate is accepted, the passing candidate is rejected, or a
random candidate passes any verifier at a rate above 1 in 1000 trials.
The access verdict fails if Epoch publishes a free public entry route or a
stated country eligibility rule; recheck the Epoch FAQ before acting.

## Next criterion

Expand the factory to 10 original problems across at least 4 fields, each
with pass candidate, 3 plus near-miss rejects, warm-up variant, and timed
solve log, all $0 local. Only then consider, with Haseem approval, whether
any public declaration is worth making. No contact with Epoch in this lane.

## Accounting

- Spend: $0. Signup: none. Entry: none. Submission: none. Outreach: none.
- Solved: 0. Claims: 0. AI declared: yes, in this report and in code.
- Files: REPORT.md, verifier_demo.py, results.json in this folder.
- Sources checked 29 Dec 2026: Epoch Open Problems announcement
  (published 27 Jan 2026) and Epoch Open Problems FAQ, both read in full;
  Epoch clarification on creation and use (23 Jan 2025) via search extract;
  secondary trackers reporting Epoch data as of 22 Nov and 27 Dec 2026 for
  v2 counts, tier definitions, harness limits, and model scores.
