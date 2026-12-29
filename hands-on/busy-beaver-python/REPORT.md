# Busy Beaver, hands-on in Python

AI declared. Solved 0, claims 0, cost $0. Local only, nothing posted.
Builds on `../../three-pillars/busy-beaver/` (dual simulators, exhaustive
n=1,2, BB(5) full run 30.4s, Antihydra capped at 1e6 machine steps).
New here: BB(2) step trace, random search at n=3,4, machine-count table,
Antihydra accelerated map iteration, faster BB(5) rerun (24.2s).
Code: `busy_beaver.py`. Raw output: `results.json`. Run: `python3 busy_beaver.py`
(about 36s wall, almost all of it the 47M-step BB(5) run).

## Conventions, stated once

n states (A, B, ...), 2 symbols, blank all-0 bi-infinite tape, start state A,
head at 0. Code per state gives the transition on reading 0, then on reading 1,
each as write/move/next, with Z for halt; example `1RB1LB_1LA1RZ`.
The halting transition writes, moves, and counts as a step. Two different
maxima: S(n) = most steps before halting, Sigma(n) = most ones left on the
tape. "BB(n)" in the literature is used for both, so this report always says
which. The champions for the two can be different machines (they are at n=3).

## Champions verified exactly by simulation

| n | code | steps S | ones | note |
|---|---|---|---|---|
| 2 | `1RB1LB_1LA1RZ` | 6 | 4 | attains both S(2) and Sigma(2) |
| 3 | `1RB1RZ_1LB0RC_1LC1LA` | 21 | 5 | S(3) champion, not the ones champion |
| 3 | `1RB1RZ_0RC1RB_1LC1LA` | 14 | 6 | Sigma(3)=6, a different machine |
| 4 | `1RB1LB_1LA0LC_1RZ1LD_1RD0RA` | 107 | 13 | attains both S(4) and Sigma(4) |
| 5 | `1RB1LC_1RC1RB_1RD0LE_1LA1LD_1RZ0LA` | 47,176,870 | 4,098 | full run here, 24.2s, head ends at -12,242 |

All five match literature exactly (`all_champions_match: true`).
Simulation verifies these machines halt with these counts. It does not prove
no machine does better; those optimality proofs are literature results
(Lin and Rado 1965 for n=3, Brady 1983 for n=4, bbchallenge 2024 for n=5).

BB(2) trace (state, head, read, write/move/next): A,0,0,1RB; B,1,0,1LA;
A,0,1,1LB; B,-1,0,1LA; A,-2,0,1RB; B,-1,1,1RZ. Ones end at -2,-1,0,1.

## Why search explodes

Each of the 2n transitions has 2 writes x 2 moves x (n+1) next states
(including halt), so there are (4(n+1))^(2n) machines:

| n | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| machines | 64 | 20,736 | 16,777,216 | 2.56e10 | 6.34e13 | 2.32e17 |
| S(n) | 1 | 6 | 21 | 107 | 47,176,870 | unknown, > 10^^10^^10^^8 |

Worse than the count: most machines never halt, and deciding which is the
halting problem. A cap only separates "halted by cap" from "unknown".

Measured here:
- Exhaustive n=2, cap 200: all 20,736 machines run; 9,784 halt within cap,
  max 6 steps, max 4 ones, matching S(2) and Sigma(2). Halted step counts:
  1 step: 6,912; 2: 2,304; 3: 384; 4: 128; 5: 16; 6: 40. The 10,952 machines
  not halting within cap are not proved non-halting by this run; cap 200 is
  decisive only because literature S(2)=6 says any halter stops by step 6.
- Random n=3, 100,000 machines, cap 120, seed 42: 45.31% halt within cap,
  best found 18 steps / 5 ones (`1RC0LC_1LA1LZ_0RB1RB`), short of S(3)=21.
- Random n=4, 50,000 machines, cap 300, seed 42: 43.49% halt within cap,
  best found 23 steps / 5 ones, nowhere near S(4)=107. Champions are
  vanishingly rare needles; random search already fails at n=4.

## BB(5) = 47,176,870, how it was settled

The champion above was found by Marxen and Buntrock in 1989, giving
S(5) >= 47,176,870; Aaronson conjectured equality in 2020. In July 2024 the
bbchallenge collaboration proved S(5) = 47,176,870, with the proof formalised
in Coq (now renamed Rocq) as Coq-BB5. The proof enumerates 181,385,789
5-state machines in tree normal form (far fewer than the raw 6.34e13, after
symmetry and normal-form pruning) and decides each one with a pipeline of
deciders (loop detection, n-gram closed position sets, repeated word lists,
finite automata reduction, and 13 sporadic machines needing individual
proofs); only 183 machines were long halters needing simulation up to the
champion bound. Sources: Sterin and the bbchallenge Collaboration, "Coq proof
of the fifth Busy Beaver value", TYPES 2025,
https://msp-strath.github.io/MSPweb/types2025/abstracts/TYPES2025_paper43.pdf
and https://arxiv.org/html/2504.20563v1 . Our rerun confirms the champion
itself halts in exactly 47,176,870 steps with 4,098 ones; the "no machine
beats it" half is the collaboration's machine-checked proof, not ours.

## BB(6): where number theory blocks the door

S(6) is unknown. The current champion, found by mxdys in June 2025,
`1RB1RA_1RC1RZ_1LD0RF_1RA0LE_0LD1RC_1RA0RE`, is proved to halt after more
than 10^^10^^10^^8 steps (^^ is tetration, a power tower; the height of the
tower is itself a tower), so S(6) and Sigma(6) both exceed that. It cannot
be simulated step by step; its halting is proved by analysing its structure.
Source: https://wiki.bbchallenge.org/wiki/BB(6)

The deeper block is not size but undecided machines called cryptids, whose
halting is equivalent to an open Collatz-like problem. The first, Antihydra
(found by mxdys, June 2024), is
`1RB1RA_0LC1LE_1LD1LC_1LA0LB_1LF1RE_---0RA`, where --- is the undefined
(halting) transition. Its tape behaviour compresses to an arithmetic rule:
from configuration A(0,4), repeatedly replace b by floor(3b/2)+2, with a
counter a that gains 2 when b is even and loses 1 when b is odd; it halts
exactly if odd values ever outnumber even values by more than two to one at
some point. Parities of such 3b/2 iterations behave like coin flips
heuristically, so halting looks astronomically unlikely, but nobody can
prove the parities behave; Conway showed generalised Collatz problems are
undecidable, so no universal method exists. Settling BB(6) requires settling
Antihydra, which needs new mathematics, not more simulation.
Sources: https://www.sligocki.com/2024/07/06/bb-6-2-is-hard.html and
https://wiki.bbchallenge.org/wiki/Antihydra

Our finite check of the accelerated map (not the machine): 10,000 iterations
from A(0,4) give 4,954 evens, 5,046 odds, counter ending at 4,862, never
below 2 after the start, b grown to 1,762 digits, no halt. This proves
nothing about halting; it only shows the counter drifting up as the random
walk heuristic predicts. The three-pillars lane separately ran the actual
machine for 1,000,000 steps without halting, also no claim.

## Honest limits

- Simulation here verifies champions and explores small n. Optimality of
  S(2)..S(5) and the BB(6) lower bound are cited literature, not re-proved.
- Random search results depend on seed and cap; both are recorded.
- Nothing here solves or claims anything about BB(6) or Antihydra.
