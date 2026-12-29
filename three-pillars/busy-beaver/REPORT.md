# Busy Beaver: three-pillars lane report

Great Mysteries Lab. Public, $0, local only. No posting, submission or spend.
AI declared. Solved 0. Claims 0. $0.
No claim beyond verification is made in this file.

## Headline

BB(5) = 47,176,870 is proved (bbchallenge, July 2024, proof checked in Coq, now
renamed Rocq). BB(6) is open, with tower-sized lower bounds and Collatz-like
"cryptid" machines such as Antihydra blocking any exact value. In this lane we
re-verified, with two independent simulators written from scratch, the champion
machines for 1 to 4 states and ran the 5-state champion for its full
47,176,870 steps, confirming 4,098 ones left on the tape.

## What the problem is

Fix n. Consider all deterministic Turing machines with n states, a two-symbol
tape (0 and 1), starting in state A on an all-0 tape. Some halt, most do not.
BB(n), also written S(n), is the largest number of steps taken by any halting
n-state machine. Sigma(n) is the largest number of 1s any halting n-state
machine leaves on the tape. Convention used here, matching bbchallenge: a
transition is written as write, move, next state, for example 1RB means write 1,
move right, go to state B. Z is halt. The halting transition writes, moves, and
counts as a step.

Known values, verified live by search on 29 Dec 2026:

| n | BB(n) = S(n) | Sigma(n) | Settled |
|---|---|---|---|
| 1 | 1 | 1 | Rado, 1962 |
| 2 | 6 | 4 | Rado, 1962 |
| 3 | 21 | 6 | Lin and Rado, 1965 |
| 4 | 107 | 13 | Brady, 1983 |
| 5 | 47,176,870 | 4,098 | bbchallenge collaboration, 2024 |
| 6 | unknown, huge lower bounds | unknown | open |

Note the n = 3 subtlety: the step champion (21 steps) leaves 5 ones, while
Sigma(3) = 6 comes from a different machine that halts in 14 steps. Both are
checked in `analysis.py`.

## History in brief

- 1962: Tibor Rado defines the busy beaver function. It is uncomputable: no
  algorithm computes BB(n) for all n, and it eventually outgrows every
  computable function. Knowing BB(n) would decide halting for every n-state
  machine (run it for BB(n) + 1 steps; if it has not stopped, it never will).
- 1965: Lin and Rado settle n = 3. 1983: Brady settles n = 4 at 107 steps.
- 1989/1990: Marxen and Buntrock find a 5-state machine halting after
  47,176,870 steps, so BB(5) is at least that. The bound stood for decades.
- 2020: Scott Aaronson states the exact-value conjecture explicitly.
- 2022: the Busy Beaver Challenge (bbchallenge) is founded as an open online
  collaboration to prove or disprove BB(5) = 47,176,870.
- 2 July 2024: bbchallenge announces the conjecture is proved. The proof,
  Coq-BB5 by contributor mxdys, enumerates 181,385,789 machines (after
  symmetry and normalisation reductions from the raw count) and runs a pipeline
  of "deciders" on each, classifying it as halting or non-halting. The whole
  argument is checked by the Coq proof assistant, since renamed Rocq. A TYPES
  2025 abstract by Sterin and the bbchallenge Collaboration describes the
  method. Sources: https://bbchallenge.org/story and
  https://arxiv.org/html/2504.20563v1

The 5-state champion, sourced exactly from the search results above:

`1RB1LC_1RC1RB_1RD0LE_1LA1LD_1RZ0LA`

In the original table the E-on-0 entry is undefined (---); writing it as 1RZ
gives the same step count and ones count under the convention above, which our
full run confirms.

## Why it is hard

1. Uncomputability in general. There is no shortcut formula. Each value is a
   finite but brutal case analysis: every machine must be shown to halt within
   the bound or never halt. The raw machine counts grow as (4(n+1))^(2n):
   about 63 trillion for n = 5 and about 2.3 x 10^17 for n = 6.
2. Non-halting is the hard half. Simulating a halting machine is easy, even at
   47 million steps (30 seconds in plain Python here). Proving a machine never
   halts needs deciders: loop detection, automata reduction, and more, and
   some machines resist all of them.
3. Cryptids. Some small machines have behaviour that can be described exactly
   by a simple arithmetic rule, but whether they halt is an unsolved
   Collatz-like problem. The bbchallenge wiki defines cryptids this way and
   notes that if a cryptid exists in a domain, that BB value cannot be solved
   without solving the underlying hard problem:
   https://wiki.bbchallenge.org/wiki/Cryptid
4. Independence phenomena at larger n. For sufficiently large n, exact values
   encode statements that standard axiom systems cannot decide. This does not
   block BB(6) directly, but it shows the frontier is not just engineering.

## Current status of BB(6), as of late Dec 2026

Verified live by search on 29 Dec 2026; recent items are provisional and are
labelled as such.

- BB(6) is unsolved. Source: https://wiki.bbchallenge.org/wiki/BB(6)
- Antihydra, found June 2024 (mxdys, shown to be a cryptid by racheline), is a
  6-state cryptid: `1RB1RA_0LC1LE_1LD1LC_1LA0LB_1LF1RE_---0RA`. Its halting
  reduces to a Collatz-like iteration (roughly, repeatedly replace x by
  floor(3x/2), tracking odd versus even counts; it halts only if odds ever
  outnumber evens by more than two to one). Nobody knows whether it halts, so
  BB(6) cannot be settled without solving that problem. The wiki states this
  directly: with Antihydra, "we must solve a Collatz-like problem in order to
  solve BB(6)".
- Lower bounds are tower-sized. The wiki lists the current champion
  `1RB1RA_1RC1RZ_1LD0RF_1RA0LE_0LD1RC_1RA0RE`, discovered by mxdys in June
  2025, proving S(6) > Sigma(6) > 10^^10^^10^^8 in Knuth up-arrow notation
  (each ^^ is a power tower). Secondary reporting phrases the June 2025 record
  as exceeding 2^^^5. Either way, the exact value is far beyond direct
  simulation: the champion's runtime cannot even be written down in decimal.
- Holdout counts are shrinking but not zero. Secondary reporting of the
  bbchallenge wiki holdout lists gives 608 undecided 6-state machines up to
  equivalence on 30 Oct 2026, and a 515-machine holdout file shared by mxdys on
  29 Nov 2026. Provisional: these counts come from community lists, not from a
  peer-reviewed proof, and Antihydra remains unresolved in both.
- Provisional recent claims, not relied on here: October 2026 reports of
  AI-assisted Lean-checked arithmetic rules for some BB(6) holdouts (labelled
  provisional pending community acceptance), and of a Rocq-checked result that
  a 215-state machine's non-halting is unprovable in ZF if ZF is consistent.
  These are interesting but are not a BB(6) solution, and this lane makes no
  claim about them beyond noting they were reported.

## What we computed (the checkable dent)

Code: `analysis.py`. Output: `results.json`. Two independent simulators, both
written from scratch for this lane:

- Simulator A: sparse dict tape, naive and obviously correct.
- Simulator B: flat bytearray tape with offset and integer-encoded
  transitions, tight loop, used for the full BB(5) run.

Results, all matching the literature values:

| Machine | Code | Steps | Ones | Simulators |
|---|---|---|---|---|
| BB(1) | `1RZ1RZ` | 1 | 1 | A and B agree |
| BB(2) | `1RB1LB_1LA1RZ` | 6 | 4 | A and B agree |
| BB(3) steps | `1RB1RZ_1LB0RC_1LC1LA` | 21 | 5 | A and B agree |
| Sigma(3) | `1RB1RZ_0RC1RB_1LC1LA` | 14 | 6 | A and B agree |
| BB(4) | `1RB1LB_1LA0LC_1RZ1LD_1RD0RA` | 107 | 13 | A and B agree |
| BB(5) | `1RB1LC_1RC1RB_1RD0LE_1LA1LD_1RZ0LA` | 47,176,870 | 4,098 | B, full run, 30.4 s |

Extra checks in the same run:

- BB(5) full run details: halted at exactly step 47,176,870, 4,098 ones,
  final head position -12,242, tape span visited [-12,243, 45]. No cap was
  hit; the run completed.
- Exhaustive consistency check for n = 1 (all 64 machines) and n = 2 (all
  20,736 machines), cap 200 steps: among machines halting within the cap, the
  maxima are 1 step / 1 one and 6 steps / 4 ones respectively, matching
  BB(1) and BB(2). This is a consistency check only. Machines that do not halt
  within the cap are not proved non-halting by this code; the exact values rest
  on the published proofs.
- Antihydra capped spot check: 1,000,000 steps, did not halt, 1,381 ones,
  head at 604. A capped run only. No halting or non-halting claim follows, and
  none is made.

Champion codes for n = 2, 3, 4 and the Sigma(3) machine were sourced from
https://algorithm.tamnd.com/busy-beaver-function/ and cross-checked against
the values table there (Lin and Rado 1965 for n = 3, Brady 1983 for n = 4,
bbchallenge 2024 for n = 5). The BB(5) code was sourced from
https://bbchallenge.org/story and the TYPES 2025 abstract summary.

## What this does and does not show

Does show: the champion machines behave exactly as the literature says, under
an explicit convention, verified by two independent implementations, including
a complete 47,176,870-step run of the BB(5) champion with the 4,098 ones
count confirmed.

Does not show: any new bound, any proof that no machine does better (that is
the bbchallenge Rocq proof for n = 5 and the older literature for n up to 4),
and nothing at all about whether Antihydra or any other BB(6) holdout halts.

## Next checkable steps, if this lane continues

1. Reproduce a bbchallenge decider (for example a translated cycler or
   backwards reasoning check) and verify it classifies a published set of
   5-state holdouts correctly.
2. Verify the Antihydra arithmetic description against direct simulation at
   checkpoints, in the style of: simulator and map agree on every checkpoint
   for the first 10^6 steps. That tests the description, not the halting
   question.
3. Take one machine from the current BB(6) holdout list and attempt a
   human-checkable halting or non-halting proof with a checker that runs in
   under a minute. Any success would be reported as provisional until checked
   by the community.

Solved 0. Claims 0. $0. AI declared.
