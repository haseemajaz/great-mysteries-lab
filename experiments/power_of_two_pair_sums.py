"""Heuristic search for sets with many pair sums that are powers of two.

This is OEIS A352178 territory: a(n) is the maximum, over n distinct
integers, of the number of pairs i<j whose sum is a power of two.
Known values seen in OEIS search results on 2026-12-26, n=0..20:
0,1,3,4,6,7,9,11,13,15,17,19,21,24,26,29,31,34,36,39,41

A heuristic result is only a lower bound. It becomes interesting only
if it beats a verified published lower bound for that n, and even then
it needs an independent recount and a literature check before any claim.
AI assistance declaration: search code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-26.
"""
import itertools
import json
import math
import random
import sys

POWERS = {2**k for k in range(0, 12)}  # 1 .. 2048


def score(s):
    return sum(1 for a, b in itertools.combinations(sorted(s), 2) if a + b in POWERS)


def recount(s):
    # Independent recount, deliberately written differently.
    total = 0
    items = list(s)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            v = items[i] + items[j]
            if v > 0 and (v & (v - 1)) == 0:
                total += 1
    return total


def search(n, seconds_seed=1, iterations=60000):
    rng = random.Random(1000 * n + seconds_seed)
    # Start from the odd-number construction that does well for small n.
    start = list(range(-(n - 1), n, 2))[:n]
    while len(start) < n:
        start.append(start[-1] + 2)
    best = set(start)
    best_score = score(best)
    cur = set(best)
    cur_score = best_score
    lo, hi = -4 * n - 40, 4 * n + 40
    for it in range(iterations):
        temp = max(0.02, 1.5 * (1 - it / iterations))
        out = rng.choice(tuple(cur))
        inn = rng.randint(lo, hi)
        if inn in cur:
            continue
        trial = (cur - {out}) | {inn}
        trial_score = score(trial)
        delta = trial_score - cur_score
        if delta >= 0 or rng.random() < math.exp(delta / temp):
            cur, cur_score = trial, trial_score
            if cur_score > best_score:
                best, best_score = set(cur), cur_score
    return sorted(best), best_score


if __name__ == "__main__":
    results = []
    for n in range(10, 31):
        s, sc = search(n, iterations=25000)
        assert recount(s) == sc, (n, s, sc, recount(s))
        results.append({"n": n, "score": sc, "set": s, "recount": recount(s)})
        print(f"n={n} score={sc} set={s}")
    with open("power_of_two_pair_sums_results.json", "w") as f:
        json.dump(results, f, indent=2)
