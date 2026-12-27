"""Round five transit: joint GP plus transit fit at candidate periods.

Same harder SYNTHETIC curves and seed 20261227 as rounds three and
four (60 null, 60 injected). Round four GP detrend plus TLS recovered
44/60 at SDE 7 with 1/60 false positives, but only 3/16 in the
400 to 800 ppm shallow bin. Detrending first can absorb part of a
shallow transit into the GP. This round fits GP and transit jointly:

stage 1: round four GP detrend plus TLS periodogram, top 20 distinct
  candidate frequencies per curve.
stage 2: for each candidate, profile penalised least squares over
  [mean, inducing-point GP basis, trapezoid transit template] on the
  raw flux, local grid in frequency, phase and duration. Score is
  depth significance sqrt(objective reduction)/sigma, where the GP
  basis is projected out with its ridge penalty, so a template the
  GP can mimic earns a smaller effective norm and a lower score.
Detection threshold is calibrated on the 60 nulls (99th percentile
and matched 1/60 false positive rate), not assumed. An oracle score
at the true period (phase scanned, truth used only as a diagnostic
ceiling, never for detection) separates candidate-selection failure
from joint-scoring failure. No discovery claim.
"""
import json
import time

import numpy as np
from scipy.linalg import cho_factor, cho_solve

import transit_bls as tb
import transit_round3 as r3
import transit_round4 as r4

NB = r4.NB
K_CAND = 20
DURATIONS_H = [1.75, 2.5, 3.5]


def tls_periodogram(t, flux):
    """Round four TLS, also returning best phase bin and width per freq."""
    freqs = np.arange(1 / 12.0, 1 / 0.8, 0.002)
    scores = np.empty(len(freqs))
    phases = np.empty(len(freqs))
    widths = np.empty(len(freqs), int)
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
        for wdt, ker in zip(r4.WIDTHS, r4.KERS):
            num = np.convolve(s2, ker[::-1], "valid")[:NB]
            den = np.convolve(c2, (ker * ker)[::-1], "valid")[:NB]
            ksum = np.convolve(c2, ker[::-1], "valid")[:NB]
            den_c = den - ksum**2 / n
            num_c = num - ksum * total / n
            valid = den_c > 1
            depth = np.where(valid, -num_c / np.maximum(den_c, 1), 0.0)
            score = np.where(
                valid, depth * np.sqrt(np.maximum(den_c, 0)) / sig, -np.inf)
            j = int(np.argmax(score))
            if score[j] > period_best:
                period_best = float(score[j])
                phases[i] = (j + (wdt - 1) / 2 + 0.5) / NB
                widths[i] = wdt
        scores[i] = period_best
    med = np.median(scores)
    mad = np.median(np.abs(scores - med)) * 1.4826
    sde = (scores - med) / mad
    return freqs, scores, sde, phases, widths


def top_candidates(freqs, sde, phases, widths, k=K_CAND, excl=0.008):
    order = np.argsort(sde)[::-1]
    picked = []
    for i in order:
        if all(abs(freqs[i] - freqs[j]) > excl for j in picked):
            picked.append(int(i))
        if len(picked) >= k:
            break
    return [{"freq": float(freqs[i]), "sde": float(sde[i]),
             "phase": float(phases[i]), "width_bins": int(widths[i])}
            for i in picked]


class JointFit:
    """Profile ridge GP basis plus transit template on raw flux."""

    def __init__(self, t, flux, ell=0.75, spacing=0.2):
        self.t = t
        self.y = flux
        u = np.arange(t.min() - 0.5, t.max() + 0.51, spacing)
        amp = np.std(flux)
        phi = np.exp(-0.5 * ((t[:, None] - u[None, :]) / ell) ** 2)
        self.design = np.column_stack([np.ones(len(t)), phi])
        lam = 300.0**2 / amp**2 * 2.0
        pen = lam * np.eye(self.design.shape[1])
        pen[0, 0] = 0.0
        a = self.design.T @ self.design + pen
        self.cho = cho_factor(a)
        # M y where M = I - D (D^T D + pen)^-1 D^T
        self.my = flux - self.design @ cho_solve(self.cho, self.design.T @ flux)
        self.sigma = 1.4826 * np.median(np.abs(self.my - np.median(self.my)))

    def template_score(self, phase_all, freq, center_phase, dur_d):
        dphase = (phase_all - center_phase + 0.5) % 1.0 - 0.5
        dt = dphase / freq
        idx = np.abs(dt) < dur_d / 2
        if idx.sum() < 3:
            return -np.inf, 0.0
        temp = np.clip((dur_d / 2 - np.abs(dt[idx])) / (dur_d / 4), 0, 1)
        # temp^T M temp and temp^T M y, sparse in temp
        dsub = self.design[idx]
        q = cho_solve(self.cho, dsub.T @ temp)
        mt_norm = float(temp @ temp - (dsub @ q) @ temp)
        if mt_norm <= 1e-9:
            return -np.inf, 0.0
        cross = float(temp @ self.my[idx])
        depth = -cross / mt_norm  # flux model is GP minus depth*template
        if depth <= 0:
            return -np.inf, depth
        score = depth * np.sqrt(mt_norm) / self.sigma
        return float(score), float(depth)

    def scan_candidate(self, cand):
        best = {"score": -np.inf}
        for df in np.linspace(-0.002, 0.002, 7):
            freq = cand["freq"] + df
            if freq <= 0:
                continue
            phase_all = (self.t * freq) % 1.0
            half_w = 0.5 * cand["width_bins"] / NB
            for dph in np.linspace(-half_w, half_w, 7):
                center = (cand["phase"] + dph) % 1.0
                for dur_h in DURATIONS_H:
                    score, depth = self.template_score(
                        phase_all, freq, center, dur_h / 24.0)
                    if score > best["score"]:
                        best = {"score": score, "period": float(1 / freq),
                                "depth_ppm": depth, "duration_h": dur_h,
                                "phase": float(center)}
        return best

    def oracle_score(self, period_true):
        freq = 1.0 / period_true
        phase_all = (self.t * freq) % 1.0
        best = -np.inf
        step = (2.5 / 24.0) / 3.0 / period_true  # phase step, dur/3
        for center in np.arange(0.0, 1.0, step):
            for dur_h in DURATIONS_H:
                score, _ = self.template_score(
                    phase_all, freq, center, dur_h / 24.0)
                best = max(best, score)
        return float(best)


def analyse_curve(t, f):
    resid = r4.gp_detrend(t, f)
    freqs, scores, sde, phases, widths = tls_periodogram(t, resid)
    i0 = int(np.argmax(sde))
    stage1 = {"period": float(1 / freqs[i0]), "sde": float(sde[i0])}
    cands = top_candidates(freqs, sde, phases, widths)
    jf = JointFit(t, f)
    best = {"score": -np.inf}
    cand_results = []
    for cand in cands:
        got = jf.scan_candidate(cand)
        cand_results.append({"cand_period": 1 / cand["freq"],
                             "cand_sde": cand["sde"], **got})
        if got["score"] > best["score"]:
            best = got
    return stage1, best, cand_results, jf


def main():
    start = time.time()
    rng = np.random.default_rng(20261227)
    nulls = []
    for k in range(60):
        t, f = r3.make_hard(rng)
        stage1, best, _, _ = analyse_curve(t, f)
        nulls.append({"stage1_sde": stage1["sde"],
                      "joint_score": best["score"],
                      "joint_period": best["period"]})
        print(f"null {k} joint {best['score']:.2f} "
              f"stage1sde {stage1['sde']:.2f}", flush=True)
    null_scores = np.array([r["joint_score"] for r in nulls])
    thr99 = float(np.quantile(null_scores, 0.99))
    # matched false positive threshold: midpoint of the two largest
    # null scores, so exactly 1 of 60 nulls exceeds it
    top2 = np.sort(null_scores)[-2:]
    thr_fp1 = float(top2.mean())
    inj = []
    for k in range(60):
        period = float(rng.uniform(1.5, 9.0))
        depth = float(rng.uniform(400.0, 3000.0))
        t, f = r3.make_hard(rng, period, depth)
        stage1, best, cand_results, jf = analyse_curve(t, f)
        oracle = jf.oracle_score(period)
        cand_has_true = any(
            abs(c["cand_period"] - period) / period < 0.01
            for c in cand_results)
        inj.append({
            "period_true": period, "depth_true_ppm": depth,
            "stage1_period": stage1["period"], "stage1_sde": stage1["sde"],
            "stage1_recovered_sde7": bool(
                abs(stage1["period"] - period) / period < 0.01
                and stage1["sde"] >= 7),
            "joint_period": best["period"], "joint_score": best["score"],
            "joint_depth_ppm": best["depth_ppm"],
            "joint_recovered_any": bool(
                abs(best["period"] - period) / period < 0.01),
            "candidate_list_has_true_period": bool(cand_has_true),
            "oracle_joint_score_at_true_period": oracle})
        print(f"inj {k} depth {depth:.0f} joint {best['score']:.2f} "
              f"rec {inj[-1]['joint_recovered_any']} oracle {oracle:.2f} "
              f"cand {cand_has_true}", flush=True)

    def summarise(thr, label):
        rec = [r for r in inj if r["joint_recovered_any"]
               and r["joint_score"] >= thr]
        by_depth = {}
        for lo, hi in [(400, 800), (800, 1500), (1500, 3000)]:
            sub = [r for r in inj if lo <= r["depth_true_ppm"] < hi]
            by_depth[f"{lo}-{hi}ppm"] = {
                "n": len(sub),
                "recovered": int(sum(
                    r["joint_recovered_any"] and r["joint_score"] >= thr
                    for r in sub)),
                "oracle_above_thr": int(sum(
                    r["oracle_joint_score_at_true_period"] >= thr
                    for r in sub)),
                "candidate_has_true": int(sum(
                    r["candidate_list_has_true_period"] for r in sub))}
        return {"threshold_label": label, "threshold": thr,
                "false_positives": int(np.sum(null_scores >= thr)),
                "recovered": len(rec), "by_depth": by_depth}

    out = {
        "data": "SYNTHETIC harder curves, same seed 20261227 as rounds "
                "three and four, no discovery claim",
        "seconds": round(time.time() - start, 1),
        "round4_gp_tls": {"recovered_sde7": 44, "false_positives_sde7": 1,
                          "shallow_400_800": "3/16"},
        "stage1_reproduction_check": {
            "recovered_sde7": int(sum(r["stage1_recovered_sde7"] for r in inj)),
            "false_positives_sde7": int(sum(r["stage1_sde"] >= 7 for r in nulls))},
        "null_joint_score_median": float(np.median(null_scores)),
        "null_joint_score_max": float(null_scores.max()),
        "joint_at_thr99": summarise(thr99, "99th percentile of nulls"),
        "joint_at_matched_fp1": summarise(thr_fp1, "at most 1/60 null FP"),
        "joint_recovered_any_score": int(sum(
            r["joint_recovered_any"] for r in inj)),
        "candidate_list_has_true_period_total": int(sum(
            r["candidate_list_has_true_period"] for r in inj)),
        "oracle_above_thr99_total": int(sum(
            r["oracle_joint_score_at_true_period"] >= thr99 for r in inj)),
    }
    with open("transit_round5_results.json", "w") as fh:
        json.dump(out, fh, indent=2)
    with open("transit_round5_injections.json", "w") as fh:
        json.dump({"nulls": nulls, "injected": inj}, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
