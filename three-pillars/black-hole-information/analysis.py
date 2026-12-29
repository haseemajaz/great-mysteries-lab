"""Black hole information lane: extended Page curve and island toy.

Reuse: extends ~/workspace/great-mysteries-lab/mind-bending/page_curve_demo.py
(same Haar random pure state bipartition, same Page 1993 average entropy
formula, same island min leading order). Extensions here:
 1. Larger total dimension D = 65536 (was 4096), peak split 256 x 256.
 2. Island-model toy in continuous time: S(t) = min(S_rad_thermal(t),
    S_BH(t)) with Hawking mass loss M(t) = M0 (1 - t/tau)^(1/3), so
    S_BH(t) = S0 (1 - t/tau)^(2/3). Page time found by bisection and
    checked against the analytic solution, for two entropy flux factors.
 3. Second implementation recount: entropy recomputed from eigenvalues of
    the reduced density matrix (not Schmidt singular values), and the Page
    formula recomputed via harmonic numbers H_mn - H_n - (m-1)/(2n).

No black hole claim. Reproduction toy only. Solved 0, claims 0, $0.
AI declared.
"""
import json, math, os
import numpy as np

rng = np.random.default_rng(20261229)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")

# --- reused from page_curve_demo.py (Page 1993 average, nats) ---
def page_average(m, n):
    if m > n:
        m, n = n, m
    if m == 1:
        return 0.0
    return sum(1.0 / k for k in range(n + 1, m * n + 1)) - (m - 1) / (2 * n)

# --- second implementation of the same formula, via harmonic numbers ---
def page_average_harmonic(m, n):
    if m > n:
        m, n = n, m
    if m == 1:
        return 0.0
    h_mn = math.fsum(1.0 / k for k in range(1, m * n + 1))
    h_n = math.fsum(1.0 / k for k in range(1, n + 1))
    return h_mn - h_n - (m - 1) / (2 * n)

def entropy_svd(psi):
    s = np.linalg.svd(psi, compute_uv=False)
    p = s ** 2
    p = p[p > 1e-15]
    return float(-np.sum(p * np.log(p))), s

def entropy_eig(psi):
    # reduced density matrix on the smaller side, eigenvalues only
    if psi.shape[0] <= psi.shape[1]:
        rho = psi @ psi.conj().T
    else:
        rho = psi.conj().T @ psi
    w = np.linalg.eigvalsh(rho)
    w = w[w > 1e-15]
    return float(-np.sum(w * np.log(w)))

# Part A: Haar bipartition, D = 65536
D = 65536
splits = [(2 ** k, D // 2 ** k) for k in range(0, 17)]
rows = []
recount_max_diff = 0.0
for d_rad, d_bh in splits:
    assert d_rad * d_bh == D
    trials = 60 if min(d_rad, d_bh) <= 64 else 30
    ents = []
    for t in range(trials):
        psi = (rng.standard_normal((d_rad, d_bh))
               + 1j * rng.standard_normal((d_rad, d_bh)))
        psi /= np.linalg.norm(psi)
        ent, s = entropy_svd(psi)
        assert abs(np.sum(s ** 2) - 1.0) < 1e-10
        assert -1e-12 <= ent <= math.log(min(d_rad, d_bh)) + 1e-9
        if t < 3:  # second implementation recount on a subset
            recount_max_diff = max(recount_max_diff,
                                   abs(ent - entropy_eig(psi)))
        ents.append(ent)
    mean = float(np.mean(ents)); sd = float(np.std(ents, ddof=1)) if trials > 1 else 0.0
    pred = page_average(d_rad, d_bh)
    rows.append(dict(d_rad=d_rad, d_bh=d_bh, trials=trials,
                     mean_entropy_nats=mean, sd=sd,
                     page_formula_nats=pred,
                     island_min_nats=math.log(min(d_rad, d_bh)),
                     abs_diff_page=abs(mean - pred)))
    print(f"d_rad={d_rad:6d} d_bh={d_bh:6d} S={mean:.6f} sd={sd:.6f} "
          f"Page={pred:.6f} island_min={math.log(min(d_rad, d_bh)):.6f}")

# Page formula second implementation, exact agreement check on all splits
formula_recount_max_diff = max(
    abs(page_average(a, b) - page_average_harmonic(a, b)) for a, b in splits)

# Finite size peak deficit: log d - Page(d, d) should approach 0.5 nat
peak_deficits = {str(d): math.log(d) - page_average(d, d)
                 for d in (4, 16, 64, 256, 1024)}

# Part B: island toy, S(t) = min(S_rad_thermal, S_BH), t in units of tau
def island_toy(S0, alpha):
    # alpha = radiation entropy carried per unit of BH entropy lost.
    # alpha = 1 is the crude equal split toy. alpha = 4/3 is the blackbody
    # entropy flux factor for idealised Hawking emission.
    def s_bh(x):      # x = t / tau
        return S0 * (1.0 - x) ** (2.0 / 3.0)
    def s_rad(x):
        return alpha * (S0 - s_bh(x))
    def gap(x):
        return s_rad(x) - s_bh(x)
    lo, hi = 0.0, 1.0 - 1e-12
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if gap(mid) < 0:
            lo = mid
        else:
            hi = mid
    x_page = 0.5 * (lo + hi)
    # analytic: alpha (S0 - y) = y with y = S_BH at Page time
    y = alpha * S0 / (1.0 + alpha)
    x_analytic = 1.0 - (y / S0) ** 1.5
    grid = [i / 1000.0 for i in range(0, 1001)]
    s_curve = [min(s_rad(x), s_bh(x)) for x in grid]
    return dict(S0_nats=S0, alpha=alpha,
                page_time_fraction_numeric=x_page,
                page_time_fraction_analytic=x_analytic,
                abs_diff=abs(x_page - x_analytic),
                s_bh_at_page_nats=s_bh(x_page),
                s_bh_fraction_at_page=s_bh(x_page) / S0,
                peak_entropy_nats=min(s_rad(x_page), s_bh(x_page)),
                peak_entropy_grid_nats=max(s_curve),
                endpoint_start_nats=s_curve[0],
                endpoint_end_nats=s_curve[-1],
                naive_hawking_final_nats=s_rad(1.0 - 1e-12))

island = [island_toy(100.0, 1.0), island_toy(100.0, 4.0 / 3.0)]
for r in island:
    print(f"island toy alpha={r['alpha']:.4f} t_Page/tau="
          f"{r['page_time_fraction_numeric']:.6f} analytic="
          f"{r['page_time_fraction_analytic']:.6f} "
          f"S_BH(Page)/S0={r['s_bh_fraction_at_page']:.6f} "
          f"peak={r['peak_entropy_nats']:.4f} naive final="
          f"{r['naive_hawking_final_nats']:.4f}")

peak = max(rows, key=lambda r: r["mean_entropy_nats"])
checks = {
    "peak_at_equal_split_256_256": peak["d_rad"] == 256 and peak["d_bh"] == 256,
    "entropy_rises_then_falls": rows[0]["mean_entropy_nats"]
        < rows[8]["mean_entropy_nats"] > rows[-1]["mean_entropy_nats"],
    "endpoints_zero": abs(rows[0]["mean_entropy_nats"]) < 1e-12
        and abs(rows[-1]["mean_entropy_nats"]) < 1e-12,
    "max_abs_diff_vs_page_formula": max(r["abs_diff_page"] for r in rows),
    "all_within_3se_or_0p02_of_page": all(
        r["abs_diff_page"] < max(3 * r["sd"] / math.sqrt(r["trials"]), 0.02)
        for r in rows),
    "symmetry_max_diff": max(abs(rows[i]["mean_entropy_nats"]
                                 - rows[-1 - i]["mean_entropy_nats"])
                             for i in range(8)),
    "second_impl_entropy_recount_max_diff": recount_max_diff,
    "second_impl_page_formula_max_diff": formula_recount_max_diff,
    "peak_deficit_approaches_half_nat": abs(peak_deficits["1024"] - 0.5) < 0.001,
    "island_page_time_matches_analytic": all(r["abs_diff"] < 1e-9 for r in island),
    "island_endpoints_zero": all(abs(r["endpoint_start_nats"]) < 1e-12
                                 and abs(r["endpoint_end_nats"]) < 1e-9
                                 for r in island),
}
print(json.dumps(checks, indent=2))
assert checks["peak_at_equal_split_256_256"] and checks["entropy_rises_then_falls"]
assert checks["endpoints_zero"] and checks["all_within_3se_or_0p02_of_page"]
assert recount_max_diff < 1e-9 and formula_recount_max_diff < 1e-9
assert checks["island_page_time_matches_analytic"]

with open(OUT, "w") as f:
    json.dump(dict(
        model="Haar bipartition D=65536 plus island min toy, extended from "
              "mind-bending/page_curve_demo.py",
        units="nats", rows=rows, peak_deficits=peak_deficits,
        island_toy=island, checks=checks,
        claim="reproduction toy only, no black hole claim, solved 0, "
              "claims 0, $0, AI declared"), f, indent=2)
print("ALL CHECKS PASS, wrote", OUT)
