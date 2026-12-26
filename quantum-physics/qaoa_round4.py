"""Round four: QAOA at n=18 to 24, checkpointed, deduplicated.

Directed by Muhammad Haseem Ajaz, AI assistance from Muse (Meta AI)
declared. Exact lightcone expectation (validated against full
statevector), exact optimum by Gray-code enumeration in C, longer
classical annealing and local search. Best-known reference is the
exact optimum, so gaps are honest.
"""
from __future__ import annotations
import hashlib, json, subprocess, time
from collections import deque
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from qaoa_maxcut import cut_values, expected_cut, qaoa_state, self_checks
from qaoa_round3 import random_cubic, girth, connected

SEED = 20261228
SIZES = [18, 20, 22, 24]
PER = 1
DEPTHS = [2, 3]
HERE = Path(__file__).parent
CHECKPOINT = HERE / "results_round4_checkpoint.jsonl"

def wl_hash(n, edges, rounds=6):
    adj = [[] for _ in range(n)]
    for i, j in edges:
        adj[i].append(j); adj[j].append(i)
    labels = ["3"] * n
    for _ in range(rounds):
        labels = [hashlib.sha256(
            (labels[v] + "|" + ",".join(sorted(labels[u] for u in adj[v]))
             ).encode()).hexdigest()[:16] for v in range(n)]
    return hashlib.sha256(",".join(sorted(labels)).encode()).hexdigest()[:24]

def exact_optimum(n, edges):
    binary = HERE / "classical_exact"
    if not binary.exists():
        subprocess.run(["gcc", "-O3", "-o", str(binary),
                        str(HERE / "classical_exact.c")], check=True)
    inp = f"{n} {len(edges)}\n" + "\n".join(f"{i} {j}" for i, j in edges) + "\n"
    out = subprocess.run([str(binary)], input=inp, capture_output=True,
                         text=True, check=True).stdout.split()
    return int(out[0]), int(out[1])

def local_search(n, edges, rng, restarts):
    adj = [[] for _ in range(n)]
    for i, j in edges:
        adj[i].append(j); adj[j].append(i)
    best = -1
    for _ in range(restarts):
        x = [int(v) for v in rng.integers(0, 2, size=n)]
        improved = True
        while improved:
            improved = False
            for v in range(n):
                same = sum(1 for u in adj[v] if x[u] == x[v])
                if 2 * same > len(adj[v]):
                    x[v] ^= 1; improved = True
        val = sum(x[i] != x[j] for i, j in edges)
        best = max(best, val)
    return int(best)

def annealing_long(n, edges, rng, chains=256, steps=20000):
    """Vectorised parallel annealing chains, longer than round three
    (256 x 20000 chain-steps against 3 x 20000)."""
    adj = np.zeros((n, 3), dtype=int)
    deg = np.zeros(n, dtype=int)
    for i, j in edges:
        adj[i, deg[i]] = j; deg[i] += 1
        adj[j, deg[j]] = i; deg[j] += 1
    x = rng.integers(0, 2, size=(chains, n)).astype(np.int8)
    cur = np.zeros(chains, dtype=int)
    for i, j in edges:
        cur += x[:, i] != x[:, j]
    best = cur.copy()
    rows = np.arange(chains)
    for t in range(steps):
        temp = 1.2 * (1 - t / steps) + 0.02
        v = rng.integers(0, n, size=chains)
        neigh = x[rows[:, None], adj[v]]            # chains x 3
        same = np.sum(neigh == x[rows, v][:, None], axis=1)
        delta = 2 * same - 3
        accept = (delta >= 0) | (rng.random(chains) < np.exp(delta / temp))
        x[rows[accept], v[accept]] ^= 1
        cur = cur + np.where(accept, delta, 0)
        best = np.maximum(best, cur)
    return int(best.max()), float(np.mean(best))

class Lightcone:
    """Exact QAOA expected cut from per-edge radius-p subgraphs."""
    def __init__(self, n, edges, depth):
        adj = [[] for _ in range(n)]
        for i, j in edges:
            adj[i].append(j); adj[j].append(i)
        self.depth = depth
        self.subs = []
        for (u, v) in edges:
            dist = {u: 0, v: 0}
            dq = deque([u, v])
            while dq:
                x = dq.popleft()
                if dist[x] == depth:
                    continue
                for y in adj[x]:
                    if y not in dist:
                        dist[y] = dist[x] + 1; dq.append(y)
            verts = sorted(dist)
            idx = {x: i for i, x in enumerate(verts)}
            sub = [(idx[i], idx[j]) for i, j in edges
                   if i in idx and j in idx]
            k = len(verts)
            a = np.arange(1 << k)
            edge_cut = (((a >> idx[u]) ^ (a >> idx[v])) & 1).astype(bool)
            self.subs.append((k, cut_values(k, sub), edge_cut))
        self.ks = [s[0] for s in self.subs]
        self.evaluations = 0
        # Batch subgraphs of equal size for vectorised evaluation.
        self.groups = []
        for k in sorted(set(self.ks)):
            group = [s for s in self.subs if s[0] == k]
            self.groups.append((k, np.stack([s[1] for s in group]),
                                np.stack([s[2] for s in group])))

    def expected(self, angles):
        self.evaluations += 1
        angles = np.asarray(angles, float)
        gammas, betas = angles[:self.depth], angles[self.depth:]
        total = 0.0
        for k, cuts, edge_cut in self.groups:
            dim = 1 << k
            state = np.full(cuts.shape, 1.0 / np.sqrt(dim),
                            dtype=np.complex128)
            for gamma, beta in zip(gammas, betas):
                state = state * np.exp(-1j * gamma * cuts)
                c, s = np.cos(beta), -1j * np.sin(beta)
                for q in range(k):
                    stride = 1 << q
                    blocks = state.reshape(len(cuts), -1, 2, stride)
                    zero = blocks[:, :, 0, :].copy()
                    one = blocks[:, :, 1, :]
                    blocks[:, :, 0, :] = c * zero + s * one
                    blocks[:, :, 1, :] = s * zero + c * one
                    state = blocks.reshape(len(cuts), dim)
            probs = np.abs(state) ** 2
            total += float(np.sum(probs * edge_cut))
        return total

def optimise_c(n, edges, depth, starts, maxeval):
    """Angle optimisation in the C lightcone evaluator (Nelder-Mead).
    Python statevector evaluation was too slow under shared CPU."""
    binary = HERE / "qaoa_lightcone"
    if not binary.exists():
        subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", "-o", str(binary),
                        str(HERE / "qaoa_lightcone.c"), "-lm"], check=True)
    lines = [f"{n} {len(edges)} {depth} {maxeval} {len(starts)}"]
    lines += [f"{i} {j}" for i, j in edges]
    lines += [" ".join(f"{v:.12f}" for v in s) for s in starts]
    out = subprocess.run([str(binary)], input="\n".join(lines) + "\n",
                         capture_output=True, text=True, check=True)
    parts = out.stdout.split()
    return {"expected_cut": float(parts[0]),
            "evaluations": int(parts[1]),
            "lightcone_k_mean": float(parts[2]),
            "lightcone_k_max": int(parts[3]),
            "angles": [float(v) for v in parts[4:]]}

def adiabatic(depth, scale=1.0):
    return np.concatenate([scale * np.linspace(0.25, 0.85, depth),
                           scale * np.linspace(0.65, 0.25, depth)])

def extend_angles(angles2):
    g, b = angles2[:2], angles2[2:]
    return np.array([g[0], 0.5 * (g[0] + g[1]), g[1],
                     b[0], 0.5 * (b[0] + b[1]), b[1]])

def lightcone_check(rng):
    n, depth = 14, 3
    edges = random_cubic(rng, n, 0)
    angles = rng.uniform(0, 1, 2 * depth)
    full = expected_cut(cut_values(n, edges), n, angles, depth)
    light = Lightcone(n, edges, depth).expected(angles)
    assert abs(full - light) < 1e-9, (full, light)
    return {"n": n, "depth": depth, "full": full, "lightcone": light,
            "abs_diff": abs(full - light)}

def main():
    checks = self_checks()
    rng = np.random.default_rng(SEED)
    checks["lightcone"] = lightcone_check(np.random.default_rng(SEED + 1))
    done = {}
    if CHECKPOINT.exists():
        for line in CHECKPOINT.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                done[(rec["family"], rec["n"], rec["index"])] = rec
    print("checkpointed instances:", len(done), flush=True)
    instances = []
    seen_hashes = set()
    families = [("random_cubic", 0), ("girth_ge_5_cubic", 5)]
    started = time.time()
    for family, min_g in families:
        for n in SIZES:
            for index in range(PER):
                key = (family, n, index)
                # Regenerate deterministically to keep graph stream stable,
                # deduplicating by WL hash within family and size.
                while True:
                    edges = random_cubic(rng, n, min_g)
                    h = wl_hash(n, edges)
                    if (family, n, h) not in seen_hashes:
                        seen_hashes.add((family, n, h))
                        break
                if key in done:
                    assert done[key]["wl_hash"] == h, "checkpoint mismatch"
                    instances.append(done[key])
                    print("resume", key, flush=True)
                    continue
                t0 = time.time()
                optimum, opt_count = exact_optimum(n, edges)
                local200 = local_search(n, edges, rng, 200)
                local5000 = local_search(n, edges, rng, 5000)
                anneal_best, anneal_mean = annealing_long(n, edges, rng)
                best_classical = max(local200, local5000, anneal_best)
                rec = {"family": family, "n": n, "index": index,
                       "edges": [list(e) for e in edges],
                       "edge_count": len(edges), "girth": girth(n, edges),
                       "wl_hash": h, "optimum": optimum,
                       "optimum_assignments": opt_count,
                       "local200_cut": local200,
                       "local5000_cut": local5000,
                       "annealing_long_best": anneal_best,
                       "annealing_long_mean_best": anneal_mean,
                       "best_classical_cut": best_classical,
                       "classical_gap_to_optimum": optimum - best_classical,
                       "qaoa": {}}
                angles2 = None
                for depth in DEPTHS:
                    if depth == 2:
                        starts = [adiabatic(2, 0.7), adiabatic(2, 1.0)]
                        res = optimise_c(n, edges, depth, starts, 120)
                        angles2 = res["angles"]
                    else:
                        starts = [extend_angles(angles2), adiabatic(3, 1.0)]
                        res = optimise_c(n, edges, depth, starts, 48)
                    value = res["expected_cut"]
                    rec["qaoa"][str(depth)] = {
                        "expected_cut": value, "angles": res["angles"],
                        "ratio_to_optimum": value / optimum,
                        "gap_to_best_classical": best_classical - value,
                        "evaluations": res["evaluations"],
                        "lightcone_k_mean": res["lightcone_k_mean"],
                        "lightcone_k_max": res["lightcone_k_max"]}
                rec["seconds"] = time.time() - t0
                instances.append(rec)
                with CHECKPOINT.open("a") as f:
                    f.write(json.dumps(rec) + "\n")
                print(family, n, index, "g", rec["girth"], "opt", optimum,
                      "local200", local200, "local5000", local5000,
                      "anneal", anneal_best,
                      "p2", round(rec["qaoa"]["2"]["ratio_to_optimum"], 4),
                      "p3", round(rec["qaoa"]["3"]["ratio_to_optimum"], 4),
                      f"{rec['seconds']:.0f}s", flush=True)
    summary = {}
    for family, _ in families:
        sub = [r for r in instances if r["family"] == family]
        row = {"instances": len(sub),
               "mean_girth": float(np.mean([r["girth"] for r in sub])),
               "local200_optimum_hits": int(sum(
                   r["local200_cut"] == r["optimum"] for r in sub)),
               "local5000_optimum_hits": int(sum(
                   r["local5000_cut"] == r["optimum"] for r in sub)),
               "annealing_optimum_hits": int(sum(
                   r["annealing_long_best"] == r["optimum"] for r in sub)),
               "best_classical_optimum_hits": int(sum(
                   r["best_classical_cut"] == r["optimum"] for r in sub)),
               "mean_classical_gap": float(np.mean(
                   [r["classical_gap_to_optimum"] for r in sub]))}
        for d in DEPTHS:
            ratios = [r["qaoa"][str(d)]["ratio_to_optimum"] for r in sub]
            row[f"qaoa_p{d}_mean_ratio"] = float(np.mean(ratios))
            row[f"qaoa_p{d}_min_ratio"] = float(np.min(ratios))
            row[f"qaoa_p{d}_max_ratio"] = float(np.max(ratios))
            row[f"qaoa_p{d}_mean_gap_to_best_classical"] = float(np.mean(
                [r["qaoa"][str(d)]["gap_to_best_classical"] for r in sub]))
            row[f"qaoa_p{d}_expected_beats_best_classical"] = int(sum(
                r["qaoa"][str(d)]["expected_cut"] > r["best_classical_cut"]
                for r in sub))
        summary[family] = row
    by_size = {}
    for n in SIZES:
        sub = [r for r in instances if r["n"] == n]
        by_size[str(n)] = {
            "instances": len(sub),
            "best_classical_optimum_hits": int(sum(
                r["best_classical_cut"] == r["optimum"] for r in sub)),
            "local200_optimum_hits": int(sum(
                r["local200_cut"] == r["optimum"] for r in sub)),
            "qaoa_p2_mean_ratio": float(np.mean(
                [r["qaoa"]["2"]["ratio_to_optimum"] for r in sub])),
            "qaoa_p3_mean_ratio": float(np.mean(
                [r["qaoa"]["3"]["ratio_to_optimum"] for r in sub]))}
    out = {"experiment": "QAOA n=18 to 24 cubic MaxCut round four",
           "date": "2026-12-26", "seed": SEED, "sizes": SIZES,
           "per_size_family": PER, "depths": DEPTHS,
           "self_checks": checks, "summary": summary, "by_size": by_size,
           "total_seconds_this_run": time.time() - started,
           "instances": instances}
    path = HERE / "results_round4.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print(json.dumps(by_size, indent=2))
    print("wrote", path)

if __name__ == "__main__":
    main()
