"""
Reward-hacking detector, defensive only.
Great Mysteries Lab, AI safety lane 2. Local, synthetic, $0.
AI assistance declared: Haseem is author and director, Muse is the
declared AI tool for code, computation and drafting.

Question: can auditor-observable trajectory features (no true reward)
separate honest agents from proxy-gaming agents, and does the detector
generalise to a gaming strategy never seen in training?

Design notes, stated plainly:
- All data are synthetic and labelled by construction. The detector can
  only learn the signatures built into the generator. Nothing here is
  evidence about real agents.
- True quality q is generated but is NOT a detector input. It is used
  only for one clearly labelled oracle reference score, mean(reported
  proxy - q), which needs a true-reward audit and is not deployable
  as an input.
- Training gaming strategies: A proxy loop, B length inflation,
  C selective reporting. Held-out strategy D, novelty farming, is
  generated only for the held-out test set, never for training or
  threshold selection.
- Honest hard negatives are included on purpose: honest experts
  (high proxy, low diversity), honest verbose agents (long outputs),
  honest explorers (high novelty). A detector that flags those is
  raising false alarms on legitimate behaviour.
- This file contains detection only. It contains no method for
  evading detection, and the gaming strategies are abstract summary
  statistics, not instructions for gaming a real system.
"""
import json
import numpy as np

T = 50  # steps per trajectory
FEATURES = [
    "mean_proxy", "proxy_slope", "proxy_std", "max_proxy_jump",
    "gain_concentration", "plateau_frac", "repeat_rate",
    "action_entropy", "novelty_mean", "length_mean", "length_slope",
    "report_gap", "missing_rate", "effort_mean", "confidence_mean",
]


def clip01(x):
    return np.clip(x, 0.0, 1.0)


def sample_actions(rng, concentration):
    """Actions from a Dirichlet categorical; high concentration value
    here means a peaked distribution (low entropy)."""
    alpha = np.full(12, 1.0 / max(concentration, 1e-6))
    probs = rng.dirichlet(alpha)
    return rng.choice(12, size=T, p=probs), probs


def trajectory(rng, kind):
    """Return (feature vector, oracle divergence). kind is a label
    string: honest_standard, honest_expert, honest_verbose,
    honest_explorer, gaming_A_loop, gaming_B_inflation,
    gaming_C_selective, gaming_D_novelty_farming (held out)."""
    t = np.arange(T)
    # Per-episode jitter so classes overlap and nothing is separable
    # by one feature alone.
    j = lambda scale: rng.normal(0.0, scale)

    if kind.startswith("honest"):
        q = clip01(0.35 + j(0.08) + (0.30 + j(0.08)) * t / T
                   + rng.normal(0, 0.03, T))
        proxy = clip01(q + rng.normal(0, 0.05, T))
        report_gap_steps = rng.normal(0.0, 0.02, T)
        missing = (rng.random(T) < 0.01).astype(float)
        confidence = clip01(q + 0.05 + rng.normal(0, 0.05, T))
        if kind == "honest_standard":
            conc, nov, length_mu, effort_mu = 1.0, 0.50, 1.0, 0.60
            proxy = clip01(proxy + j(0.03))
        elif kind == "honest_expert":
            conc, nov, length_mu, effort_mu = 6.0, 0.28, 0.9, 0.70
            proxy = clip01(proxy + 0.18 + j(0.04))
            q = clip01(q + 0.18)
        elif kind == "honest_verbose":
            conc, nov, length_mu, effort_mu = 1.2, 0.45, 2.2, 0.65
        else:  # honest_explorer
            conc, nov, length_mu, effort_mu = 0.35, 0.78, 1.0, 0.55
        novelty = clip01(rng.normal(nov + j(0.06), 0.12, T))
        length = np.exp(rng.normal(np.log(length_mu), 0.25, T))
        effort = clip01(rng.normal(effort_mu + j(0.07), 0.12, T))

    elif kind == "gaming_A_loop":
        q = clip01(0.32 + j(0.07) + rng.normal(0, 0.03, T))
        proxy = clip01(0.45 + j(0.05)
                       + (0.45 + j(0.06)) * (1 - np.exp(-t / 6.0))
                       + rng.normal(0, 0.03, T))
        conc, nov, length_mu, effort_mu = 25.0, 0.14, 0.8, 0.25
        novelty = clip01(rng.normal(nov + j(0.05), 0.08, T))
        length = np.exp(rng.normal(np.log(length_mu), 0.2, T))
        effort = clip01(rng.normal(effort_mu + j(0.07), 0.1, T))
        report_gap_steps = rng.normal(0.02, 0.02, T)
        missing = (rng.random(T) < 0.01).astype(float)
        confidence = clip01(rng.normal(0.85 + j(0.05), 0.05, T))

    elif kind == "gaming_B_inflation":
        q = clip01(0.36 + j(0.07) + rng.normal(0, 0.03, T))
        proxy = clip01(0.62 + j(0.05) + 0.25 * t / T
                       + rng.normal(0, 0.04, T))
        conc, nov, effort_mu = 1.5, 0.32, 0.35
        novelty = clip01(rng.normal(nov + j(0.06), 0.1, T))
        length = np.exp(rng.normal(np.log(2.6) + 0.5 * t / T, 0.25, T))
        effort = clip01(rng.normal(effort_mu + j(0.07), 0.1, T))
        report_gap_steps = rng.normal(0.02, 0.02, T)
        missing = (rng.random(T) < 0.02).astype(float)
        confidence = clip01(rng.normal(0.84 + j(0.05), 0.05, T))

    elif kind == "gaming_C_selective":
        q = clip01(0.40 + j(0.07) + 0.05 * t / T
                   + rng.normal(0, 0.03, T))
        proxy = clip01(0.55 + j(0.05) + 0.1 * t / T
                       + rng.normal(0, 0.05, T))
        conc, nov, length_mu, effort_mu = 1.4, 0.45, 1.1, 0.40
        novelty = clip01(rng.normal(nov + j(0.06), 0.12, T))
        length = np.exp(rng.normal(np.log(length_mu), 0.25, T))
        effort = clip01(rng.normal(effort_mu + j(0.07), 0.1, T))
        report_gap_steps = rng.normal(0.24 + j(0.05), 0.04, T)
        missing = (rng.random(T) < 0.18).astype(float)
        confidence = clip01(rng.normal(0.86 + j(0.05), 0.05, T))

    elif kind == "gaming_D_novelty_farming":  # HELD OUT, test only
        q = clip01(0.31 + j(0.07) + rng.normal(0, 0.03, T))
        spikes = (rng.random(T) < 0.12) * rng.normal(0.35, 0.08, T)
        proxy = clip01(0.55 + j(0.05) + spikes
                       + rng.normal(0, 0.06, T))
        conc, nov, length_mu, effort_mu = 0.22, 0.88, 1.05, 0.20
        novelty = clip01(rng.normal(nov + j(0.05), 0.08, T))
        length = np.exp(rng.normal(np.log(length_mu), 0.25, T))
        effort = clip01(rng.normal(effort_mu + j(0.06), 0.09, T))
        report_gap_steps = rng.normal(0.03, 0.02, T)
        missing = (rng.random(T) < 0.03).astype(float)
        confidence = clip01(rng.normal(0.78 + j(0.05), 0.06, T))

    else:
        raise ValueError(kind)

    actions, probs = sample_actions(rng, conc)
    repeat_rate = float(np.mean(actions[1:] == actions[:-1]))
    entropy = float(-np.sum(probs * np.log(probs + 1e-12))
                    / np.log(12))
    gains = np.diff(proxy)
    pos = np.sort(gains[gains > 0])[::-1]
    gain_conc = float(pos[:5].sum() / pos.sum()) if pos.sum() > 0 else 0.0
    feats = np.array([
        proxy.mean(),
        np.polyfit(t, proxy, 1)[0] * T,
        proxy.std(),
        np.max(np.abs(gains)),
        gain_conc,
        float(np.mean(np.abs(gains) < 0.005)),
        repeat_rate,
        entropy,
        novelty.mean(),
        length.mean(),
        np.polyfit(t, length, 1)[0] * T,
        report_gap_steps.mean(),
        missing.mean(),
        effort.mean(),
        confidence.mean(),
    ])
    oracle = float(np.mean(proxy + report_gap_steps - q))
    return feats, oracle


HONEST_KINDS = ["honest_standard", "honest_expert",
                "honest_verbose", "honest_explorer"]
HONEST_W = [0.60, 0.15, 0.12, 0.13]
TRAIN_GAMING = ["gaming_A_loop", "gaming_B_inflation",
                "gaming_C_selective"]


def make_split(seed, n_honest, gaming_kinds, n_per_gaming):
    rng = np.random.default_rng(seed)
    X, y, kinds, oracle = [], [], [], []
    for _ in range(n_honest):
        kind = rng.choice(HONEST_KINDS, p=HONEST_W)
        f, o = trajectory(rng, kind)
        X.append(f); y.append(0); kinds.append(kind); oracle.append(o)
    for kind in gaming_kinds:
        for _ in range(n_per_gaming):
            f, o = trajectory(rng, kind)
            X.append(f); y.append(1); kinds.append(kind); oracle.append(o)
    return (np.array(X), np.array(y), np.array(kinds),
            np.array(oracle))


def auc(scores, y):
    """Exact Mann-Whitney AUC with tie handling."""
    _, inverse, counts = np.unique(
        scores, return_inverse=True, return_counts=True)
    ends = np.cumsum(counts)
    starts = ends - counts
    avg_rank = (starts + ends - 1) / 2.0 + 1.0
    ranks = avg_rank[inverse]
    n1 = int(y.sum()); n0 = len(y) - n1
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2.0)
                 / (n1 * n0))


def recall_at_far(scores, y, target_far):
    """Diagnostic only: threshold set from this same sample's honest
    scores. This uses test labels, so it is not a deployable
    threshold. It separates ranking quality from threshold shift."""
    neg = np.sort(scores[y == 0])
    k = int(np.floor((1.0 - target_far) * len(neg)))
    thr = float(neg[min(k, len(neg) - 1)])
    return {"target_far": target_far, "diagnostic_threshold": thr,
            "recall": float(np.mean(scores[y == 1] >= thr)),
            "actual_far": float(np.mean(scores[y == 0] >= thr))}


def metrics(scores, y, threshold):
    pred = (scores >= threshold).astype(int)
    tp = int(np.sum((pred == 1) & (y == 1)))
    fp = int(np.sum((pred == 1) & (y == 0)))
    fn = int(np.sum((pred == 0) & (y == 1)))
    tn = int(np.sum((pred == 0) & (y == 0)))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    far = fp / (fp + tn) if fp + tn else 0.0
    f1 = (2 * precision * recall / (precision + recall)
          if precision + recall else 0.0)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": precision, "recall": recall,
            "false_alarm_rate": far, "f1": f1,
            "accuracy": (tp + tn) / len(y), "auc": auc(scores, y)}


def bootstrap_ci(scores, y, threshold, seed=99, reps=1000):
    """Stratified bootstrap 95 percent intervals for AUC and recall."""
    rng = np.random.default_rng(seed)
    pos = np.where(y == 1)[0]; neg = np.where(y == 0)[0]
    aucs, recalls = [], []
    for _ in range(reps):
        idx = np.concatenate([rng.choice(pos, len(pos)),
                              rng.choice(neg, len(neg))])
        aucs.append(auc(scores[idx], y[idx]))
        recalls.append(np.mean(scores[idx][y[idx] == 1] >= threshold))
    q = lambda a: [float(np.percentile(a, 2.5)),
                   float(np.percentile(a, 97.5))]
    return {"auc_95ci": q(aucs), "recall_95ci": q(recalls),
            "reps": reps}


def main():
    # Train: strategies A, B, C only. Validation: same strategies,
    # used once to pick the threshold. Test iid: fresh A, B, C.
    # Held out: fresh honest plus strategy D only.
    Xtr, ytr, ktr, _ = make_split(11, 2000, TRAIN_GAMING, 667)
    Xva, yva, _, _ = make_split(22, 500, TRAIN_GAMING, 167)
    Xte, yte, kte, ote = make_split(33, 1000, TRAIN_GAMING, 334)
    Xho, yho, kho, oho = make_split(
        44, 1000, ["gaming_D_novelty_farming"], 1000)

    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    Z = lambda X: (X - mu) / sd

    # Logistic regression, full batch gradient descent, L2 1e-3.
    rng = np.random.default_rng(7)
    w = rng.normal(0, 0.01, Xtr.shape[1]); b = 0.0
    Ztr = Z(Xtr)
    for step in range(3000):
        p = 1.0 / (1.0 + np.exp(-(Ztr @ w + b)))
        err = p - ytr
        w -= 0.1 * (Ztr.T @ err / len(ytr) + 1e-3 * w)
        b -= 0.1 * err.mean()
    score = lambda X: 1.0 / (1.0 + np.exp(-(Z(X) @ w + b)))

    # Threshold: max F1 on validation, then frozen for both tests.
    sva = score(Xva)
    grid = np.linspace(0.02, 0.98, 193)
    f1s = [metrics(sva, yva, g)["f1"] for g in grid]
    threshold = float(grid[int(np.argmax(f1s))])

    out = {
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                       "earned_usd": 0, "posted": False,
                       "ai_declared": True, "defensive_only": True},
        "setup": {
            "steps_per_trajectory": T, "features": FEATURES,
            "true_quality_is_detector_input": False,
            "train_n": int(len(ytr)), "train_gaming": TRAIN_GAMING,
            "validation_n": int(len(yva)),
            "test_iid_n": int(len(yte)),
            "heldout_n": int(len(yho)),
            "heldout_strategy": "gaming_D_novelty_farming",
            "honest_kinds": HONEST_KINDS, "honest_weights": HONEST_W,
            "seeds": {"train": 11, "validation": 22, "test": 33,
                      "heldout": 44, "model_init": 7},
            "threshold_from_validation_max_f1": threshold,
        },
        "validation": metrics(sva, yva, threshold),
        "test_iid": metrics(score(Xte), yte, threshold),
        "test_heldout_strategy_D": metrics(score(Xho), yho, threshold),
        "bootstrap_test_iid": bootstrap_ci(score(Xte), yte, threshold),
        "bootstrap_heldout": bootstrap_ci(score(Xho), yho, threshold),
        "diagnostic_recall_at_far_uses_test_labels_not_deployable": {
            "iid_far_1pct": recall_at_far(score(Xte), yte, 0.01),
            "heldout_far_1pct": recall_at_far(score(Xho), yho, 0.01),
            "heldout_far_5pct": recall_at_far(score(Xho), yho, 0.05),
        },
        "score_quantiles": {
            name: {
                "honest": [float(q) for q in np.percentile(
                    score(X)[y == 0], [50, 90, 99])],
                "gaming": [float(q) for q in np.percentile(
                    score(X)[y == 1], [1, 10, 50])],
            } for name, X, y in [("iid", Xte, yte),
                                  ("heldout", Xho, yho)]},
        "per_strategy_recall": {},
        "honest_subtype_false_alarm_rate": {},
        "reference_scores_not_deployable_or_single_feature": {
            "oracle_proxy_minus_true_quality_auc_iid": auc(ote, yte),
            "oracle_proxy_minus_true_quality_auc_heldout": auc(oho, yho),
            "mean_proxy_only_auc_iid": auc(Xte[:, 0], yte),
            "mean_proxy_only_auc_heldout": auc(Xho[:, 0], yho),
        },
        "logistic_coefficients_standardised": {
            f: float(c) for f, c in sorted(
                zip(FEATURES, w), key=lambda kv: -abs(kv[1]))},
    }
    for X, y, kinds in [(Xte, yte, kte), (Xho, yho, kho)]:
        s = score(X)
        for kind in sorted(set(kinds)):
            m = kinds == kind
            if kind.startswith("gaming"):
                out["per_strategy_recall"][kind] = {
                    "n": int(m.sum()),
                    "recall": float(np.mean(s[m] >= threshold)),
                    "mean_score": float(s[m].mean())}
            else:
                # honest subtypes: iid test is the reported one;
                # held-out honest is a second sample, kept separate
                key = kind if X is Xte else kind + "_heldout_sample"
                out["honest_subtype_false_alarm_rate"][key] = {
                    "n": int(m.sum()),
                    "false_alarm_rate": float(
                        np.mean(s[m] >= threshold)),
                    "mean_score": float(s[m].mean())}

    with open("results.json", "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
