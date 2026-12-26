"""Two independent exact counters for simple cycles of a given length.

Checker A (canonical DFS): root each cycle at its smallest vertex, walk
only through larger vertices, and keep only the direction whose second
vertex is smaller than its last vertex. Each undirected simple cycle is
counted exactly once.

Checker B (meet in the middle): root each cycle at its smallest vertex s,
split it at the antipodal vertex m into two internally disjoint paths of
length L/2 from s to m, enumerate all such paths, and count disjoint
pairs with numpy. Written differently from A on purpose, so agreement is
real evidence, not the same bug twice.

AI assistance declaration: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Local use only, no public claim.
"""
import random

import numpy as np

POWER_LENGTHS = (4, 8, 16, 32)


def adjacency(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        if a == b:
            raise ValueError("loop edge")
        adj[a].append(b)
        adj[b].append(a)
    return [tuple(sorted(set(x))) for x in adj]


def count_cycles_a(n, edges, length, cap=None):
    """Canonical depth-first enumeration. Exact unless cap is hit."""
    if length > n or length < 3:
        return 0
    adj = adjacency(n, edges)
    adj_set = [set(x) for x in adj]
    total = 0
    for s in range(n):
        if n - s < length:
            break

        def dfs(u, mask, depth, second):
            nonlocal total
            if cap is not None and total >= cap:
                return
            if depth == length - 1:
                if s in adj_set[u] and second < u:
                    total += 1
                return
            for w in adj[u]:
                if w <= s or (mask >> w) & 1:
                    continue
                dfs(w, mask | (1 << w), depth + 1, w if depth == 0 else second)
                if cap is not None and total >= cap:
                    return

        dfs(s, 1 << s, 0, -1)
        if cap is not None and total >= cap:
            break
    return total


def count_cycles_b(n, edges, length):
    """Meet-in-the-middle enumeration. Exact, even lengths only."""
    if length > n or length < 4 or length % 2:
        return 0
    adj = adjacency(n, edges)
    half = length // 2
    total = 0
    for s in range(n):
        if n - s < length:
            break
        by_end = {}
        stack = [(s, 1 << s, 0)]
        while stack:
            u, mask, depth = stack.pop()
            if depth == half:
                if u > s:
                    by_end.setdefault(u, []).append(mask)
                continue
            for w in adj[u]:
                if w <= s or (mask >> w) & 1:
                    continue
                stack.append((w, mask | (1 << w), depth + 1))
        for m, masks in by_end.items():
            # Split masks into low and high 64-bit halves so n > 64 works.
            lo = np.array([x & ((1 << 64) - 1) for x in masks], dtype=np.uint64)
            hi = np.array([x >> 64 for x in masks], dtype=np.uint64)
            common = (1 << s) | (1 << m)
            common_lo = np.uint64(common & ((1 << 64) - 1))
            common_hi = np.uint64(common >> 64)
            for i in range(len(lo)):
                total += int(np.count_nonzero(
                    ((lo[i + 1:] & lo[i]) == common_lo)
                    & ((hi[i + 1:] & hi[i]) == common_hi)))
    return total


def power_cycle_counts(n, edges, checker):
    fn = count_cycles_a if checker == "a" else count_cycles_b
    return {str(length): fn(n, edges, length) for length in POWER_LENGTHS}


def degrees(n, edges):
    deg = [0] * n
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    return deg


def random_cubic(n, rng):
    """Configuration model with rejection of loops and multi-edges."""
    if n % 2:
        raise ValueError("cubic graph needs even n")
    while True:
        stubs = [v for v in range(n) for _ in range(3)]
        rng.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            a, b = stubs[i], stubs[i + 1]
            e = (min(a, b), max(a, b))
            if a == b or e in edges:
                ok = False
                break
            edges.add(e)
        if ok:
            return sorted(edges)


def petersen():
    edges = []
    for i in range(5):
        edges.append((i, (i + 1) % 5))
        edges.append((i, i + 5))
    inner = [5, 7, 9, 6, 8]
    for i in range(5):
        a, b = inner[i], inner[(i + 1) % 5]
        edges.append((min(a, b), max(a, b)))
    return 10, sorted(set(edges))


def cube():
    edges = []
    for v in range(8):
        for bit in (1, 2, 4):
            w = v ^ bit
            if v < w:
                edges.append((v, w))
    return 8, edges


def utility():
    return 6, [(a, b) for a in range(3) for b in range(3, 6)]


def complete(k):
    return k, [(a, b) for a in range(k) for b in range(a + 1, k)]


def cycle_graph(k):
    return k, [(i, (i + 1) % k) if i + 1 < k else (0, k - 1) for i in range(k)]


def verification_suite():
    """Known graphs plus random cubic graphs. Returns list of records."""
    cases = [
        ("petersen",) + petersen(),
        ("cube_Q3",) + cube(),
        ("utility_K33",) + utility(),
        ("complete_K4",) + complete(4),
        ("cycle_C8",) + cycle_graph(8),
        ("cycle_C16",) + cycle_graph(16),
    ]
    rng = random.Random(20261226)
    for n in (10, 14, 18, 22, 24, 30):
        cases.append((f"random_cubic_n{n}", n, random_cubic(n, rng)))
    records = []
    for name, n, edges in cases:
        counts_a = power_cycle_counts(n, edges, "a")
        counts_b = power_cycle_counts(n, edges, "b")
        records.append({
            "name": name,
            "n": n,
            "edges": [list(e) for e in edges],
            "degrees": degrees(n, edges),
            "counts_checker_a": counts_a,
            "counts_checker_b": counts_b,
            "agree": counts_a == counts_b,
        })
    return records


if __name__ == "__main__":
    for rec in verification_suite():
        print(rec["name"], "n=", rec["n"], rec["counts_checker_a"],
              "agree=", rec["agree"])
        assert rec["agree"], rec
    print("all checkers agree")
