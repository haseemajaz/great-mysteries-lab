#!/usr/bin/env python3
"""Exact count of primes of form n^2+1 for 1 <= n <= 100000.

AI declared: this code was written with AI assistance for Great Mysteries Lab.
Solved 0, claims 0. This is a finite check, not a proof of infinitude.

Two independent primality methods must agree on every n:
  A) deterministic Miller-Rabin for integers below 2^64
  B) trial division by all sieve primes up to sqrt(n^2+1) <= 100001
Heuristic: Bateman-Horn prediction C * integral_2^N dt / log(t^2+1),
with C = 1.372813462818... (equivalently about 0.6864067 * Li(N)).
"""
import hashlib
import json
import math
from pathlib import Path

N = 100000
C_BH = 1.372813462818


def miller_rabin_deterministic(m: int) -> bool:
    if m < 2:
        return False
    small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for p in small:
        if m % p == 0:
            return m == p
    d = m - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    # Deterministic for m < 2^64.
    for a in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]:
        x = pow(a, d, m)
        if x in (1, m - 1):
            continue
        for _ in range(s - 1):
            x = (x * x) % m
            if x == m - 1:
                break
        else:
            return False
    return True


def sieve_primes(limit: int):
    is_p = bytearray(b"\x01") * (limit + 1)
    is_p[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if is_p[i]:
            step = i
            start = i * i
            is_p[start:limit + 1:step] = b"\x00" * ((limit - start) // step + 1)
    return [i for i, v in enumerate(is_p) if v]


PRIMES = sieve_primes(N + 1)


def trial_division(m: int) -> bool:
    if m < 2:
        return False
    r = int(math.isqrt(m))
    for p in PRIMES:
        if p > r:
            break
        if m % p == 0:
            return m == p
    return True


def heuristic(n_max: int) -> float:
    # Simpson integral of dt / log(t^2+1) from 2 to n_max, even step count.
    a, b, steps = 2.0, float(n_max), 200000
    h = (b - a) / steps
    total = 1.0 / math.log(a * a + 1) + 1.0 / math.log(b * b + 1)
    for i in range(1, steps):
        t = a + i * h
        total += (4 if i % 2 else 2) / math.log(t * t + 1)
    return C_BH * total * h / 3.0


def main() -> None:
    hits_a = []
    hits_b = []
    for n in range(1, N + 1):
        m = n * n + 1
        if miller_rabin_deterministic(m):
            hits_a.append(n)
        if trial_division(m):
            hits_b.append(n)
    assert hits_a == hits_b, "independent methods disagree"
    pred = heuristic(N)
    subranges = []
    for lo in range(1, N + 1, 10000):
        hi = min(lo + 9999, N)
        count = sum(1 for n in hits_a if lo <= n <= hi)
        subranges.append({"n_lo": lo, "n_hi": hi, "count": count})
    digest = hashlib.sha256(
        ",".join(str(n) for n in hits_a).encode()
    ).hexdigest()
    results = {
        "ai_declared": True,
        "solved": 0,
        "claims": 0,
        "cost_usd": 0,
        "problem": "Landau fourth problem, primes of form n^2+1",
        "range": {"n_lo": 1, "n_hi": N, "inclusive": True},
        "count_primes_n2_plus_1": len(hits_a),
        "first_n": hits_a[:20],
        "last_n": hits_a[-5:],
        "largest_prime_found": hits_a[-1] ** 2 + 1,
        "methods_agree": True,
        "method_a": "deterministic Miller-Rabin for integers below 2^64",
        "method_b": "trial division by sieve primes up to sqrt(n^2+1)",
        "n_list_sha256": digest,
        "heuristic": {
            "name": "Bateman-Horn for f(t)=t^2+1",
            "constant_C": C_BH,
            "formula": "C * integral_2^N dt / log(t^2+1)",
            "prediction": pred,
            "observed_over_predicted": len(hits_a) / pred,
            "difference_observed_minus_predicted": len(hits_a) - pred,
        },
        "subranges_10000": subranges,
        "note": "Finite exact count only. It does not prove infinitely many such primes.",
    }
    out = Path(__file__).with_name("results.json")
    out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
