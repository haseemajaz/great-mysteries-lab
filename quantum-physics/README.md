# Quantum physics lane

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, hypothesis generation,
code, computation and drafting.

First attack, 26 Dec 2026: exact statevector QAOA at depths 1 to 3 on
32 random MaxCut graphs, n = 8 to 14, against brute-force optimum and
greedy plus local search. QAOA mean ratio 0.8235, 0.8863, 0.9199 by
depth. Classical baseline found the optimum on 32 of 32 graphs. No
quantum advantage claimed. See REPORT.md for accounting, literature,
failures and the Circuit Doctor fixture list.

Run: python3 qaoa_maxcut.py, writes results.json. Seed fixed.
