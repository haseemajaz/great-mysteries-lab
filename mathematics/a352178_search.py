"""OEIS A352178 round two: search for a 22-element set with 45 or more
power-of-two pair sums.

Definition: a(n) is the maximum, over sets of n distinct integers, of the
number of pairs i < j whose sum is a power of two (1, 2, 4, 8, ...).
Context supplied for this round: a(21) = 41 exact, a(22) unknown, lower
bound 44 from consecutive odd sets. This script does three things:

1. Encodes known construction families and scores them exactly, for
   n = 21 and n = 22, including exhaustive shift ranges with tail
   arguments for consecutive odds and consecutive integers.
2. Runs a heuristic search (simulated annealing with incremental
   scoring, greedy and structured seeds, many restarts, then exact
   1-swap hill climbing) over the pool -256..256, plus a wider pool
   phase over -1024..1024, looking for a 22-set scoring 45 or more.
3. Verifies the best set with three independent scoring implementations
   and checks exact k-swap local optimality of the consecutive odd set
   over all integers (see k_swap_check for the finite candidate proof).

A heuristic failure to find 45 is not a proof that a(22) = 44. The only
exact statements made are the restricted-family and local-optimality
results, each stated with its scope.

AI declaration: directed by Muhammad Haseem Ajaz, AI assistance
Muse (Meta AI), 2026-12-26. Local computation only, $0.
"""

import argparse
import itertools
import json
import math
import os
import random
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "a352178_round2.json")

AI_DECLARATION = (
    "Directed by Muhammad Haseem Ajaz, AI assistance Muse (Meta AI), "
    "2026-12-26."
)


# ----------------------------------------------------------------------
# Scoring: three independent implementations.
# ----------------------------------------------------------------------

def is_power_of_two(v):
    return v > 0 and (v & (v - 1)) == 0


def score_a(s):
    """Implementation A: enumerate all pairs, bit trick on the sum."""
    return sum(
        1 for a, b in itertools.combinations(sorted(s), 2)
        if is_power_of_two(a + b)
    )


def pair_list(s):
    return [
        [a, b, a + b]
        for a, b in itertools.combinations(sorted(s), 2)
        if is_power_of_two(a + b)
    ]


def score_b(s):
    """Implementation B: for each a, look up partners P - a in the set."""
    st = set(s)
    total = 0
    for a in s:
        p = 1
        while p <= 1 << 24:
            if p - a > a and (p - a) in st:
                total += 1
            p *= 2
    return total


def score_c(s):
    """Implementation C: count pair sums with a Counter, sum over powers."""
    counts = Counter(
        a + b for a, b in itertools.combinations(sorted(s), 2)
    )
    total = 0
    p = 1
    while p <= 1 << 24:
        total += counts.get(p, 0)
        p *= 2
    return total


def verified_score(s):
    a, b, c = score_a(s), score_b(s), score_c(s)
    assert a == b == c, (s, a, b, c)
    return a


# ----------------------------------------------------------------------
# Construction families.
# ----------------------------------------------------------------------

def odd_block(start, size):
    return [start + 2 * i for i in range(size)]


def block_internal_score(start, size):
    return score_a(odd_block(start, size))


def cross_odd_blocks(s1, size1, s2, size2):
    """Cross pairs between two odd blocks, counted by interval overlap.

    A cross pair a in block1, b in block2 with a + b = P (P an even
    power of two) needs a in [P - max2, P - min2] intersected with
    block1. Counting odd integers in that intersection is O(1) per P.
    """
    lo1, hi1 = s1, s1 + 2 * (size1 - 1)
    lo2, hi2 = s2, s2 + 2 * (size2 - 1)
    total = 0
    p = 2
    while p <= hi1 + hi2:
        lo = max(lo1, p - hi2)
        hi = min(hi1, p - lo2)
        if lo <= hi:
            first_odd = lo if lo % 2 else lo + 1
            if first_odd <= hi:
                total += (hi - first_odd) // 2 + 1
        p *= 2
    return total


def ap_score(start, step, n):
    """Score of an arithmetic progression via pair-sum multiplicities.

    Pair sums are 2*start + step*t where t = i + j for indices
    0 <= i < j < n, so t ranges over 1..2n-3 with a known multiplicity.
    """
    mult = [0] * (2 * n - 2)
    for i in range(n):
        for j in range(i + 1, n):
            mult[i + j] += 1
    total = 0
    p = 1
    max_sum = 2 * start + step * (2 * n - 3)
    while p <= max_sum:
        num = p - 2 * start
        if num % step == 0:
            t = num // step
            if 1 <= t <= 2 * n - 3:
                total += mult[t]
        p *= 2
    return total


def family_result(best_score, best_params, best_set, evaluated, scope):
    return {
        "best_score": best_score,
        "best_params": best_params,
        "best_set": sorted(best_set),
        "pair_list": pair_list(best_set),
        "pair_count_check": verified_score(best_set),
        "evaluated": evaluated,
        "scope": scope,
    }


def constructions(n):
    out = {}

    # Consecutive odds, all shifts in a wide range. Tail argument:
    # start <= -(2n-1) makes every element <= -1, score 0. Start > 2n-5
    # makes the pair-sum interval [2s+2, 2s+4n-6] lie above its own
    # width 4n-8, so it contains at most one power of two (consecutive
    # powers P, 2P differ by P), giving score at most floor(n/2).
    # The searched range covers every shift that could beat that.
    best = (-1, None, None)
    evaluated = 0
    argbest_starts = []
    for s in range(-201, 202, 2):
        s_odd = s if s % 2 else s + 1
        cand = odd_block(s_odd, n)
        v = score_a(cand)
        evaluated += 1
        if v > best[0]:
            best = (v, {"start": s_odd}, cand)
            argbest_starts = [s_odd]
        elif v == best[0]:
            argbest_starts.append(s_odd)
    res = family_result(
        best[0], best[1], best[2], evaluated,
        "Exhaustive over all shifts: searched odd starts in [-201, 201]; "
        "starts <= -(2n-1) score 0 and starts > 2n-5 score at most "
        "floor(n/2) by the one-power-in-interval argument in the code, "
        "so the maximum over all consecutive odd sets is exact.",
    )
    res["all_argbest_starts"] = argbest_starts
    out["consecutive_odds"] = res

    # Consecutive integers, all shifts. Tail argument: start <= -n
    # makes every element <= -1, score 0. Start >= n makes the pair-sum
    # interval [2s+1, 2s+2n-3] lie above its width 2n-4, so at most one
    # power of two, score at most floor(n/2).
    best = (-1, None, None)
    evaluated = 0
    argbest_starts = []
    for s in range(-201, 202):
        cand = list(range(s, s + n))
        v = score_a(cand)
        evaluated += 1
        if v > best[0]:
            best = (v, {"start": s}, cand)
            argbest_starts = [s]
        elif v == best[0]:
            argbest_starts.append(s)
    res = family_result(
        best[0], best[1], best[2], evaluated,
        "Exhaustive over all shifts: searched starts in [-201, 201]; "
        "starts <= -n score 0 and starts >= n score at most floor(n/2) "
        "by the one-power-in-interval argument in the code, so the "
        "maximum over all consecutive integer sets is exact.",
    )
    res["all_argbest_starts"] = argbest_starts
    out["consecutive_integers"] = res

    # Symmetric intervals and symmetric parity classes, explicit variants.
    variants = {}
    half = n // 2
    variants["centered_interval"] = list(range(-half, n - half))
    variants["centered_interval_shifted"] = list(range(-half + 1, n - half + 1))
    odds_sym = []
    k = 1
    while len(odds_sym) < n:
        odds_sym.extend([-k, k])
        k += 2
    variants["symmetric_odds"] = sorted(odds_sym[:n])
    variants["symmetric_odds_plus"] = sorted(odds_sym[: n - 1] + [k])
    evens_sym = [0]
    k = 2
    while len(evens_sym) < n:
        evens_sym.extend([-k, k])
        k += 2
    variants["symmetric_evens"] = sorted(evens_sym[:n])
    scored = {name: (score_a(s), sorted(s)) for name, s in variants.items()}
    best_name = max(scored, key=lambda name: scored[name][0])
    out["symmetric_variants"] = family_result(
        scored[best_name][0], {"variant": best_name},
        scored[best_name][1], len(variants),
        "Explicit variants only: " + ", ".join(
            "%s=%d" % (name, scored[name][0]) for name in sorted(scored)
        ) + ".",
    )

    # Arithmetic progressions over a parameter box, scored by the
    # multiplicity formula and spot-verified against direct scoring.
    best = (-1, None, None)
    evaluated = 0
    for step in range(1, 65):
        for s in range(-512, 513):
            v = ap_score(s, step, n)
            evaluated += 1
            if v > best[0]:
                best = (v, {"start": s, "step": step},
                        [s + step * i for i in range(n)])
    assert ap_score(best[1]["start"], best[1]["step"], n) == score_a(best[2])
    out["arithmetic_progressions"] = family_result(
        best[0], best[1], best[2], evaluated,
        "Exhaustive over step 1..64 and start -512..512 only. Scaling a "
        "set by 2 preserves the score exactly, so scaled copies of the "
        "odd construction (step 4, 8, 16, ...) also attain the same "
        "score; no claim is made for steps above 64 with odd start "
        "outside the box.",
    )

    # Two odd blocks (sizes split every way, starts in a box), scored by
    # internal scores plus the interval-overlap cross count.
    internal = {}
    starts = list(range(-81, 82, 2))
    for size in range(1, n):
        for s in starts:
            internal[(s, size)] = block_internal_score(s, size)
    best = (-1, None, None)
    evaluated = 0
    for size1 in range(1, n):
        size2 = n - size1
        for s1 in starts:
            block1 = odd_block(s1, size1)
            set1 = set(block1)
            for s2 in starts:
                block2 = odd_block(s2, size2)
                if set1 & set(block2):
                    continue
                v = (internal[(s1, size1)] + internal[(s2, size2)]
                     + cross_odd_blocks(s1, size1, s2, size2))
                evaluated += 1
                if v > best[0]:
                    best = (v, {"size1": size1, "start1": s1,
                                "size2": size2, "start2": s2},
                            block1 + block2)
    assert best[0] == score_a(best[2])
    out["two_odd_blocks"] = family_result(
        best[0], best[1], best[2], evaluated,
        "Exhaustive over all size splits and odd starts in [-81, 81] "
        "with disjoint blocks. No claim outside that start box.",
    )

    # Three odd blocks, balanced size splits, ordered starts in a box.
    best = (-1, None, None)
    evaluated = 0
    splits = sorted(set(itertools.permutations(
        [n // 3, n // 3, n - 2 * (n // 3)])))
    starts3 = list(range(-63, 64, 2))
    for sizes in splits:
        for s1 in starts3:
            for s2 in starts3:
                if s2 <= s1 + 2 * (sizes[0] - 1):
                    continue
                for s3 in starts3:
                    if s3 <= s2 + 2 * (sizes[1] - 1):
                        continue
                    blocks = [(s1, sizes[0]), (s2, sizes[1]),
                              (s3, sizes[2])]
                    v = sum(internal[b] for b in blocks)
                    for (sa, za), (sb, zb) in itertools.combinations(
                            blocks, 2):
                        v += cross_odd_blocks(sa, za, sb, zb)
                    evaluated += 1
                    if v > best[0]:
                        cand = []
                        for s, z in blocks:
                            cand.extend(odd_block(s, z))
                        best = (v, {"sizes": list(sizes),
                                    "starts": [s1, s2, s3]}, cand)
    assert best[0] == score_a(best[2])
    out["three_odd_blocks_balanced"] = family_result(
        best[0], best[1], best[2], evaluated,
        "Exhaustive over balanced size splits %s and ordered disjoint "
        "odd starts in [-63, 63]. No claim outside that box or split."
        % (splits,),
    )

    # Multi-scale families.
    # (a) Scaled consecutive odds: score is exactly invariant under
    # scaling by a power of two.
    best = (-1, None, None)
    evaluated = 0
    for scale in (1, 2, 4, 8, 16, 32):
        for s in range(-31, 32, 2):
            cand = [scale * x for x in odd_block(s, n)]
            v = score_a(cand)
            evaluated += 1
            if v > best[0]:
                best = (v, {"scale": scale, "base_start": s}, cand)
    out["scaled_consecutive_odds"] = family_result(
        best[0], best[1], best[2], evaluated,
        "Scales 1..32 (powers of two), base odd starts in [-31, 31]. "
        "Scaling by a power of two preserves every pair-sum power, so "
        "each scale attains the consecutive-odds maximum.",
    )

    # (b) Translate or reflect a half-size odd block: A union (A + t)
    # and A union (-A + t).
    if n % 2 == 0:
        half_n = n // 2
        best = (-1, None, None)
        evaluated = 0
        for s in range(-31, 32, 2):
            block = odd_block(s, half_n)
            for t in range(-160, 161, 2):
                for kind in ("translate", "reflect"):
                    if kind == "translate":
                        other = [x + t for x in block]
                    else:
                        other = [-x + t for x in block]
                    if set(block) & set(other):
                        continue
                    cand = block + other
                    v = score_a(cand)
                    evaluated += 1
                    if v > best[0]:
                        best = (v, {"kind": kind, "block_start": s,
                                    "t": t}, cand)
        out["block_translate_reflect"] = family_result(
            best[0], best[1], best[2], evaluated,
            "Half-size odd block, odd starts in [-31, 31], even shifts "
            "t in [-160, 160], translate and reflect variants.",
        )

    # (c) Two-scale union: an odd block plus a shifted scaled odd block.
    size1 = n // 2
    size2 = n - size1
    best = (-1, None, None)
    evaluated = 0
    for scale in (2, 4, 8):
        for s1 in range(-21, 22, 2):
            block1 = odd_block(s1, size1)
            set1 = set(block1)
            for s2 in range(-21, 22, 2):
                base2 = [scale * x for x in odd_block(s2, size2)]
                for shift in range(-128, 129, 16):
                    block2 = [x + shift for x in base2]
                    if set1 & set(block2):
                        continue
                    cand = block1 + block2
                    v = score_a(cand)
                    evaluated += 1
                    if v > best[0]:
                        best = (v, {"scale": scale, "start1": s1,
                                    "start2": s2, "shift": shift}, cand)
    out["two_scale_union"] = family_result(
        best[0], best[1], best[2], evaluated,
        "Odd block of size %d (starts in [-21, 21]) plus shifted scaled "
        "odd block of size %d, scales 2, 4, 8, shifts in [-128, 128] "
        "step 16." % (size1, size2),
    )

    return out


# ----------------------------------------------------------------------
# Heuristic search: simulated annealing with incremental scoring.
# ----------------------------------------------------------------------

def build_adjacency(lo, hi):
    pool = list(range(lo, hi + 1))
    index = {v: i for i, v in enumerate(pool)}
    adj = [[] for _ in pool]
    for x in pool:
        p = 1
        while p <= 2 * hi + 2:
            y = p - x
            if lo <= y <= hi and y != x:
                adj[index[x]].append(index[y])
            p *= 2
    return pool, index, [tuple(a) for a in adj], [set(a) for a in adj]


def hill_climb(slist, cnt, in_s, adj, adj_set, cur):
    """Exact best 1-swap improvement until a 1-swap local optimum."""
    improved = True
    while improved:
        improved = False
        best_delta = 0
        best_move = None
        for oi, u in enumerate(slist):
            cu = cnt[u]
            for v in range(len(cnt)):
                if in_s[v]:
                    continue
                delta = cnt[v] - (1 if v in adj_set[u] else 0) - cu
                if delta > best_delta:
                    best_delta = delta
                    best_move = (oi, u, v)
        if best_move is not None:
            oi, u, v = best_move
            for w in adj[u]:
                cnt[w] -= 1
            for w in adj[v]:
                cnt[w] += 1
            in_s[u] = 0
            in_s[v] = 1
            slist[oi] = v
            cur += best_delta
            improved = True
    return cur


def greedy_seed(rng, pool, index, adj, lo, hi, n):
    start = rng.randint(max(lo, -64), min(hi, 96))
    chosen = [index[start]]
    in_s = bytearray(len(pool))
    in_s[chosen[0]] = 1
    cnt = [0] * len(pool)
    for w in adj[chosen[0]]:
        cnt[w] += 1
    while len(chosen) < n:
        candidates = [v for v in range(len(pool))
                      if not in_s[v] and cnt[v] > 0]
        if not candidates:
            v = rng.randrange(len(pool))
            while in_s[v]:
                v = rng.randrange(len(pool))
        else:
            # Randomized greedy: pick among the top few by cnt + noise.
            candidates.sort(key=lambda v: cnt[v] + rng.random() * 2.0,
                            reverse=True)
            v = candidates[rng.randrange(min(5, len(candidates)))]
        chosen.append(v)
        in_s[v] = 1
        for w in adj[v]:
            cnt[w] += 1
    return [pool[i] for i in chosen]


def anneal_phase(lo, hi, restarts, iterations, seed_base, structured,
                 checkpoint=None):
    """Simulated annealing restarts over pool [lo, hi], n = 22.

    Incremental scoring: cnt[v] = number of neighbours of v in the
    current set. Swapping u out and v in changes the score by
    cnt[v] - [v adjacent u] - cnt[u], and updating cnt costs O(degree).
    Candidate in-vertices are biased toward neighbours of current
    members; out-vertices are biased toward low cnt by 2-sample minimum.
    """
    n = 22
    pool, index, adj, adj_set = build_adjacency(lo, hi)
    pool_size = len(pool)
    structured_in_pool = [
        [x for x in s if lo <= x <= hi] for s in structured
    ]
    structured_in_pool = [s for s in structured_in_pool if len(s) == n]
    seed_type_counts = Counter()
    restart_best = []
    best_overall = -1
    best_set = None
    distinct_best = Counter()
    total_proposals = 0
    t_start = time.time()

    for r in range(restarts):
        rng = random.Random(seed_base + r)
        kind = r % 6
        if kind == 0:
            init = rng.sample(pool, n)
            kind_name = "random_pool"
        elif kind == 1:
            init = rng.sample(
                list(range(max(lo, -64), min(hi, 96) + 1)), n)
            kind_name = "random_narrow"
        elif kind == 2 and structured_in_pool:
            init = list(rng.choice(structured_in_pool))
            swaps = 1 + (r // 6) % 8
            for _ in range(swaps):
                init[rng.randrange(n)] = rng.randint(lo, hi)
            init = list(dict.fromkeys(init))
            while len(init) < n:
                v = rng.randint(lo, hi)
                if v not in init:
                    init.append(v)
            kind_name = "perturbed_construction"
        elif kind == 3:
            init = greedy_seed(rng, pool, index, adj, lo, hi, n)
            kind_name = "greedy_randomized"
        elif kind == 4:
            odds = [x for x in range(lo, hi + 1) if x % 2]
            init = rng.sample(odds, n)
            kind_name = "random_odds"
        else:
            centre = rng.randint(-32, 32)
            init = rng.sample(
                list(range(max(lo, centre - 48),
                           min(hi, centre + 48) + 1)), n)
            kind_name = "random_window"
        seed_type_counts[kind_name] += 1

        slist = [index[x] for x in init]
        in_s = bytearray(pool_size)
        cnt = [0] * pool_size
        for u in slist:
            in_s[u] = 1
        for u in slist:
            for w in adj[u]:
                cnt[w] += 1
        cur = sum(cnt[u] for u in slist) // 2
        best = cur
        best_snapshot = list(slist)

        # Pre-generated randomness keeps the inner loop fast.
        try:
            import numpy as np
            np_rng = np.random.default_rng(seed_base + r)
            out1 = np_rng.integers(0, n, iterations).tolist()
            out2 = np_rng.integers(0, n, iterations).tolist()
            member = np_rng.integers(0, n, iterations).tolist()
            pick = np_rng.integers(0, pool_size, iterations).tolist()
            mode = np_rng.random(iterations).tolist()
            accept_u = np_rng.random(iterations).tolist()
        except ImportError:
            out1 = [rng.randrange(n) for _ in range(iterations)]
            out2 = [rng.randrange(n) for _ in range(iterations)]
            member = [rng.randrange(n) for _ in range(iterations)]
            pick = [rng.randrange(pool_size) for _ in range(iterations)]
            mode = [rng.random() for _ in range(iterations)]
            accept_u = [rng.random() for _ in range(iterations)]

        for it, (oi, oj, mem, pk, md, au) in enumerate(
                zip(out1, out2, member, pick, mode, accept_u)):
            total_proposals += 1
            if cnt[slist[oj]] < cnt[slist[oi]]:
                oi = oj
            u = slist[oi]
            if md < 0.7:
                neighbours = adj[slist[mem]]
                if not neighbours:
                    continue
                v = neighbours[pk % len(neighbours)]
            else:
                v = pk
            if in_s[v]:
                continue
            delta = cnt[v] - (1 if v in adj_set[u] else 0) - cnt[u]
            if delta < 0:
                temp = 0.55 * (1.0 - it / iterations) + 0.02
                if au >= math.exp(delta / temp):
                    continue
            for w in adj[u]:
                cnt[w] -= 1
            for w in adj[v]:
                cnt[w] += 1
            in_s[u] = 0
            in_s[v] = 1
            slist[oi] = v
            cur += delta
            if cur > best:
                best = cur
                best_snapshot = list(slist)
                if best >= 45:
                    break

        # Polish the annealed best with exact 1-swap hill climbing.
        slist = list(best_snapshot)
        in_s = bytearray(pool_size)
        cnt = [0] * pool_size
        for u in slist:
            in_s[u] = 1
        for u in slist:
            for w in adj[u]:
                cnt[w] += 1
        cur = hill_climb(slist, cnt, in_s, adj, adj_set, best)
        restart_best.append(cur)
        found = tuple(sorted(pool[i] for i in slist))
        assert score_a(found) == cur
        if cur > best_overall:
            best_overall = cur
            best_set = list(found)
            distinct_best = Counter({found: 1})
            if checkpoint is not None:
                checkpoint(best_overall, best_set)
        elif cur == best_overall:
            distinct_best[found] += 1
        if best_overall >= 45:
            break

    return {
        "pool": [lo, hi],
        "pool_size": pool_size,
        "restarts": len(restart_best),
        "iterations_per_restart": iterations,
        "total_proposals": total_proposals,
        "seed_type_counts": dict(seed_type_counts),
        "restart_best_distribution": {
            str(k): v for k, v in sorted(Counter(restart_best).items())
        },
        "restarts_hitting_44": sum(1 for v in restart_best if v >= 44),
        "best_score": best_overall,
        "best_set": best_set,
        "distinct_best_sets_count": len(distinct_best),
        "distinct_best_set_examples": [
            list(s) for s in list(distinct_best)[:25]
        ],
        "runtime_seconds": round(time.time() - t_start, 2),
    }


# ----------------------------------------------------------------------
# Exact k-swap local optimality of the consecutive odd 22-set.
# ----------------------------------------------------------------------

def k_swap_check(s, max_k=5):
    """Prove no swap of at most max_k elements (over all integers)
    improves s, for each k where the argument below closes.

    Facts used, all verified in code:
    - Every vertex of s has degree at least 3 inside s.
    - No integer outside s has 3 or more neighbours in s. Proof: a
      vertex x with two neighbours a, b in s gives two distinct powers
      P = x + a < Q = x + b with Q - P = b - a <= max(s) - min(s) = 42
      and Q >= 2P, so P <= 42. Hence every outside vertex of degree at
      least 2 is P - a for some power P <= 64 and a in s, a finite list
      enumerated in code; its maximum degree is 2. Every other outside
      vertex has degree at most 1.
    - Removing a subset U of size k from s loses
      cost(U) = sum of degrees in U minus edges inside U. The minimum
      cost over all U of size k is computed exhaustively.
    - Adding a set X of k outside vertices gains at most
      sum of degrees into s plus edges inside X, at most
      2k + C(k,2), and at most 2(k-1) + 1 + C(k,2) if some vertex of X
      has degree at most 1 into s.
    So if 2(k-1) + 1 + C(k,2) <= min cost, only X consisting entirely
    of degree-2 candidates could improve, and those finitely many X
    (subsets of the enumerated candidate list) are checked exhaustively
    against every U, with the exact delta formula
    delta = (sum of degrees of X into s) - (edges from X to U)
            + (edges inside X) - cost(U).
    """
    st = set(s)

    def neighbours_in_s(x):
        return [a for a in s if is_power_of_two(x + a)]

    degrees = {x: len(neighbours_in_s(x)) for x in s}
    candidates = set()
    p = 1
    while p <= 64:
        for a in s:
            candidates.add(p - a)
        p *= 2
    candidates -= st
    deg2 = sorted(x for x in candidates if len(neighbours_in_s(x)) == 2)
    max_candidate_degree = max(len(neighbours_in_s(x)) for x in candidates)
    assert max_candidate_degree == 2
    assert min(degrees.values()) >= 3

    results = {}
    for k in range(1, max_k + 1):
        min_cost = None
        for u_subset in itertools.combinations(s, k):
            cost = sum(degrees[u] for u in u_subset) - sum(
                1 for a, b in itertools.combinations(u_subset, 2)
                if is_power_of_two(a + b)
            )
            if min_cost is None or cost < min_cost:
                min_cost = cost
        mixed_gain_bound = 2 * (k - 1) + 1 + k * (k - 1) // 2
        entry = {
            "min_removal_cost": min_cost,
            "gain_bound_if_not_all_degree_2": mixed_gain_bound,
            "mixed_case_ruled_out": mixed_gain_bound <= min_cost,
        }
        if mixed_gain_bound <= min_cost:
            best_delta = None
            best_example = None
            ties = 0
            # Precompute removal costs once per k.
            removal = []
            for u_subset in itertools.combinations(s, k):
                cost = sum(degrees[u] for u in u_subset) - sum(
                    1 for a, b in itertools.combinations(u_subset, 2)
                    if is_power_of_two(a + b)
                )
                removal.append((u_subset, cost))
            x_subsets = list(itertools.combinations(deg2, k))
            gain0_list = []
            overlap_rows = []
            s_index = {a: i for i, a in enumerate(s)}
            for x_subset in x_subsets:
                gain0 = sum(len(neighbours_in_s(x)) for x in x_subset)
                gain0 += sum(
                    1 for a, b in itertools.combinations(x_subset, 2)
                    if is_power_of_two(a + b)
                )
                gain0_list.append(gain0)
                row = [0] * len(s)
                for x in x_subset:
                    for a in neighbours_in_s(x):
                        row[s_index[a]] += 1
                overlap_rows.append(row)
            try:
                import numpy as np
                overlap_mat = np.array(overlap_rows, dtype=np.int32)
                u_indicator = np.zeros((len(removal), len(s)),
                                       dtype=np.int32)
                for i, (u_subset, _cost) in enumerate(removal):
                    for u in u_subset:
                        u_indicator[i, s_index[u]] = 1
                costs = np.array([c for _u, c in removal], dtype=np.int32)
                gains = np.array(gain0_list, dtype=np.int32)
                # Chunk over X subsets to bound memory.
                for lo_i in range(0, len(x_subsets), 64):
                    hi_i = min(lo_i + 64, len(x_subsets))
                    delta_mat = (
                        gains[lo_i:hi_i, None]
                        - overlap_mat[lo_i:hi_i] @ u_indicator.T
                        - costs[None, :]
                    )
                    chunk_best = int(delta_mat.max())
                    if best_delta is None or chunk_best > best_delta:
                        best_delta = chunk_best
                        ties = int((delta_mat == chunk_best).sum())
                        xi, ui = np.unravel_index(
                            int(delta_mat.argmax()), delta_mat.shape)
                        best_example = [
                            list(removal[ui][0]),
                            list(x_subsets[lo_i + xi]),
                        ]
                    elif chunk_best == best_delta:
                        ties += int((delta_mat == chunk_best).sum())
            except ImportError:
                for xi, x_subset in enumerate(x_subsets):
                    row = overlap_rows[xi]
                    for u_subset, cost in removal:
                        overlap = sum(row[s_index[u]] for u in u_subset)
                        delta = gain0_list[xi] - overlap - cost
                        if best_delta is None or delta > best_delta:
                            best_delta = delta
                            best_example = [list(u_subset),
                                            list(x_subset)]
                            ties = 1
                        elif delta == best_delta:
                            ties += 1
            entry["all_degree_2_case_best_delta"] = best_delta
            entry["all_degree_2_case_best_example_remove_add"] = best_example
            entry["all_degree_2_case_ties_at_best_delta"] = ties
            entry["proved_no_improving_swap"] = best_delta <= 0
        else:
            entry["proved_no_improving_swap"] = False
            entry["note"] = (
                "Gain bound does not close the mixed case at this k; "
                "no local-optimality claim at this k."
            )
        results[str(k)] = entry
    return {
        "set": sorted(s),
        "degrees_in_set": [degrees[x] for x in sorted(s)],
        "degree_2_outside_candidates": deg2,
        "degree_2_candidate_neighbours": {
            str(x): neighbours_in_s(x) for x in deg2
        },
        "max_outside_degree_into_set": 2,
        "by_k": results,
        "scope": (
            "Exact over all integers, by the finite candidate argument "
            "in the code docstring. This is local optimality only; a "
            "better set differing in more elements, or a scaled copy, "
            "is not ruled out."
        ),
    }


# ----------------------------------------------------------------------
# Main.
# ----------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--restarts", type=int, default=144)
    parser.add_argument("--iterations", type=int, default=60000)
    parser.add_argument("--wide-restarts", type=int, default=36)
    parser.add_argument("--wide-iterations", type=int, default=50000)
    parser.add_argument("--max-k", type=int, default=5)
    args = parser.parse_args()
    t0 = time.time()

    results = {
        "problem": "OEIS A352178, a(22) search, round two",
        "definition": (
            "a(n) = maximum over sets of n distinct integers of the "
            "number of pairs i < j whose sum is a power of two "
            "(1, 2, 4, 8, ...)."
        ),
        "known_context_supplied": (
            "a(21) = 41 exact; a(22) unknown; lower bound 44 from "
            "consecutive odd sets."
        ),
        "ai_declaration": AI_DECLARATION,
        "status": "running",
    }

    def checkpoint(best_score, best_set):
        results["checkpoint_best"] = {
            "score": best_score,
            "set": best_set,
            "pair_list": pair_list(best_set),
        }
        with open(OUT_PATH, "w") as f:
            json.dump(results, f, indent=2)

    print("Constructions n=21 ...", flush=True)
    cons21 = constructions(21)
    print("Constructions n=22 ...", flush=True)
    cons22 = constructions(22)
    results["constructions"] = {"n21": cons21, "n22": cons22}
    for n, cons in ((21, cons21), (22, cons22)):
        for name, res in cons.items():
            print("  n=%d %-28s best=%d params=%s evaluated=%d"
                  % (n, name, res["best_score"], res["best_params"],
                     res["evaluated"]), flush=True)

    odd22 = cons22["consecutive_odds"]["best_set"]
    assert cons21["consecutive_odds"]["best_score"] == 41
    assert cons22["consecutive_odds"]["best_score"] == 44
    checkpoint(44, odd22)

    structured = [
        odd22,
        cons22["arithmetic_progressions"]["best_set"],
        cons22["two_odd_blocks"]["best_set"],
        cons22["scaled_consecutive_odds"]["best_set"],
        [-19, -15, -13, -11, -9, -7, -5, -3, -1, 1, 3, 5, 7, 9, 11, 13,
         15, 17, 19, 21, 23, 27],
        [2 * x for x in odd22],
        [4 * x for x in odd22],
        [8 * x for x in odd22],
        [16 * x for x in odd22],
    ]

    print("Annealing pool -256..256: %d restarts x %d iterations ..."
          % (args.restarts, args.iterations), flush=True)
    main_phase = anneal_phase(
        -256, 256, args.restarts, args.iterations,
        seed_base=20261226, structured=structured, checkpoint=checkpoint)
    results["heuristic_main_pool"] = main_phase
    print("  best=%d distribution=%s hitting44=%d/%d distinct_best=%d"
          % (main_phase["best_score"],
             main_phase["restart_best_distribution"],
             main_phase["restarts_hitting_44"], main_phase["restarts"],
             main_phase["distinct_best_sets_count"]), flush=True)

    print("Annealing wider pool -1024..1024: %d restarts x %d ..."
          % (args.wide_restarts, args.wide_iterations), flush=True)
    wide_phase = anneal_phase(
        -1024, 1024, args.wide_restarts, args.wide_iterations,
        seed_base=987654, structured=structured, checkpoint=checkpoint)
    results["heuristic_wide_pool"] = wide_phase
    print("  best=%d distribution=%s hitting44=%d/%d"
          % (wide_phase["best_score"],
             wide_phase["restart_best_distribution"],
             wide_phase["restarts_hitting_44"], wide_phase["restarts"]),
          flush=True)

    best_score = max(main_phase["best_score"], wide_phase["best_score"], 44)
    if main_phase["best_score"] >= wide_phase["best_score"]:
        best_set = main_phase["best_set"]
    else:
        best_set = wide_phase["best_set"]
    if best_score == 44:
        # Report the canonical consecutive odd set as the headline set.
        best_set = odd22

    print("k-swap local optimality check, max k=%d ..." % args.max_k,
          flush=True)
    kswap = k_swap_check(odd22, max_k=args.max_k)
    results["restricted_exact"] = {
        "consecutive_odds_maximum_n21": 41,
        "consecutive_odds_maximum_n22": 44,
        "consecutive_integers_maximum_n21":
            cons21["consecutive_integers"]["best_score"],
        "consecutive_integers_maximum_n22":
            cons22["consecutive_integers"]["best_score"],
        "k_swap_local_optimality_of_consecutive_odd_22_set": kswap,
    }
    for k, entry in kswap["by_k"].items():
        print("  k=%s min_cost=%d mixed_bound=%d proved=%s best_delta=%s"
              % (k, entry["min_removal_cost"],
                 entry["gain_bound_if_not_all_degree_2"],
                 entry["proved_no_improving_swap"],
                 entry.get("all_degree_2_case_best_delta")), flush=True)

    results["best_found"] = {
        "score": best_score,
        "set": best_set,
        "pair_list": pair_list(best_set),
        "verification": {
            "implementation_a_pair_enumeration": score_a(best_set),
            "implementation_b_partner_lookup": score_b(best_set),
            "implementation_c_pair_sum_counter": score_c(best_set),
            "degrees_in_set": [
                sum(1 for b in best_set if b != a
                    and is_power_of_two(a + b))
                for a in best_set
            ],
        },
        "candidate_new_lower_bound": best_score >= 45,
    }
    results["conclusion"] = (
        "CANDIDATE NEW LOWER BOUND: a 22-set scoring %d was found and "
        "recounted by three implementations. No public claim made here; "
        "parent to declare after literature check." % best_score
        if best_score >= 45 else
        "No 22-set scoring 45 or more was found. Best score is 44, "
        "attained by consecutive odds and by scaled and variant sets. "
        "This does not prove a(22) = 44; the exact statements are the "
        "restricted-family maxima and k-swap local optimality recorded "
        "above."
    )
    results["status"] = "complete"
    results["total_runtime_seconds"] = round(time.time() - t0, 2)
    with open(OUT_PATH, "w") as f:
        json.dump(results, f, indent=2)
    print("Best score %d, set %s" % (best_score, best_set))
    print("Wrote %s" % OUT_PATH)


if __name__ == "__main__":
    main()
