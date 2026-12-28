"""Digital twin drift detection, Great Mysteries Lab lane 10.

AI assistance declared: Muse (Meta AI) wrote this code at the direction
of Muhammad Haseem Ajaz. Simulation only. No safety signoff claim.

Plant (normalised first order thermal-like system), step = 1 time unit:
    x[t+1] = a * x[t] + b * u[t] + w[t],   w ~ N(0, 0.02^2)
    y[t]   = x[t] + bias[t] + v[t],       v ~ N(0, 0.05^2)
Nominal a = 0.95, b = 0.5. Input u is a known random step signal,
redrawn every 50 steps from U(0.2, 1.8), known exactly to the twin.

Twin: one step observer with nominal parameters,
    xhat[t+1] = a0 * xhat[t] + b0 * u[t] + L * (y[t] - xhat[t]), L = 0.3
Residual r[t] = y[t] - xhat[t], standardised by a calibration sd from
separate nominal runs (no leakage from test runs).

Detectors compared on identical runs:
    raw     |y - mean_y| / sd_y          (no twin, baseline)
    instant |r| / sd_r                   (twin residual, no memory)
    ewma    EWMA of z = r / sd_r, lambda 0.1, normalised
    cusum   two sided CUSUM of z, reference k = 0.5

Faults injected at t = 300 of 600:
    param_drift    a ramps 0.95 to 0.94 over 200 steps
    sensor_drift   bias ramps 0 to 0.15 over 200 steps
    actuator_step  b steps 0.5 to 0.42
    sensor_step    bias steps 0 to 0.15
Plus a no fault model mismatch scenario: a = 0.9475 constant while the
twin keeps 0.95, to price twin model error in false alarms.

Outputs: exact empirical ROC per detector and fault (episode score =
max statistic in t in [300, 400) for fault runs, same window for
nominal runs, every unique score used as a threshold, AUC by the
Mann-Whitney rank statistic with tie correction, cross checked
against the trapezoid area), and a threshold sweep of false alarm
events per 1000 steps against detection delay, with detector reset
and a 20 step refractory after each alarm.
"""
import json
import numpy as np

T, ONSET, BURN = 600, 300, 50
A0, B0, L = 0.95, 0.5, 0.3
SIG_W, SIG_V = 0.02, 0.05
REFRACTORY = 20
FAULTS = ["param_drift", "sensor_drift", "actuator_step", "sensor_step"]
DETECTORS = ["raw", "instant", "ewma", "cusum"]


def simulate(scenario, n, seed, gain=None):
    rng = np.random.default_rng(seed)
    u_steps = rng.uniform(0.2, 1.8, size=(n, T // 50 + 1))
    u = np.repeat(u_steps, 50, axis=1)[:, :T]
    w = rng.normal(0, SIG_W, size=(n, T))
    v = rng.normal(0, SIG_V, size=(n, T))
    a_t = np.full(T, A0)
    b_t = np.full(T, B0)
    bias = np.zeros(T)
    ramp = np.clip((np.arange(T) - ONSET + 1) / 200.0, 0, 1)
    ramp[:ONSET] = 0
    if scenario == "param_drift":
        a_t = A0 - 0.01 * ramp
    elif scenario == "sensor_drift":
        bias = 0.15 * ramp
    elif scenario == "actuator_step":
        b_t[ONSET:] = 0.42
    elif scenario == "sensor_step":
        bias[ONSET:] = 0.15
    elif scenario == "mismatch":
        a_t = np.full(T, 0.9475)
    elif scenario != "nominal":
        raise ValueError(scenario)
    x = np.full(n, 10.0)
    xhat = np.full(n, 10.0)
    y_out = np.empty((n, T))
    r_out = np.empty((n, T))
    for t in range(T):
        y = x + bias[t] + v[:, t]
        r = y - xhat
        y_out[:, t] = y
        r_out[:, t] = r
        xhat = A0 * xhat + B0 * u[:, t] + (L if gain is None else gain) * r
        x = a_t[t] * x + b_t[t] * u[:, t] + w[:, t]
    return y_out, r_out


def statistics(y, r, mean_y, sd_y, sd_r):
    z = r / sd_r
    lam = 0.1
    ewma = np.empty_like(z)
    e = np.zeros(z.shape[0])
    norm = np.sqrt(lam / (2 - lam))
    for t in range(T):
        e = (1 - lam) * e + lam * z[:, t]
        ewma[:, t] = np.abs(e) / norm
    sp = np.zeros(z.shape[0])
    sm = np.zeros(z.shape[0])
    cusum = np.empty_like(z)
    for t in range(T):
        sp = np.maximum(0, sp + z[:, t] - 0.5)
        sm = np.maximum(0, sm - z[:, t] - 0.5)
        cusum[:, t] = np.maximum(sp, sm)
    return {
        "raw": np.abs(y - mean_y) / sd_y,
        "instant": np.abs(z),
        "ewma": ewma,
        "cusum": cusum,
    }, z


def exact_roc(pos, neg):
    """Every unique score as threshold. Returns fpr, tpr, auc."""
    pos_s = np.sort(pos)
    neg_s = np.sort(neg)
    thr = np.unique(np.concatenate([pos, neg]))[::-1]
    # score >= thr counts as alarm; searchsorted left gives first >= thr
    tpr = 1.0 - np.searchsorted(pos_s, thr, side="left") / len(pos)
    fpr = 1.0 - np.searchsorted(neg_s, thr, side="left") / len(neg)
    fpr = np.concatenate([[0.0], fpr])
    tpr = np.concatenate([[0.0], tpr])
    # Mann-Whitney AUC with ties, via average ranks
    allv = np.concatenate([pos, neg])
    order = np.argsort(allv, kind="mergesort")
    ranks = np.empty(len(allv), dtype=float)
    sv = allv[order]
    i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    auc = (ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (
        len(pos) * len(neg))
    trap = np.trapz(tpr, fpr)
    assert abs(auc - trap) < 1e-9, (auc, trap)
    return fpr, tpr, float(auc)


def alarm_times(detector, stat, z, h):
    """First alarm time per run and alarm count, with reset/refractory.

    stat is the no-reset statistic (used for raw/instant); ewma/cusum
    state is rebuilt from z so an alarm truly resets the detector.
    Counting window for false alarms starts at BURN.
    """
    n = z.shape[0]
    first = np.full(n, -1)
    count = np.zeros(n, dtype=int)
    refractory_until = np.full(n, -1)
    e = np.zeros(n)
    sp = np.zeros(n)
    sm = np.zeros(n)
    lam = 0.1
    norm = np.sqrt(lam / (2 - lam))
    for t in range(T):
        if detector == "ewma":
            e = (1 - lam) * e + lam * z[:, t]
            s = np.abs(e) / norm
        elif detector == "cusum":
            sp = np.maximum(0, sp + z[:, t] - 0.5)
            sm = np.maximum(0, sm - z[:, t] - 0.5)
            s = np.maximum(sp, sm)
        else:
            s = stat[:, t]
        hit = (s >= h) & (t > refractory_until)
        if hit.any():
            newly = hit & (first < 0)
            first[newly] = t
            if t >= BURN:
                count += hit
            refractory_until[hit] = t + REFRACTORY
            e[hit] = 0.0
            sp[hit] = 0.0
            sm[hit] = 0.0
    return first, count


def main():
    # Calibration on separate nominal runs.
    y_cal, r_cal = simulate("nominal", 200, seed=101)
    mean_y = float(y_cal[:, BURN:].mean())
    sd_y = float(y_cal[:, BURN:].std())
    sd_r = float(r_cal[:, BURN:].std())
    lag1 = float(np.corrcoef(r_cal[:, BURN:-1].ravel(),
                             r_cal[:, BURN + 1:].ravel())[0, 1])

    data = {}
    y, r = simulate("nominal", 400, seed=202)
    data["nominal"] = statistics(y, r, mean_y, sd_y, sd_r)
    for i, f in enumerate(FAULTS):
        y, r = simulate(f, 200, seed=303 + i)
        data[f] = statistics(y, r, mean_y, sd_y, sd_r)
    y, r = simulate("mismatch", 200, seed=404)
    data["mismatch"] = statistics(y, r, mean_y, sd_y, sd_r)

    grids = {
        "raw": np.round(np.arange(0.5, 3.01, 0.1), 2),
        "instant": np.round(np.arange(1.5, 5.01, 0.25), 2),
        "ewma": np.round(np.arange(1.5, 6.01, 0.25), 2),
        "cusum": np.round(np.arange(1.0, 12.01, 0.5), 2),
    }

    results = {
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                       "earned_usd": 0, "posted": False},
        "ai_declared": "Muse (Meta AI), code and drafting, directed by "
                       "Muhammad Haseem Ajaz",
        "safety_signoff_claim": False,
        "plant": {"a0": A0, "b0": B0, "observer_gain_L": L,
                  "sigma_w": SIG_W, "sigma_v": SIG_V, "T": T,
                  "onset": ONSET, "burn_in": BURN},
        "calibration": {"runs": 200, "seed": 101, "mean_y": mean_y,
                        "sd_y": sd_y, "sd_r": sd_r,
                        "residual_lag1_autocorr": lag1},
        "runs": {"nominal": 400, "per_fault": 200, "mismatch": 200},
        "roc": {}, "sweep": {}, "operating_points": {},
    }

    # Exact ROC, episode window [ONSET, ONSET+100).
    for det in DETECTORS:
        neg = data["nominal"][0][det][:, ONSET:ONSET + 100].max(axis=1)
        results["roc"][det] = {}
        for f in FAULTS:
            pos = data[f][0][det][:, ONSET:ONSET + 100].max(axis=1)
            fpr, tpr, auc = exact_roc(pos, neg)
            at = {}
            for target in (0.01, 0.05):
                ok = fpr <= target
                at[str(target)] = float(tpr[ok].max()) if ok.any() else 0.0
            results["roc"][det][f] = {
                "auc": auc, "tpr_at_fpr": at,
                "fpr": [round(float(x), 4) for x in fpr],
                "tpr": [round(float(x), 4) for x in tpr],
            }

    # Delay versus false alarm sweep, resetting detectors.
    nom_stats, nom_z = data["nominal"]
    for det in DETECTORS:
        rows = []
        for h in grids[det]:
            _, cnt = alarm_times(det, nom_stats[det], nom_z, float(h))
            far = float(cnt.sum() / (400 * (T - BURN)) * 1000)
            row = {"threshold": float(h),
                   "false_alarms_per_1000_steps": far, "faults": {}}
            for f in FAULTS:
                stats_f, z_f = data[f]
                # Delay needs first alarm at or after onset, so rerun
                # with onset masking by shifting: alarm_times returns
                # first overall; recompute post onset via a second pass
                # is wasteful, so record all firsts from a helper below.
                first_post = first_post_onset(det, stats_f[det], z_f,
                                              float(h))
                delay = np.where(first_post >= 0, first_post - ONSET, -1)
                detected = delay >= 0
                row["faults"][f] = {
                    "detected_frac_300": float(detected.mean()),
                    "detected_frac_100": float(
                        (detected & (delay <= 100)).mean()),
                    "median_delay_detected": (
                        float(np.median(delay[detected]))
                        if detected.any() else None),
                    "restricted_mean_delay_censor300": float(
                        np.where(detected, delay, 300).mean()),
                }
            rows.append(row)
        results["sweep"][det] = rows

    # Operating point per detector: lowest threshold with FAR <= 1/1000,
    # else the threshold with smallest FAR. Then mismatch alarm rate.
    for det in DETECTORS:
        rows = results["sweep"][det]
        ok = [r for r in rows if r["false_alarms_per_1000_steps"] <= 1.0]
        chosen = ok[0] if ok else min(
            rows, key=lambda r: r["false_alarms_per_1000_steps"])
        h = chosen["threshold"]
        mm_stats, mm_z = data["mismatch"]
        _, cnt = alarm_times(det, mm_stats[det], mm_z, h)
        results["operating_points"][det] = {
            "threshold": h,
            "nominal_false_alarms_per_1000_steps":
                chosen["false_alarms_per_1000_steps"],
            "mismatch_false_alarms_per_1000_steps": float(
                cnt.sum() / (200 * (T - BURN)) * 1000),
            "faults": chosen["faults"],
        }


    # Observer gain sweep: does lowering L unmask slow sensor drift?
    # EWMA detector only, same seeds, threshold picked per gain at
    # nominal FAR <= 1 per 1000 steps from a fixed grid.
    results["gain_sweep_ewma"] = {}
    for gain in (0.0, 0.05, 0.1, 0.3):
        _, r_cal_g = simulate("nominal", 200, seed=101, gain=gain)
        sd_g = float(r_cal_g[:, BURN:].std())
        scen = {}
        for name, n, seed in (("nominal", 400, 202),
                              ("sensor_drift", 200, 304),
                              ("param_drift", 200, 303),
                              ("mismatch", 200, 404)):
            _, r_g = simulate(name, n, seed=seed, gain=gain)
            scen[name] = r_g / sd_g
        # episode AUC for sensor drift from no-reset EWMA statistic
        def ewma_stat(z):
            lam = 0.1
            e = np.zeros(z.shape[0]); out = np.empty_like(z)
            norm = np.sqrt(lam / (2 - lam))
            for t in range(T):
                e = (1 - lam) * e + lam * z[:, t]
                out[:, t] = np.abs(e) / norm
            return out
        neg = ewma_stat(scen["nominal"])[:, ONSET:ONSET + 100].max(axis=1)
        pos = ewma_stat(scen["sensor_drift"])[:, ONSET:ONSET + 100].max(axis=1)
        _, _, auc_g = exact_roc(pos, neg)
        chosen = None
        for h in np.arange(2.0, 9.01, 0.25):
            _, cnt = alarm_times("ewma", None, scen["nominal"], float(h))
            far = float(cnt.sum() / (400 * (T - BURN)) * 1000)
            if far <= 1.0:
                chosen = (float(h), far)
                break
        entry = {"sd_r": sd_g, "sensor_drift_auc_100": auc_g}
        if chosen:
            h, far = chosen
            entry["threshold"] = h
            entry["nominal_far_per_1000"] = far
            _, cnt = alarm_times("ewma", None, scen["mismatch"], h)
            entry["mismatch_far_per_1000"] = float(
                cnt.sum() / (200 * (T - BURN)) * 1000)
            for name in ("sensor_drift", "param_drift"):
                fp = first_post_onset("ewma", None, scen[name], h)
                delay = np.where(fp >= 0, fp - ONSET, -1)
                det = delay >= 0
                entry[name] = {
                    "detected_frac_300": float(det.mean()),
                    "median_delay_detected": (
                        float(np.median(delay[det])) if det.any() else None),
                    "restricted_mean_delay_censor300": float(
                        np.where(det, delay, 300).mean()),
                }
        results["gain_sweep_ewma"][str(gain)] = entry

    with open("results.json", "w") as fh:
        json.dump(results, fh, indent=1)

    print(f"calibration mean_y={mean_y:.3f} sd_y={sd_y:.3f} "
          f"sd_r={sd_r:.4f} residual lag1={lag1:.3f}")
    print("\nAUC by detector and fault (episode window 100 steps)")
    print("detector  " + "  ".join(f"{f:>14}" for f in FAULTS))
    for det in DETECTORS:
        print(f"{det:9} " + "  ".join(
            f"{results['roc'][det][f]['auc']:14.4f}" for f in FAULTS))
    print("\nTPR at FPR <= 0.01")
    for det in DETECTORS:
        print(f"{det:9} " + "  ".join(
            f"{results['roc'][det][f]['tpr_at_fpr']['0.01']:14.3f}"
            for f in FAULTS))
    print("\nOperating point, FAR target <= 1 per 1000 steps")
    for det in DETECTORS:
        op = results["operating_points"][det]
        print(f"{det}: h={op['threshold']} "
              f"FAR={op['nominal_false_alarms_per_1000_steps']:.3f} "
              f"mismatchFAR={op['mismatch_false_alarms_per_1000_steps']:.2f}")
        for f in FAULTS:
            d = op["faults"][f]
            print(f"  {f:15} det300={d['detected_frac_300']:.3f} "
                  f"det100={d['detected_frac_100']:.3f} "
                  f"median_delay={d['median_delay_detected']} "
                  f"restr_mean={d['restricted_mean_delay_censor300']:.1f}")
    print("\nTradeoff, median delay pooled over faults at FAR targets")
    for det in DETECTORS:
        line = [det]
        for target in (10.0, 3.0, 1.0, 0.3):
            ok = [r for r in results["sweep"][det]
                  if r["false_alarms_per_1000_steps"] <= target]
            if not ok:
                line.append(f"FAR<={target}: unreachable")
                continue
            r0 = ok[0]
            med = np.mean([r0["faults"][f]["restricted_mean_delay_censor300"]
                           for f in FAULTS])
            line.append(f"FAR<={target}: h={r0['threshold']} "
                        f"actual={r0['false_alarms_per_1000_steps']:.2f} "
                        f"pooled_restr_mean_delay={med:.1f}")
        print(" | ".join(line))
    print("\nObserver gain sweep, EWMA, FAR <= 1 per 1000")
    for gain, e in results["gain_sweep_ewma"].items():
        print(gain, {k: (round(v, 3) if isinstance(v, float) else v)
                     for k, v in e.items()})


def first_post_onset(detector, stat, z, h):
    """First alarm time at or after ONSET, detector reset on any alarm."""
    n = z.shape[0]
    first = np.full(n, -1)
    refractory_until = np.full(n, -1)
    e = np.zeros(n)
    sp = np.zeros(n)
    sm = np.zeros(n)
    lam = 0.1
    norm = np.sqrt(lam / (2 - lam))
    for t in range(T):
        if detector == "ewma":
            e = (1 - lam) * e + lam * z[:, t]
            s = np.abs(e) / norm
        elif detector == "cusum":
            sp = np.maximum(0, sp + z[:, t] - 0.5)
            sm = np.maximum(0, sm - z[:, t] - 0.5)
            s = np.maximum(sp, sm)
        else:
            s = stat[:, t]
        hit = (s >= h) & (t > refractory_until)
        if hit.any():
            newly = hit & (first < 0) & (t >= ONSET)
            first[newly] = t
            refractory_until[hit] = t + REFRACTORY
            e[hit] = 0.0
            sp[hit] = 0.0
            sm[hit] = 0.0
    return first


if __name__ == "__main__":
    main()
