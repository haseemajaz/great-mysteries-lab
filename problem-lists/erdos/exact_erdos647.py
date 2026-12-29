#!/usr/bin/env python3
"""Exact small computation tied to Erdos problem 647.

Question (board, 28 Dec 2026): tau(n) = number of divisors of n.
Is there n > 24 with max_{m < n} (m + tau(m)) <= n + 2 ?

This script computes tau(m) exactly by sieve for m up to N, forms the
prefix maximum M(n) = max_{m < n} (m + tau(m)), and records every
n in (24, N] meeting the condition, plus the smallest margin
M(n) - (n + 2) over that range. A second, independent divisor count
by trial division cross-checks tau on m <= 2000 and on every m that
attains a prefix record. Exact integer arithmetic throughout.

Scope limit: this is a finite check to N only. Published searches
reported in December 2026 reach far larger bounds, so no novelty,
no resolution and no lower-bound claim is made here.
"""
import json
import math
import os
import time

N = 5_000_000


def tau_sieve(n):
    tau = [0] * (n + 1)
    for d in range(1, n + 1):
        step = d
        for multiple in range(d, n + 1, step):
            tau[multiple] += 1
    return tau


def tau_trial(m):
    count = 0
    r = int(math.isqrt(m))
    for d in range(1, r + 1):
        if m % d == 0:
            count += 1 if d * d == m else 2
    return count


def main():
    start = time.time()
    tau = tau_sieve(N)

    # Independent cross-check on a prefix.
    prefix_checked = 2000
    for m in range(1, prefix_checked + 1):
        assert tau[m] == tau_trial(m), m

    hits = []
    best_margin = None
    best_n = None
    best_m = None
    prefix_max = -1
    prefix_argmax = None
    records = []
    # n runs 2..N; before testing n, fold m = n-1 into the prefix max,
    # so prefix_max = max_{m < n} (m + tau(m)).
    for n in range(2, N + 1):
        m = n - 1
        value = m + tau[m]
        if value > prefix_max:
            prefix_max = value
            prefix_argmax = m
            records.append(m)
        if n > 24:
            margin = prefix_max - (n + 2)
            if margin <= 0:
                hits.append(n)
            if best_margin is None or margin < best_margin:
                best_margin = margin
                best_n = n
                best_m = prefix_argmax

    # Cross-check tau at every prefix-record m by trial division.
    for m in records:
        assert tau[m] == tau_trial(m), m

    result = {
        "problem": "Erdos 647",
        "question": "exists n > 24 with max_{m<n} (m + tau(m)) <= n + 2",
        "N_checked_inclusive": N,
        "range_checked": "25 <= n <= 5000000",
        "hits": hits,
        "hit_count": len(hits),
        "smallest_margin_M_minus_n_plus_2": best_margin,
        "margin_attained_at_n": best_n,
        "prefix_argmax_m_at_that_n": best_m,
        "tau_of_that_m": tau[best_m],
        "prefix_max_at_that_n": best_m + tau[best_m],
        "prefix_records_count": len(records),
        "cross_check": {
            "method": "trial division divisor count",
            "prefix_m_checked": prefix_checked,
            "all_prefix_record_m_checked": len(records),
            "all_agree": True,
        },
        "known_small_case_note": "n <= 24 excluded by the problem statement; not tested as hits",
        "claim": "none beyond the finite range above; no resolution, no novelty claim",
        "runtime_seconds": round(time.time() - start, 3),
    }
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
        fh.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
