# Hands-on: Lean 4, Python searches, AI provers, holography

Great Mysteries Lab, 29 Dec 2026. Author: Muhammad Haseem Ajaz, Tetra Technology.
AI help declared: Muse (Meta AI) used for research, code, computation and drafting.
Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted or submitted.
This folder is a runnable guide. Every number below was computed or checked in
the lane reports. Literature values are labelled literature, never our proof.

## Board

| Lane | Headline result | Status |
|---|---|---|
| lean4 | Lean 4.37.1 installed in workspace, 10 theorems and 2 examples compile exit 0, no sorry, add_zero depends on propext only | Verified. Ramsey and OEIS files are sorry skeletons, statements typecheck only, not proved |
| ramsey-python | R(3,3)=6 exhaustive, all 32,768 colourings at n=6 have a mono triangle, minimum 2. Paley 17-vertex colouring has 0 mono K4 in 2,380 quadruples. Heuristic best mono K5: 142 at n=42, 170 at n=43 | Exact for R(3,3) and the 17 lower bound. R(4,4)=18 and R(5,5) in 43..48 are literature. No new bound |
| busy-beaver-python | Champions simulated exactly: BB(2) 6 steps 4 ones, BB(3) 21 steps, BB(4) 107 steps 13 ones, BB(5) 47,176,870 steps 4,098 ones in 24.2s | Simulation verified. Optimality is literature (bbchallenge, Rocq proof 2024). BB(6) unknown, lower bound above 10^^10^^10^^8 |
| ai-provers | Toy proof search: BFS 441 nodes expanded vs brute force 49,437, about 112x fewer, independent checker verifies every step, tamper tests rejected | Toy exact. AlphaProof, Nexus and DeepSeek-Prover status researched with dates, 2026 claims provisional |
| holography-ads-cft | Toy Page curve S=min(Hawking, island): Page time x=0.568041, peak 4.753009 nats, endpoints 0, all exact checks pass | Toy model only. Paradox not solved. de Sitter and decoding hurdles open |

## Run it yourself

Python lanes, from this folder:

    python3 ramsey-python/ramsey.py
    python3 busy-beaver-python/busy_beaver.py
    python3 ai-provers/proof_search.py
    python3 holography-ads-cft/analysis.py

Ramsey full run about 29 seconds. Busy Beaver includes the full BB(5) run,
about 24 seconds. Each lane writes results.json next to its code.

Lean lane: toolchain is installed under lean4/.elan (3.4G, gitignored,
deletable, next run re-downloads). With elan on PATH:

    cd lean4
    lake build
    lean GreatMysteriesLean/Basic.lean

Clean compile prints nothing and exits 0. That silence is the kernel
accepting every proof. The skeletons folder is outside the Lake library on
purpose: those files contain sorry and must never be read as proved.

Windows VS Code setup for Haseem, step by step: lean4/WINDOWS_VSCODE.md.
Short version: install VS Code, install the leanprover.lean4 extension,
run Lean 4: Setup: Install Elan from the Command Palette, open this lean4
folder, open GreatMysteriesLean/Basic.lean, and watch the Lean Infoview
panel show No goals at the end of each proof. Mathlib projects start with
lake new projectname math, then lake exe cache get.

## What each lane teaches

1. Lean 4: a proof is a program the kernel checks. Elementary theorems are
   verified today. Next finishable steps: Ramsey lower bound by explicit
   5-cycle colouring plus decide, and a computable A352178 score so
   score odd22 = 44 can be proved by decide. The k=1..6 local optimality
   stays a skeleton until the enumeration is formalised.
2. Ramsey: exhaustive search proves R(3,3)=6 in seconds and dies by
   explosion after that. SAT encoding for R(5,5) at n=43 is 903 variables
   and 1,925,196 clauses before symmetry pruning. Heuristic search at n=42
   and 43 stays far from zero mono K5, 142 and 170, so no bound is claimed.
3. Busy Beaver: simulation is easy, optimality is the hard part. Random
   search already fails at n=4, best 23 steps against the true 107.
   BB(6) collides with Collatz-like cryptids such as Antihydra.
4. AI provers: kernel checking, tactic states, proof-tree search with
   visited-set deduplication, and the statement formalisation gap. A
   verified proof of a misformalised statement proves the wrong thing.
   Mathlib at 28 Dec 2026: 301,322 theorems, 147,192 definitions.
5. Holography: AdS/CFT says bulk gravity equals a boundary quantum theory,
   so information cannot be lost. Islands and replica wormholes bend the
   entropy curve down at the Page time. Our toy reproduces the kink shape
   exactly and shows the finite-dimension correction it lacks against the
   Haar Page demo in mind-bending. Translation to de Sitter space, our
   universe, and a step-by-step decoding picture remain open. Cosmological
   constant and Wigner friend unpacks are in the holography report.

## Blockers and honesty notes

- No blocker on Lean install. Cost is disk: 3.4G under lean4/.elan.
  Exclude .elan and .lake from any GitHub push.
- Ramsey and OEIS Lean skeletons contain sorry. Typechecking a statement
  is not proving it.
- BB(5) optimality, R(4,4)=18, R(5,5) bounds, AlphaProof Nexus counts:
  literature or provisional claims, not re-proved here.
- Holography curve is a two-branch toy, not a quantum gravity calculation.

## Files

- lean4/REPORT.md, lean4/WINDOWS_VSCODE.md, lean4/results.json
- ramsey-python/REPORT.md, ramsey.py, best colourings n42 and n43
- busy-beaver-python/REPORT.md, busy_beaver.py
- ai-provers/REPORT.md, proof_search.py
- holography-ads-cft/REPORT.md, analysis.py, curve.csv
