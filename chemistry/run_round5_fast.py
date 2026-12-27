"""Chemistry round 5 fast corrected run.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-27. Public data, prediction only.

Corrections to first round 5 attempt, recorded plainly:
1. In-sample residual effects are near zero because pairwise identity
   fits training additives. Effects are now cross-fitted: each
   training additive effect is its mean residual under a pairwise
   model trained without that additive.
2. Quantum descriptor blocks are now centred as well as scaled.
   Uncentred blocks gave published R2 0.1267, a measured failure.
3. GFN2-xTB features are cached to xtb_features_cache.json and ridge
   fits use a Gram cache, after the first run was killed at 44 min
   under shared CPU during leave-one-additive-out.

Inner alpha and weight selection uses cached cross-fitted effects.
Outer test additives are never used. Inner selection is slightly
optimistic because another additive effect was computed from a model
that included the inner held-out additive rows. Disclosed in report.
Criterion unchanged: beat 0.5624 published and median over 0.6459.
"""
import itertools
import json
import os
import time

import numpy as np

from run_real_benchmark import load_rows, onehot, pairwise
from run_round3_benchmark import component_smiles
from run_round5_benchmark import effect_ridge_predict, xtb_descriptors
from yield_benchmark import metrics

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "round5_benchmark_results.json")
CACHE = os.path.join(HERE, "xtb_features_cache.json")
PUBLISHED_HOLDOUT = {"2", "10", "12"}
SEED = 20261226


def save(results):
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)


class GramRidge:
    """Ridge alpha 10 with Gram cache for fast subset fits."""

    def __init__(self, X, y, alpha=10.0):
        self.X, self.y, self.alpha = X, y, alpha
        self.gram = X.T @ X
        self.xty = X.T @ y
        self.sum_y = y.sum()
        self.n = len(y)

    def predict(self, tr, te):
        # Complement trick when train is most rows.
        mask = np.ones(self.n, dtype=bool)
        mask[tr] = False
        out_idx = np.where(mask)[0]
        if len(out_idx) < len(tr):
            gram = self.gram - self.X[out_idx].T @ self.X[out_idx]
            xty = self.xty - self.X[out_idx].T @ self.y[out_idx]
            mu = (self.sum_y - self.y[out_idx].sum()) / len(tr)
        else:
            gram = self.X[tr].T @ self.X[tr]
            xty = self.X[tr].T @ self.y[tr]
            mu = self.y[tr].mean()
        # Centre y: X^T (y-mu) = xty - mu * X^T 1
        xt1 = self.X[tr].sum(axis=0)
        w = np.linalg.solve(gram + self.alpha * np.eye(self.X.shape[1]),
                            xty - mu * xt1)
        return np.clip(mu + self.X[te] @ w, 0.0, 100.0)


def main():
    t0 = time.time()
    rows = load_rows()
    y = np.array([float(r["yield"]) for r in rows])
    additives = np.array([r["additive_number"] for r in rows])
    keys = ["aryl_halide_number", "ligand", "base", "additive_number"]
    X_main, cats, offsets = onehot(rows, keys)
    X_pair = pairwise(X_main, cats, offsets, keys)
    smiles = component_smiles()
    if os.path.exists(CACHE):
        raw = json.load(open(CACHE))
        comp_feat = {(k.split("|")[0], k.split("|")[1]): np.array(v)
                     for k, v in raw.items()}
        print("xtb cache loaded", len(comp_feat), flush=True)
    else:
        comp_feat = xtb_descriptors(smiles)
        json.dump({f"{k[0]}|{k[1]}": [float(v) for v in vals]
                   for k, vals in comp_feat.items()},
                  open(CACHE, "w"), indent=1)
        print("xtb cache written", round(time.time() - t0), flush=True)

    def block(key):
        M = np.array([comp_feat[(key, str(r[key]))] for r in rows],
                     dtype=float)
        sd = M.std(axis=0)
        sd[sd == 0] = 1.0
        return (M - M.mean(axis=0)) / sd

    X_xtb_add = np.hstack([X_pair, block("additive_number")])
    X_xtb_all = np.hstack([X_pair] + [block(k) for k in keys])
    add_feat = {a: comp_feat[("additive_number", a)]
                for a in sorted(set(additives), key=int)}
    models_gram = {
        "pairwise_ridge_a10": GramRidge(X_pair, y),
        "pairwise_plus_xtb_additive": GramRidge(X_xtb_add, y),
        "pairwise_plus_xtb_all_components": GramRidge(X_xtb_all, y),
    }
    pair_gram = models_gram["pairwise_ridge_a10"]

    def crossfit(tr):
        """Base LOAO preds and cross-fitted effects inside tr."""
        train_adds = sorted(set(additives[tr]), key=int)
        base_pred = {}
        effects = {}
        for a in train_adds:
            te_a = tr[additives[tr] == a]
            tr_a = tr[additives[tr] != a]
            p = pair_gram.predict(tr_a, te_a)
            base_pred[a] = (te_a, p)
            n = len(te_a)
            effects[a] = float((y[te_a] - p).mean() * n / (n + 50.0))
        return train_adds, base_pred, effects

    def hurdle_effects(feat, effects, train_adds, test_adds, alpha,
                       pred_eff):
        inhib = {a: 1.0 if effects[a] < -8.0 else 0.0
                 for a in train_adds}
        p_inhib = effect_ridge_predict(feat, inhib, train_adds,
                                       test_adds, alpha)
        vals = [effects[a] for a in train_adds if effects[a] < -8.0]
        mean_inhib = float(np.mean(vals)) if vals else -8.0
        out = {}
        for a in test_adds:
            p = min(max(p_inhib[a], 0.0), 1.0)
            out[a] = p * mean_inhib + (1.0 - p) * pred_eff[a]
        return out

    def select_params(tr, base_pred, effects, train_adds, hurdle=False):
        best = None
        for alpha in (1.0, 10.0, 100.0, 1000.0):
            corr = {}
            for a in train_adds:
                others = [x for x in train_adds if x != a]
                pe = effect_ridge_predict(add_feat, effects, others,
                                          [a], alpha)
                if hurdle:
                    pe = hurdle_effects(add_feat, effects, others,
                                        [a], alpha, pe)
                corr[a] = pe[a]
            for weight in (0.25, 0.5, 0.75, 1.0):
                preds = np.full(len(tr), np.nan)
                pos = {idx: i for i, idx in enumerate(tr)}
                for a in train_adds:
                    te_a, p = base_pred[a]
                    vals = np.clip(p + weight * corr[a], 0, 100)
                    for idx, v in zip(te_a, vals):
                        preds[pos[idx]] = v
                r2 = metrics(y[tr], preds)["r2"]
                if best is None or r2 > best[2]:
                    best = (alpha, weight, r2)
        return best

    def run_models(tr, te):
        out, preds = {}, {}
        for name, gram in models_gram.items():
            preds[name] = gram.predict(tr, te)
        train_adds, base_pred, effects = crossfit(tr)
        test_adds = sorted(set(additives[te]), key=int)
        for label, hurdle in (("residual_effect_xtb", False),
                              ("residual_hurdle_xtb", True)):
            alpha, weight, inner_r2 = select_params(
                tr, base_pred, effects, train_adds, hurdle=hurdle)
            pred_eff = effect_ridge_predict(add_feat, effects,
                                            train_adds, test_adds,
                                            alpha)
            if hurdle:
                pred_eff = hurdle_effects(add_feat, effects, train_adds,
                                          test_adds, alpha, pred_eff)
            corr = np.array([pred_eff[a] for a in additives[te]])
            preds[label] = np.clip(
                preds["pairwise_ridge_a10"] + weight * corr, 0, 100)
            out[label + "_selected"] = {
                "alpha": alpha, "weight": weight,
                "inner_loao_r2_approx": inner_r2}
            out[label + "_predicted_effects"] = {
                a: round(v, 3) for a, v in pred_eff.items()}
        # Fixed strong-regularisation sensitivity, exploratory only.
        # Criterion is judged on the inner-selected models above.
        for label, hurdle in (("residual_fixed_a1000_w05", False),
                              ("hurdle_fixed_a1000_w05", True)):
            pred_eff = effect_ridge_predict(add_feat, effects,
                                            train_adds, test_adds,
                                            1000.0)
            if hurdle:
                pred_eff = hurdle_effects(add_feat, effects, train_adds,
                                          test_adds, 1000.0, pred_eff)
            corr = np.array([pred_eff[a] for a in additives[te]])
            preds[label] = np.clip(
                preds["pairwise_ridge_a10"] + 0.5 * corr, 0, 100)
            out[label + "_predicted_effects"] = {
                a: round(v, 3) for a, v in pred_eff.items()}
        out["crossfitted_train_effects"] = {
            a: round(v, 3) for a, v in effects.items()}
        preds["ensemble_pairwise_xtb_all"] = np.clip(
            0.5 * preds["pairwise_ridge_a10"]
            + 0.5 * preds["pairwise_plus_xtb_all_components"], 0, 100)
        for name, p in preds.items():
            out[name] = metrics(y[te], p)
        return out, preds

    results = {
        "data": "REAL Buchwald-Hartwig, 3,955 rows, round 2 rebuild",
        "quantum_note": "GFN2-xTB via tblite, semi-empirical, not DFT. "
                        "RDKit ETKDG/MMFF geometries, seed fixed. "
                        "Descriptor blocks centred and scaled.",
        "first_attempt_failures": {
            "in_sample_effects": "near zero, published residual R2 "
                                 "0.5449, predicted benzo[c] effect "
                                 "+0.934 wrong sign",
            "uncentred_xtb_blocks": "published R2 0.1267 all "
                                    "components, 0.1986 additive",
            "runtime": "killed at 44 min during LOAO, checkpoint kept",
        },
        "criterion_fixed_round3": "Beat pairwise R2 0.5624 on "
                                  "published split AND improve median "
                                  "sampled-combination R2 over 0.6459.",
        "published_model_r2": 0.576,
        "additive_xtb_features": {
            a: [round(float(v), 6) for v in add_feat[a]]
            for a in add_feat},
    }
    te = np.where(np.isin(additives, list(PUBLISHED_HOLDOUT)))[0]
    tr = np.where(~np.isin(additives, list(PUBLISHED_HOLDOUT)))[0]
    split, preds = run_models(tr, te)
    split["n_train"], split["n_test"] = int(len(tr)), int(len(te))
    for name in preds:
        split[name + "_per_additive"] = {
            a: metrics(y[te][additives[te] == a],
                       preds[name][additives[te] == a])
            for a in sorted(PUBLISHED_HOLDOUT, key=int)}
    results["leave_three_out_published_split"] = split
    save(results)
    print("published", json.dumps(
        {k: v for k, v in split.items()
         if isinstance(v, dict) and "r2" in v}, indent=1), flush=True)
    print("effects", split["residual_effect_xtb_predicted_effects"],
          split["crossfitted_train_effects"], flush=True)

    model_names = list(preds.keys())
    oof = {m: np.full(len(rows), np.nan) for m in model_names}
    for a in sorted(set(additives), key=int):
        te_a = np.where(additives == a)[0]
        tr_a = np.where(additives != a)[0]
        _, p = run_models(tr_a, te_a)
        for m in model_names:
            oof[m][te_a] = p[m]
        print("loao", a, round(time.time() - t0), flush=True)
    results["leave_one_additive_out_pooled"] = {
        m: metrics(y, oof[m]) for m in model_names}
    save(results)
    print("LOAO", json.dumps(
        results["leave_one_additive_out_pooled"], indent=1), flush=True)

    rng = np.random.default_rng(SEED)
    all_combos = list(itertools.combinations(
        sorted(set(additives), key=int), 3))
    chosen = [tuple(sorted(PUBLISHED_HOLDOUT, key=int))]
    chosen += [all_combos[i] for i in
               rng.choice(len(all_combos), size=199, replace=False)]
    combo_r2 = {m: [] for m in model_names}
    for i, combo in enumerate(chosen):
        te_c = np.where(np.isin(additives, list(combo)))[0]
        tr_c = np.where(~np.isin(additives, list(combo)))[0]
        _, p = run_models(tr_c, te_c)
        for m in model_names:
            combo_r2[m].append(metrics(y[te_c], p[m])["r2"])
        if i % 20 == 0:
            print("combo", i, round(time.time() - t0), flush=True)
            results["combos_progress"] = i
            save(results)
    dist = {}
    for name, vals in combo_r2.items():
        r2 = np.array(vals)
        dist[name] = {
            "n_combinations": int(len(r2)),
            "r2_mean": round(float(r2.mean()), 4),
            "r2_median": round(float(np.median(r2)), 4),
            "r2_p10": round(float(np.quantile(r2, 0.10)), 4),
            "r2_min": round(float(r2.min()), 4),
            "frac_r2_above_published_0.576":
                round(float((r2 > 0.576).mean()), 4),
        }
    base = np.array(combo_r2["pairwise_ridge_a10"])
    for name in combo_r2:
        if name == "pairwise_ridge_a10":
            continue
        diff = np.array(combo_r2[name]) - base
        dist[name + "_minus_pairwise"] = {
            "mean": round(float(diff.mean()), 4),
            "median": round(float(np.median(diff)), 4),
            "frac_improved": round(float((diff > 0).mean()), 4),
        }
    results["leave_three_out_sampled_combinations"] = dist
    results.pop("combos_progress", None)
    results["runtime_seconds"] = round(time.time() - t0)
    results["ai_declaration"] = (
        "Directed by Muhammad Haseem Ajaz. AI assistance from Muse "
        "(Meta AI) was used for literature search, code and computation. "
        "Errors are ours.")
    save(results)
    print("combos", json.dumps(dist, indent=1), flush=True)
    print("done", results["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
