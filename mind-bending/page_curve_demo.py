"""Mind-bending demo: Page curve from exact random pure states.

Model: total Hilbert space dimension D = d_rad * d_bh fixed.
Evaporation step transfers dimension from black hole to radiation.
At each split, draw Haar random pure state (complex Gaussian, normalised),
compute exact von Neumann entropy of radiation via Schmidt coefficients.
Compare with Page (1993) average entropy formula and island min formula
S = min(log d_rad, log d_bh) in nats, leading order.
No black hole claim. Toy unitary evaporation only.
"""
import json, math
import numpy as np

rng = np.random.default_rng(20261229)
D = 4096
splits = [(1,4096),(2,2048),(4,1024),(8,512),(16,256),(32,128),(64,64),
          (128,32),(256,16),(512,8),(1024,4),(2048,2),(4096,1)]
trials = 40

def page_average(m, n):
    # Page 1993 average entropy, m <= n wlog, nats
    if m > n: m, n = n, m
    if m == 1: return 0.0
    # sum_{k=n+1}^{mn} 1/k - (m-1)/(2n)
    return sum(1.0/k for k in range(n+1, m*n+1)) - (m-1)/(2*n)

rows = []
for d_rad, d_bh in splits:
    assert d_rad * d_bh == D
    ents = []
    for _ in range(trials):
        psi = (rng.standard_normal((d_rad, d_bh)) + 1j*rng.standard_normal((d_rad, d_bh)))
        psi /= np.linalg.norm(psi)
        s = np.linalg.svd(psi, compute_uv=False)
        p = s**2
        p = p[p > 1e-15]
        ents.append(float(-np.sum(p*np.log(p))))
        # exact checks
        assert abs(np.sum(s**2) - 1.0) < 1e-10
        assert ents[-1] <= math.log(min(d_rad, d_bh)) + 1e-9
        assert ents[-1] >= -1e-12
    mean = float(np.mean(ents)); sd = float(np.std(ents, ddof=1))
    pred = page_average(d_rad, d_bh)
    island = math.log(min(d_rad, d_bh))
    rows.append(dict(d_rad=d_rad, d_bh=d_bh, mean_entropy_nats=mean,
                     sd=sd, page_formula_nats=pred, island_min_nats=island,
                     abs_diff_page=abs(mean-pred)))
    print(f"d_rad={d_rad:5d} d_bh={d_bh:5d} S={mean:.6f} sd={sd:.6f} "
          f"Page={pred:.6f} island_min={island:.6f}")

peak = max(rows, key=lambda r: r["mean_entropy_nats"])
checks = {
    "peak_at_equal_split": peak["d_rad"] == 64 and peak["d_bh"] == 64,
    "entropy_rises_then_falls": rows[0]["mean_entropy_nats"] < rows[6]["mean_entropy_nats"] > rows[-1]["mean_entropy_nats"],
    "endpoints_zero": abs(rows[0]["mean_entropy_nats"]) < 1e-12 and abs(rows[-1]["mean_entropy_nats"]) < 1e-12,
    "max_abs_diff_vs_page_formula": max(r["abs_diff_page"] for r in rows),
    "all_within_3sd_or_0p02_of_page": all(
        r["abs_diff_page"] < max(3*r["sd"]/math.sqrt(trials), 0.02) for r in rows),
    "symmetry_max_diff": max(abs(rows[i]["mean_entropy_nats"]-rows[-1-i]["mean_entropy_nats"]) for i in range(6)),
}
print(json.dumps(checks, indent=2))
assert checks["peak_at_equal_split"] and checks["entropy_rises_then_falls"]
assert checks["endpoints_zero"] and checks["all_within_3sd_or_0p02_of_page"]
with open("results.json", "w") as f:
    json.dump(dict(model="Haar random pure state bipartition, D=4096, 40 trials per split",
                   units="nats", rows=rows, checks=checks,
                   claim="toy unitary evaporation only, no black hole solved"), f, indent=2)
print("ALL CHECKS PASS")
