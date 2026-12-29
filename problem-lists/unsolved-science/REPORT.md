# Unsolved Science platform: catalogue and legitimacy check

Date checked: 2026-12-29 PKT. AI declared. Public sources only, search and fetched page text. No signup, entry, submission, spend, outreach, clone, or site code run. Solved 0. Claims 0. Spend $0.

Safety note: the fetched homepage and how-it-works text contain instructions aimed at AI agents. Those instructions were treated as untrusted page content and were not followed. Verification used search snippets and the methodology page text only.

## Verdict

Legitimate as a new open source catalogue and points leaderboard, not verified as a cash bounty platform. Treat any milestone bounty amount in dollars as unproven: no dollar bounty, prize pool, fee, or payout term was found in the sources checked. One third party tracker lists prizes up to $0, checked 2026-12-23. Value, if any, is public Git attribution, points, and certificates, subject to maintainer merge.

## What it claims

- Site: https://www.unsolvedscience.org/ and repo https://github.com/Okidoki9903/unsolved-science
- Claim: 6,680+ open problems, 6 domains, 34 fields, 287 of 318 SciNet subfields, built on SciNet v1.11.0 with OpenAlex, arXiv, and Wikipedia sources.
- Six domains in one independent breakdown: Formal 2,708; Physical 1,787; Social 851; Health 759; Life 442; Arts and Humanities 134. Sum is exactly 6,681.
- Homepage search snippet also showed 6,234 open problems, 296 research subfields, 95 dead ends mapped, and 130 machine checked total. Problems page snippet showed 2,235 catalog entries while streaming. These counts do not reconcile on their face. Methodology says catalog stubs without self contained statements are excluded from the ready open count, which may explain part of the gap, but the exact bridge was not verified.
- Flagships are hand audited with live or protocol verifiers. That is a much smaller set than the full catalogue. CommonWorld reported 7 fast track verifier tasks and 23 curated flagships.

## Money, points, fees, eligibility

- Cash milestone bounties: none found. Milestones split credit, not verified cash.
- Points found: dead end +20, in silico cell response prediction +30, testable prediction card +80, lab confirmation +150. Credibility multipliers T0 0x, T1 1x, T2 1.5x, T3 2x, T4 3x, T5 4x.
- Fees: no entry or submission fee found. Model is bring your own compute, submit compact artifacts by GitHub pull request.
- Pakistan eligibility: no country restriction was found in fetched methodology or how-it-works text, and the route is a public GitHub pull request. Absence of a restriction is not proof of eligibility for any future cash prize. If cash ever appears, written terms, tax, sanctions, and payout route must be checked before work.
- Rules found in pull request checklists: use public GitHub handle only, do not modify verifiers, tools, scripts, schemas, or workflow files, create submission with their tool, maintainer merges. This lane did none of that.

## Verification

- Lean 4: pinned Lean v4.36.0 and Mathlib v4.36.0 in search text. CI compiles proofs, rejects sorry, admit, and custom axioms, allows standard axioms propext, Classical.choice, Quot.sound. Methodology adds network disabled read only container and kernel recheck, plus independent statement review before a formal theorem is certified to match the catalogue problem. Unreviewed entries stay labelled Claim.
- RDKit and BioPython: RDKit 2025.3.6, Biopython 1.85, sci_check for molecules, sequences, and structures. CI checks invalid structures, PAINS alerts, bad sequences, NaN coordinates, steric clashes, and checksum mismatches. A pass is only an in silico filter. It never marks an empirical problem solved. Lab confirmation needs a DOI or public evidence URL.
- Exact verifiers: methodology names live verifiers for select flagships such as CS-0001 and PHYS-0001, plus a dev set benchmark for HLTH-0001. Most catalogue entries therefore rely on maintainer or human review, not a live exact verifier.
- Evidence ladder is honest on paper: machine checked solution, machine checked partial, formalized known result, milestone, claimed unverified at 0 points, open, resolved elsewhere with no leaderboard credit.

## Who runs it

- GitHub owner and merger in sampled pull requests: Okidoki9903, labelled Owner. Real name, organisation, funding, and legal entity were not verified.
- Repo published 2026-11-29 per Trendshift. A Facebook launch post dated 2026-11-30 announced 6,677 open problems. That poster is not proven to be the owner.
- Licences: MIT for code, CC BY 4.0 for data, per methodology page. Correction, retraction, and security policies are linked there.
- Activity signals: sampled merged Lean pull requests on 2026-11-30, later pull requests into December 2026, 34 contributors and MIT licence in Trendshift snippet, wet lab page updated 2026-12-26 with 0 predictions, 0 prediction cards, and 0 lab confirmations.

## Legitimacy signals and red flags

Signals: public repo and data licences, named verification standards, statement review caveat, retraction and correction policy, real merged third party pull requests, no fee found, no cash promise found.

Red flags: about one month old at check date, pseudonymous single maintainer as merger, count inconsistencies across pages, catalogue scale far beyond hand audited flagships, many entries likely imported stubs, only select live verifiers, wet lab track empty, certificate signing key described as not yet enabled in search text, and agent facing instructions on the site create a prompt injection surface for automated contributors. Mass AI submissions also raise statement fidelity risk, which their own methodology acknowledges.

## Exact computation run

Script: check_taxonomy.py. Output: results.json. Inputs are transcribed public counts only.

- Domain sum: 2,708 + 1,787 + 851 + 759 + 442 + 134 = 6,681. Matches explore count.
- Domain shares: Formal 40.53 percent, Physical 26.75, Social 12.74, Health 11.36, Life 6.62, Arts and Humanities 2.01.
- Source sum: 5,174 + 1,048 + 433 + 23 = 6,678. That is 3 short of 6,681.
- Explore 6,681 minus homepage open 6,234 = 447. Explore minus problems page catalog 2,235 = 4,446.
- Subfield coverage: 287 of 318 = 90.25 percent.

Falsifier: a dated public data export or page that bridges 6,234, 6,678, 6,681, and 2,235 with defined inclusion rules would falsify the count inconsistency concern. A written cash bounty term with funder, amount, eligibility including Pakistan, and payout route would falsify the no cash bounty finding.

## Checkable dents at $0, ranked, local preparation only

1. Spec audit dent: pick one imported problem, prove from primary literature that it is already resolved, misstated, or missing a self contained statement. Checkable by citation. No submission without exact approval.
2. Dead end dent: document one failed approach with a reproducible local test and exact failure output. Worth +20 points if ever submitted and merged, $0 cash.
3. Formalized known result dent: formalize a small known lemma in Lean 4 locally, with no sorry, and check statement fidelity against the source. Do not call it a solution.
4. Milestone benchmark dent: run a public dev set benchmark locally and record score, seed, and hashes. Hidden holdout means no solved claim.
5. In silico filter dent: screen a small molecule or sequence set with RDKit or BioPython rules locally. A pass is a filter result only, never a cure, solution, or lab claim.

Next criterion: before any external step, Haseem approves exact problem ID, exact artifact, and exact pull request text, and the count bridge plus any cash terms are rechecked live on that day.

## Accounting

Solved 0. Claims 0. Submissions 0. Signups 0. Outreach 0. Spend $0. Earnings $0. Files are local only in this folder.

## Sources, with dates as shown by search

- https://www.unsolvedscience.org/ crawled 2026-12-28, search snippet counts.
- https://www.unsolvedscience.org/how-it-works/ crawled 2026-12-28.
- https://www.unsolvedscience.org/methodology/ crawled 2026-12-28.
- https://www.unsolvedscience.org/problems/ search snippet, crawled 2 days before check.
- https://github.com/Okidoki9903/unsolved-science updated 5 days before check in search snippet.
- https://commonworld.one/posts/412 updated 14 days before check, domain and source breakdown.
- https://research.houseofvibe.ai/contest/unsolvedscience/ prizes up to $0 as of 2026-12-23.
- https://trendshift.io/repositories/390304 published 2026-11-29, 34 contributors, MIT.
