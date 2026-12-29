#!/usr/bin/env python3
"""
Great Mysteries Lab, FrontierMath replica-style pipeline demo.
AI declared. Solved 0, claims 0. $0 local only.
Three ORIGINAL problems invented for this lane. They are not FrontierMath
problems, not copies, and no FrontierMath private or public problem is used.
Each has: statement, candidate format, independent exact verifier,
one passing candidate, and perturbed failing candidates (near misses).
Verifier returns True only on exact pass. No partial credit.
"""
import json, time, itertools, math
from fractions import Fraction

# ---------- Problem 1: Golomb ruler (combinatorial construction) ----------
# Statement: Give 8 distinct integers a0<...<a7 with a0=0, a7<=34, such that
# all 28 pairwise differences ai-aj (i>j) are distinct.
# Guess resistance: random 8-subset of 0..34 almost surely repeats a difference.
# Research flavour: optimal Golomb rulers are a classic construction search.
def verify_p1(c):
    if not isinstance(c, list) or len(c) != 8: return False
    if any(not isinstance(x, int) or isinstance(x, bool) for x in c): return False
    if c[0] != 0 or c[-1] > 34 or c != sorted(c) or len(set(c)) != 8: return False
    diffs = [c[i]-c[j] for i in range(8) for j in range(i)]
    return len(diffs) == 28 and len(set(diffs)) == 28

P1_PASS = [0, 1, 4, 9, 15, 22, 32, 34]
P1_FAILS = [[0,1,4,9,15,22,32,33], [0,1,4,9,15,22,31,34], [0,2,4,9,15,22,32,34]]

# ---------- Problem 2: Pell equation minimal large solution ----------
# Statement: Give integers (x,y), y>0, with x^2 - 61*y^2 = 1 and
# 10^9 < x < 2*10^9. (The fundamental unit of Q(sqrt61) is famously large;
# guessing a 10-digit x satisfying the equation is infeasible.)
def verify_p2(c):
    if not isinstance(c, list) or len(c) != 2: return False
    x, y = c
    if any(not isinstance(v, int) or isinstance(v, bool) for v in c): return False
    return y > 0 and 10**9 < x < 2*10**9 and x*x - 61*y*y == 1

P2_PASS = [1766319049, 226153980]
P2_FAILS = [[1766319049, 226153981], [1766319050, 226153980], [29718, 3805]]  # last: x^2-61y^2=-1 type near miss / out of range

# ---------- Problem 3: Hadamard matrix order 12 (Paley construction) ----------
# Statement: Give a 12x12 matrix H with entries in {+1,-1} such that
# H * H^T = 12 * I exactly (integer arithmetic).
# Guess resistance: random sign matrix has orthogonal rows with prob. ~0.
def paley_hadamard_12():
    # q=11, Legendre symbol; Jacobsthal matrix Q, then standard Paley I construction
    q = 11
    def legendre(a):
        a %= q
        if a == 0: return 0
        return 1 if pow(a, (q-1)//2, q) == 1 else -1
    Q = [[legendre(j-i) for j in range(q)] for i in range(q)]
    # H = [[1, 1...],[ -1? ]] use bordered form: top row all +1, first col +1 then -1,
    # core Q+I ... verify below; if sign variant fails, try the other border sign.
    for s in (1, -1):
        H = [[0]*12 for _ in range(12)]
        H[0] = [1]*12
        for i in range(q):
            H[i+1][0] = s
            for j in range(q):
                H[i+1][j+1] = Q[i][j] + (1 if i == j else 0)
                if H[i+1][j+1] == 0: H[i+1][j+1] = 1
        if verify_p3(H):
            return H
    raise RuntimeError("Paley construction failed")

def verify_p3(c):
    if not isinstance(c, list) or len(c) != 12: return False
    if any(not isinstance(r, list) or len(r) != 12 for r in c): return False
    if any(v not in (1, -1) for r in c for v in r): return False
    for i in range(12):
        for j in range(12):
            dot = sum(c[i][k]*c[j][k] for k in range(12))
            if dot != (12 if i == j else 0): return False
    return True

P3_PASS = paley_hadamard_12()
def flip(H, i, j):
    import copy; M = copy.deepcopy(H); M[i][j] = -M[i][j]; return M
P3_FAILS = [flip(P3_PASS, 3, 5), flip(P3_PASS, 0, 0)]

PROBLEMS = [
    {"id": "GML-FM-01", "title": "Optimal-length 8-mark Golomb ruler",
     "field": "combinatorics", "tier_style": "Tier 1 to 2 style (construction, exact check)",
     "statement": "Give 8 distinct integers a0<...<a7, a0=0, a7<=34, all 28 pairwise differences distinct.",
     "candidate_format": "JSON list of 8 integers",
     "verifier": verify_p1, "pass_candidate": P1_PASS, "fail_candidates": P1_FAILS},
    {"id": "GML-FM-02", "title": "Large fundamental unit, Pell equation x^2-61y^2=1",
     "field": "number theory", "tier_style": "Tier 2 style (exact integer, guess resistant)",
     "statement": "Give integers (x,y), y>0, x^2-61y^2=1, 10^9<x<2*10^9.",
     "candidate_format": "JSON list [x, y] of integers",
     "verifier": verify_p2, "pass_candidate": P2_PASS, "fail_candidates": P2_FAILS},
    {"id": "GML-FM-03", "title": "Hadamard matrix of order 12",
     "field": "combinatorics / linear algebra", "tier_style": "Tier 1 to 2 style (matrix construction)",
     "statement": "Give 12x12 matrix H, entries +1/-1, with H H^T = 12 I exactly.",
     "candidate_format": "JSON list of 12 lists of 12 integers in {1,-1}",
     "verifier": verify_p3, "pass_candidate": P3_PASS, "fail_candidates": P3_FAILS},
]

def main():
    results = {"ai_declared": True, "solved": 0, "claims": 0, "spend_usd": 0,
               "note": "Original replica-style problems only. No FrontierMath problem used, entered, or solved.",
               "problems": []}
    all_ok = True
    for p in PROBLEMS:
        t0 = time.perf_counter()
        pass_ok = p["verifier"](p["pass_candidate"])
        fail_results = [p["verifier"](c) for c in p["fail_candidates"]]
        dt_ms = (time.perf_counter()-t0)*1000
        demo_ok = pass_ok is True and all(r is False for r in fail_results)
        all_ok = all_ok and demo_ok
        entry = {k: p[k] for k in ("id","title","field","tier_style","statement","candidate_format")}
        entry.update({"pass_candidate_accepted": pass_ok,
                      "fail_candidates_rejected": [not r for r in fail_results],
                      "n_fail_candidates": len(fail_results),
                      "demo_exact": demo_ok, "verify_ms": round(dt_ms, 3)})
        if p["id"] != "GML-FM-03":
            entry["pass_candidate"] = p["pass_candidate"]
        else:
            entry["pass_candidate"] = "12x12 Paley matrix generated in code (see verifier_demo.py)"
        results["problems"].append(entry)
        print(p["id"], p["title"], "| pass accepted:", pass_ok,
              "| fails rejected:", [not r for r in fail_results], "|", round(dt_ms,3), "ms")
    results["all_demos_exact"] = all_ok
    results["pipeline_verdict"] = ("PASS: verifier accepts exact constructions and rejects every near miss, "
                                   "no partial credit" if all_ok else "FAIL: investigate")
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(results["pipeline_verdict"])
    print("solved 0 claims 0 spend $0")

if __name__ == "__main__":
    main()
