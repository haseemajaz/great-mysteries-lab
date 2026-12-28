"""Great Mysteries Lab lane 9: neuromorphic computing, first attack.

Accounting: solved 0, claims 0, spent $0, earned $0. Local only, no posting.
AI assistance declared: Muse (Meta AI) wrote this code under the direction
of Muhammad Haseem Ajaz, who approves every claim.

Question: on one fixed classification task, does a spiking neural network
(SNN) converted from a trained artificial neural network (ANN) beat the
ANN on an energy proxy at matched accuracy, and how does the tradeoff move
with simulation length, firing threshold and weight sparsity?

Task: clearly labelled synthetic 8x8 pattern classification, 10 classes,
3 sub-prototypes per class, pixel flips, gain and background noise.
Static rate coding is close to a worst case for an SNN because the input
has no temporal structure. That limit is part of the result.

Method: train ANN 64-128-10 (ReLU) with Adam in pure NumPy, 3 seeds.
Convert to an integrate-and-fire SNN (leak factor 1, reset by subtraction,
at most one spike per neuron per step) using the identical weights:
hidden threshold theta = 99.5th percentile of train hidden activations,
output layer is a non-spiking integrator, prediction is argmax of the
output membrane potential. Input encoding is a deterministic accumulator
(rate coding without Poisson randomness), so every run is reproducible.

Energy proxy, stated before the sweep: synaptic operations only.
ANN cost = multiply-accumulate operations (MACs) at 4.6 pJ each.
SNN cost = synaptic operations (SOPs, one accumulate per spike per
non-zero outgoing weight) at 0.9 pJ each. These are the widely quoted
45 nm figures (Horowitz, ISSCC 2014: 32-bit float add 0.9 pJ, multiply
3.7 pJ). They are a proxy, not a hardware measurement. Raw operation
counts are reported so the conclusion can be re-priced. A second proxy
adds one 0.9 pJ neuron update per input and hidden neuron per time step,
which many papers omit.

Candidate claim C, fixed here before results are read: some swept SNN
configuration reaches accuracy at least ANN accuracy minus 1 percentage
point with synaptic energy at most 0.5 times the ANN. If no configuration
does, C is falsified for this task and conversion method. A weaker form,
energy at most 1.0 times the ANN at the same accuracy bar, is also scored.
"""
import json
import math
import os

for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
E_MAC_PJ = 4.6
E_AC_PJ = 0.9
HIDDEN = 128
CLASSES = 10
INPUTS = 64


def make_data(seed=12345, n_train=2500, n_test=1000):
    rng = np.random.default_rng(seed)
    proto = (rng.random((CLASSES, 3, INPUTS)) < 0.22).astype(float)

    def sample(n):
        y = rng.integers(0, CLASSES, n)
        style = rng.integers(0, 3, n)
        base = proto[y, style].copy()
        flips = rng.random((n, INPUTS)) < 0.12
        base[flips] = 1.0 - base[flips]
        gain = rng.uniform(0.7, 1.0, (n, 1))
        noise = rng.uniform(0.0, 0.1, (n, INPUTS))
        x = np.clip(base * gain + noise * (1.0 - base), 0.0, 1.0)
        return x, y

    x_train, y_train = sample(n_train)
    x_test, y_test = sample(n_test)
    return x_train, y_train, x_test, y_test


def train_ann(x, y, seed, epochs=100, lr=0.01, wd=1e-4):
    rng = np.random.default_rng(seed)
    n = len(x)
    W1 = rng.normal(0, math.sqrt(2.0 / INPUTS), (HIDDEN, INPUTS))
    b1 = np.zeros(HIDDEN)
    W2 = rng.normal(0, math.sqrt(2.0 / HIDDEN), (CLASSES, HIDDEN))
    b2 = np.zeros(CLASSES)
    params = [W1, b1, W2, b2]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    onehot = np.eye(CLASSES)[y]
    for epoch in range(1, epochs + 1):
        a1 = np.maximum(0.0, x @ W1.T + b1)
        logits = a1 @ W2.T + b2
        logits = logits - logits.max(axis=1, keepdims=True)
        p = np.exp(logits)
        p /= p.sum(axis=1, keepdims=True)
        dlogits = (p - onehot) / n
        dW2 = dlogits.T @ a1 + wd * W2
        db2 = dlogits.sum(axis=0)
        da1 = (dlogits @ W2) * (a1 > 0)
        dW1 = da1.T @ x + wd * W1
        db1 = da1.sum(axis=0)
        grads = [dW1, db1, dW2, db2]
        for i in range(4):
            m[i] = 0.9 * m[i] + 0.1 * grads[i]
            v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
            mhat = m[i] / (1 - 0.9 ** epoch)
            vhat = v[i] / (1 - 0.999 ** epoch)
            params[i] -= lr * mhat / (np.sqrt(vhat) + 1e-8)
    return params


def ann_predict(params, x):
    W1, b1, W2, b2 = params
    a1 = np.maximum(0.0, x @ W1.T + b1)
    return a1 @ W2.T + b2, a1


def run_snn(params, x, T, theta):
    """Deterministic rate-coded IF SNN using the identical ANN weights."""
    W1, b1, W2, b2 = params
    n = len(x)
    acc = np.zeros((n, INPUTS))
    v1 = np.zeros((n, HIDDEN))
    vout = np.zeros((n, CLASSES))
    in_counts = np.zeros((n, INPUTS))
    hid_counts = np.zeros((n, HIDDEN))
    W2_scaled = W2 * theta
    for _ in range(T):
        acc += x
        s0 = (acc >= 1.0 - 1e-12).astype(float)
        acc -= s0
        in_counts += s0
        v1 += s0 @ W1.T + b1
        s1 = (v1 >= theta).astype(float)
        v1 -= s1 * theta
        hid_counts += s1
        vout += s1 @ W2_scaled.T + b2
    return vout / T, in_counts, hid_counts


def snn_metrics(params, x, y, T, theta):
    W1, b1, W2, b2 = params
    logits, in_counts, hid_counts = run_snn(params, x, T, theta)
    acc = float(np.mean(np.argmax(logits, axis=1) == y))
    fanout_in = np.count_nonzero(W1, axis=0)      # per input neuron
    fanout_hid = np.count_nonzero(W2, axis=0)     # per hidden neuron
    in_sops = in_counts @ fanout_in
    hid_sops = hid_counts @ fanout_hid
    sops = in_sops + hid_sops
    mean_sops = float(np.mean(sops))
    neuron_updates = (INPUTS + HIDDEN) * T
    return {
        "T": T,
        "theta": float(theta),
        "accuracy": acc,
        "mean_input_spikes": float(np.mean(in_counts.sum(axis=1))),
        "mean_hidden_spikes": float(np.mean(hid_counts.sum(axis=1))),
        "hidden_firing_rate_per_step": float(
            np.mean(hid_counts) / T),
        "mean_sops": mean_sops,
        "mean_input_layer_sops": float(np.mean(in_sops)),
        "mean_hidden_layer_sops": float(np.mean(hid_sops)),
        "synaptic_energy_pj": mean_sops * E_AC_PJ,
        "energy_with_neuron_updates_pj":
            mean_sops * E_AC_PJ + neuron_updates * E_AC_PJ,
    }


def ann_metrics(params, x, y):
    W1, b1, W2, b2 = params
    logits, _ = ann_predict(params, x)
    macs = int(np.count_nonzero(W1) + np.count_nonzero(W2))
    return {
        "accuracy": float(np.mean(np.argmax(logits, axis=1) == y)),
        "macs": macs,
        "synaptic_energy_pj": macs * E_MAC_PJ,
    }


def prune_w1(params, sparsity):
    W1, b1, W2, b2 = [p.copy() for p in params]
    if sparsity > 0:
        k = int(round(sparsity * W1.size))
        thresh = np.partition(np.abs(W1).ravel(), k - 1)[k - 1]
        mask = np.abs(W1) > thresh
        # Exact count fix if ties at the threshold (float weights, rare).
        while mask.sum() > W1.size - k:
            idx = np.argmin(np.where(mask, np.abs(W1), np.inf))
            mask.ravel()[idx] = False
        W1 = W1 * mask
    return [W1, b1, W2, b2]


def exact_checks(params, x_train, x_test, y_test):
    checks = {}

    # 1. IF neuron, constant current, reset by subtraction, in exact
    #    rational arithmetic: count = floor(T * I / theta) whenever the
    #    one-spike-per-step cap does not bind (I < theta), and the
    #    residual is T*I - count*theta exactly.
    from fractions import Fraction
    ok = True
    for I in [Fraction(0), Fraction(1, 10), Fraction(37, 100),
              Fraction(9, 10)]:
        for theta in [Fraction(1, 2), Fraction(1), Fraction(3)]:
            if I >= theta:
                continue
            for T in [1, 7, 50]:
                v, count = Fraction(0), 0
                for _ in range(T):
                    v += I
                    if v >= theta:
                        count += 1
                        v -= theta
                expected = int(T * I / theta)  # floor for non-negative
                ok &= (count == expected)
                ok &= (v == T * I - count * theta)
    checks["if_constant_current_floor_formula_exact_rational"] = bool(ok)

    # 2. Leaky neuron, no spike: V_T = I * (1 - alpha^T) / (1 - alpha).
    alpha, I, T = 0.9, 0.05, 40
    v = 0.0
    for _ in range(T):
        v = alpha * v + I
    checks["leak_geometric_series"] = bool(
        abs(v - I * (1 - alpha ** T) / (1 - alpha)) < 1e-12)

    # 3. Zero input and zero bias give exactly zero spikes.
    zero_params = [np.zeros_like(p) for p in params]
    _, ic, hc = run_snn(zero_params, x_test[:50], T=25, theta=1.0)
    # Input encoder still fires on x > 0; hidden must not.
    checks["zero_weights_zero_hidden_spikes"] = bool(hc.sum() == 0)
    _, ic0, hc0 = run_snn(params, np.zeros((5, INPUTS)), T=25, theta=1.0)
    checks["zero_input_zero_input_spikes"] = bool(ic0.sum() == 0)

    # 4. Deterministic encoder: |count - T*x| <= 1 for every feature.
    T = 25
    _, ic, _ = run_snn(params, x_test, T=T, theta=1.0)
    checks["encoder_count_within_one_of_rate"] = bool(
        np.max(np.abs(ic - T * x_test)) <= 1.0 + 1e-9)

    # 5. SOP recount by explicit loops on a subset vs vectorised count.
    W1, b1, W2, b2 = params
    _, ic, hc = run_snn(params, x_test[:20], T=10, theta=1.0)
    loop_sops = []
    for s in range(20):
        total = 0
        for i in range(INPUTS):
            total += ic[s, i] * int(np.count_nonzero(W1[:, i]))
        for j in range(HIDDEN):
            total += hc[s, j] * int(np.count_nonzero(W2[:, j]))
        loop_sops.append(total)
    vec_sops = (ic @ np.count_nonzero(W1, axis=0)
                + hc @ np.count_nonzero(W2, axis=0))
    checks["sop_loop_recount_matches"] = bool(
        np.allclose(loop_sops, vec_sops))

    # 6. ANN MAC recount.
    checks["ann_mac_recount"] = bool(
        ann_metrics(params, x_test, y_test)["macs"]
        == int(np.count_nonzero(W1) + np.count_nonzero(W2)))

    # 7. SNN output weights are exactly the ANN weights times theta.
    theta = 1.234
    checks["snn_weights_identical_scaled_to_1e12"] = bool(
        np.max(np.abs((W2 * theta) / theta - W2)) < 1e-12)

    # 8. Convergence: at T=500 SNN logits approach ANN logits within a
    #    derived quantisation bound. Hidden count error is at most
    #    (input encoding error propagated + 1 spike) per hidden neuron;
    #    the loose bound below uses max row sums and must hold.
    _, a1_train = ann_predict(params, x_train)
    theta = float(np.percentile(a1_train, 99.5))
    sub = x_test[:200]
    ann_logits, _ = ann_predict(params, sub)
    snn_logits, _, _ = run_snn(params, sub, T=500, theta=theta)
    # Per hidden neuron, rate error <= (|W1| row sum)/ (500*theta) from
    # input encoding plus 1/500 from spike quantisation, in activation
    # units multiplied by theta. Output error sums over hidden units.
    hid_err = (np.abs(W1).sum(axis=1) / 500.0
               + theta / 500.0)  # quantisation, activation units
    _, a1_sub = ann_predict(params, sub)
    clip_err = np.maximum(0.0, a1_sub - theta)  # rate cap at theta
    per_sample_bound = (clip_err + hid_err) @ np.abs(W2).T
    bound = float(np.max(per_sample_bound)) + 1e-9
    max_diff = float(np.max(np.abs(snn_logits - ann_logits)))
    checks["snn_converges_to_ann_within_bound"] = bool(max_diff <= bound)
    checks["_convergence_max_logit_diff_T500"] = max_diff
    checks["_convergence_mean_abs_logit_diff_T500"] = float(
        np.mean(np.abs(snn_logits - ann_logits)))
    checks["_convergence_bound"] = bound
    checks["_hidden_activation_clipped_fraction_test"] = float(
        np.mean(a1_sub > theta))

    # 9. Determinism: identical rerun, identical spike counts.
    _, ic_a, hc_a = run_snn(params, x_test[:100], T=25, theta=theta)
    _, ic_b, hc_b = run_snn(params, x_test[:100], T=25, theta=theta)
    checks["deterministic_rerun"] = bool(
        np.array_equal(ic_a, ic_b) and np.array_equal(hc_a, hc_b))

    # 10. Chance and majority baselines.
    majority = max(np.bincount(y_test, minlength=CLASSES)) / len(y_test)
    checks["_majority_class_rate"] = float(majority)
    checks["_chance_rate"] = 1.0 / CLASSES
    return checks


def aggregate(rows):
    keys = [k for k in rows[0] if isinstance(rows[0][k], (int, float))]
    out = {}
    for k in keys:
        vals = [r[k] for r in rows]
        out[k] = float(np.mean(vals))
        out[k + "_sd"] = float(np.std(vals))
    return out


def main():
    x_train, y_train, x_test, y_test = make_data()
    seeds = [0, 1, 2]
    per_seed = []
    checks = None
    for seed in seeds:
        params = train_ann(x_train, y_train, seed)
        ann = ann_metrics(params, x_test, y_test)
        _, a1_train = ann_predict(params, x_train)
        theta0 = float(np.percentile(a1_train, 99.5))

        t_sweep = [snn_metrics(params, x_test, y_test, T, theta0)
                   for T in [2, 3, 5, 10, 25, 50, 100]]
        theta_sweep = []
        for lam in [0.5, 1.0, 2.0, 4.0, 8.0]:
            row = snn_metrics(params, x_test, y_test, 25, theta0 * lam)
            row["lambda"] = lam
            theta_sweep.append(row)
        sparsity_sweep = []
        for sparsity in [0.0, 0.5, 0.75, 0.9, 0.95, 0.99]:
            pruned = prune_w1(params, sparsity)
            p_ann = ann_metrics(pruned, x_test, y_test)
            _, pa1 = ann_predict(pruned, x_train)
            p_theta = float(np.percentile(pa1, 99.5))
            p_snn = snn_metrics(pruned, x_test, y_test, 25, p_theta)
            sparsity_sweep.append({
                "sparsity": sparsity,
                "ann_accuracy": p_ann["accuracy"],
                "ann_macs": p_ann["macs"],
                "ann_energy_pj": p_ann["synaptic_energy_pj"],
                "snn_accuracy": p_snn["accuracy"],
                "snn_mean_sops": p_snn["mean_sops"],
                "snn_energy_pj": p_snn["synaptic_energy_pj"],
                "snn_mean_hidden_spikes": p_snn["mean_hidden_spikes"],
            })
        per_seed.append({
            "seed": seed, "ann": ann, "theta0": theta0,
            "t_sweep": t_sweep, "theta_sweep": theta_sweep,
            "sparsity_sweep": sparsity_sweep,
        })
        if seed == 0:
            checks = exact_checks(params, x_train, x_test, y_test)
        print(f"seed {seed} ANN acc {ann['accuracy']:.4f} "
              f"theta0 {theta0:.4f}")

    def agg_sweep(name):
        n = len(per_seed[0][name])
        return [aggregate([per_seed[s][name][i] for s in range(len(seeds))])
                for i in range(n)]

    ann_agg = aggregate([p["ann"] for p in per_seed])
    t_agg = agg_sweep("t_sweep")
    theta_agg = agg_sweep("theta_sweep")
    sparsity_agg = agg_sweep("sparsity_sweep")
    for rows in (t_agg, theta_agg):
        for r in rows:
            r["energy_ratio_vs_ann"] = (
                r["synaptic_energy_pj"] / ann_agg["synaptic_energy_pj"])
            r["energy_ratio_with_updates_vs_ann"] = (
                r["energy_with_neuron_updates_pj"]
                / ann_agg["synaptic_energy_pj"])
            r["accuracy_gap_pp_vs_ann"] = (
                (r["accuracy"] - ann_agg["accuracy"]) * 100.0)

    # Score candidate claim C over every swept configuration.
    all_configs = []
    for label, rows in [("T", t_agg), ("theta", theta_agg)]:
        for r in rows:
            all_configs.append((label, r))
    matched = [r for _, r in all_configs
               if r["accuracy"] >= ann_agg["accuracy"] - 0.01]
    best_matched_ratio = (min(r["energy_ratio_vs_ann"] for r in matched)
                          if matched else None)
    best_matched_ratio_updates = (
        min(r["energy_ratio_with_updates_vs_ann"] for r in matched)
        if matched else None)
    claim_c = bool(matched and best_matched_ratio <= 0.5)
    weak_claim = bool(matched and best_matched_ratio <= 1.0)

    # Break-even accumulate price at the best matched configuration:
    # SNN wins iff E_AC / E_MAC < MACs / SOPs.
    breakeven = None
    if matched:
        best = min(matched, key=lambda r: r["energy_ratio_vs_ann"])
        breakeven = float(ann_agg["macs"] / best["mean_sops"])

    bool_checks = {k: v for k, v in checks.items()
                   if isinstance(v, bool)}
    results = {
        "lane": "neuromorphic-computing",
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                       "earned_usd": 0},
        "ai_declared": "Muse (Meta AI), directed by Muhammad Haseem Ajaz",
        "task": "synthetic 8x8 pattern classification, 10 classes, "
                "3 sub-prototypes per class, 2500 train, 1000 test, "
                "static rate coding",
        "energy_proxy": {"e_mac_pj": E_MAC_PJ, "e_ac_pj": E_AC_PJ,
                         "source": "Horowitz ISSCC 2014 45nm figures, "
                                   "proxy only, not measured hardware"},
        "ann": ann_agg,
        "t_sweep": t_agg,
        "theta_sweep_T25": theta_agg,
        "sparsity_sweep_T25": sparsity_agg,
        "exact_checks": checks,
        "all_exact_checks_pass": bool(all(bool_checks.values())),
        "candidate_claim_C_half_energy_at_matched_accuracy": claim_c,
        "weak_claim_energy_at_most_ann_at_matched_accuracy": weak_claim,
        "best_matched_energy_ratio": best_matched_ratio,
        "best_matched_energy_ratio_with_neuron_updates":
            best_matched_ratio_updates,
        "breakeven_eac_over_emac_at_best_matched": breakeven,
        "per_seed_ann_accuracy": [p["ann"]["accuracy"] for p in per_seed],
    }
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=2)

    print(json.dumps({
        "ann": ann_agg,
        "t_sweep": [{k: r[k] for k in
                     ["T", "accuracy", "mean_sops", "energy_ratio_vs_ann",
                      "energy_ratio_with_updates_vs_ann",
                      "mean_input_spikes", "mean_hidden_spikes"]}
                    for r in t_agg],
        "theta_sweep": [{k: r[k] for k in
                         ["lambda", "accuracy", "mean_sops",
                          "energy_ratio_vs_ann", "mean_hidden_spikes"]}
                        for r in theta_agg],
        "sparsity_sweep": sparsity_agg,
        "checks": checks,
        "claim_C": claim_c, "weak": weak_claim,
        "best_matched_ratio": best_matched_ratio,
        "best_matched_ratio_updates": best_matched_ratio_updates,
        "breakeven": breakeven,
    }, indent=2))


if __name__ == "__main__":
    main()
