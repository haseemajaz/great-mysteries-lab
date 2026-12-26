"""Round four transit: GP-style whitening and TLS trapezoid template.

Same harder SYNTHETIC curves and seed as round three (60 null, 60
injected, red noise plus stellar variability plus gaps), so recovery
is directly comparable with round three detrended BLS 42/60 and
12/60 false positives at SDE 7. No discovery claim.

Pipelines:
A gp_bls: inducing-point GP detrend (squared-exponential kernel,
  length scale 0.75 day, inducing points every 0.2 day, iterative
  masking of negative outliers so transits are not absorbed), then
  the round one BLS. Full GP Cholesky took about 13 s per curve in
  a timing test, too slow under shared CPU for 120 curves, so the
  inducing approximation is used and declared.
B gp_tls: same GP detrend, then trapezoid matched-filter template
  (TLS-style, flat bottom half the width, ramps a quarter each).
C median_tls: round three rolling-median detrend plus TLS, to
  separate template gain from detrend gain.
"""
import json
import time

import numpy as np

import transit_bls as tb
import transit_round3 as r3

NB = 300
WIDTHS = [4, 6, 8, 10, 12]


def gp_detrend(t, flux, ell=0.75, spacing=0.2):
    u = np.arange(t.min() - 0.5, t.max() + 0.51, spacing)
    amp = np.std(flux)
    phi = np.exp(-0.5 * ((t[:, None] - u[None, :]) / ell) ** 2)
    lam = 300.0**2 / amp**2 * 2.0
    mu = np.median(flux)
    mask = np.ones(len(t), bool)
    resid = flux - mu
    for _ in range(4):
        a = phi[mask].T @ phi[mask] + lam * np.eye(len(u))
        b = phi[mask].T @ (flux[mask] - mu)
        w = np.linalg.solve(a, b)
        resid = flux - (mu + phi @ w)
        sig = 1.4826 * np.median(np.abs(resid - np.median(resid)))
        mask = resid > -2.5 * sig
    return resid


def _kernel(w):
    x = (np.arange(w) + 0.5) / w
    return np.clip(np.minimum(x / 0.25, (1 - x) / 0.25), 0, 1)


KERS = [_kernel(w) for w in WIDTHS]


def tls(t, flux):
    freqs = np.arange(1 / 12.0, 1 / 0.8, 0.002)
    scores = np.empty(len(freqs))
    best = {"score": -np.inf, "period": None, "depth": None, "width_bins": None}
    sig = 1.4826 * np.median(np.abs(flux - np.median(flux)))
    n = len(t)
    for i, fr in enumerate(freqs):
        idx = ((t * fr) % 1.0 * NB).astype(int) % NB
        sums = np.bincount(idx, weights=flux, minlength=NB)
        counts = np.bincount(idx, minlength=NB).astype(float)
        s2 = np.concatenate([sums, sums])
        c2 = np.concatenate([counts, counts])
        total = sums.sum()
        period_best = -np.inf
        for wdt, ker in zip(WIDTHS, KERS):
            num = np.convolve(s2, ker[::-1], "valid")[:NB]
            den = np.convolve(c2, (ker * ker)[::-1], "valid")[:NB]
            ksum = np.convolve(c2, ker[::-1], "valid")[:NB]
            den_c = den - ksum**2 / n
            num_c = num - ksum * total / n
            valid = den_c > 1
            depth = np.where(valid, -num_c / np.maximum(den_c, 1), 0.0)
            score = np.where(
                valid, depth * np.sqrt(np.maximum(den_c, 0)) / sig, -np.inf
            )
            j = int(np.argmax(score))
            if score[j] > period_best:
                period_best = float(score[j])
            if score[j] > best["score"]:
                best = {"score": float(score[j]), "period": float(1 / fr),
                        "depth": float(depth[j]), "width_bins": int(wdt)}
        scores[i] = period_best
    med = np.median(scores)
    mad = np.median(np.abs(scores - med)) * 1.4826
    best["sde"] = float((best["score"] - med) / mad) if mad > 0 else float("nan")
    return best


def run_pipeline(name, transform, detector):
    start = time.time()
    rng = np.random.default_rng(20261227)
    null_sde = []
    for _ in range(60):
        t, f = r3.make_hard(rng)
        null_sde.append(detector(t, transform(t, f))["sde"])
    null_sde = np.array(null_sde)
    inj = []
    for _ in range(60):
        period = float(rng.uniform(1.5, 9.0))
        depth = float(rng.uniform(400.0, 3000.0))
        t, f = r3.make_hard(rng, period, depth)
        got = detector(t, transform(t, f))
        inj.append({"period_true": period, "depth_true_ppm": depth,
                    "period_found": got["period"],
                    "depth_found_ppm": got["depth"], "sde": got["sde"],
                    "recovered": bool(abs(got["period"] - period) / period < 0.01)})
    thr = float(np.quantile(null_sde, 0.99))
    out = {"pipeline": name, "seconds": round(time.time() - start, 1),
           "null_n": 60, "null_sde_median": float(np.median(null_sde)),
           "null_sde_max": float(null_sde.max()),
           "false_positives_sde7": int(np.sum(null_sde >= 7.0)),
           "sde_thr_1pct_nulls": thr,
           "false_positives_at_thr": int(np.sum(null_sde >= thr)),
           "injected_n": 60,
           "recovered_any_sde": int(sum(r["recovered"] for r in inj)),
           "recovered_sde7": int(sum(r["recovered"] and r["sde"] >= 7 for r in inj)),
           "recovered_at_thr": int(sum(r["recovered"] and r["sde"] >= thr for r in inj)),
           "by_depth": {}}
    for lo, hi in [(400, 800), (800, 1500), (1500, 3000)]:
        sub = [r for r in inj if lo <= r["depth_true_ppm"] < hi]
        out["by_depth"][f"{lo}-{hi}ppm"] = {
            "n": len(sub),
            "recovered_sde7": int(sum(r["recovered"] and r["sde"] >= 7 for r in sub)),
            "recovered_at_thr": int(sum(r["recovered"] and r["sde"] >= thr for r in sub))}
    print(name, out["recovered_sde7"], "/60 rec,",
          out["false_positives_sde7"], "/60 FP, thr", round(thr, 2),
          "rec_at_thr", out["recovered_at_thr"], flush=True)
    return out, inj


def main():
    results, all_inj = {}, {}
    for name, transform, detector in [
        ("gp_bls", gp_detrend, tb.bls),
        ("gp_tls", gp_detrend, tls),
        ("median_tls", r3.detrend, tls),
    ]:
        out, inj = run_pipeline(name, transform, detector)
        results[name] = out
        all_inj[name] = inj
        with open("transit_round4_results.json", "w") as fh:
            json.dump({"data": "SYNTHETIC harder curves, same seed 20261227 as round three, no discovery claim",
                       "round3_median_bls": {"recovered_sde7": 42, "false_positives_sde7": 12,
                                             "sde_thr_1pct_nulls": 10.88},
                       "pipelines": results}, fh, indent=2)
        with open("transit_round4_injections.json", "w") as fh:
            json.dump(all_inj, fh, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
