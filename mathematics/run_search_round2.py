"""Round two Erdos-Gyarfas search driver, n = 54, 56, 58, 60, 62.

Compiles search2.c, runs a random cubic baseline per n, then annealing
searches two at a time under shared CPU. Each finished size is verified
with both Python checkers and written to results_round2.json immediately,
so a timeout still leaves evidence. Checker A on 32 cycles is run in a
subprocess with a timeout and its status recorded honestly.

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
SIZES = [54, 56, 58, 60, 62]
BUDGETS = {n: (4, 15000) for n in SIZES}
SEEDS = {54: 5401, 56: 5601, 58: 5801, 60: 6001, 62: 6201}
C32_CAP = 400000
BASELINE_TRIALS = 20
CHECKER_A32_TIMEOUT = 900


def write_results(results):
    tmp = HERE / "results_round2.json.tmp"
    with open(tmp, "w") as f:
        json.dump(results, f, indent=2)
    tmp.replace(HERE / "results_round2.json")


def baseline(n):
    out = subprocess.run(
        ["./search2", "baseline", str(n), str(9000 + n), str(BASELINE_TRIALS)],
        cwd=HERE, capture_output=True, text=True, check=True,
    )
    rec = json.loads(out.stdout)
    summary = {}
    for length in ("4", "8", "16", "32"):
        vals = [c[length] for c in rec["counts"]]
        summary[length] = {
            "mean": round(statistics.mean(vals), 1),
            "min": min(vals),
            "max": max(vals),
        }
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
        out = subprocess.run(
            [sys.executable, "-c", code, json.dumps(edges), str(n)],
            cwd=HERE, capture_output=True, text=True,
            timeout=CHECKER_A32_TIMEOUT,
        )
        return {"status": "done", "count": int(out.stdout.strip()),
                "seconds": round(time.time() - t0, 1)}
    except subprocess.TimeoutExpired:
        return {"status": f"timeout_after_{CHECKER_A32_TIMEOUT}s",
                "count": None, "seconds": CHECKER_A32_TIMEOUT}


def verify(n, rec):
    edges = [tuple(e) for e in rec["edges"]]
    counts_b = power_cycle_counts(n, edges, "b")
    counts_a_partial = {
        str(L): count_cycles_a(n, edges, L) for L in (4, 8, 16)
    }
    a32 = checker_a32(n, rec["edges"])
    counts_a = dict(counts_a_partial)
    counts_a["32"] = a32["count"]
    comps, girth = components_and_girth(n, edges)
    triangles = None
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    triangles = sum(
        1 for a in range(n) for b in adj[a] if b > a
        for c in adj[a] & adj[b] if c > b
    )
    rec["counts_checker_b_python"] = counts_b
    rec["counts_checker_a_python"] = counts_a
    rec["checker_a32"] = a32
    rec["degrees"] = degrees(n, edges)
    rec["is_cubic"] = all(d == 3 for d in rec["degrees"])
    rec["min_degree"] = min(rec["degrees"])
    rec["component_sizes"] = [len(c) for c in comps]
    rec["girth"] = girth
    rec["triangles"] = triangles
    rec["counterexample"] = all(v == 0 for v in counts_b.values())
    rec["agree_b_c_mitm_c_dfs"] = (
        counts_b == rec["counts"] == rec["counts_dfs_c"]
    )
    rec["agree_a_where_done"] = all(
        counts_a[str(L)] == counts_b[str(L)] for L in (4, 8, 16)
    ) and (a32["count"] is None or a32["count"] == counts_b["32"])
    if "energy_winner" in rec:
        ew = rec["energy_winner"]
        ew_edges = [tuple(e) for e in ew["edges"]]
        ew["counts_checker_b_python"] = power_cycle_counts(n, ew_edges, "b")
        ew["agree_b"] = ew["counts_checker_b_python"] == ew["counts"]
    return rec


def run_size(n):
    restarts, iterations = BUDGETS[n]
    ckpt = HERE / f"checkpoint_n{n}.json"
    proc = subprocess.run(
        ["./search2", str(n), str(SEEDS[n]), str(restarts), str(iterations),
         str(C32_CAP), str(ckpt)],
        cwd=HERE, capture_output=True, text=True,
    )
    print(proc.stderr.strip(), file=sys.stderr, flush=True)
    if proc.returncode != 0:
        raise RuntimeError(f"search2 failed n={n}: {proc.stderr[-2000:]}")
    rec = json.loads(proc.stdout)
    rec = verify(n, rec)
    print(f"n={n} counts={rec['counts']} agree={rec['agree_b_c_mitm_c_dfs']} "
          f"a32={rec['checker_a32']} cubic={rec['is_cubic']} "
          f"girth={rec['girth']} triangles={rec['triangles']}", flush=True)
    return n, rec


def main():
    subprocess.run(
        ["gcc", "-O2", "-std=c11", "-Wall", "-Wextra",
         "-o", "search2", "search2.c", "-lm"],
        cwd=HERE, check=True,
    )
    results = {
        "date": "2026-12-26",
        "round": 2,
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                       "earned_usd": 0},
        "energy": "1000*c4 + 200*c8 + 5*c16 + 50*log10(1+min(c32,400000))",
        "budgets": {str(n): {"restarts": BUDGETS[n][0],
                             "iterations_per_restart": BUDGETS[n][1],
                             "seed": SEEDS[n]} for n in SIZES},
        "baseline": {},
        "search": {},
        "status": "running",
    }
    for n in SIZES:
        results["baseline"][str(n)] = baseline(n)
        print(f"baseline n={n} {results['baseline'][str(n)]['summary']}",
              flush=True)
        write_results(results)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(run_size, n): n for n in SIZES}
        for fut in as_completed(futures):
            n, rec = fut.result()
            results["search"][str(n)] = rec
            write_results(results)
            print(f"checkpointed results_round2.json with n={n}", flush=True)
    results["status"] = "complete"
    write_results(results)
    print("wrote", HERE / "results_round2.json")


if __name__ == "__main__":
    main()
