"""Real Buchwald-Hartwig benchmark, Great Mysteries Lab chemistry round 2.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26.

Data: buchwald_hartwig_real.csv, rebuilt from doylelab/rxnpredict
primary plate files, see build_real_dataset.py and provenance JSON.
3,955 reactions, controls and additive 7 excluded, matching published.

Models, all honest baselines, no RDKit or scikit-learn available:
- mean: train mean.
- ridge_main: one-hot aryl halide, ligand, base, additive.
- ridge_pairwise: main effects plus all pairwise component interactions.
  In leave-one-additive-out the held-out additive has no learned effect,
  which is the point of the test.
- ridge_hashed_smiles: hashed character n-grams of component SMILES,
  the round 1 harness features, so unseen additives still get features
  from their structure text.
- forest_onehot: bagged CART trees on one-hot main effects.

Splits: random 80/20 fixed seed, 5-fold random CV, and
leave-one-additive-out over all 22 additives, pooled.
"""
import csv
import itertools
import json
import os

import numpy as np

from yield_benchmark import Ridge, hashed_features, metrics

SEED = 20261226
HERE = os.path.dirname(os.path.abspath(__file__))


def load_rows():
    with open(os.path.join(HERE, "buchwald_hartwig_real.csv"),
              newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def onehot(rows, keys):
    cats = {k: sorted(set(r[k] for r in rows)) for k in keys}
    index = {k: {c: i for i, c in enumerate(cats[k])} for k in keys}
    offsets, total = {}, 0
    for k in keys:
        offsets[k] = total
        total += len(cats[k])
    X = np.zeros((len(rows), total))
    for i, r in enumerate(rows):
        for k in keys:
            X[i, offsets[k] + index[k][r[k]]] = 1.0
    return X, cats, offsets


def pairwise(X, cats, offsets, keys):
    blocks = [X]
    for a, b in itertools.combinations(keys, 2):
        Xa = X[:, offsets[a]:offsets[a] + len(cats[a])]
        Xb = X[:, offsets[b]:offsets[b] + len(cats[b])]
        blocks.append((Xa[:, :, None] * Xb[:, None, :]).reshape(len(X), -1))
    return np.hstack(blocks)


class FastForest:
    """Bagged CART on binary features, splits at 0.5 only."""

    def __init__(self, n_trees=60, max_depth=10, min_leaf=5, seed=SEED):
        self.n_trees, self.max_depth, self.min_leaf, self.seed = \
            n_trees, max_depth, min_leaf, seed

    def fit(self, X, y):
        rng = np.random.default_rng(self.seed)
        self.trees = []
        for _ in range(self.n_trees):
            idx = rng.integers(0, len(y), size=len(y))
            self.trees.append(self._split(X, y, idx, 0, rng))
        return self

    def _split(self, X, y, idx, depth, rng):
        node = {"value": float(y[idx].mean())}
        if depth >= self.max_depth or len(idx) < 2 * self.min_leaf:
            return node
        Xsub, ysub = X[idx], y[idx]
        if ysub.std() < 1e-9:
            return node
        feats = rng.choice(X.shape[1], size=min(16, X.shape[1]), replace=False)
        counts = Xsub[:, feats].sum(axis=0)
        sums = Xsub[:, feats].T @ ysub
        total_n, total_s = len(idx), ysub.sum()
        best = None
        for j, f in enumerate(feats):
            nl = counts[j]
            nr = total_n - nl
            if nl < self.min_leaf or nr < self.min_leaf:
                continue
            sl, sr = sums[j], total_s - sums[j]
            # SSE reduction proxy: maximise between-group sum of squares.
            gain = sl * sl / nl + sr * sr / nr
            if best is None or gain > best[0]:
                best = (gain, int(f))
        if best is None:
            return node
        f = best[1]
        left = idx[X[idx, f] > 0.5]
        right = idx[X[idx, f] <= 0.5]
        if len(left) < self.min_leaf or len(right) < self.min_leaf:
            return node
        node.update({"feature": f,
                     "left": self._split(X, y, left, depth + 1, rng),
                     "right": self._split(X, y, right, depth + 1, rng)})
        return node

    def predict(self, X):
        preds = np.zeros(len(X))
        for tree in self.trees:
            for i in range(len(X)):
                node = tree
                while "feature" in node:
                    node = node["left"] if X[i, node["feature"]] > 0.5 \
                        else node["right"]
                preds[i] += node["value"]
        return preds / len(self.trees)


def main():
    rows = load_rows()
    y = np.array([float(r["yield"]) for r in rows])
    keys = ["aryl_halide_number", "ligand", "base", "additive_number"]
    X_main, cats, offsets = onehot(rows, keys)
    X_pair = pairwise(X_main, cats, offsets, keys)
    harness_rows = [{"reactants": r["reactants"], "reagents": r["reagents"]}
                    for r in rows]
    X_hash = hashed_features(harness_rows, dim=512)

    feature_sets = {
        "ridge_main": (X_main, lambda: Ridge(alpha=1.0)),
        "ridge_pairwise": (X_pair, lambda: Ridge(alpha=10.0)),
        "ridge_hashed_smiles": (X_hash, lambda: Ridge(alpha=10.0)),
        "forest_onehot": (X_main, lambda: FastForest()),
    }

    def run_split(train_idx, test_idx):
        out = {"mean": metrics(y[test_idx],
                               np.full(len(test_idx), y[train_idx].mean()))}
        for name, (X, make) in feature_sets.items():
            model = make().fit(X[train_idx], y[train_idx])
            pred = np.clip(model.predict(X[test_idx]), 0.0, 100.0)
            out[name] = metrics(y[test_idx], pred)
        return out

    rng = np.random.default_rng(SEED)
    perm = rng.permutation(len(rows))
    cut = int(0.8 * len(rows))
    results = {
        "data": "REAL Buchwald-Hartwig, rebuilt from doylelab/rxnpredict "
                "primary plate files, MIT licence",
        "n_rows": len(rows),
        "yield_mean": round(float(y.mean()), 3),
        "yield_sd": round(float(y.std()), 3),
        "yield_at_0": int((y == 0).sum()),
        "yield_at_100": int((y == 100).sum()),
        "random_80_20": run_split(perm[:cut], perm[cut:]),
    }

    # 5-fold random CV, pooled out-of-fold predictions for ridge models
    # and mean; forest included with fewer trees for time.
    folds = np.array_split(perm, 5)
    oof = {m: np.full(len(rows), np.nan)
           for m in ["mean"] + list(feature_sets)}
    for fold in folds:
        train_idx = np.setdiff1d(perm, fold)
        oof["mean"][fold] = y[train_idx].mean()
        for name, (X, make) in feature_sets.items():
            model = make().fit(X[train_idx], y[train_idx])
            oof[name][fold] = np.clip(model.predict(X[fold]), 0.0, 100.0)
    results["random_5fold_pooled"] = {m: metrics(y, oof[m]) for m in oof}

    # Leave-one-additive-out, pooled. This is the extrapolation test.
    additives = np.array([r["additive_number"] for r in rows])
    oof = {m: np.full(len(rows), np.nan)
           for m in ["mean"] + list(feature_sets)}
    per_additive = {}
    for add in sorted(set(additives), key=int):
        test_idx = np.where(additives == add)[0]
        train_idx = np.where(additives != add)[0]
        oof["mean"][test_idx] = y[train_idx].mean()
        for name, (X, make) in feature_sets.items():
            model = make().fit(X[train_idx], y[train_idx])
            oof[name][test_idx] = np.clip(model.predict(X[test_idx]), 0.0, 100.0)
        per_additive[add] = {
            "n": int(len(test_idx)),
            "yield_mean": round(float(y[test_idx].mean()), 2),
            "ridge_pairwise": metrics(y[test_idx], oof["ridge_pairwise"][test_idx]),
            "ridge_hashed_smiles": metrics(y[test_idx],
                                           oof["ridge_hashed_smiles"][test_idx]),
        }
    results["leave_one_additive_out_pooled"] = {
        m: metrics(y, oof[m]) for m in oof}
    results["leave_one_additive_out_per_additive"] = per_additive
    results["published_comparison"] = {
        "source": "2026 reconstruction cited in round 1 report, histogram "
                  "gradient boosting with DFT descriptors",
        "random_r2": 0.953, "random_rmse": 6.07,
        "unseen_additives_r2": 0.576, "unseen_additives_rmse": 17.60,
        "note": "Published unseen test withheld three additives at once "
                "and used 120 DFT descriptors. Our LOAO withholds one "
                "additive at a time and uses no DFT descriptors, so the "
                "numbers are not directly comparable.",
    }
    results["ai_declaration"] = (
        "Directed by Muhammad Haseem Ajaz. AI assistance from Muse "
        "(Meta AI) was used for literature search, code and computation. "
        "Errors are ours.")

    out_path = os.path.join(HERE, "real_benchmark_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    for split in ("random_80_20", "random_5fold_pooled",
                  "leave_one_additive_out_pooled"):
        print(split)
        for model, m in results[split].items():
            print(f"  {model:22s} MAE {m['mae']:7.3f}  RMSE {m['rmse']:7.3f}  "
                  f"R2 {m['r2']:.4f}  n {m['n_test']}")
    print("written", out_path)


if __name__ == "__main__":
    main()
