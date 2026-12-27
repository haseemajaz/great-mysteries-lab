"""Round five: weighted denser MaxCut, classical suboptimal first,
then QAOA. Directed by Muhammad Haseem Ajaz, AI assistance from
Muse (Meta AI) declared.

Pilot mode screens families and sizes for a regime where the
round four classical budgets (local search 200 restarts, annealing)
miss the exact optimum. Main mode uses fresh seeds in the chosen
regime and runs exact QAOA expectation by full statevector
(qaoa_weighted.c), so gaps to optimum and to classical are honest.
"""
from __future__ import annotations
import json, subprocess, sys, time
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
PILOT_SEED = 20261229
MAIN_SEED = 20261230
FAMILIES = {
    # name: (edge probability, weight kind)
    "pos_dense": (0.5, "uniform01"),
    "signed_dense": (0.5, "normal_scaled"),
    "pos_p03": (0.3, "uniform01"),
    "signed_p03": (0.3, "normal_scaled"),
}

def compile_c(source, binary):
    if not binary.exists() or binary.stat().st_mtime < source.stat().st_mtime:
        subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp",
                        "-o", str(binary), str(source), "-lm"],
                       check=True)
    return binary

def solvers():
    return compile_c(HERE / "weighted_solvers.c",
                     HERE / "weighted_solvers")

def qaoa_binary():
    return compile_c(HERE / "qaoa_weighted.c", HERE / "qaoa_weighted")

def generate(rng, family, n):
    p, kind = FAMILIES[family]
    edges = []
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                if kind == "uniform01":
                    w = float(rng.random())
                else:
                    w = float(rng.normal() / np.sqrt(n * p))
                edges.append((i, j, w))
    return edges

def edge_lines(edges):
    return "\n".join(f"{i} {j} {w:.12f}" for i, j, w in edges) + "\n"

def exact_optimum(n, edges):
    inp = f"{n} {len(edges)}\n" + edge_lines(edges)
    out = subprocess.run([str(solvers()), "exact"], input=inp,
                         capture_output=True, text=True,
                         check=True).stdout.split()
    return float(out[0]), int(out[1])

def classical(n, edges, seed, optimum):
    inp = f"{n} {len(edges)} {seed} {optimum:.12f}\n" + edge_lines(edges)
    out = subprocess.run([str(solvers()), "classical"], input=inp,
                         capture_output=True, text=True,
                         check=True).stdout.split()
    keys = ["local1", "local10", "local200", "local5000",
            "local_hits_5000", "anneal64_best", "anneal64_mean_best",
            "anneal256_best", "anneal256_mean_best"]
    rec = {}
    for k, v in zip(keys, out):
        rec[k] = int(v) if k == "local_hits_5000" else float(v)
    return rec

def normalised(value, optimum, random_mean):
    return (value - random_mean) / (optimum - random_mean)

def instance_record(family, n, index, edges, seed):
    optimum, opt_count = exact_optimum(n, edges)
    cls = classical(n, edges, seed, optimum)
    random_mean = 0.5 * sum(w for _, _, w in edges)
    rec = {"family": family, "n": n, "index": index,
           "edge_count": len(edges),
           "density": len(edges) / (n * (n - 1) / 2),
           "weight_sum": sum(w for _, _, w in edges),
           "random_mean_cut": random_mean,
           "optimum": optimum, "optimum_assignments": opt_count,
           "classical": cls,
           "edges": [[i, j, w] for i, j, w in edges]}
    for name in ["local1", "local10", "local200", "local5000",
                 "anneal64_best", "anneal256_best"]:
        rec[f"{name}_normalised"] = normalised(
            cls[name], optimum, random_mean)
        rec[f"{name}_miss"] = bool(cls[name] < optimum - 1e-9)
    return rec

def pilot():
    rng = np.random.default_rng(PILOT_SEED)
    checkpoint = HERE / "results_round5_pilot_checkpoint.jsonl"
    done = {}
    if checkpoint.exists():
        for line in checkpoint.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done[(r["family"], r["n"], r["index"])] = r
    records = []
    for family in FAMILIES:
        for n, per in [(20, 8), (24, 8), (28, 5)]:
            for index in range(per):
                edges = generate(rng, family, n)
                key = (family, n, index)
                if key in done:
                    records.append(done[key])
                    print("resume", key, flush=True)
                    continue
                t0 = time.time()
                rec = instance_record(family, n, index, edges,
                                      PILOT_SEED + 1000 * n + index)
                rec["seconds"] = time.time() - t0
                records.append(rec)
                with checkpoint.open("a") as f:
                    f.write(json.dumps(rec) + "\n")
                print(family, n, index,
                      "opt", round(rec["optimum"], 4),
                      "l10miss", rec["local10_miss"],
                      "l200miss", rec["local200_miss"],
                      "l200norm", round(rec["local200_normalised"], 4),
                      "a64miss", rec["anneal64_best_miss"],
                      f"{rec['seconds']:.0f}s", flush=True)
    summary = {}
    for family in FAMILIES:
        for n in [20, 24, 28]:
            sub = [r for r in records
                   if r["family"] == family and r["n"] == n]
            if not sub:
                continue
            summary[f"{family}_n{n}"] = {
                "instances": len(sub),
                "mean_density": float(np.mean(
                    [r["density"] for r in sub])),
                "local10_misses": int(sum(r["local10_miss"] for r in sub)),
                "local200_misses": int(sum(
                    r["local200_miss"] for r in sub)),
                "local5000_misses": int(sum(
                    r["local5000_miss"] for r in sub)),
                "anneal64_misses": int(sum(
                    r["anneal64_best_miss"] for r in sub)),
                "anneal256_misses": int(sum(
                    r["anneal256_best_miss"] for r in sub)),
                "mean_local10_normalised": float(np.mean(
                    [r["local10_normalised"] for r in sub])),
                "mean_local200_normalised": float(np.mean(
                    [r["local200_normalised"] for r in sub])),
                "mean_anneal64_normalised": float(np.mean(
                    [r["anneal64_best_normalised"] for r in sub])),
                "mean_local_hits_5000": float(np.mean(
                    [r["classical"]["local_hits_5000"] for r in sub])),
            }
    out = {"experiment": "round five pilot screen, weighted denser",
           "seed": PILOT_SEED, "summary": summary, "instances": records}
    path = HERE / "results_round5_pilot.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print("wrote", path)


def qaoa_exact(n, edges, depth, budget, thresh1, thresh2):
    """Exact QAOA expectation by half-statevector C evaluator.
    Weights scaled so sum w^2 = n, angles O(1); result unscaled."""
    scale = float(np.sqrt(n / sum(w * w for _, _, w in edges)))
    starts = []
    for s in [1.0]:
        gammas = list(s * np.linspace(0.9, 0.45, depth))
        betas = list(s * np.linspace(0.45, 0.2, depth))
        starts.append(gammas + betas)
    inp = (f"{n} {len(edges)} {depth} {budget} {len(starts)} "
           f"{thresh1 * scale:.12f} {thresh2 * scale:.12f}\n"
           + "\n".join(f"{i} {j} {w * scale:.12f}" for i, j, w in edges)
           + "\n" + "\n".join(" ".join(f"{a:.6f}" for a in st)
                              for st in starts) + "\n")
    import os
    env = dict(os.environ, OMP_NUM_THREADS="2")
    out = subprocess.run([str(qaoa_binary())], input=inp,
                         capture_output=True, text=True, check=True,
                         env=env).stdout.split()
    return {"expected_cut": float(out[0]) / scale,
            "evaluations": int(out[1]),
            "prob_ge_local10": float(out[2]),
            "prob_ge_optimum": float(out[3]),
            "angles": [float(v) for v in out[4:]],
            "weight_scale": scale, "budget": budget}

def qaoa_p1_expected(n, edges, gamma, beta):
    """Exact depth-1 QAOA expected weighted cut, analytic formula
    derived in REPORT_ROUND5.md, validated against statevector."""
    W = np.zeros((n, n))
    for i, j, w in edges:
        W[i, j] += w; W[j, i] += w
    ii = np.array([e[0] for e in edges]); jj = np.array([e[1] for e in edges])
    ww = np.array([e[2] for e in edges])
    cosW = np.cos(gamma * W)
    rowprod = np.prod(cosW, axis=1)
    # Products over k != i,j: divide out k=i and k=j factors.
    # cosW[j,j]=1, cosW[j,i]=cos(gamma*w_ij).
    denom = np.cos(gamma * ww)
    prod_j = rowprod[jj] / denom
    prod_i = rowprod[ii] / denom
    B = -np.sin(gamma * ww) * prod_j
    C = -np.sin(gamma * ww) * prod_i
    A_mat = W[ii]  # edges x n, a_k = w_ik
    B_mat = W[jj]
    # Exclude k=i,j by zeroing those columns per edge: cos(0)=1.
    A_mat = A_mat.copy(); B_mat = B_mat.copy()
    rows = np.arange(len(edges))
    A_mat[rows, ii] = 0; A_mat[rows, jj] = 0
    B_mat[rows, ii] = 0; B_mat[rows, jj] = 0
    D = 0.5 * (np.prod(np.cos(gamma * (A_mat - B_mat)), axis=1)
               - np.prod(np.cos(gamma * (A_mat + B_mat)), axis=1))
    c, s = np.cos(2 * beta), np.sin(2 * beta)
    mm = c * s * (B + C) + s * s * D
    return float(np.sum(ww * (1.0 - mm) / 2.0))

def qaoa_p1_optimise(n, edges):
    from scipy.optimize import minimize
    scale = float(np.sqrt(n / sum(w * w for _, _, w in edges)))
    scaled = [(i, j, w * scale) for i, j, w in edges]
    best = None; evals = 0
    for start in [(0.9, 0.45), (0.54, 0.27), (1.4, 0.35), (0.3, 0.6)]:
        def neg(x):
            nonlocal evals; evals += 1
            return -qaoa_p1_expected(n, scaled, x[0], x[1])
        res = minimize(neg, np.array(start), method="Nelder-Mead",
                       options={"maxfev": 120, "xatol": 1e-6,
                                "fatol": 1e-9})
        if best is None or res.fun < best.fun:
            best = res
    return {"expected_cut": float(-best.fun / scale),
            "gamma": float(best.x[0]), "beta": float(best.x[1]),
            "evaluations": evals, "weight_scale": scale}

def main_exact():
    rng = np.random.default_rng(MAIN_SEED)
    plan = []
    for family in ["pos_dense", "signed_p03"]:
        for index in range(2):
            plan.append((family, 24, index, generate(rng, family, 24)))
    checkpoint = HERE / "results_round5_checkpoint.jsonl"
    done = {}
    if checkpoint.exists():
        for line in checkpoint.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done[(r["family"], r["n"], r["index"])] = r
    records = []
    for family, n, index, edges in plan:
        key = (family, n, index)
        if key in done:
            records.append(done[key]); print("resume", key, flush=True)
            continue
        t0 = time.time()
        rec = instance_record(family, n, index, edges,
                              MAIN_SEED + 1000 * n + index)
        rec["qaoa"] = {}
        for depth, budget in [(1, 0), (2, 30), (3, 30)]:
            if depth == 1:
                # Analytic exact expectation, no statevector needed.
                res = qaoa_p1_optimise(n, edges)
                res["prob_ge_local10"] = None
                res["prob_ge_optimum"] = None
                res["angles"] = [res["gamma"], res["beta"]]
            else:
                res = qaoa_exact(n, edges, depth, budget,
                                 rec["classical"]["local10"],
                                 rec["optimum"])
            res["normalised"] = normalised(
                res["expected_cut"], rec["optimum"],
                rec["random_mean_cut"])
            res["ratio_to_optimum"] = res["expected_cut"] / rec["optimum"]
            rec["qaoa"][str(depth)] = res
            print(family, index, "depth", depth,
                  "norm", round(res["normalised"], 4),
                  "p_opt", res["prob_ge_optimum"], flush=True)
        rec["seconds"] = time.time() - t0
        records.append(rec)
        with checkpoint.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(family, n, index, "done", round(rec["seconds"]), "s",
              flush=True)
    summary = {}
    for family in ["pos_dense", "signed_p03"]:
        sub = [r for r in records if r["family"] == family]
        row = {"instances": len(sub),
               "local1_misses": int(sum(r["local1_miss"] for r in sub)),
               "local10_misses": int(sum(r["local10_miss"] for r in sub)),
               "local200_misses": int(sum(
                   r["local200_miss"] for r in sub)),
               "mean_local1_normalised": float(np.mean(
                   [r["local1_normalised"] for r in sub])),
               "mean_local10_normalised": float(np.mean(
                   [r["local10_normalised"] for r in sub]))}
        for d in ["1", "2", "3"]:
            row[f"qaoa_p{d}_mean_normalised"] = float(np.mean(
                [r["qaoa"][d]["normalised"] for r in sub]))
            probs = [r["qaoa"][d]["prob_ge_optimum"] for r in sub
                     if r["qaoa"][d]["prob_ge_optimum"] is not None]
            row[f"qaoa_p{d}_mean_prob_ge_optimum"] = (
                float(np.mean(probs)) if probs else None)
            row[f"qaoa_p{d}_expected_beats_local10"] = int(sum(
                r["qaoa"][d]["expected_cut"] > r["classical"]["local10"]
                for r in sub))
        summary[family] = row
    out = {"experiment": "round five exact arm n=24 weighted denser",
           "seed": MAIN_SEED, "summary": summary, "instances": records}
    path = HERE / "results_round5.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(summary, indent=2)); print("wrote", path)

def main_large():
    rng = np.random.default_rng(MAIN_SEED + 7)
    plan = []
    for family in ["pos_dense", "signed_dense", "signed_p03"]:
        for n in [60, 90]:
            for index in range(4):
                plan.append((family, n, index, generate(rng, family, n)))
    checkpoint = HERE / "results_round5_large_checkpoint.jsonl"
    done = {}
    if checkpoint.exists():
        for line in checkpoint.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done[(r["family"], r["n"], r["index"])] = r
    records = []
    for family, n, index, edges in plan:
        key = (family, n, index)
        if key in done:
            records.append(done[key]); print("resume", key, flush=True)
            continue
        t0 = time.time()
        # Classical first, reference is best-known from strong budgets.
        # Exact optimum unknown at this size; classical() needs an
        # optimum only for hit counting, pass inf so hits stay 0.
        cls = classical(n, edges, MAIN_SEED + 1000 * n + index,
                        float("inf"))
        reference = max(cls["local5000"], cls["anneal256_best"])
        random_mean = 0.5 * sum(w for _, _, w in edges)
        rec = {"family": family, "n": n, "index": index,
               "edge_count": len(edges),
               "density": len(edges) / (n * (n - 1) / 2),
               "random_mean_cut": random_mean,
               "best_known_cut": reference,
               "best_known_source": ("local5000" if cls["local5000"]
                                     >= cls["anneal256_best"]
                                     else "anneal256"),
               "classical": cls, "edges": [[i, j, w] for i, j, w in edges]}
        for name in ["local1", "local10", "local200", "local5000",
                     "anneal64_best", "anneal256_best"]:
            rec[f"{name}_normalised_to_best_known"] = normalised(
                cls[name], reference, random_mean)
            rec[f"{name}_below_best_known"] = bool(
                cls[name] < reference - 1e-9)
        p1 = qaoa_p1_optimise(n, edges)
        p1["normalised_to_best_known"] = normalised(
            p1["expected_cut"], reference, random_mean)
        rec["qaoa_p1"] = p1
        rec["seconds"] = time.time() - t0
        records.append(rec)
        with checkpoint.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(family, n, index,
              "l200norm", round(rec["local200_normalised_to_best_known"], 4),
              "l10norm", round(rec["local10_normalised_to_best_known"], 4),
              "p1norm", round(p1["normalised_to_best_known"], 4),
              round(rec["seconds"]), "s", flush=True)
    summary = {}
    for family in ["pos_dense", "signed_dense", "signed_p03"]:
        for n in [60, 90]:
            sub = [r for r in records
                   if r["family"] == family and r["n"] == n]
            summary[f"{family}_n{n}"] = {
                "instances": len(sub),
                "local10_below_best_known": int(sum(
                    r["local10_below_best_known"] for r in sub)),
                "local200_below_best_known": int(sum(
                    r["local200_below_best_known"] for r in sub)),
                "anneal64_below_best_known": int(sum(
                    r["anneal64_best_below_best_known"] for r in sub)),
                "mean_local1_normalised": float(np.mean(
                    [r["local1_normalised_to_best_known"] for r in sub])),
                "mean_local10_normalised": float(np.mean(
                    [r["local10_normalised_to_best_known"] for r in sub])),
                "mean_local200_normalised": float(np.mean(
                    [r["local200_normalised_to_best_known"] for r in sub])),
                "mean_qaoa_p1_normalised": float(np.mean(
                    [r["qaoa_p1"]["normalised_to_best_known"]
                     for r in sub])),
                "qaoa_p1_expected_beats_local10": int(sum(
                    r["qaoa_p1"]["expected_cut"] > r["classical"]["local10"]
                    for r in sub)),
            }
    out = {"experiment": "round five large arm, best-known reference",
           "seed": MAIN_SEED + 7, "summary": summary,
           "instances": records}
    path = HERE / "results_round5_large.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(summary, indent=2)); print("wrote", path)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "pilot":
        pilot()
    elif len(sys.argv) > 1 and sys.argv[1] == "main":
        main_exact()
    elif len(sys.argv) > 1 and sys.argv[1] == "large":
        main_large()
    else:
        print("usage: qaoa_round5.py pilot|main|large")
