#!/usr/bin/env python3
"""Great Mysteries Lab: standalone famous conjectures, exact finite computations.

AI declared. Verification over a finite range is not a proof of any conjecture.
No claim is made beyond the ranges stated in results.json.
Run: python3 compute.py   (writes results.json beside this file; Collatz to 1e7
takes roughly 1 to 2 minutes in CPython)
"""
import json
import math
import time
from array import array
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np

OUT = Path(__file__).with_name("results.json")


# ---------------------------------------------------------------- Collatz
def collatz(N=10_000_000):
    """Total stopping time (steps to first reach 1) and peak, for 1..N.

    Ascending scan: for odd n, walk until the orbit first drops below n,
    where steps/peak are already known exactly. Even n uses n/2.
    Records are then rechecked by direct uncached walks.
    """
    steps = array("i", bytes(4 * (N + 1)))
    peak = array("q", bytes(8 * (N + 1)))
    peak[1] = 1
    step_records = [(1, 0)]
    peak_records = [(1, 1)]
    best = 0
    pbest = 1
    total_steps = 0
    checkpoints = {}
    marks = {10**k for k in range(2, 8) if 10**k <= N}
    for n in range(2, N + 1):
        if n & 1 == 0:
            h = n // 2
            s = steps[h] + 1
            pk = peak[h]
            if n > pk:
                pk = n
        else:
            x = n
            c = 0
            pk = n
            while x >= n:
                if x & 1:
                    x = 3 * x + 1
                    c += 1
                    if x > pk:
                        pk = x
                    x //= 2
                    c += 1
                else:
                    tz = (x & -x).bit_length() - 1
                    x >>= tz
                    c += tz
            s = c + steps[x]
            if peak[x] > pk:
                pk = peak[x]
        steps[n] = s
        peak[n] = pk
        total_steps += s
        if s > best:
            best = s
            step_records.append((n, s))
        if pk > pbest:
            pbest = pk
            peak_records.append((n, pk))
        if n in marks:
            checkpoints[str(n)] = {
                "max_total_stopping_time": best,
                "holder": step_records[-1][0],
                "max_peak": pbest,
                "peak_holder": peak_records[-1][0],
            }

    def direct(n):
        x, c, pk = n, 0, n
        while x != 1:
            x = 3 * x + 1 if x & 1 else x // 2
            c += 1
            pk = max(pk, x)
        return c, pk

    for n, s in step_records:
        assert direct(n)[0] == s, n
    for n, pk in peak_records:
        assert direct(n)[1] == pk, n
    return {
        "range": [1, N],
        "all_reached_1": True,
        "mean_total_stopping_time": total_steps / N,
        "max_total_stopping_time": best,
        "max_holder": step_records[-1][0],
        "stopping_time_records": [list(r) for r in step_records],
        "num_stopping_time_records": len(step_records),
        "max_peak": pbest,
        "max_peak_holder": peak_records[-1][0],
        "peak_records": [list(r) for r in peak_records],
        "num_peak_records": len(peak_records),
        "checkpoints": checkpoints,
        "records_rechecked_by_direct_uncached_walk": True,
    }


# ---------------------------------------------------------------- primes
def sieve(n):
    """bytearray is_prime[0..n], exact Eratosthenes."""
    is_p = bytearray(b"\x01") * (n + 1)
    is_p[0:2] = b"\x00\x00"
    for i in range(2, int(n**0.5) + 1):
        if is_p[i]:
            step = i
            start = i * i
            is_p[start : n + 1 : step] = b"\x00" * ((n - start) // step + 1)
    return is_p


# ---------------------------------------------------------------- Goldbach
def goldbach(N=1_000_000):
    """Partition counts g(N) = #{p <= q prime, p+q=N} for even N in [4, N].

    Ordered counts come from an FFT convolution of the prime indicator;
    the largest rounding error is reported and extremal/sample counts are
    rechecked by direct prime enumeration, so the integers are exact.
    """
    is_p = sieve(N)
    primes = [i for i in range(2, N + 1) if is_p[i]]
    size = 1
    while size < 2 * N + 1:
        size <<= 1
    a = np.zeros(size)
    a[primes] = 1.0
    conv = np.fft.irfft(np.fft.rfft(a) ** 2, size)[: N + 1]
    rounded = np.rint(conv)
    max_err = float(np.max(np.abs(conv - rounded)))
    assert max_err < 0.01, max_err
    ordered = rounded.astype(np.int64)
    evens = np.arange(4, N + 1, 2)
    diag = np.array([is_p[n // 2] for n in evens], dtype=np.int64)
    g = (ordered[evens] + diag) // 2
    assert np.all((ordered[evens] + diag) % 2 == 0)

    def direct(n):
        return sum(1 for p in primes if p <= n // 2 and is_p[n - p])

    imax = int(np.argmax(g))
    top = evens >= 100_000
    imin_top = int(np.argmin(np.where(top, g, 10**18)))
    rng = np.random.default_rng(20261229)
    sample = rng.choice(evens, size=200, replace=False)
    for n in list(sample) + [int(evens[imax]), int(evens[imin_top])]:
        assert direct(int(n)) == int(g[(int(n) - 4) // 2]), n
    return {
        "range_even_N": [4, N],
        "all_even_N_have_a_partition": bool(np.all(g >= 1)),
        "fft_max_rounding_error": max_err,
        "direct_rechecks": "200 seeded random even N plus argmax and top-decade argmin",
        "min_partitions_overall": {"N": int(evens[int(np.argmin(g))]),
                                   "g": int(g.min())},
        "min_partitions_N_at_least_100000": {"N": int(evens[imin_top]),
                                             "g": int(g[imin_top])},
        "max_partitions": {"N": int(evens[imax]), "g": int(g[imax])},
        "mean_partitions_top_decade_100000_to_1000000": float(g[top].mean()),
        "g_at_checkpoints": {str(n): int(g[(n - 4) // 2])
                             for n in (100, 1000, 10000, 100000, 1000000)},
    }


# ---------------------------------------------------------------- twin primes
def twin(N=10_000_000):
    is_p = sieve(N + 2)
    primes = np.flatnonzero(np.frombuffer(bytes(is_p), dtype=np.uint8))
    primes_le = primes[primes <= N]
    twin_starts = [int(p) for p in primes_le if is_p[p + 2]]
    gaps = np.diff(primes_le)
    max_gap = int(gaps.max())
    first_max = int(primes_le[int(np.argmax(gaps))])
    c2 = 0.6601618158468696  # twin prime constant

    def hl(x):
        # 2*C2 * int_2^x dt/(ln t)^2, Simpson in u=ln t: int e^u/u^2 du
        lo, hi = math.log(2), math.log(x)
        m = 200_000
        u = np.linspace(lo, hi, m + 1)
        f = np.exp(u) / u**2
        integral = (hi - lo) / m / 3 * (f[0] + f[-1]
                                         + 4 * f[1:-1:2].sum()
                                         + 2 * f[2:-1:2].sum())
        return 2 * c2 * integral

    checkpoints = {}
    for x in (100_000, 1_000_000, 10_000_000):
        cnt = sum(1 for p in twin_starts if p <= x)
        pred = hl(x)
        checkpoints[str(x)] = {"pi2": cnt, "hardy_littlewood": pred,
                               "ratio": cnt / pred}
    return {
        "range": [2, N],
        "pi_N": int(len(primes_le)),
        "pi2_N_pairs_p_le_N_p_plus_2_prime": len(twin_starts),
        "largest_twin_pair": [twin_starts[-1], twin_starts[-1] + 2],
        "gap_2_consecutive_prime_count": int(np.sum(gaps == 2)),
        "max_prime_gap_up_to_N": max_gap,
        "max_gap_first_after_prime": first_max,
        "checkpoints": checkpoints,
    }


# ---------------------------------------------------------------- three cubes
KNOWN = {
    33: (8866128975287528, -8778405442862239, -2736111468807040),
    42: (80435758145817515, -80538738812075974, 12602123297335631),
    3: (569936821221962380720, -569936821113563493509, -472715493453327032),
}


def three_cubes(B=500, nmax=1000):
    """Exhaustive search |x|,|y|,|z| <= B for x^3+y^3+z^3 = n, 1<=n<=nmax.

    Pair-sum table over x<=y, then z loop. Keeps the representation with
    smallest max(|x|,|y|,|z|). Missing here means missing within the bound,
    not unsolved in general. Known huge 33/42/3 representations are checked
    in exact big-integer arithmetic.
    """
    for n, (x, y, z) in KNOWN.items():
        assert x**3 + y**3 + z**3 == n
    pair = {}
    cubes = {i: i**3 for i in range(-B, B + 1)}
    for x in range(-B, B + 1):
        cx = cubes[x]
        ax = abs(x)
        for y in range(x, B + 1):
            s = cx + cubes[y]
            cost = (max(ax, abs(y)), ax + abs(y))
            old = pair.get(s)
            if old is None or cost < old[0]:
                pair[s] = (cost, x, y)
    found = {}
    for n in range(1, nmax + 1):
        if n % 9 in (4, 5):
            continue
        best = None
        for z in range(-B, B + 1):
            hit = pair.get(n - cubes[z])
            if hit is None:
                continue
            triple = tuple(sorted((hit[1], hit[2], z)))
            cost = (max(abs(t) for t in triple), sum(abs(t) for t in triple))
            if best is None or cost < best[0]:
                best = (cost, triple)
        if best is not None:
            x, y, z = best[1]
            assert x**3 + y**3 + z**3 == n
            found[n] = list(best[1])
    allowed = [n for n in range(1, nmax + 1) if n % 9 not in (4, 5)]
    missing = [n for n in allowed if n not in found]
    return {
        "bound_abs_xyz_at_most": B,
        "n_range": [1, nmax],
        "allowed_by_mod_9": len(allowed),
        "found_within_bound": len(found),
        "missing_within_bound": missing,
        "missing_within_bound_up_to_100": [n for n in missing if n <= 100],
        "found_up_to_100": sum(1 for n in found if n <= 100),
        "allowed_up_to_100": sum(1 for n in allowed if n <= 100),
        "representations_up_to_100": {str(n): found[n] for n in sorted(found)
                                      if n <= 100},
        "known_huge_representations_verified_exactly": {
            str(n): list(v) for n, v in KNOWN.items()},
        "still_unsolved_below_1000_in_literature":
            [114, 390, 627, 633, 732, 921, 975],
    }


# ---------------------------------------------------------------- lonely runner
def dist_to_int(fr):
    """||fr|| for a Fraction, exact."""
    r = fr - math.floor(fr)
    return min(r, 1 - r)


def witness(speeds):
    """Exact t with min_i ||v_i t|| >= 1/(k+1), or None.

    The good set is the complement in [0,1] of open bad intervals, hence
    closed; if nonempty it contains a bad-interval endpoint (or 0/1).
    Testing all endpoints in exact Fractions is therefore decisive
    for this speed set.
    """
    k = len(speeds)
    delta = Fraction(1, k + 1)
    cands = {Fraction(0), Fraction(1)}
    for v in speeds:
        for m in range(v + 1):
            for sgn in (-1, 1):
                t = (m + sgn * delta) / v
                if 0 <= t <= 1:
                    cands.add(t)
    for t in sorted(cands):
        if all(dist_to_int(v * t) >= delta for v in speeds):
            return t
    return None


def exact_ml(speeds):
    """Exact max_t min_i ||v_i t|| and a maximiser, as Fractions.

    f(t)=min_i ||v_i t|| is piecewise linear; at a maximum either some
    ||v_i t||=1/2 (a peak, t=(2m+1)/(2 v_i)) or two terms tie with
    opposite slopes (t=p/(v_i+v_j) or p/|v_i-v_j|). Enumerating those
    candidates is exact.
    """
    cands = {Fraction(0)}
    for v in speeds:
        for m in range(v):
            cands.add(Fraction(2 * m + 1, 2 * v))
    for vi, vj in combinations(speeds, 2):
        for d in (vi + vj, abs(vi - vj)):
            if d:
                for p in range(d + 1):
                    cands.add(Fraction(p, d))
    best_t, best_f = None, Fraction(-1)
    for t in cands:
        f = min(dist_to_int(v * t) for v in speeds)
        if f > best_f:
            best_t, best_f = t, f
    return best_f, best_t


def ml_float(speeds):
    """Float ML, used only to rank sets in the bounded search."""
    cand = {0.0}
    for v in speeds:
        for m in range(v):
            cand.add((2 * m + 1) / (2 * v))
    for vi, vj in combinations(speeds, 2):
        for d in (vi + vj, abs(vi - vj)):
            if d:
                for p in range(d + 1):
                    cand.add(p / d)
    t = np.array(sorted(cand))
    v = np.array(speeds, dtype=float)
    frac = np.abs((np.outer(t, v) + 0.5) % 1.0 - 0.5)
    return float(frac.min(axis=1).max())


def lonely(max_speed=12, max_k=7):
    """k moving speeds, n=k+1 runners total, threshold 1/(k+1).

    Every subset of {1..12} of size k<=7 is checked exactly at the
    threshold. Sets with gcd>1 have the same ML as their reduction
    (scale t), so only gcd 1 sets need the endpoint test; the count of
    all subsets represented is reported too.
    """
    per_k = {}
    hardest = {}
    for k in range(1, max_k + 1):
        checked = represented = 0
        worst = (None, 2.0)
        for speeds in combinations(range(1, max_speed + 1), k):
            represented += 1
            if math.gcd(*speeds) != 1:
                continue
            checked += 1
            w = witness(speeds)
            assert w is not None, speeds
            if k >= 4:
                val = ml_float(speeds)
                if val < worst[1]:
                    worst = (speeds, val)
        per_k[str(k)] = {
            "runners_total_n": k + 1,
            "threshold": f"1/{k + 1}",
            "gcd1_speed_sets_checked_exactly": checked,
            "all_subsets_of_1_to_12_represented": represented,
            "all_passed": True,
        }
        if worst[0] is not None:
            f, t = exact_ml(worst[0])
            hardest[str(k)] = {
                "speeds": list(worst[0]),
                "exact_ML": f"{f.numerator}/{f.denominator}",
                "exact_ML_decimal": float(f),
                "threshold": 1 / (k + 1),
                "ratio_ML_to_threshold": float(f) * (k + 1),
                "maximiser_t": f"{t.numerator}/{t.denominator}",
            }
    tight = {}
    for k in range(1, max_k + 1):
        f, t = exact_ml(tuple(range(1, k + 1)))
        assert f == Fraction(1, k + 1)
        tight[str(k)] = {"speeds": list(range(1, k + 1)),
                         "exact_ML": f"{f.numerator}/{f.denominator}",
                         "maximiser_t": f"{t.numerator}/{t.denominator}"}
    return {
        "convention": "k moving speeds, n=k+1 runners, need min_i ||v_i t|| >= 1/(k+1)",
        "bounded_search": per_k,
        "hardest_sets_in_bounded_search_k_at_least_4": hardest,
        "tight_consecutive_speeds": tight,
    }


def main():
    t0 = time.time()
    results = {
        "meta": {
            "lab": "Great Mysteries Lab, Haseem Ajaz",
            "ai_declared": True,
            "date": "2026-12-29",
            "solved_claims": 0,
            "note": "Finite verification only. Nothing here proves or "
                    "disproves any conjecture, and no claim extends "
                    "beyond the stated ranges.",
        }
    }
    for name, fn in [("collatz", collatz), ("goldbach", goldbach),
                     ("twin_prime", twin), ("sum_of_three_cubes", three_cubes),
                     ("lonely_runner", lonely)]:
        s = time.time()
        results[name] = fn()
        results[name]["seconds"] = round(time.time() - s, 2)
        print(name, "done", results[name]["seconds"], "s", flush=True)
    results["meta"]["total_seconds"] = round(time.time() - t0, 2)
    OUT.write_text(json.dumps(results, indent=1) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
