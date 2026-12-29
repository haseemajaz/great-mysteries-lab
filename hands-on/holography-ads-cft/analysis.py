"""Holography AdS/CFT lane: exact toy Page curve, island min model.

Builds on mind-bending/page_curve_demo.py (Haar D=4096) and
three-pillars/black-hole-information (Haar D=65536, island toy S0=100).
Here S0 = ln(4096) nats so the toy scale matches the Haar demo total
dimension, and the primary entropy flux factor is alpha = 4/3.

Model, x = t/tau in [0,1], tau normalised to 1:
  S_BH(x)      = S0 * (1-x)^(2/3)          island branch, falling
                 (from M(t)=M0(1-x)^(1/3), S_BH proportional to M^2)
  S_Hawking(x) = alpha * (S0 - S_BH(x))    naive Hawking branch, rising
  S(x)         = min(S_Hawking(x), S_BH(x))
Island branch is leading order only: area term S_BH, bulk field entropy
of radiation union island omitted. Branches are imposed, not derived
from a gravitational path integral. No paradox solved claim.
Solved 0, claims 0, $0, AI declared.
"""
import csv, json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
S0 = math.log(4096)          # 8.317766166719343 nats, matches Haar D
ALPHAS = [1.0, 4.0/3.0]      # sensitivity: equal split, blackbody flux
PRIMARY = 4.0/3.0

def branches(x, alpha):
    s_bh = S0 * (1.0 - x) ** (2.0/3.0) if x < 1.0 else 0.0
    return alpha * (S0 - s_bh), s_bh

def page_point(alpha):
    # alpha*(S0-y)=y  =>  y = alpha*S0/(1+alpha);  y=S0(1-x)^(2/3)
    y = alpha * S0 / (1.0 + alpha)
    x = 1.0 - (y / S0) ** 1.5
    # independent bisection recount
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        h, b = branches(mid, alpha)
        if h < b: lo = mid
        else: hi = mid
    return x, y, 0.5 * (lo + hi)

results = {"lane": "hands-on holography AdS/CFT Page curve toy",
           "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                          "earned_usd": 0, "posted": False},
           "ai_declared": True, "units": "nats, x=t/tau dimensionless",
           "parameters": {"S0_nats": S0, "S0_definition": "ln(4096)",
                          "primary_alpha": PRIMARY, "alphas": ALPHAS,
                          "tau": 1.0},
           "cases": {}}
checks = {}

for alpha in ALPHAS:
    x_page, peak, x_bisect = page_point(alpha)
    h_at, b_at = branches(x_page, alpha)
    # analytic derivatives dx: dS_BH/dx = -(2/3) S0 (1-x)^(-1/3)
    d_bh = -(2.0/3.0) * S0 * (1.0 - x_page) ** (-1.0/3.0)
    d_hawk = -alpha * d_bh
    eps = 1e-7
    left = min(branches(x_page - eps, alpha))
    right = min(branches(x_page + eps, alpha))
    grid = [i / 10000 for i in range(10001)]
    curve = [min(branches(x, alpha)) for x in grid]
    switch_ok = all(
        (branches(x, alpha)[0] <= branches(x, alpha)[1]) == (x <= x_page + 1e-12)
        for x in grid[::10])
    rise = all(curve[i] <= curve[i+1] + 1e-12 for i in range(int(x_page*10000)))
    fall = all(curve[i] >= curve[i+1] - 1e-12
               for i in range(int(x_page*10000)+1, 10000))
    case = {
        "alpha": alpha, "page_time_fraction": x_page,
        "page_time_bisection": x_bisect,
        "page_time_abs_diff": abs(x_page - x_bisect),
        "peak_entropy_nats": peak,
        "peak_fraction_of_S0": peak / S0,
        "branch_gap_at_page": abs(h_at - b_at),
        "left_limit_eps1e-7": left, "right_limit_eps1e-7": right,
        "continuity_gap_eps": abs(left - right),
        "derivative_left_hawking_per_tau": d_hawk,
        "derivative_right_island_per_tau": d_bh,
        "endpoint_start_nats": min(branches(0.0, alpha)),
        "endpoint_end_nats": min(branches(1.0, alpha)),
        "naive_hawking_final_nats": branches(1.0, alpha)[0],
        "grid_peak_nats": max(curve),
        "grid_peak_x": grid[curve.index(max(curve))],
    }
    results["cases"][str(alpha)] = case
    checks[f"alpha_{alpha:.4f}"] = {
        "min_switch_at_page": bool(switch_ok),
        "continuity_branch_gap_lt_1e-12": case["branch_gap_at_page"] < 1e-12,
        "continuity_eps_gap_lt_1e-5": case["continuity_gap_eps"] < 1e-5,
        "derivative_sign_change": d_hawk > 0 > d_bh,
        "endpoints_zero": case["endpoint_start_nats"] == 0.0
                          and case["endpoint_end_nats"] == 0.0,
        "monotone_rise_then_fall_grid": bool(rise and fall),
        "bisection_matches_analytic_lt_1e-12":
            case["page_time_abs_diff"] < 1e-12,
    }
    print(f"alpha={alpha:.6f} x_Page={x_page:.10f} peak={peak:.10f} "
          f"dS_left={d_hawk:.6f} dS_right={d_bh:.6f} "
          f"gap={case['branch_gap_at_page']:.3e}")

# Haar comparison numbers read from mind-bending results if present
haar_path = HERE.parents[1] / "mind-bending" / "results.json"
haar = json.loads(haar_path.read_text())
peak_row = max(haar["rows"], key=lambda r: r["mean_entropy_nats"])
results["haar_mind_bending_comparison"] = {
    "D": 4096, "peak_split": [peak_row["d_rad"], peak_row["d_bh"]],
    "peak_mean_nats": peak_row["mean_entropy_nats"],
    "peak_page_formula_nats": peak_row["page_formula_nats"],
    "peak_island_min_nats": peak_row["island_min_nats"],
    "island_min_minus_page_formula":
        peak_row["island_min_nats"] - peak_row["page_formula_nats"],
    "alpha1_toy_peak_equals_ln64":
        abs(results["cases"]["1.0"]["peak_entropy_nats"] - math.log(64)),
}
checks["alpha1_peak_is_ln64"] = \
    results["haar_mind_bending_comparison"]["alpha1_toy_peak_equals_ln64"] < 1e-12
results["checks"] = checks
assert all(v for c in checks.values() if isinstance(c, dict) for v in c.values())
assert checks["alpha1_peak_is_ln64"]

with open(HERE / "curve.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["x_t_over_tau", "S_hawking_alpha4_3", "S_island",
                "S_min_alpha4_3", "S_min_alpha1", "branch_alpha4_3"])
    x_page = results["cases"][str(PRIMARY)]["page_time_fraction"]
    for i in range(101):
        x = i / 100
        h, b = branches(x, PRIMARY)
        w.writerow([f"{x:.2f}", f"{h:.10f}", f"{b:.10f}",
                    f"{min(h,b):.10f}", f"{min(branches(x,1.0)):.10f}",
                    "hawking" if x < x_page else "island"])
(HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n")
print(json.dumps(checks, indent=2))
print("ALL CHECKS PASS")
