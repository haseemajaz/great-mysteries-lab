"""Robotics and linguistics first attack, Great Mysteries Lab.

Robotics: A-star grid planning verified exactly against Dijkstra,
against RRT and RRT-star sampling planners in continuous space.
Linguistics: Zipf and Heaps law fits on public domain books fetched
through the GitHub connector from GITenberg Project Gutenberg mirrors.

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI) wrote this code.
"""
import heapq
import json
import math
import random
import re
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
SQRT2 = math.sqrt(2.0)
MOVES = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
         (-1, -1, SQRT2), (-1, 1, SQRT2), (1, -1, SQRT2), (1, 1, SQRT2)]


def grid_search(blocked, n, start, goal, heuristic=True):
    """A-star if heuristic else Dijkstra. 8-connected, no corner cutting."""
    def h(p):
        dx, dy = abs(p[0] - goal[0]), abs(p[1] - goal[1])
        return max(dx, dy) + (SQRT2 - 1.0) * min(dx, dy)
    dist = {start: 0.0}
    pq = [(h(start) if heuristic else 0.0, 0.0, start)]
    expanded = 0
    while pq:
        _, g, p = heapq.heappop(pq)
        if g > dist.get(p, 1e18) + 1e-12:
            continue
        expanded += 1
        if p == goal:
            return g, expanded
        for dx, dy, c in MOVES:
            q = (p[0] + dx, p[1] + dy)
            if not (0 <= q[0] < n and 0 <= q[1] < n) or q in blocked:
                continue
            if dx and dy and ((p[0] + dx, p[1]) in blocked
                              or (p[0], p[1] + dy) in blocked):
                continue
            ng = g + c
            if ng < dist.get(q, 1e18) - 1e-12:
                dist[q] = ng
                heapq.heappush(pq, (ng + (h(q) if heuristic else 0.0), ng, q))
    return None, expanded


def seg_free(a, b, blocked):
    steps = max(2, int(math.dist(a, b) / 0.25))
    for i in range(steps + 1):
        t = i / steps
        x = a[0] + t * (b[0] - a[0])
        y = a[1] + t * (b[1] - a[1])
        if (int(x), int(y)) in blocked:
            return False
    return True


def rrt(blocked, n, start, goal, rng, star=False, max_iter=3000, step=3.0):
    nodes = [start]
    parent = [-1]
    cost = [0.0]
    goal_f = (goal[0] + 0.5, goal[1] + 0.5)
    for it in range(max_iter):
        if rng.random() < 0.10:
            sample = goal_f
        else:
            sample = (rng.uniform(0, n), rng.uniform(0, n))
        near = min(range(len(nodes)), key=lambda i: math.dist(nodes[i], sample))
        d = math.dist(nodes[near], sample)
        if d < 1e-9:
            continue
        t = min(1.0, step / d)
        new = (nodes[near][0] + t * (sample[0] - nodes[near][0]),
               nodes[near][1] + t * (sample[1] - nodes[near][1]))
        if (int(new[0]), int(new[1])) in blocked:
            continue
        if not seg_free(nodes[near], new, blocked):
            continue
        best_parent, best_cost = near, cost[near] + math.dist(nodes[near], new)
        if star:
            radius = 6.0
            for i, p in enumerate(nodes):
                dd = math.dist(p, new)
                if dd <= radius and cost[i] + dd < best_cost \
                        and seg_free(p, new, blocked):
                    best_parent, best_cost = i, cost[i] + dd
        nodes.append(new)
        parent.append(best_parent)
        cost.append(best_cost)
        idx = len(nodes) - 1
        if star:
            for i, p in enumerate(nodes[:-1]):
                dd = math.dist(p, new)
                if dd <= 6.0 and best_cost + dd < cost[i] - 1e-9 \
                        and seg_free(new, p, blocked):
                    parent[i] = idx
                    cost[i] = best_cost + dd
        if math.dist(new, goal_f) <= step and seg_free(new, goal_f, blocked):
            return best_cost + math.dist(new, goal_f), it + 1
    return None, max_iter


def robotics():
    n = 60
    start, goal = (0, 0), (n - 1, n - 1)
    rows = []
    for density in (0.0, 0.10, 0.20, 0.30):
        agg = {"density": density, "maps": 0, "solvable": 0,
               "astar_eq_dijkstra": 0, "astar_expanded": [],
               "dijkstra_expanded": [], "astar_time_ms": [],
               "rrt_success": 0, "rrt_ratio": [], "rrt_time_ms": [],
               "rrtstar_success": 0, "rrtstar_ratio": [],
               "rrtstar_time_ms": []}
        for seed in range(10):
            rng = random.Random(1000 + seed)
            blocked = {(rng.randrange(n), rng.randrange(n))
                       for _ in range(int(density * n * n))}
            blocked.discard(start)
            blocked.discard(goal)
            agg["maps"] += 1
            t0 = time.perf_counter()
            opt, exp_a = grid_search(blocked, n, start, goal, True)
            agg["astar_time_ms"].append((time.perf_counter() - t0) * 1000)
            opt_d, exp_d = grid_search(blocked, n, start, goal, False)
            if opt is None:
                assert opt_d is None
                continue
            agg["solvable"] += 1
            if abs(opt - opt_d) < 1e-9:
                agg["astar_eq_dijkstra"] += 1
            agg["astar_expanded"].append(exp_a)
            agg["dijkstra_expanded"].append(exp_d)
            for name, star in (("rrt", False), ("rrtstar", True)):
                t0 = time.perf_counter()
                length, _ = rrt(blocked, n, (0.5, 0.5), goal,
                                random.Random(5000 + seed), star=star)
                agg[name + "_time_ms"].append(
                    (time.perf_counter() - t0) * 1000)
                if length is not None:
                    agg[name + "_success"] += 1
                    agg[name + "_ratio"].append(length / opt)
        rows.append(agg)
    # Narrow passage: vertical wall with a 2-cell gap.
    blocked = {(30, y) for y in range(n) if y not in (29, 30)}
    opt, exp_a = grid_search(blocked, n, start, goal, True)
    opt_d, _ = grid_search(blocked, n, start, goal, False)
    narrow = {"astar_opt": opt, "dijkstra_opt": opt_d,
              "astar_expanded": exp_a, "rrt_success": 0,
              "rrtstar_success": 0, "trials": 10}
    for seed in range(10):
        for name, star in (("rrt", False), ("rrtstar", True)):
            length, _ = rrt(blocked, n, (0.5, 0.5), goal,
                            random.Random(9000 + seed), star=star)
            if length is not None:
                narrow[name + "_success"] += 1

    def med(xs):
        xs = sorted(xs)
        return xs[len(xs) // 2] if xs else None

    summary = []
    for a in rows:
        summary.append({
            "density": a["density"], "maps": a["maps"],
            "solvable": a["solvable"],
            "astar_eq_dijkstra": a["astar_eq_dijkstra"],
            "astar_expanded_med": med(a["astar_expanded"]),
            "dijkstra_expanded_med": med(a["dijkstra_expanded"]),
            "astar_time_ms_med": round(med(a["astar_time_ms"]), 2),
            "rrt_success_of_solvable": [a["rrt_success"], a["solvable"]],
            "rrt_ratio_med": round(med(a["rrt_ratio"]), 4)
            if a["rrt_ratio"] else None,
            "rrt_time_ms_med": round(med(a["rrt_time_ms"]), 2),
            "rrtstar_success_of_solvable": [a["rrtstar_success"],
                                            a["solvable"]],
            "rrtstar_ratio_med": round(med(a["rrtstar_ratio"]), 4)
            if a["rrtstar_ratio"] else None,
            "rrtstar_time_ms_med": round(med(a["rrtstar_time_ms"]), 2),
        })
    return {"grid": n, "by_density": summary, "narrow_passage": narrow}


def strip_gutenberg(text):
    start = text.find("*** START OF")
    if start >= 0:
        text = text[text.find("\n", start) + 1:]
    end = text.find("*** END OF")
    if end >= 0:
        text = text[:end]
    return text


def ols(xs, ys):
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    slope = sxy / sxx
    inter = my - slope * mx
    ss_res = sum((y - (inter + slope * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    return slope, inter, 1.0 - ss_res / ss_tot


def linguistics():
    books = [("pride_and_prejudice.txt", "English",
              "Pride and Prejudice, Austen"),
             ("alice.txt", "English",
              "Alice's Adventures in Wonderland, Carroll"),
             ("candide_fr.txt", "French", "Candide, Voltaire")]
    out = []
    for fname, lang, title in books:
        text = strip_gutenberg((HERE / fname).read_text(encoding="utf-8",
                                                        errors="ignore"))
        tokens = re.findall(r"[^\W\d_]+", text.lower(), flags=re.UNICODE)
        counts = Counter(tokens)
        freqs = sorted(counts.values(), reverse=True)
        entry = {"file": fname, "language": lang, "title": title,
                 "tokens": len(tokens), "types": len(counts),
                 "hapax_fraction": round(
                     sum(1 for c in freqs if c == 1) / len(freqs), 4),
                 "top10": counts.most_common(10)}
        for lo, hi in ((1, 1000), (10, 1000), (10, 10000)):
            hi = min(hi, len(freqs))
            xs = [math.log(r) for r in range(lo, hi + 1)]
            ys = [math.log(freqs[r - 1]) for r in range(lo, hi + 1)]
            slope, _, r2 = ols(xs, ys)
            entry[f"zipf_s_ranks_{lo}_{hi}"] = round(-slope, 4)
            entry[f"zipf_r2_ranks_{lo}_{hi}"] = round(r2, 4)
        # Heaps: vocabulary growth at log-spaced token counts.
        seen = set()
        points = []
        targets = [int(1000 * (1.5 ** k)) for k in range(30)
                   if int(1000 * (1.5 ** k)) <= len(tokens)]
        ti = 0
        for i, tok in enumerate(tokens, 1):
            seen.add(tok)
            while ti < len(targets) and i >= targets[ti]:
                points.append((targets[ti], len(seen)))
                ti += 1
        xs = [math.log(p[0]) for p in points]
        ys = [math.log(p[1]) for p in points]
        slope, inter, r2 = ols(xs, ys)
        entry["heaps_beta"] = round(slope, 4)
        entry["heaps_K"] = round(math.exp(inter), 2)
        entry["heaps_r2"] = round(r2, 4)
        entry["heaps_points"] = points
        entry["one_over_zipf_s_10_1000"] = round(
            1.0 / entry["zipf_s_ranks_10_1000"], 4)
        out.append(entry)
    return out


if __name__ == "__main__":
    results = {"robotics": robotics(), "linguistics": linguistics()}
    (HERE / "results.json").write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2)[:6000])
