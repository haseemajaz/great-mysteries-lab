#!/usr/bin/env python3
"""Exact finite check tied to Hilbert problem 8(b).

Scope, stated plainly:
- Verify Goldbach for every even n with 4 <= n <= LIMIT.
- Count twin prime pairs (p, p+2) with p+2 <= LIMIT.
- Count pi(LIMIT).
All arithmetic is exact integer arithmetic. Primality from a sieve is
cross-checked against trial division for every integer up to LIMIT, and
every Goldbach witness pair is rechecked by trial division.
This proves nothing beyond LIMIT. It does not prove Goldbach, the twin
prime conjecture, or the Riemann hypothesis.
AI help declared: this script was drafted with AI assistance for the
Great Mysteries Lab. Cost: 0 dollars. Claim beyond range: none.
"""

import json
import math
from pathlib import Path

LIMIT = 20000


def sieve(limit):
    is_prime = bytearray(b"\x01") * (limit + 1)
    is_prime[0:2] = b"\x00\x00"
    for p in range(2, int(limit**0.5) + 1):
        if is_prime[p]:
            step = p
            start = p * p
            is_prime[start : limit + 1 : step] = b"\x00" * (
                ((limit - start) // step) + 1
            )
    return is_prime


def is_prime_trial(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    r = int(math.isqrt(n))
    d = 3
    while d <= r:
        if n % d == 0:
            return False
        d += 2
    return True


def main():
    is_prime = sieve(LIMIT)
    primes = [n for n in range(2, LIMIT + 1) if is_prime[n]]

    # Cross-check 1: sieve agrees with trial division everywhere in range.
    for n in range(0, LIMIT + 1):
        assert bool(is_prime[n]) == is_prime_trial(n), n

    # Goldbach: count unordered representations n = p + q, p <= q, both prime.
    min_reps = None
    min_reps_at = []
    max_reps = 0
    max_reps_at = []
    total_reps = 0
    failures = []
    first_witness = {}
    for n in range(4, LIMIT + 1, 2):
        reps = 0
        witness = None
        for p in primes:
            if p > n // 2:
                break
            q = n - p
            if is_prime[q]:
                reps += 1
                if witness is None:
                    witness = (p, q)
        if reps == 0:
            failures.append(n)
        else:
            # Cross-check 2: witness sums to n and both parts are prime
            # by the independent trial-division test.
            p, q = witness
            assert p + q == n
            assert is_prime_trial(p) and is_prime_trial(q)
            if n in (4, 100, 1000, 10000, 20000):
                first_witness[str(n)] = [p, q]
        total_reps += reps
        if min_reps is None or reps < min_reps:
            min_reps = reps
            min_reps_at = [n]
        elif reps == min_reps:
            min_reps_at.append(n)
        if reps > max_reps:
            max_reps = reps
            max_reps_at = [n]
        elif reps == max_reps:
            max_reps_at.append(n)

    twin_pairs = [
        [p, p + 2] for p in primes if p + 2 <= LIMIT and is_prime[p + 2]
    ]
    # Cross-check 3: every twin pair rechecked by trial division.
    for p, q in twin_pairs:
        assert q - p == 2
        assert is_prime_trial(p) and is_prime_trial(q)

    results = {
        "problem": "Hilbert 8(b): Goldbach and twin primes, finite range only",
        "limit": LIMIT,
        "goldbach_even_n_checked": len(range(4, LIMIT + 1, 2)),
        "goldbach_failures_in_range": failures,
        "goldbach_total_unordered_representations": total_reps,
        "goldbach_min_representations": min_reps,
        "goldbach_min_representations_at_first_10": min_reps_at[:10],
        "goldbach_max_representations": max_reps,
        "goldbach_max_representations_at": max_reps_at,
        "goldbach_first_witness_examples": first_witness,
        "pi_limit": len(primes),
        "largest_prime_at_or_below_limit": primes[-1],
        "twin_prime_pairs_with_upper_at_or_below_limit": len(twin_pairs),
        "largest_twin_pair_in_range": twin_pairs[-1] if twin_pairs else None,
        "exact_checks": [
            "sieve primality equals trial division for all n in [0, LIMIT]",
            "every Goldbach first witness rechecked by trial division and p + q = n",
            "every twin pair rechecked by trial division and q - p = 2",
        ],
        "claim_beyond_range": "none",
        "cost_usd": 0,
    }

    out = Path(__file__).with_name("results.json")
    out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
