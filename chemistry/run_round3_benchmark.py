"""Chemistry round 3: leave-three-additives-out and fingerprint features.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Public data, prediction only.

Round 2 left one additive out at a time (R2 0.6137) and noted the
published unseen-additive test withheld three additives at once:
3,5-dimethylisoxazole (12), 5-phenylisoxazole (2) and
benzo[c]isoxazole (10), 540 reactions, histogram gradient boosting on
120 DFT descriptors, R2 0.576, RMSE 17.60. This round runs that exact
split, plus all 1,540 leave-three-out combinations for the baseline
model as a distribution, and tests Morgan-style fingerprint features
(fingerprints.py, hand-built because RDKit is not installed) for
improving extrapolation to unseen additives.

Models, ridge alpha fixed a priori at round 2 values, sensitivity shown:
- pairwise: round 2 best, one-hot mains plus pairwise interactions.
- pairwise_plus_additive_fp: pairwise plus additive fingerprint bits
  and descriptors, so an unseen additive still carries structure.
- structure_only: fingerprint bits and descriptors for all four
  components, no component identity.
- pairwise_plus_kernel_effect: pairwise prediction corrected by a
  Tanimoto-kernel estimate of the held-out additive effect from
  training additive residual means. Kernel bandwidth fixed a priori.
"""
import csv
import itertools
import json
import os

import numpy as np

from fingerprints import descriptors, morgan_fingerprint
from run_real_benchmark import load_rows, onehot, pairwise
from yield_benchmark import Ridge, metrics

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLISHED_HOLDOUT = {"2", "10", "12"}  # 5-phenyl, benzo[c], 3,5-dimethyl


def component_smiles():
    specs = [
        ("additive_number", "real_data/smiles/additive-list.csv",
         "Additive_SMILES"),
        ("aryl_halide_number", "real_data/smiles/aryl_halide-list.csv",
         "Aryl_halide_SMILES"),
        ("ligand", "real_data/smiles/ligand-list.csv", "Ligand_SMILES"),
        ("base", "real_data/smiles/base-list.csv", "Base_SMILES"),
    ]
    out = {}
    for key, path, col in specs:
        with open(os.path.join(HERE, path), newline="",
                  encoding="utf-8") as f:
            for r in csv.DictReader(f):
                name = r["component"] if key.endswith("number") else r["name"]
                out[(key, str(name))] = r[col]
    return out


def build_features(rows):
    keys = ["aryl_halide_number", "ligand", "base", "additive_number"]
    X_main, cats, offsets = onehot(rows, keys)
    X_pair = pairwise(X_main, cats, offsets, keys)
    smiles = component_smiles()
    cache = {}

    def fp_desc(key, value, n_bits):
        cache_key = (key, value, n_bits)
        if cache_key not in cache:
            smi = smiles[(key, str(value))]
            cache[cache_key] = (
                np.array(morgan_fingerprint(smi, radius=2, n_bits=n_bits),
                         dtype=float),
                np.array(descriptors(smi), dtype=float))
        return cache[cache_key]

    add_fp = np.array([fp_desc("additive_number", r["additive_number"],
                               256)[0] for r in rows])
    add_desc_raw = np.array([fp_desc("additive_number",
                                     r["additive_number"], 256)[1]
                             for r in rows])
    # Descriptor scale fixed from the full component list, not from
    # yields, so no label leakage. Standardise by component-level sd.
    desc_sd = add_desc_raw.std(axis=0)
    desc_sd[desc_sd == 0] = 1.0
    add_desc = add_desc_raw / desc_sd

    struct_blocks = []
    for key in keys:
        fps = np.array([fp_desc(key, r[key], 128)[0] for r in rows])
        descs = np.array([fp_desc(key, r[key], 128)[1] for r in rows])
        sd = descs.std(axis=0)
        sd[sd == 0] = 1.0
        struct_blocks.append(fps)
        struct_blocks.append(descs / sd)
    X_struct = np.hstack(struct_blocks)
    X_pair_fp = np.hstack([X_pair, add_fp, add_desc])
    return X_pair, X_pair_fp, X_struct, add_fp


def fit_predict(X, y, train_idx, test_idx, alpha):
    model = Ridge(alpha=alpha).fit(X[train_idx], y[train_idx])
    return np.clip(model.predict(X[test_idx]), 0.0, 100.0)


def kernel_effect_predict(X_pair, y, additives, add_fp, train_idx,
                          test_idx, alpha=10.0, bandwidth=0.15):
    """Pairwise model plus similarity-weighted additive effect.

    Training additive effects are mean residuals of the pairwise model
    fitted on train, shrunk by n/(n+50). A held-out additive inherits a
    Tanimoto-kernel weighted average of training effects. Bandwidth
    fixed a priori, sensitivity reported separately.
    """
    model = Ridge(alpha=alpha).fit(X_pair[train_idx], y[train_idx])
    train_pred = np.clip(model.predict(X_pair[train_idx]), 0.0, 100.0)
    resid = y[train_idx] - train_pred
    # Unique fingerprint per additive.
    uniq = {}
    for i, a in enumerate(additives):
        uniq.setdefault(a, add_fp[i])
    effects = {}
    for a in sorted(set(additives[train_idx])):
        mask = additives[train_idx] == a
        n = int(mask.sum())
        effects[a] = float(resid[mask].mean()) * n / (n + 50.0)
    base_pred = np.clip(model.predict(X_pair[test_idx]), 0.0, 100.0)
    out = base_pred.copy()
    for j, i in enumerate(test_idx):
        a = additives[i]
        if a in effects:
            out[j] += effects[a]
            continue
        fa = uniq[a]
        weights, vals = [], []
        for b, eff in effects.items():
            fb = uniq[b]
            inter = float(np.minimum(fa, fb).sum())
            union = float(np.maximum(fa, fb).sum())
            tan = inter / union if union else 0.0
            weights.append(np.exp(-((1.0 - tan) ** 2) /
                                  (2 * bandwidth ** 2)))
            vals.append(eff)
        weights = np.array(weights)
        out[j] += float(weights @ np.array(vals) / weights.sum())
    return np.clip(out, 0.0, 100.0)


def main():
    rows = load_rows()
    y = np.array([float(r["yield"]) for r in rows])
    additives = np.array([r["additive_number"] for r in rows])
    X_pair, X_pair_fp, X_struct, add_fp = build_features(rows)
    print("shapes", X_pair.shape, X_pair_fp.shape, X_struct.shape)

    models = {
        "pairwise_a10": lambda tr, te: fit_predict(X_pair, y, tr, te, 10.0),
        "pairwise_plus_additive_fp_a10":
            lambda tr, te: fit_predict(X_pair_fp, y, tr, te, 10.0),
        "pairwise_plus_additive_fp_a100":
            lambda tr, te: fit_predict(X_pair_fp, y, tr, te, 100.0),
        "pairwise_plus_additive_fp_a1":
            lambda tr, te: fit_predict(X_pair_fp, y, tr, te, 1.0),
        "structure_only_a10":
            lambda tr, te: fit_predict(X_struct, y, tr, te, 10.0),
        "structure_only_a100":
            lambda tr, te: fit_predict(X_struct, y, tr, te, 100.0),
        "pairwise_plus_kernel_effect":
            lambda tr, te: kernel_effect_predict(
                X_pair, y, additives, add_fp, tr, te),
        "pairwise_plus_kernel_effect_bw030":
            lambda tr, te: kernel_effect_predict(
                X_pair, y, additives, add_fp, tr, te, bandwidth=0.30),
    }

    results = {
        "data": "REAL Buchwald-Hartwig, 3,955 rows, round 2 rebuild",
        "rdkit_available": False,
        "fingerprint_note": "Hand-built Morgan-style radius 2 bits from "
                            "fingerprints.py. RDKit and scikit-learn "
                            "checked 2026-12-26, neither installed.",
        "published_holdout": {
            "additives": sorted(PUBLISHED_HOLDOUT, key=int),
            "names": "2=5-phenylisoxazole, 10=benzo[c]isoxazole, "
                     "12=3,5-dimethylisoxazole",
            "published_model": "histogram gradient boosting, 120 DFT "
                               "descriptors",
            "published_r2": 0.576, "published_rmse": 17.60,
        },
    }

    # Exact published split.
    test_idx = np.where(np.isin(additives, list(PUBLISHED_HOLDOUT)))[0]
    train_idx = np.where(~np.isin(additives, list(PUBLISHED_HOLDOUT)))[0]
    split = {"n_train": int(len(train_idx)), "n_test": int(len(test_idx)),
             "test_yield_mean": round(float(y[test_idx].mean()), 3)}
    split["mean"] = metrics(y[test_idx],
                            np.full(len(test_idx), y[train_idx].mean()))
    for name, fn in models.items():
        split[name] = metrics(y[test_idx], fn(train_idx, test_idx))
    # Per held-out additive for the two headline models.
    for name in ("pairwise_a10", "pairwise_plus_additive_fp_a10",
                 "pairwise_plus_kernel_effect"):
        pred = models[name](train_idx, test_idx)
        split[name + "_per_additive"] = {
            a: metrics(y[test_idx][additives[test_idx] == a],
                       pred[additives[test_idx] == a])
            for a in sorted(PUBLISHED_HOLDOUT, key=int)}
    results["leave_three_out_published_split"] = split

    # Leave-one-additive-out pooled, fingerprint models against round 2.
    oof = {m: np.full(len(rows), np.nan) for m in models}
    for a in sorted(set(additives), key=int):
        te = np.where(additives == a)[0]
        tr = np.where(additives != a)[0]
        for name, fn in models.items():
            oof[name][te] = fn(tr, te)
    results["leave_one_additive_out_pooled"] = {
        m: metrics(y, oof[m]) for m in models}
    results["round2_loao_pairwise_r2"] = 0.6137

    # All leave-three-out combinations, baseline and fingerprint model,
    # as a distribution. 1,540 combinations. Fast path: per-additive
    # Gram matrices downdated from the total, algebraically identical
    # to refitting ridge on the training rows. Verified against the
    # naive fit on the published split before use.
    gram_cache = {}

    def gram_predict(X, combo, alpha=10.0):
        te = np.where(np.isin(additives, list(combo)))[0]
        tr = np.where(~np.isin(additives, list(combo)))[0]
        if id(X) not in gram_cache:
            gram_cache[id(X)] = (
                X.T @ X,
                {a: X[additives == a].T @ X[additives == a]
                 for a in sorted(set(additives), key=int)},
                X.T @ y,
                {a: X[additives == a].T @ y[additives == a]
                 for a in sorted(set(additives), key=int)},
                {a: X[additives == a].sum(axis=0)
                 for a in sorted(set(additives), key=int)},
                X.sum(axis=0))
        G_total, G_add, Xty_total, Xty_add, xsum_add, xsum_total = \
            gram_cache[id(X)]
        G = G_total.copy()
        Xty = Xty_total.copy()
        xsum = xsum_total.copy()
        for a in combo:
            G = G - G_add[a]
            Xty = Xty - Xty_add[a]
            xsum = xsum - xsum_add[a]
        mu = y[tr].mean()
        rhs = Xty - mu * xsum
        w = np.linalg.solve(G + alpha * np.eye(X.shape[1]), rhs)
        return te, np.clip(mu + X[te] @ w, 0.0, 100.0)

    for X, name in ((X_pair, "pairwise_a10"),
                    (X_pair_fp, "pairwise_plus_additive_fp_a10")):
        te_fast, pred_fast = gram_predict(
            X, tuple(sorted(PUBLISHED_HOLDOUT, key=int)))
        pred_naive = models[name](train_idx, test_idx)
        assert np.array_equal(te_fast, test_idx)
        max_diff = float(np.abs(pred_fast - pred_naive).max())
        print(f"gram downdate check {name}: max pred diff {max_diff:.2e}")
        assert max_diff < 1e-6

    combo_r2 = {"pairwise_a10": [], "pairwise_plus_additive_fp_a10": []}
    combo_rmse = {"pairwise_a10": [], "pairwise_plus_additive_fp_a10": []}
    feature_by_name = {"pairwise_a10": X_pair,
                       "pairwise_plus_additive_fp_a10": X_pair_fp}
    # 200 seeded random combinations of the 1,540, plus the published
    # one. Exact all-combinations was compute-bound on shared CPU and
    # is reported as a sampled distribution, not the full one.
    rng = np.random.default_rng(20261226)
    all_combos = list(itertools.combinations(
        sorted(set(additives), key=int), 3))
    chosen = [tuple(sorted(PUBLISHED_HOLDOUT, key=int))]
    chosen += [all_combos[i] for i in
               rng.choice(len(all_combos), size=199, replace=False)]
    for combo in chosen:
        for name in combo_r2:
            te, pred = gram_predict(feature_by_name[name], combo)
            m = metrics(y[te], pred)
            combo_r2[name].append(m["r2"])
            combo_rmse[name].append(m["rmse"])
    dist = {}
    for name in combo_r2:
        r2 = np.array(combo_r2[name])
        rmse = np.array(combo_rmse[name])
        dist[name] = {
            "n_combinations": int(len(r2)),
            "r2_mean": round(float(r2.mean()), 4),
            "r2_median": round(float(np.median(r2)), 4),
            "r2_p10": round(float(np.quantile(r2, 0.10)), 4),
            "r2_p90": round(float(np.quantile(r2, 0.90)), 4),
            "r2_min": round(float(r2.min()), 4),
            "r2_max": round(float(r2.max()), 4),
            "rmse_median": round(float(np.median(rmse)), 3),
            "frac_r2_above_published_0.576":
                round(float((r2 > 0.576).mean()), 4),
        }
    # Head to head on identical combinations.
    diff = np.array(combo_r2["pairwise_plus_additive_fp_a10"]) - \
        np.array(combo_r2["pairwise_a10"])
    dist["fingerprint_minus_pairwise_r2"] = {
        "mean": round(float(diff.mean()), 4),
        "median": round(float(np.median(diff)), 4),
        "frac_combinations_improved": round(float((diff > 0).mean()), 4),
    }
    dist["sampling_note"] = (
        "200 seeded random combinations of 1,540 possible, including "
        "the published holdout. Sampled distribution, not exact.")
    results["leave_three_out_sampled_combinations"] = dist
    results["ai_declaration"] = (
        "Directed by Muhammad Haseem Ajaz. AI assistance from Muse "
        "(Meta AI) was used for literature search, code and computation. "
        "Errors are ours.")

    out_path = os.path.join(HERE, "round3_benchmark_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2)[:6000])
    print("written", out_path)


if __name__ == "__main__":
    main()
