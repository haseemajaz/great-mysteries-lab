"""Harder synthetic transit BLS, round three. SYNTHETIC, labelled.

Real Kepler light curves are FITS files at NASA MAST, not obtainable
through the GitHub connector route available here, and Kaggle-style
preprocessed flux rows carry no period truth to score against. So
this round makes the synthetic harder instead, plainly labelled:
AR(1) red noise, sinusoidal stellar variability 500 to 2000 ppm,
a 1 day mid-sector gap plus random block gaps, same 27.4 day,
30 minute, 300 ppm white noise base as round one. Two pipelines:
raw BLS and BLS after a 1 day rolling median detrend. Recovery and
false positives measured on 60 injected and 60 null curves each.
No discovery claim.
"""
import json

import numpy as np
from scipy.ndimage import median_filter

import transit_bls as tb


def make_hard(rng, period=None, depth=0.0):
    t = np.arange(0.0, tb.BASELINE_D, tb.CADENCE_D)
    white = rng.normal(0.0, tb.NOISE_PPM, len(t))
    # AR(1) red noise, correlation time 0.5 day, sigma 300 ppm
    rho = np.exp(-tb.CADENCE_D / 0.5)
    red = np.empty(len(t))
    red[0] = rng.normal(0.0, 300.0)
    innov = rng.normal(0.0, 300.0 * np.sqrt(1 - rho**2), len(t))
    for i in range(1, len(t)):
        red[i] = rho * red[i - 1] + innov[i]
    # stellar variability
    amp = rng.uniform(500.0, 2000.0)
    p_var = rng.uniform(3.0, 15.0)
    var = amp * np.sin(2 * np.pi * t / p_var + rng.uniform(0, 2 * np.pi))
    flux = white + red + var
    if period is not None:
        ph0 = rng.uniform(0.0, period)
        ph = (t - ph0) % period
        flux[((ph < tb.DURATION_D / 2) | (ph > period - tb.DURATION_D / 2))] -= depth
    # gaps: 1 day mid-sector plus random blocks, about 10 percent more
    keep = ~((t > 13.0) & (t < 14.0))
    for _ in range(6):
        start = rng.uniform(0, tb.BASELINE_D - 0.3)
        keep &= ~((t > start) & (t < start + rng.uniform(0.1, 0.3)))
    return t[keep], flux[keep]


def detrend(t, flux):
    # rolling median on the kept grid, window about 1 day
    win = 49
    trend = median_filter(flux, size=win, mode="nearest")
    return flux - trend


def run_pipeline(name, transform):
    rng = np.random.default_rng(20261227)
    null_sde = []
    for _ in range(60):
        t, f = make_hard(rng)
        null_sde.append(tb.bls(t, transform(t, f))["sde"])
    null_sde = np.array(null_sde)
    inj = []
    for _ in range(60):
        period = float(rng.uniform(1.5, 9.0))
        depth = float(rng.uniform(400.0, 3000.0))
        t, f = make_hard(rng, period, depth)
        got = tb.bls(t, transform(t, f))
        inj.append({"period_true": period, "depth_true_ppm": depth,
                    "period_found": got["period"], "depth_found_ppm": got["depth"],
                    "sde": got["sde"],
                    "recovered": bool(abs(got["period"] - period) / period < 0.01)})
    rec7 = [r for r in inj if r["recovered"] and r["sde"] >= 7.0]
    by_depth = {}
    for lo, hi in [(400, 800), (800, 1500), (1500, 3000)]:
        sub = [r for r in inj if lo <= r["depth_true_ppm"] < hi]
        ok = [r for r in sub if r["recovered"] and r["sde"] >= 7.0]
        by_depth[f"{lo}-{hi}ppm"] = {"n": len(sub), "recovered_sde7": len(ok)}
    return {"pipeline": name,
            "null_n": 60, "null_sde_median": float(np.median(null_sde)),
            "null_sde_max": float(null_sde.max()),
            "false_positives_sde7": int(np.sum(null_sde >= 7.0)),
            "sde_thr_1pct_nulls": float(np.quantile(null_sde, 0.99)),
            "injected_n": 60, "recovered_sde7": len(rec7),
            "recovery_rate_sde7": len(rec7) / 60,
            "by_depth": by_depth, "injections": inj}


def main():
    raw = run_pipeline("raw_no_detrend", lambda t, f: f)
    det = run_pipeline("rolling_median_1day_detrend", detrend)
    out = {"data": "SYNTHETIC harder curves in transit_round3.py, seed 20261227, red noise plus variability plus gaps, no discovery claim. Real Kepler FITS at MAST not obtainable via connector route.",
           "round1_white_only_recovery_sde7": "59/60, false positives 3/60",
           "raw": {k: v for k, v in raw.items() if k != "injections"},
           "detrended": {k: v for k, v in det.items() if k != "injections"}}
    with open("transit_round3_results.json", "w") as fh:
        json.dump(out, fh, indent=2)
    with open("transit_round3_injections.json", "w") as fh:
        json.dump({"raw": raw["injections"], "detrended": det["injections"]}, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
