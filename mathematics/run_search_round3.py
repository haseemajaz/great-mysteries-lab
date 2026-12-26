"""Round three Erdos-Gyarfas search, seeded from the n=58 winner.

Sizes 58 (local search around the round two winner) and 64, 66, 68, 70.
Larger seeds are built from the n=58 winner by greedy triangle splits:
a vertex v with neighbours a, b, c is replaced by a triangle v-x-y with
a-v, b-x, c-y, adding two vertices and preserving cubicity. At each
step the split minimising (c4, c8, c16) exactly is chosen. Annealing
(search3.c) then starts restart 0 at the seed, later restarts at the
seed plus 5, 15, 40, 80, 25 random valid edge swaps, with random
cubic restarts interleaved. Winners verified with checker B (meet in
the middle), checker A (canonical DFS, 4/8/16 plus 32 in a subprocess),
and the C counters inside search3 output.

AI assistance declaration: code drafted with Muse (Meta AI), directed
by Muhammad Haseem Ajaz, 2026-12-26. Local use only, no public claim.
"""
import json
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from cycle_checkers import count_cycles_a, degrees, power_cycle_counts
from run_search import components_and_girth

HERE = Path(__file__).resolve().parent
SIZES = [int(x) for x in sys.argv[1:]] or [58, 64, 66, 68, 70]
RESTARTS = 6
ITERATIONS = 10000
SEEDS = {n: 30000 + n for n in SIZES}
C32_CAP = 600000
BASELINE_TRIALS = 20


def write_results(results):
    tmp = HERE / "results_round3.json.tmp"
    with open(tmp, "w") as f:
        json.dump(results, f, indent=2)
    tmp.replace(HERE / "results_round3.json")


def split_vertex(n, edges, v):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    a, b, c = sorted(adj[v])
    x, y = n, n + 1
    kept = [(p, q) for p, q in edges if v not in (p, q)]
    return kept + [(v, x), (x, y), (y, v), (a, v), (b, x), (c, y)]


def expand(n, edges, target):
    history = []
    while n < target:
        best = None
        for v in range(n):
            cand = split_vertex(n, edges, v)
            counts = tuple(count_cycles_a(n + 2, cand, L) for L in (4, 8, 16))
            if best is None or counts < best[0]:
                best = (counts, v, cand)
        counts, v, edges = best
        n += 2
        history.append({"n": n, "split_vertex": v,
                        "counts_4_8_16": list(counts)})
        print(f"expand to n={n} split v={v} counts={counts}", flush=True)
    return edges, history


def baseline(n):
    out = subprocess.run(
        ["./search3", "baseline", str(n), str(31000 + n), str(BASELINE_TRIALS)],
        cwd=HERE, capture_output=True, text=True, check=True,
    )
    rec = json.loads(out.stdout)
    summary = {}
    for length in ("4", "8", "16", "32"):
        vals = [c[length] for c in rec["counts"]]
        summary[length] = {"mean": round(statistics.mean(vals), 1),
                           "min": min(vals), "max": max(vals)}
    return {"trials": BASELINE_TRIALS, "summary": summary, "raw": rec["counts"]}


def checker_a32(n, edges):
    code = (
        "import json,sys;"
        "from cycle_checkers import count_cycles_a;"
        "edges=[tuple(e) for e in json.loads(sys.argv[1])];"
        "print(count_cycles_a(int(sys.argv[2]), edges, 32))"
    )
    t0 = time.time()
    try:
        out = subprocess.run([sys.executable, "-c", code, json.dumps(edges), str(n)],
                             cwd=HERE, capture_output=True, text=True, timeout=900)
        return {"status": "done", "count": int(out.stdout.strip()),
                "seconds": round(time.time() - t0, 1)}
    except subprocess.TimeoutExpired:
        return {"status": "timeout_after_900s", "count": None, "seconds": 900}


def verify(n, rec):
    edges = [tuple(e) for e in rec["edges"]]
    counts_b = power_cycle_counts(n, edges, "b")
    counts_a = {str(L): count_cycles_a(n, edges, L) for L in (4, 8, 16)}
    a32 = checker_a32(n, rec["edges"])
    counts_a["32"] = a32["count"]
    comps, girth = components_and_girth(n, edges)
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    rec["counts_checker_b_python"] = counts_b
    rec["counts_checker_a_python"] = counts_a
    rec["checker_a32"] = a32
    rec["degrees"] = degrees(n, edges)
    rec["is_cubic"] = all(d == 3 for d in rec["degrees"])
    rec["component_sizes"] = [len(c) for c in comps]
    rec["girth"] = girth
    rec["triangles"] = sum(
        1 for a in range(n) for b in adj[a] if b > a
        for c in adj[a] & adj[b] if c > b)
    rec["counterexample"] = all(v == 0 for v in counts_b.values())
    rec["agree_b_c_mitm_c_dfs"] = counts_b == rec["counts"] == rec["counts_dfs_c"]
    rec["agree_a_where_done"] = all(
        counts_a[str(L)] == counts_b[str(L)] for L in (4, 8, 16)) and (
        a32["count"] is None or a32["count"] == counts_b["32"])
    return rec


def run_size(n, seed_edges):
    seed_path = HERE / f"seed_round3_n{n}.txt"
    seed_path.write_text("".join(f"{a} {b}\n" for a, b in seed_edges))
    ckpt = HERE / f"checkpoint_round3_n{n}.json"
    proc = subprocess.run(
        ["./search3", str(n), str(SEEDS[n]), str(RESTARTS), str(ITERATIONS),
         str(C32_CAP), str(ckpt), str(seed_path)],
        cwd=HERE, capture_output=True, text=True)
    print(proc.stderr.strip(), file=sys.stderr, flush=True)
    if proc.returncode != 0:
        raise RuntimeError(f"search3 failed n={n}: {proc.stderr[-2000:]}")
    rec = verify(n, json.loads(proc.stdout))
    print(f"n={n} counts={rec['counts']} agree={rec['agree_b_c_mitm_c_dfs']} "
          f"a32={rec['checker_a32']} cubic={rec['is_cubic']}", flush=True)
    return n, rec


def main():
    subprocess.run(["gcc", "-O2", "-std=c11", "-Wall", "-Wextra",
                    "-o", "search3", "search3.c", "-lm"], cwd=HERE, check=True)
    ck = json.loads((HERE / "checkpoint_n58.json").read_text())
    seed58 = [tuple(e) for e in ck["edges"]]
    existing = {}
    if (HERE / "results_round3.json").exists():
        existing = json.loads((HERE / "results_round3.json").read_text())
    results = {
        "date": "2026-12-26", "round": 3,
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0, "earned_usd": 0},
        "seed_source": "checkpoint_n58.json round two winner c16=37",
        "budgets": {str(n): {"restarts": RESTARTS,
                             "iterations_per_restart": ITERATIONS,
                             "seed": SEEDS[n]} for n in SIZES},
        "expansion": existing.get("expansion", {}),
        "seed_counts": existing.get("seed_counts", {}),
        "baseline": existing.get("baseline", {}),
        "search": {k: v for k, v in existing.get("search", {}).items()
                   if int(k) not in SIZES},
        "status": "running",
        "note_mask_fix": ("First run C counters overflowed 64-bit masks "
                          "above n=64; n=66,68,70 rerun with 128-bit "
                          "masks. Invalid first-run counts discarded."),
    }
    seeds = {58: seed58}
    edges, n = seed58, 58
    for target in (64, 66, 68, 70):
        edges, hist = expand(n, edges, target)
        n = target
        seeds[target] = edges
        results["expansion"][str(target)] = hist
    for n in SIZES:
        results["seed_counts"][str(n)] = power_cycle_counts(n, seeds[n], "b")
        print(f"seed n={n} counts={results['seed_counts'][str(n)]}", flush=True)
        write_results(results)
    for n in SIZES:
        results["baseline"][str(n)] = baseline(n)
        print(f"baseline n={n} {results['baseline'][str(n)]['summary']}", flush=True)
        write_results(results)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(run_size, n, seeds[n]): n for n in SIZES}
        for fut in as_completed(futures):
            n, rec = fut.result()
            results["search"][str(n)] = rec
            write_results(results)
            print(f"checkpointed results_round3.json with n={n}", flush=True)
    results["status"] = "complete"
    write_results(results)
    print("wrote", HERE / "results_round3.json")


if __name__ == "__main__":
    main()
