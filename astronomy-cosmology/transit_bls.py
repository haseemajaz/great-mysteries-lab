"""Box least squares transit detection on labelled synthetic light curves.

All light curves here are SYNTHETIC, generated in this file with known
injected period and depth, or with no transit at all for false
positive measurement. No exoplanet discovery is claimed.

Setup mirrors a TESS-like sector: 27.4 days, 30 minute cadence,
white noise 300 ppm per point. Injected depths 400 to 3000 ppm,
periods 1.5 to 9 days, transit duration 2.5 hours.

BLS implementation: phase fold, bin into 300 phase bins, then for
box widths of 2 to 12 bins use cumulative sums to find the deepest
box at each trial period. Trial periods: frequency grid oversampled
so phase drift over the baseline stays under one bin. Score is
depth divided by its standard error, SDE is the peak score
standardised against the periodogram median and MAD, following
common practice (Hippke and Heller 2019 report SDE 7 for a 1 percent
false positive rate and about 76 percent BLS recovery for Earth-size
injections at 110 ppm noise).
"""
import json

import numpy as np

RNG_SEED = 20261226
BASELINE_D = 27.4
CADENCE_D = 0.5 / 24.0
NOISE_PPM = 300.0
DURATION_D = 2.5 / 24.0
NBINS = 300
WIDTHS = [2, 3, 4, 6, 8, 10, 12]


def make_curve(rng, period=None, depth_ppm=0.0):
    t = np.arange(0.0, BASELINE_D, CADENCE_D)
    flux = rng.normal(0.0, NOISE_PPM, len(t))
    if period is not None:
        phase0 = rng.uniform(0.0, period)
        ph = ((t - phase0) % period)
        in_transit = (ph < DURATION_D / 2) | (ph > period - DURATION_D / 2)
        flux[in_transit] -= depth_ppm
    return t, flux


def _scan(t, flux, freqs):
    n = len(t)
    best = {"score": -np.inf, "period": None, "depth": None, "width_bins": None}
    scores = np.empty(len(freqs))
    for i, fr in enumerate(freqs):
        period = 1.0 / fr
        phase = (t * fr) % 1.0
        idx = (phase * NBINS).astype(int) % NBINS
        sums = np.bincount(idx, weights=flux, minlength=NBINS)
        counts = np.bincount(idx, minlength=NBINS).astype(float)
        # doubled arrays for wrap-around boxes
        s2 = np.concatenate([sums, sums])
        c2 = np.concatenate([counts, counts])
        cs = np.concatenate([[0.0], np.cumsum(s2)])
        cc = np.concatenate([[0.0], np.cumsum(c2)])
        total = sums.sum()
        period_best = -np.inf
        for wdt in WIDTHS:
            box_sum = cs[wdt:wdt + NBINS] - cs[:NBINS]
            box_n = cc[wdt:wdt + NBINS] - cc[:NBINS]
            valid = (box_n > 2) & (box_n < n - 2)
            if not valid.any():
                continue
            in_mean = np.where(valid, box_sum / np.maximum(box_n, 1), 0.0)
            out_mean = np.where(
                valid, (total - box_sum) / np.maximum(n - box_n, 1), 0.0
            )
            depth = out_mean - in_mean
            se = NOISE_PPM * np.sqrt(1.0 / np.maximum(box_n, 1)
                                     + 1.0 / np.maximum(n - box_n, 1))
            score = np.where(valid, depth / se, -np.inf)
            j = int(np.argmax(score))
            if score[j] > period_best:
                period_best = float(score[j])
                if score[j] > best["score"]:
                    best = {"score": float(score[j]), "period": float(period),
                            "depth": float(depth[j]), "width_bins": int(wdt)}
        scores[i] = period_best
    return best, scores


def bls(t, flux):
    # two stage grid: coarse scan, then refine around the coarse peak.
    # First version used one fine grid and was too slow under shared
    # CPU, recorded as a failure in the report.
    freqs = np.arange(1.0 / 12.0, 1.0 / 0.8, 0.002)
    best, scores = _scan(t, flux, freqs)
    med = np.median(scores)
    mad = np.median(np.abs(scores - med)) * 1.4826
    f0 = 1.0 / best["period"]
    fine = np.arange(max(f0 - 0.002, 1.0 / 12.0), f0 + 0.002, 0.00004)
    best_fine, _ = _scan(t, flux, fine)
    if best_fine["score"] > best["score"]:
        best = best_fine
    best["sde"] = float((best["score"] - med) / mad) if mad > 0 else float("nan")
    return best


def main():
    rng = np.random.default_rng(RNG_SEED)
    n_inj = 60
    n_null = 60

    null_sde = []
    for _ in range(n_null):
        t, f = make_curve(rng)
        null_sde.append(bls(t, f)["sde"])
    null_sde = np.array(null_sde)
    # threshold for about 1 percent false positives from nulls
    thr_1pct = float(np.quantile(null_sde, 0.99))
    thr_sde7 = 7.0
    fp_at_7 = int(np.sum(null_sde >= thr_sde7))

    results = []
    for k in range(n_inj):
        period = float(rng.uniform(1.5, 9.0))
        depth = float(rng.uniform(400.0, 3000.0))
        t, f = make_curve(rng, period=period, depth_ppm=depth)
        got = bls(t, f)
        p_err = abs(got["period"] - period) / period
        # harmonic aliases count separately, not as recovery
        alias = min(abs(got["period"] - period / 2) / (period / 2),
                    abs(got["period"] - 2 * period) / (2 * period))
        results.append({
            "period_true": period, "depth_true_ppm": depth,
            "period_found": got["period"], "depth_found_ppm": got["depth"],
            "sde": got["sde"], "period_frac_err": p_err,
            "recovered_1pct": bool(p_err < 0.01),
            "alias_half_or_double": bool(alias < 0.01 and p_err >= 0.01),
        })

    rec = [r for r in results if r["recovered_1pct"]]
    rec_sde7 = [r for r in rec if r["sde"] >= thr_sde7]
    det_sde7 = [r for r in results if r["sde"] >= thr_sde7]
    by_depth = {}
    for lo, hi in [(400, 800), (800, 1500), (1500, 3000)]:
        sub = [r for r in results if lo <= r["depth_true_ppm"] < hi]
        sub_rec = [r for r in sub if r["recovered_1pct"] and r["sde"] >= thr_sde7]
        by_depth[f"{lo}-{hi}ppm"] = {
            "n": len(sub), "recovered_at_sde7": len(sub_rec),
            "rate": len(sub_rec) / len(sub) if sub else None,
        }
    depth_err = [abs(r["depth_found_ppm"] - r["depth_true_ppm"])
                 / r["depth_true_ppm"] for r in rec_sde7]

    out = {
        "data": "SYNTHETIC light curves generated in transit_bls.py, seed 20261226, no discovery claim",
        "setup": {"baseline_days": BASELINE_D, "cadence_min": 30,
                  "noise_ppm": NOISE_PPM, "duration_hours": 2.5,
                  "period_range_days": [1.5, 9.0], "depth_range_ppm": [400, 3000]},
        "null_curves": n_null,
        "null_sde_median": float(np.median(null_sde)),
        "null_sde_max": float(null_sde.max()),
        "sde_threshold_1pct_from_nulls": thr_1pct,
        "false_positives_at_sde7": fp_at_7,
        "false_positive_rate_at_sde7": fp_at_7 / n_null,
        "injected": n_inj,
        "recovered_period_1pct_any_sde": len(rec),
        "recovered_at_sde7": len(rec_sde7),
        "recovery_rate_at_sde7": len(rec_sde7) / n_inj,
        "detections_at_sde7_including_wrong_period": len(det_sde7),
        "alias_half_or_double": int(sum(r["alias_half_or_double"] for r in results)),
        "median_depth_frac_err_recovered": float(np.median(depth_err)) if depth_err else None,
        "by_depth": by_depth,
        "literature": "Hippke and Heller 2019: SDE 7 gives 1 percent false positive rate, BLS recovery about 76 percent, TLS about 93 percent, Earth-size injections, 110 ppm noise, 80 day K2-like curves. Our setup differs: 27.4 days, 300 ppm, larger depths.",
    }
    with open("transit_results.json", "w") as fh:
        json.dump(out, fh, indent=2)
    with open("transit_injections.json", "w") as fh:
        json.dump(results, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
