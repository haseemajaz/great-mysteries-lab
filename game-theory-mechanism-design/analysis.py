"""Game theory and mechanism design lane 12.

AI assistance declared. Solved 0, claims 0, spent $0, earned $0.
Reproductions and exact checks of known theory only. No novelty claimed.

Parts:
1. Exact small equilibria with Fraction arithmetic.
2. Spatial Prisoners Dilemma cooperation phase diagram (weak PD,
   Moore neighbourhood, imitate-best plus mutation), with a Fermi and well-mixed contrast.
3. First-price vs second-price auction: exact revenue equivalence,
   efficiency and fairness (symmetry, Gini, surplus variance) checks
   against Monte Carlo on identical value draws.

Run: python3 analysis.py   (writes results.json beside this file)
"""
import json
import os
from fractions import Fraction as F

import numpy as np

SEED = 20261229
HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- exact games
def pure_nash(pay):
    """pay[i][j] = (row payoff, col payoff), Fractions. Return list of (i, j)."""
    out = []
    for i in range(len(pay)):
        for j in range(len(pay[0])):
            row_best = all(pay[i][j][0] >= pay[ii][j][0] for ii in range(len(pay)))
            col_best = all(pay[i][j][1] >= pay[i][jj][1] for jj in range(len(pay[0])))
            if row_best and col_best:
                out.append((i, j))
    return out


def exact_games():
    res = {}

    # Prisoners Dilemma: T=5, R=3, P=1, S=0. Actions 0=C, 1=D.
    pd = [[(F(3), F(3)), (F(0), F(5))],
          [(F(5), F(0)), (F(1), F(1))]]
    ne = pure_nash(pd)
    res["prisoners_dilemma"] = {
        "payoffs_T_R_P_S": [5, 3, 1, 0],
        "pure_nash": [list(x) for x in ne],
        "unique_nash_is_DD": ne == [(1, 1)],
        "defection_strictly_dominant": bool(
            pd[1][0][0] > pd[0][0][0] and pd[1][1][0] > pd[0][1][0]),
        "CC_pareto_dominates_nash": bool(pd[0][0][0] > pd[1][1][0]
                                         and pd[0][0][1] > pd[1][1][1]),
        "grim_trigger_min_discount_factor": str(F(5 - 3, 5 - 1)),
    }

    # Stag Hunt: actions 0=Stag, 1=Hare.
    sh = [[(F(4), F(4)), (F(0), F(3))],
          [(F(3), F(0)), (F(3), F(3))]]
    ne = pure_nash(sh)
    # Mixed: opponent plays Stag with prob p. Indifference 4p = 3.
    p = F(3, 4)
    assert 4 * p == 3
    # Risk dominance by deviation-loss products.
    loss_stag = (sh[0][0][0] - sh[1][0][0]) * (sh[0][0][1] - sh[0][1][1])
    loss_hare = (sh[1][1][0] - sh[0][1][0]) * (sh[1][1][1] - sh[1][0][1])
    res["stag_hunt"] = {
        "pure_nash": [list(x) for x in ne],
        "two_pure_nash": ne == [(0, 0), (1, 1)],
        "mixed_nash_prob_stag": str(p),
        "deviation_loss_product_stag": str(loss_stag),
        "deviation_loss_product_hare": str(loss_hare),
        "hare_risk_dominant": bool(loss_hare > loss_stag),
        "stag_payoff_dominant": bool(sh[0][0][0] > sh[1][1][0]),
    }

    # Matching pennies: no pure Nash, uniform mixed.
    mp = [[(F(1), F(-1)), (F(-1), F(1))],
          [(F(-1), F(1)), (F(1), F(-1))]]
    res["matching_pennies"] = {
        "pure_nash": [list(x) for x in pure_nash(mp)],
        "mixed_nash": ["1/2", "1/2"],
        "indifference_exact": bool(F(1, 2) * 1 + F(1, 2) * -1 == 0),
    }

    # Rock paper scissors: no pure Nash, uniform mixed is exact best reply.
    rps_row = [[F(0), F(-1), F(1)], [F(1), F(0), F(-1)], [F(-1), F(1), F(0)]]
    rps = [[(rps_row[i][j], -rps_row[i][j]) for j in range(3)] for i in range(3)]
    evs = [sum(rps_row[i][j] * F(1, 3) for j in range(3)) for i in range(3)]
    res["rock_paper_scissors"] = {
        "pure_nash": [list(x) for x in pure_nash(rps)],
        "mixed_nash": ["1/3", "1/3", "1/3"],
        "action_expected_payoffs_vs_uniform": [str(e) for e in evs],
        "indifference_exact": bool(all(e == 0 for e in evs)),
    }

    # Public goods: N=4, multiplier r=3, contribution cost 1, split equally.
    # Marginal private return r/N = 3/4 < 1, so defect strictly dominates.
    # All contribute payoff r - 1 = 2 each; all defect payoff 0.
    N, r, cost = F(4), F(3), F(1)
    res["public_goods"] = {
        "N": 4, "multiplier_r": 3, "cost": 1,
        "marginal_private_return": str(r / N),
        "defection_strictly_dominant": bool(r / N < cost),
        "payoff_all_contribute_each": str(r - cost),
        "payoff_all_defect_each": "0",
        "socially_efficient_to_contribute": bool(r > cost),
        "dominance_threshold_r_star": str(N),
        "efficiency_threshold_r": "1",
        "dilemma_window": "1 < r < N",
    }
    return res


# ------------------------------------------------------- spatial phase diagram
DIRS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def _boundary(bs, ys, level=0.5):
    for i in range(len(bs) - 1):
        if ys[i] >= level >= ys[i + 1] and ys[i] > ys[i + 1]:
            return round(float(bs[i] + (bs[i + 1] - bs[i])
                               * (ys[i] - level) / (ys[i] - ys[i + 1])), 3)
    return None


def imitate_best_phase(bs, mus, seeds=4, L=36, steps=250, avg_last=50):
    """Weak PD T=b, R=1, P=S=0, Moore neighbourhood, torus. Synchronous
    imitate-the-best-neighbour (Nowak-May style, ties keep own strategy),
    then each cell flips with mutation probability mu. Batched array.
    Also records cooperator assortment: CC neighbour-pair fraction
    divided by x^2, the value expected under random mixing.
    """
    cfgs = [(b, mu, s) for b in bs for mu in mus for s in range(seeds)]
    M = len(cfgs)
    rng = np.random.default_rng(SEED)
    s = (rng.random((M, L, L)) < 0.5).astype(np.int8)
    b_arr = np.array([c[0] for c in cfgs])[:, None, None]
    mu_arr = np.array([c[1] for c in cfgs])[:, None, None]
    acc = np.zeros(M)
    for t in range(steps):
        sf = s.astype(np.float64)
        rs = np.roll(sf, 1, 1) + sf + np.roll(sf, -1, 1)
        c = np.roll(rs, 1, 2) + rs + np.roll(rs, -1, 2) - sf
        pay = np.where(s == 1, c, b_arr * c)
        best = pay.copy()
        best_s = s.copy()
        for dx, dy in DIRS:
            rp = np.roll(np.roll(pay, dx, 1), dy, 2)
            rstr = np.roll(np.roll(s, dx, 1), dy, 2)
            m = rp > best
            best = np.where(m, rp, best)
            best_s = np.where(m, rstr, best_s)
        s = best_s
        flip = rng.random(s.shape) < mu_arr
        s = np.where(flip, 1 - s, s).astype(np.int8)
        if t >= steps - avg_last:
            acc += s.mean(axis=(1, 2))
    vals = acc / avg_last
    x = s.mean(axis=(1, 2))
    cc = 0.5 * ((s * np.roll(s, 1, 1)).mean(axis=(1, 2))
                + (s * np.roll(s, 1, 2)).mean(axis=(1, 2)))
    assort = np.where(x > 0.02, cc / np.maximum(x ** 2, 1e-12), np.nan)
    grid, ag = {}, {}
    for cfg, v, a in zip(cfgs, vals, assort):
        grid.setdefault(cfg[:2], []).append(float(v))
        if not np.isnan(a):
            ag.setdefault(cfg[:2], []).append(float(a))
    out = {
        "setup": {
            "game": "weak PD, T=b, R=1, P=S=0, payoff summed over 8 Moore neighbours",
            "update": "synchronous imitate best neighbour, ties keep own, then mutation mu",
            "lattice": f"{L}x{L} torus", "steps": steps,
            "averaged_last_steps": avg_last, "seeds_per_cell": seeds,
            "initial_coop_fraction": 0.5, "rng_seed": SEED,
        },
        "mean_coop": {f"b={b}": {f"mu={mu}": round(float(np.mean(grid[(b, mu)])), 4)
                                  for mu in mus} for b in bs},
        "seed_sd_max": round(float(max(np.std(v) for v in grid.values())), 4),
        "coop_half_boundary_b": {
            f"mu={mu}": _boundary(bs, [float(np.mean(grid[(b, mu)])) for b in bs])
            for mu in mus},
        "monotonicity_violations_in_b_tol_0.02": int(sum(
            1 for mu in mus for i in range(len(bs) - 1)
            if np.mean(grid[(bs[i + 1], mu)]) > np.mean(grid[(bs[i], mu)]) + 0.02)),
        "assortment_CC_over_x_squared_final": {
            f"b={b}": {f"mu={mu}": (round(float(np.mean(ag[(b, mu)])), 3)
                                     if (b, mu) in ag else None)
                       for mu in mus} for b in bs},
    }
    return out


def fermi_phase(bs, Ks, seeds=3, L=32, steps=300, avg_last=100):
    """Same weak PD, synchronous Fermi imitation of one random neighbour,
    noise K, plus a well-mixed control at the same payoff scale
    (8 interactions, opponent from global frequency, expected payoff).
    Contrast shows the phase boundary depends on the update rule.
    """
    cfgs = [(b, K, s) for b in bs for K in Ks for s in range(seeds)]
    M = len(cfgs)
    rng = np.random.default_rng(SEED + 2)
    b_arr = np.array([c[0] for c in cfgs])[:, None, None]
    K_arr = np.array([c[1] for c in cfgs])[:, None, None]
    dirs = np.array(DIRS)
    mm = np.arange(M)[:, None, None]
    ii = np.arange(L)[None, :, None]
    jj = np.arange(L)[None, None, :]

    def run(spatial):
        s = (rng.random((M, L, L)) < 0.5).astype(np.float64)
        acc = np.zeros(M)
        for t in range(steps):
            if spatial:
                rs = np.roll(s, 1, 1) + s + np.roll(s, -1, 1)
                c = np.roll(rs, 1, 2) + rs + np.roll(rs, -1, 2) - s
                pay = np.where(s == 1, c, b_arr * c)
                d = dirs[rng.integers(0, 8, size=(M, L, L))]
                ni = (ii + d[..., 0]) % L
                nj = (jj + d[..., 1]) % L
                ns = s[mm, ni, nj]
                npay = pay[mm, ni, nj]
            else:
                x = s.mean(axis=(1, 2), keepdims=True)
                pay = np.where(s == 1, 8 * x, 8 * b_arr * x)
                ns = (rng.random((M, L, L)) < x).astype(np.float64)
                npay = np.where(ns == 1, 8 * x, 8 * b_arr * x)
            z = np.clip((npay - pay) / K_arr, -60, 60)
            prob = 1.0 / (1.0 + np.exp(-z))
            s = np.where(rng.random((M, L, L)) < prob, ns, s)
            if t >= steps - avg_last:
                acc += s.mean(axis=(1, 2))
        return acc / avg_last

    out = {"setup": {
        "update": "synchronous Fermi imitation of one random neighbour, noise K",
        "lattice": f"{L}x{L} torus", "steps": steps,
        "averaged_last_steps": avg_last, "seeds_per_cell": seeds,
        "note_b_equals_1": "neutral drift, seed dependent, not a phase",
    }}
    for label, spatial in [("spatial", True), ("well_mixed", False)]:
        vals = run(spatial)
        grid = {}
        for (b, K, _sd), v in zip(cfgs, vals):
            grid.setdefault((b, K), []).append(float(v))
        out[label + "_mean_coop"] = {
            f"b={b}": {f"K={K}": round(float(np.mean(grid[(b, K)])), 4)
                       for K in Ks} for b in bs}
        out[label + "_coop_half_boundary_b"] = {
            f"K={K}": _boundary(bs, [float(np.mean(grid[(b, K)])) for b in bs])
            for K in Ks}
    return out


# ------------------------------------------------------------------- auctions
def auction_exact(n):
    """Symmetric IPV, values iid Uniform[0,1], risk neutral, n bidders.
    Second price: truthful dominant, revenue E[2nd highest] = (n-1)/(n+1).
    First price BNE bid (n-1)/n * v, revenue (n-1)/n * E[max] = (n-1)/(n+1).
    Winner surplus means are both 1/(n+1). Variances differ by factor n^2:
    SP surplus is the top spacing, Beta(1, n); FP surplus is Vmax/n,
    Vmax ~ Beta(n, 1).
    """
    rev = F(n - 1, n + 1)
    welfare = F(n, n + 1)
    surplus_mean = F(1, n + 1)
    var_sp = F(n, (n + 1) ** 2 * (n + 2))
    var_fp = F(1, n * (n + 1) ** 2 * (n + 2))
    pay_var_sp = F(2 * (n - 1), (n + 1) ** 2 * (n + 2))
    pay_var_fp = F((n - 1) ** 2, n * (n + 1) ** 2 * (n + 2))
    return {
        "n": n,
        "expected_revenue_both_formats": str(rev),
        "expected_welfare_E_max_value": str(welfare),
        "efficiency_ratio_both": "1",
        "win_probability_each_bidder": str(F(1, n)),
        "winner_surplus_mean_both": str(surplus_mean),
        "winner_surplus_var_second_price": str(var_sp),
        "winner_surplus_var_first_price": str(var_fp),
        "surplus_var_ratio_SP_over_FP": str(var_sp / var_fp),
        "payment_var_ratio_SP_over_FP": str(pay_var_sp / pay_var_fp),
        "ex_post_surplus_gini_both": str(F(n - 1, n)),
        "first_price_BNE_bid": f"({n - 1}/{n}) * v",
    }


def auction_deviation_checks():
    # Second price truthful bidding weakly dominant on an exact grid,
    # tie broken by fair coin. Values, own bids, opponent bids in tenths.
    grid = [F(i, 10) for i in range(11)]
    worst_gain = F(0)
    for v in grid:
        for opp in grid:
            def payoff(bid):
                if bid > opp:
                    return v - opp
                if bid == opp:
                    return (v - opp) / 2
                return F(0)
            truthful = payoff(v)
            for bid in grid:
                worst_gain = max(worst_gain, payoff(bid) - truthful)
    # First price: log-derivative of (v-b) * (n b/(n-1))^(n-1) is
    # -1/(v-b) + (n-1)/b, exactly zero at b = (n-1) v / n.
    fp_checks = {}
    for n in (2, 3, 5, 10):
        v = F(3, 5)
        b = F(n - 1, n) * v
        deriv = -F(1, 1) / (v - b) + F(n - 1, 1) / b
        fp_checks[f"n={n}"] = {"v": str(v), "equilibrium_bid": str(b),
                               "log_derivative_at_bid": str(deriv)}
    return {
        "second_price_max_deviation_gain_on_tenths_grid": str(worst_gain),
        "second_price_truthful_weakly_dominant_on_grid": bool(worst_gain == 0),
        "first_price_first_order_condition": fp_checks,
    }


def auction_mc(ns=(2, 3, 5, 10), trials=300_000):
    rng = np.random.default_rng(SEED + 1)
    out = {}
    for n in ns:
        v = rng.random((trials, n))
        srt = np.sort(v, axis=1)
        vmax, v2 = srt[:, -1], srt[:, -2]
        rev_sp = v2
        rev_fp = (n - 1) / n * vmax
        sur_sp = vmax - v2
        sur_fp = vmax / n
        diff = rev_fp - rev_sp  # paired on identical draws
        win_shares = np.bincount(np.argmax(v, axis=1), minlength=n) / trials
        # Ex post Gini of bidder surplus: one winner holds all surplus.
        # Computed directly on a subsample to verify the (n-1)/n formula.
        sub = 20_000
        surplus = np.zeros((sub, n))
        surplus[np.arange(sub), np.argmax(v[:sub], axis=1)] = sur_sp[:sub]
        xs = np.sort(surplus, axis=1)
        idx = np.arange(1, n + 1)
        gini = (2 * (xs * idx).sum(axis=1) / (n * xs.sum(axis=1))
                - (n + 1) / n)
        exact = auction_exact(n)
        out[f"n={n}"] = {
            "exact": exact,
            "mc": {
                "trials": trials,
                "revenue_second_price": round(float(rev_sp.mean()), 5),
                "revenue_first_price": round(float(rev_fp.mean()), 5),
                "paired_revenue_diff_FP_minus_SP": round(float(diff.mean()), 6),
                "paired_diff_standard_error": round(
                    float(diff.std(ddof=1) / np.sqrt(trials)), 6),
                "paired_diff_z": round(
                    float(diff.mean() / (diff.std(ddof=1) / np.sqrt(trials))), 3),
                "welfare_mean": round(float(vmax.mean()), 5),
                "winner_surplus_mean_SP": round(float(sur_sp.mean()), 5),
                "winner_surplus_mean_FP": round(float(sur_fp.mean()), 5),
                "surplus_var_ratio_SP_over_FP": round(
                    float(sur_sp.var(ddof=1) / sur_fp.var(ddof=1)), 3),
                "payment_var_ratio_SP_over_FP": round(
                    float(rev_sp.var(ddof=1) / rev_fp.var(ddof=1)), 3),
                "win_share_max_abs_deviation_from_1_over_n": round(
                    float(np.max(np.abs(win_shares - 1 / n))), 5),
                "ex_post_gini_mean_subsample": round(float(gini.mean()), 5),
            },
        }
    return out


def main():
    bs = [round(1.0 + 0.1 * i, 2) for i in range(10)]     # 1.0 .. 1.9
    mus = [0.0, 0.001, 0.01, 0.05]
    results = {
        "lane": "game-theory-mechanism-design",
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0, "earned_usd": 0},
        "ai_declared": True,
        "posted": False,
        "exact_equilibria": exact_games(),
        "cooperation_phase_diagram_imitate_best": imitate_best_phase(bs, mus),
        "cooperation_contrast_fermi_and_well_mixed": fermi_phase(
            [1.0, 1.05, 1.1, 1.15, 1.2, 1.4], [0.02, 0.1, 0.5]),
        "auction_deviation_checks": auction_deviation_checks(),
        "auctions_first_vs_second_price": auction_mc(),
        "falsifier": (
            "Any exact check failing, a paired auction revenue difference "
            "beyond 4 standard errors, surplus variance ratio off n^2 by "
            "more than Monte Carlo error, or imitate-best cooperation at "
            "b=1.3, mu=0.01 falling to the well-mixed level (near zero), "
            "would falsify the "
            "implementation or the stated theory conditions."
        ),
        "next_criterion": (
            "Break revenue equivalence on purpose: risk-averse bidders "
            "(CRRA) or asymmetric value distributions, pre-register the "
            "predicted sign and size of the revenue gap, then test. "
            "Spatial side: asynchronous update and scale-free network, "
            "boundary b at coop=0.5 compared at matched mean degree."
        ),
    }
    path = os.path.join(HERE, "results.json")
    with open(path, "w") as fh:
        json.dump(results, fh, indent=2)
    print("wrote", path)
    pdg = results["cooperation_phase_diagram_imitate_best"]
    print("imitate-best coop=0.5 boundary b:", pdg["coop_half_boundary_b"])
    print("seed sd max:", pdg["seed_sd_max"],
          "monotonicity violations:", pdg["monotonicity_violations_in_b_tol_0.02"])
    for b in bs:
        print(f"b={b}", [pdg["mean_coop"][f"b={b}"][f"mu={mu}"] for mu in mus],
              "assort", [pdg["assortment_CC_over_x_squared_final"][f"b={b}"][f"mu={mu}"]
                         for mu in mus])
    fer = results["cooperation_contrast_fermi_and_well_mixed"]
    print("fermi spatial:", fer["spatial_mean_coop"])
    print("fermi well-mixed:", fer["well_mixed_mean_coop"])
    for n, d in results["auctions_first_vs_second_price"].items():
        print(n, d["mc"])


if __name__ == "__main__":
    main()
