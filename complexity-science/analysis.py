#!/usr/bin/env python3
"""Tipping-point early warning signals (EWS) in a simulated fold bifurcation.

Model (saddle-node normal form, additive white noise):
    dx = (mu(t) - x^2) dt + sigma dW
Stable branch x* = sqrt(mu) for mu > 0. Linear restoring rate
lambda = -2 sqrt(mu) tends to 0 as mu tends to 0 (critical slowing down),
so rolling variance and lag-1 autocorrelation should rise before tipping.

Classes (same initial state, same noise level, same clock):
  tipping    mu: 1.00 -> -0.25 linearly over t in [0, 100]; mu = 0 at t = 80
  near_miss  mu: 1.00 ->  0.20 linearly over t in [0, 100]; never tips
  stationary mu: 1.00 constant; never tips

Primary question: can a pre-set combined variance + autocorrelation alarm,
with its threshold calibrated on a separate calibration half at a 5 percent
false alarm target, detect tipping at least 5 time units before mu = 0
(alarm confirmed by t = 75) on held-out trajectories, and at what exact
false alarm rate on held-out controls?

AI assistance declared: Muse (Meta AI) wrote this code at the direction of
Muhammad Haseem Ajaz. Solved 0, claims 0, spent $0, earned $0.
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

SEED = 20261229
N_PER_CLASS = 600
SIGMA = 0.15
T_END = 100.0
DT_SAMPLE = 0.1
SUBSTEPS = 10
WINDOW = 150          # samples (15 time units)
STEP = 5              # samples between rolling windows
T_BIF = 80.0          # mu crosses 0 in the tipping class
T_ALARM_BY = 75.0     # alarm must be confirmed by here (lead >= 5)
T_TAU_BY = 70.0       # Kendall-tau trend uses windows ending by here
TARGET_FPR = 0.05
PERSIST = 3           # consecutive windows above threshold to confirm alarm
HERE = Path(__file__).resolve().parent


def mu_trajectory(kind, t):
    if kind == "tipping":
        return 1.0 - 1.25 * t / T_END
    if kind == "near_miss":
        return 1.0 - 0.80 * t / T_END
    if kind == "stationary":
        return np.ones_like(t)
    raise ValueError(kind)


def simulate(kind, n, sigma, rng):
    """Return sampled trajectories, shape (n, n_samples). x clipped at -3
    after collapse only to stop finite-time blow-up of mu - x^2; clipped
    values are never used by the indicators (windows end by t = 75 and
    collapse time is recorded separately)."""
    n_samples = int(T_END / DT_SAMPLE) + 1
    dt = DT_SAMPLE / SUBSTEPS
    x = 1.0 + rng.normal(0.0, sigma / 2.0, size=n)  # near stationary sd
    out = np.empty((n, n_samples))
    out[:, 0] = x
    sqrt_dt = math.sqrt(dt)
    for s in range(1, n_samples):
        t0 = (s - 1) * DT_SAMPLE
        for k in range(SUBSTEPS):
            mu = float(mu_trajectory(kind, np.array([t0 + k * dt]))[0])
            x = x + (mu - x * x) * dt + sigma * sqrt_dt * rng.standard_normal(n)
            np.clip(x, -3.0, 3.0, out=x)
        out[:, s] = x
    return out


def rolling_indicators(x, window=WINDOW, step=STEP):
    """Linearly detrended rolling variance and lag-1 autocorrelation.

    Returns (end_times, var, ac1) with var/ac1 shape (n_traj, n_windows).
    """
    n, length = x.shape
    starts = np.arange(0, length - window + 1, step)
    tt = np.arange(window, dtype=float)
    tt_c = tt - tt.mean()
    denom = float(tt_c @ tt_c)
    var = np.empty((n, len(starts)))
    ac1 = np.empty((n, len(starts)))
    chunk = 100
    for i in range(0, n, chunk):
        xb = x[i:i + chunk]
        # windows[b, w, :] via stride tricks
        win = np.lib.stride_tricks.sliding_window_view(xb, window, axis=1)
        win = win[:, ::step, :]
        mean = win.mean(axis=2, keepdims=True)
        slope = (win @ tt_c) / denom
        resid = win - mean - slope[:, :, None] * tt_c[None, None, :]
        var[i:i + chunk] = resid.var(axis=2, ddof=1)
        invalid = win.min(axis=2) <= -2.5  # window touches post-collapse clip
        r0 = resid[:, :, :-1]
        r1 = resid[:, :, 1:]
        num = (r0 * r1).sum(axis=2)
        den = np.sqrt((r0 * r0).sum(axis=2) * (r1 * r1).sum(axis=2))
        with np.errstate(invalid="ignore", divide="ignore"):
            ac1[i:i + chunk] = num / den
        var[i:i + chunk][invalid] = np.nan
        ac1[i:i + chunk][invalid] = np.nan
    end_times = (starts + window - 1) * DT_SAMPLE
    return end_times, var, ac1


def combined_score(var, ac1):
    """Level score relative to each trajectory's first 3 windows.
    S = 0.5 * log(var / var_base) + 0.5 * (ac1 - ac1_base) / 0.15.
    Scaling fixed before seeing results: a doubling of variance and a
    0.104 rise in ac1 each contribute about 0.35 to S."""
    var_base = np.median(var[:, :3], axis=1, keepdims=True)
    ac1_base = np.median(ac1[:, :3], axis=1, keepdims=True)
    return 0.5 * np.log(var / var_base) + 0.5 * (ac1 - ac1_base) / 0.15


def persistence_max(score, end_times, by=T_ALARM_BY):
    """Max over t <= by of the minimum score in a PERSIST-window run.
    This is the per-trajectory score whose threshold crossing is exactly
    the confirmed alarm, so ROC and alarm rule are the same detector."""
    keep = end_times <= by + 1e-9
    s = score[:, keep]
    runs = np.minimum.reduce([s[:, i:s.shape[1] - PERSIST + 1 + i]
                              for i in range(PERSIST)])
    with np.errstate(invalid="ignore"):
        best = np.nanmax(np.where(np.isfinite(runs), runs, np.nan), axis=1)
    return best, end_times[keep][PERSIST - 1:]


def alarm_times(score, end_times, theta, by=T_ALARM_BY):
    """Confirmation time of first PERSIST-run at or above theta, else nan."""
    keep = end_times <= by + 1e-9
    s = score[:, keep]
    times = end_times[keep]
    runs = np.minimum.reduce([s[:, i:s.shape[1] - PERSIST + 1 + i]
                              for i in range(PERSIST)])
    hit = runs >= theta
    out = np.full(score.shape[0], np.nan)
    has = hit.any(axis=1)
    first = np.argmax(hit, axis=1)
    out[has] = times[PERSIST - 1 + first[has]]
    return out


def kendall_taus(indicator, end_times, by=T_TAU_BY):
    keep = end_times <= by + 1e-9
    vals = indicator[:, keep]
    t = end_times[keep]
    taus = np.empty(vals.shape[0])
    for i in range(vals.shape[0]):
        ok = np.isfinite(vals[i])
        taus[i] = stats.kendalltau(t[ok], vals[i][ok]).statistic
    return taus


def auc(pos, neg):
    """Mann-Whitney AUC with tie correction."""
    pos = np.asarray(pos, dtype=float)
    neg = np.asarray(neg, dtype=float)
    ranks = stats.rankdata(np.concatenate([pos, neg]))
    r_pos = ranks[:len(pos)].sum()
    return float((r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def auc_bootstrap_ci(pos, neg, rng, reps=2000):
    vals = np.empty(reps)
    for b in range(reps):
        vals[b] = auc(rng.choice(pos, len(pos), replace=True),
                      rng.choice(neg, len(neg), replace=True))
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [float(max(0.0, centre - half)), float(min(1.0, centre + half))]


def rate_block(k, n):
    return {"count": int(k), "n": int(n), "rate": float(k / n) if n else None,
            "wilson95": wilson(k, n)}


def run_ensemble(n_per_class, sigma, seed, window=WINDOW):
    rng = np.random.default_rng(seed)
    data = {}
    for kind in ("tipping", "near_miss", "stationary"):
        x = simulate(kind, n_per_class, sigma, rng)
        end_times, var, ac1 = rolling_indicators(x, window=window)
        score = combined_score(var, ac1)
        pmax, _ = persistence_max(score, end_times)
        collapse = np.where((x < -1.0).any(axis=1),
                            np.argmax(x < -1.0, axis=1) * DT_SAMPLE, np.nan)
        data[kind] = {"x": x, "end_times": end_times, "var": var, "ac1": ac1,
                      "score": score, "pmax": pmax, "collapse": collapse}
    return data


def main():
    rng = np.random.default_rng(SEED + 1)
    data = run_ensemble(N_PER_CLASS, SIGMA, SEED)
    tip = data["tipping"]
    controls = np.concatenate([data["near_miss"]["pmax"],
                               data["stationary"]["pmax"]])

    # --- ROC / AUC for each candidate score, tipping vs pooled controls ---
    scores = {}
    tau_var, tau_ac1 = {}, {}
    for kind, d in data.items():
        tau_var[kind] = kendall_taus(d["var"], d["end_times"])
        tau_ac1[kind] = kendall_taus(d["ac1"], d["end_times"])
    pooled = lambda dd: np.concatenate([dd["near_miss"], dd["stationary"]])
    scores["combined_level_persistence_max_by_t75"] = (
        tip["pmax"], controls)
    scores["variance_level_ratio_by_t75"] = (
        persistence_max(np.log(tip["var"] / np.median(tip["var"][:, :3], axis=1, keepdims=True)),
                        tip["end_times"])[0],
        np.concatenate([persistence_max(
            np.log(data[k]["var"] / np.median(data[k]["var"][:, :3], axis=1, keepdims=True)),
            data[k]["end_times"])[0] for k in ("near_miss", "stationary")]))
    scores["ac1_level_rise_by_t75"] = (
        persistence_max(tip["ac1"] - np.median(tip["ac1"][:, :3], axis=1, keepdims=True),
                        tip["end_times"])[0],
        np.concatenate([persistence_max(
            data[k]["ac1"] - np.median(data[k]["ac1"][:, :3], axis=1, keepdims=True),
            data[k]["end_times"])[0] for k in ("near_miss", "stationary")]))
    scores["kendall_tau_variance_to_t70"] = (tau_var["tipping"], pooled(tau_var))
    scores["kendall_tau_ac1_to_t70"] = (tau_ac1["tipping"], pooled(tau_ac1))
    tau_comb = {k: 0.5 * (tau_var[k] + tau_ac1[k]) for k in data}
    scores["kendall_tau_combined_to_t70"] = (tau_comb["tipping"], pooled(tau_comb))

    roc = {}
    for name, (pos, neg) in scores.items():
        entry = {"auc_tipping_vs_pooled_controls": auc(pos, neg)}
        if name in ("combined_level_persistence_max_by_t75",
                    "kendall_tau_combined_to_t70"):
            entry["auc_bootstrap95"] = auc_bootstrap_ci(pos, neg, rng)
        roc[name] = entry
    # Per-control-class AUC for the primary detector: near-miss is the
    # honest hard control, stationary is the easy one.
    roc["combined_level_persistence_max_by_t75"]["auc_vs_near_miss_only"] = \
        auc(tip["pmax"], data["near_miss"]["pmax"])
    roc["combined_level_persistence_max_by_t75"]["auc_vs_stationary_only"] = \
        auc(tip["pmax"], data["stationary"]["pmax"])

    # ROC curve points for the primary detector (threshold sweep).
    pos, neg = tip["pmax"], controls
    thresholds = np.unique(np.quantile(np.concatenate([pos, neg]),
                                       np.linspace(0, 1, 41)))
    roc_points = [{"threshold": float(th),
                   "tpr": float((pos >= th).mean()),
                   "fpr": float((neg >= th).mean())}
                  for th in thresholds[::-1]]

    # --- Calibration / held-out test split, stratified by class ---
    idx = {k: rng.permutation(N_PER_CLASS) for k in data}
    half = N_PER_CLASS // 2
    calib = {k: idx[k][:half] for k in data}
    test = {k: idx[k][half:] for k in data}
    calib_controls = np.concatenate([data[k]["pmax"][calib[k]]
                                     for k in ("near_miss", "stationary")])
    # Smallest threshold with calibration FPR <= target: the
    # ceil((1-target)*n)-th order statistic, nudged up by epsilon so the
    # calibration count at or above theta respects the target exactly.
    ordered = np.sort(calib_controls)
    rank = int(math.ceil((1 - TARGET_FPR) * len(ordered)))
    theta = float(ordered[min(rank, len(ordered) - 1)] + 1e-9)

    def evaluate(split):
        out = {}
        alarms = {}
        for kind in data:
            alarms[kind] = alarm_times(data[kind]["score"][split[kind]],
                                       data[kind]["end_times"], theta)
        collapse = tip["collapse"][split["tipping"]]
        detected = (~np.isnan(alarms["tipping"])) & \
                   (np.isnan(collapse) | (alarms["tipping"] < collapse))
        leads = T_BIF - alarms["tipping"][detected]
        collapse_leads = collapse[detected] - alarms["tipping"][detected]
        out["theta"] = theta
        out["detection_before_collapse_by_t75"] = rate_block(
            int(detected.sum()), len(split["tipping"]))
        out["false_alarm_near_miss"] = rate_block(
            int((~np.isnan(alarms["near_miss"])).sum()), len(split["near_miss"]))
        out["false_alarm_stationary"] = rate_block(
            int((~np.isnan(alarms["stationary"])).sum()), len(split["stationary"]))
        fa = int((~np.isnan(alarms["near_miss"])).sum()
                 + (~np.isnan(alarms["stationary"])).sum())
        out["false_alarm_pooled"] = rate_block(
            fa, len(split["near_miss"]) + len(split["stationary"]))
        if len(leads):
            out["lead_time_before_mu_zero"] = {
                "n_detected": int(len(leads)),
                "median": float(np.median(leads)),
                "q1": float(np.percentile(leads, 25)),
                "q3": float(np.percentile(leads, 75)),
                "min": float(leads.min()), "max": float(leads.max())}
            finite = collapse_leads[np.isfinite(collapse_leads)]
            out["lead_time_before_collapse_x_below_minus1"] = {
                "n_detected_with_collapse_by_t100": int(len(finite)),
                "median": float(np.median(finite)) if len(finite) else None,
                "q1": float(np.percentile(finite, 25)) if len(finite) else None,
                "q3": float(np.percentile(finite, 75)) if len(finite) else None}
        return out

    calibration_eval = evaluate(calib)
    test_eval = evaluate(test)

    # Early noise-induced collapse before mu = 0, and collapse by t = 100.
    collapse_all = tip["collapse"]
    collapse_stats = {
        "collapsed_x_below_minus1_before_mu_zero_t80": rate_block(
            int((collapse_all < T_BIF).sum()), N_PER_CLASS),
        "collapsed_by_t100": rate_block(
            int(np.isfinite(collapse_all).sum()), N_PER_CLASS),
        "median_collapse_time": float(np.nanmedian(collapse_all))}

    # --- Robustness: noise level and window length (AUC only, smaller n) ---
    robustness = {"sigma_sweep_n300_per_class": {}, "window_sweep_main_data": {}}
    for sigma in (0.10, 0.20):
        d = run_ensemble(300, sigma, SEED + int(sigma * 1000))
        neg_s = np.concatenate([d["near_miss"]["pmax"], d["stationary"]["pmax"]])
        robustness["sigma_sweep_n300_per_class"][str(sigma)] = {
            "auc_pooled": auc(d["tipping"]["pmax"], neg_s),
            "auc_vs_near_miss": auc(d["tipping"]["pmax"], d["near_miss"]["pmax"])}
    for window in (100, 200):
        pmax_by_kind = {}
        for kind, d in data.items():
            et, var_w, ac1_w = rolling_indicators(d["x"], window=window)
            pmax_by_kind[kind] = persistence_max(
                combined_score(var_w, ac1_w), et)[0]
        neg_w = np.concatenate([pmax_by_kind["near_miss"],
                                pmax_by_kind["stationary"]])
        robustness["window_sweep_main_data"][str(window)] = {
            "auc_pooled": auc(pmax_by_kind["tipping"], neg_w),
            "auc_vs_near_miss": auc(pmax_by_kind["tipping"],
                                    pmax_by_kind["near_miss"])}

    # Indicator levels at three clock times, medians per class (context).
    levels = {}
    for kind, d in data.items():
        levels[kind] = {}
        for t_target in (20.0, 50.0, 70.0):
            j = int(np.argmin(np.abs(d["end_times"] - t_target)))
            levels[kind][f"t{int(t_target)}"] = {
                "median_var": float(np.nanmedian(d["var"][:, j])),
                "median_ac1": float(np.nanmedian(d["ac1"][:, j]))}

    results = {
        "lane": "complexity-science",
        "date": "2026-12-29",
        "ai_declared": "Muse (Meta AI), directed by Muhammad Haseem Ajaz",
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0, "earned_usd": 0},
        "model": "dx = (mu(t) - x^2) dt + sigma dW, fold (saddle-node) normal form",
        "parameters": {
            "seed": SEED, "n_per_class": N_PER_CLASS, "sigma": SIGMA,
            "t_end": T_END, "dt_sample": DT_SAMPLE, "window_samples": WINDOW,
            "step_samples": STEP, "t_mu_zero_tipping": T_BIF,
            "alarm_confirmed_by": T_ALARM_BY, "tau_windows_to": T_TAU_BY,
            "target_calibration_fpr": TARGET_FPR, "persistence_windows": PERSIST,
            "mu_paths": {"tipping": "1.00 to -0.25 linear",
                         "near_miss": "1.00 to 0.20 linear",
                         "stationary": "1.00 constant"}},
        "roc_auc": roc,
        "roc_points_primary_detector": roc_points,
        "calibration_half": calibration_eval,
        "held_out_test_half": test_eval,
        "collapse_stats_tipping_class": collapse_stats,
        "indicator_median_levels": levels,
        "robustness": robustness,
        "falsifier": ("The claim that this combined EWS alarm is useful in "
                      "this system is falsified if, on held-out data, AUC "
                      "against pooled controls is at most 0.60, or detection "
                      "by t=75 at the 5 percent calibration threshold is "
                      "below 30 percent, or held-out pooled false alarm rate "
                      "exceeds 10 percent."),
        "next_criterion": ("Before any real-world wording: repeat with "
                           "coloured (autocorrelated) noise, observation "
                           "noise, and ramp rates halved and doubled, with "
                           "the same frozen score and threshold rule. Pass "
                           "only if held-out AUC stays at or above 0.80 "
                           "against near-miss controls in every condition. "
                           "Then, and only then, test on a real series with "
                           "a known transition and matched non-transition "
                           "segments, threshold frozen in advance."),
    }
    (HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({k: results[k] for k in
                      ("roc_auc", "calibration_half", "held_out_test_half",
                       "collapse_stats_tipping_class", "robustness")}, indent=2))


if __name__ == "__main__":
    main()
