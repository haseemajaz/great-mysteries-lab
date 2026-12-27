"""Round five Erdos-Gyarfas search, n = 64, 66, 68, 70.

Focus is the round four expansion-path n = 66 graph with counts
(c4, c8, c16) = (0, 1, 26), reconstructed exactly from the n = 64
winner by the recorded triangle split at vertex 31, then split at
vertex 12 for n = 68 with counts (0, 3, 49). n = 64 is seeded from
its winner (0, 0, 29) and n = 70 from the round three winner
(0, 0, 90), which beats the expansion-path seed (0, 1, 121).
Annealing is search3.c, checkpointed on every improvement to
checkpoint_round5_n{n}.json. Winners are verified by checker B
(meet in the middle, Python, all lengths including 32), checker A
(canonical DFS, Python, lengths 4, 8, 16) and the two C counters in
the search3 output. Checker A at length 32 is skipped this round:
it took 180 to 563 seconds per winner in round four and checker B
plus both C counters already give three exact c32 counts.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-27. Local use only, no
public claim.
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
from run_search_round4 import split_vertex

HERE = Path(__file__).resolve().parent
SIZES = [int(x) for x in sys.argv[1:]] or [64, 66, 68, 70]
BUDGETS = {64: (3, 4000), 66: (4, 4000), 68: (3, 4000), 70: (3, 4000)}  # reduced after first attempt stopped under shared CPU across 12 lanes; partial checkpoints kept and used as seeds for 64 and 66
SEEDS = {n: 50000 + n for n in SIZES}
C32_CAP = 600000
BASELINE_TRIALS = 20


def write_results(results):
    tmp = HERE / "results_round5.json.tmp"
    with open(tmp, "w") as f:
        json.dump(results, f, indent=2)
    tmp.replace(HERE / "results_round5.json")


def baseline(n):
    out = subprocess.run(
        ["./search3", "baseline", str(n), str(51000 + n), str(BASELINE_TRIALS)],
        cwd=HERE, capture_output=True, text=True, check=True,
    )
    rec = json.loads(out.stdout)
    summary = {}
    for length in ("4", "8", "16", "32"):
        vals = [c[length] for c in rec["counts"]]
        summary[length] = {"mean": round(statistics.mean(vals), 1),
                           "min": min(vals), "max": max(vals)}
    return {"trials": BASELINE_TRIALS, "summary": summary, "raw": rec["counts"]}


def verify(n, rec):
    edges = [tuple(e) for e in rec["edges"]]
    counts_b = power_cycle_counts(n, edges, "b")
    counts_a = {str(L): count_cycles_a(n, edges, L) for L in (4, 8, 16)}
    comps, girth = components_and_girth(n, edges)
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    rec["counts_checker_b_python"] = counts_b
    rec["counts_checker_a_python_4_8_16"] = counts_a
    rec["degrees"] = degrees(n, edges)
    rec["is_cubic"] = all(d == 3 for d in rec["degrees"])
    rec["component_sizes"] = [len(c) for c in comps]
    rec["girth"] = girth
    rec["triangles"] = sum(
        1 for a in range(n) for b in adj[a] if b > a
        for c in adj[a] & adj[b] if c > b)
    rec["counterexample"] = all(v == 0 for v in counts_b.values())
    rec["agree_b_c_mitm_c_dfs"] = counts_b == rec["counts"] == rec["counts_dfs_c"]
    rec["agree_a_4_8_16"] = all(
        counts_a[str(L)] == counts_b[str(L)] for L in (4, 8, 16))
    return rec


def run_size(n, seed_edges):
    seed_path = HERE / f"seed_round5_n{n}.txt"
    seed_path.write_text("".join(f"{a} {b}\n" for a, b in seed_edges))
    ckpt = HERE / f"checkpoint_round5_n{n}.json"
    t0 = time.time()
    proc = subprocess.run(
        ["./search3", str(n), str(SEEDS[n]), str(BUDGETS[n][0]),
         str(BUDGETS[n][1]), str(C32_CAP), str(ckpt), str(seed_path)],
        cwd=HERE, capture_output=True, text=True)
    print(proc.stderr.strip(), file=sys.stderr, flush=True)
    if proc.returncode != 0:
        raise RuntimeError(f"search3 failed n={n}: {proc.stderr[-2000:]}")
    rec = json.loads(proc.stdout)
    rec["annealing_seconds"] = round(time.time() - t0, 1)
    rec = verify(n, rec)
    print(f"n={n} counts={rec['counts']} agree={rec['agree_b_c_mitm_c_dfs']} "
          f"a={rec['agree_a_4_8_16']} cubic={rec['is_cubic']} "
          f"eval={rec['evaluations']}", flush=True)
    return n, rec


def main():
    subprocess.run(["gcc", "-O2", "-std=c11", "-Wall", "-Wextra",
                    "-o", "search3", "search3.c", "-lm"], cwd=HERE, check=True)
    ck64 = json.loads((HERE / "checkpoint_round3_n64.json").read_text())
    seed64_orig = [tuple(e) for e in ck64["edges"]]
    seed66_orig = split_vertex(64, seed64_orig, 31)
    seed68 = split_vertex(66, seed66_orig, 12)
    # Partial checkpoints from the stopped larger-budget attempt.
    seed64 = [tuple(e) for e in json.loads(
        (HERE / "checkpoint_round5_n64_partial.json").read_text())["edges"]]
    seed66 = [tuple(e) for e in json.loads(
        (HERE / "checkpoint_round5_n66_partial.json").read_text())["edges"]]
    ck70 = json.loads((HERE / "checkpoint_round3_n70.json").read_text())
    seed70 = [tuple(e) for e in ck70["edges"]]
    seeds = {64: seed64, 66: seed66, 68: seed68, 70: seed70}
    seed_source = {
        "64": "partial checkpoint from stopped larger-budget attempt seeded by round three winner, counts (0,0,24)",
        "66": "partial checkpoint from stopped larger-budget attempt seeded by expansion path split vertex 31 counts (0,1,26), partial counts (0,0,39)",
        "68": "expansion path split vertex 12 from n=66 seed, round four recorded counts (0,3,49)",
        "70": "round three winner checkpoint_round3_n70.json",
    }
    existing = {}
    if (HERE / "results_round5.json").exists():
        existing = json.loads((HERE / "results_round5.json").read_text())
    results = {
        "date": "2026-12-27", "round": 5,
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                       "earned_usd": 0},
        "seed_source": seed_source,
        "budgets": {str(n): {"restarts": BUDGETS[n][0],
                             "iterations_per_restart": BUDGETS[n][1],
                             "seed": SEEDS[n]} for n in SIZES},
        "seed_counts_4_8_16_checker_a": {},
        "seed_counts_checker_b": {},
        "baseline": existing.get("baseline", {}),
        "search": {k: v for k, v in existing.get("search", {}).items()
                   if int(k) not in SIZES},
        "status": "running",
        "note": "Checker A c32 skipped, checker B and both C counters give exact c32.",
    }
    for n in SIZES:
        counts_a = tuple(count_cycles_a(n, seeds[n], L) for L in (4, 8, 16))
        results["seed_counts_4_8_16_checker_a"][str(n)] = list(counts_a)
        print(f"seed n={n} counts 4/8/16 checker A={counts_a}", flush=True)
        write_results(results)
    for n in SIZES:
        if str(n) not in results["baseline"]:
            results["baseline"][str(n)] = baseline(n)
        print(f"baseline n={n} {results['baseline'][str(n)]['summary']}",
              flush=True)
        write_results(results)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(run_size, n, seeds[n]): n for n in SIZES}
        for fut in as_completed(futures):
            n, rec = fut.result()
            results["search"][str(n)] = rec
            write_results(results)
            print(f"checkpointed results_round5.json with n={n}", flush=True)
    for n in SIZES:
        results["seed_counts_checker_b"][str(n)] = power_cycle_counts(
            n, seeds[n], "b")
    results["status"] = "complete"
    write_results(results)
    print("wrote", HERE / "results_round5.json")


if __name__ == "__main__":
    main()
