"""Reaction yield benchmark harness, Great Mysteries Lab chemistry lane.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Public data, prediction and screening
only. No synthesis instructions are produced by this code.

Input CSV columns: reactants, reagents, product, yield
Optional column: group (scaffold, additive family, reaction class, or any
label that must not leak between train and test). If group is absent, a
crude product-prefix group is derived and flagged in the output.

Features are hashed character n-grams of reactants plus reagents only.
The product string is not used as a feature, to avoid trivial leakage.
Models: train mean, ridge regression, and a bagged decision-tree forest
implemented in NumPy, because scikit-learn and RDKit are not installed
in this environment. When RDKit is available, swap hashed features for
Morgan fingerprints plus descriptors and keep the same splits and metrics.

Splits: random row split (interpolation) and leave-one-group-out
(extrapolation to unseen groups). Exact duplicate reactions are removed
before splitting. Metrics: MAE, RMSE, R2, and a bootstrap 95 percent
confidence interval for MAE on each test set.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import random
import re
import sys

import numpy as np

SEED = 20261226


def load_csv(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"reactants", "reagents", "product", "yield"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing columns: {sorted(missing)}")
        for r in reader:
            try:
                y = float(r["yield"])
            except (TypeError, ValueError):
                continue
            rows.append({
                "reactants": (r["reactants"] or "").strip(),
                "reagents": (r["reagents"] or "").strip(),
                "product": (r["product"] or "").strip(),
                "yield": y,
                "group": (r.get("group") or "").strip(),
            })
    # Remove exact duplicate reactions before any split. Duplicates across
    # train and test are the most common silent leakage in yield benchmarks.
    seen = set()
    unique = []
    for r in rows:
        key = (r["reactants"], r["reagents"], r["product"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(r)
    derived_group = False
    for r in unique:
        if not r["group"]:
            derived_group = True
            token = re.sub(r"[^A-Za-z0-9]", "", r["product"])[:6] or "unknown"
            r["group"] = "product_prefix_" + token
    return unique, derived_group, len(rows) - len(unique)


def hashed_features(rows, dim=256):
    X = np.zeros((len(rows), dim), dtype=np.float64)
    for i, r in enumerate(rows):
        text = (r["reactants"] + " | " + r["reagents"]).lower()
        grams = []
        for n in (3, 4, 5):
            grams.extend(text[j:j + n] for j in range(len(text) - n + 1))
        grams.extend(re.findall(r"[a-z0-9]+", text))
        for g in grams:
            h = int(hashlib.md5(g.encode()).hexdigest()[:8], 16)
            X[i, h % dim] += 1.0
        norm = np.linalg.norm(X[i])
        if norm > 0:
            X[i] /= norm
    return X


class Ridge:
    def __init__(self, alpha=10.0):
        self.alpha = alpha

    def fit(self, X, y):
        self.mu = y.mean()
        A = X.T @ X + self.alpha * np.eye(X.shape[1])
        self.w = np.linalg.solve(A, X.T @ (y - self.mu))
        return self

    def predict(self, X):
        return self.mu + X @ self.w


class Tree:
    """Small CART regressor, depth limited, random feature subsets."""

    def __init__(self, rng, max_depth=7, min_leaf=8, n_features=32):
        self.rng = rng
        self.max_depth = max_depth
        self.min_leaf = min_leaf
        self.n_features = n_features

    def fit(self, X, y):
        self.root = self._split(X, y, 0)
        return self

    def _split(self, X, y, depth):
        node = {"value": float(y.mean())}
        if depth >= self.max_depth or len(y) < 2 * self.min_leaf or y.std() < 1e-9:
            return node
        feats = self.rng.choice(X.shape[1], size=min(self.n_features, X.shape[1]),
                                 replace=False)
        best = None
        total_sse = float(((y - y.mean()) ** 2).sum())
        y_sum = float(y.sum())
        y_sq = float((y * y).sum())
        for j in feats:
            col = X[:, j]
            thresholds = np.quantile(col, [0.33, 0.67])
            for t in np.unique(thresholds):
                left = col <= t
                nl = int(left.sum())
                nr = len(y) - nl
                if nl < self.min_leaf or nr < self.min_leaf:
                    continue
                sl = float(y[left].sum())
                sql = float((y[left] * y[left]).sum())
                sr = y_sum - sl
                sqr = y_sq - sql
                sse = (sql - sl * sl / nl) + (sqr - sr * sr / nr)
                if best is None or sse < best[0]:
                    best = (sse, int(j), float(t), left)
        if best is None or best[0] >= total_sse - 1e-9:
            return node
        _, j, t, left = best
        node.update({"feature": j, "threshold": t,
                     "left": self._split(X[left], y[left], depth + 1),
                     "right": self._split(X[~left], y[~left], depth + 1)})
        return node

    def _predict_one(self, x, node):
        while "feature" in node:
            node = node["left"] if x[node["feature"]] <= node["threshold"] else node["right"]
        return node["value"]

    def predict(self, X):
        return np.array([self._predict_one(x, self.root) for x in X])


class BaggedForest:
    def __init__(self, n_trees=25, seed=SEED):
        self.n_trees = n_trees
        self.seed = seed

    def fit(self, X, y):
        rng = np.random.default_rng(self.seed)
        self.trees = []
        n = len(y)
        for _ in range(self.n_trees):
            idx = rng.integers(0, n, size=n)
            tree = Tree(rng).fit(X[idx], y[idx])
            self.trees.append(tree)
        return self

    def predict(self, X):
        return np.mean([t.predict(X) for t in self.trees], axis=0)


def metrics(y_true, y_pred, seed=SEED):
    err = np.abs(y_true - y_pred)
    mae = float(err.mean())
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - y_true.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    rng = np.random.default_rng(seed)
    boots = [err[rng.integers(0, len(err), size=len(err))].mean()
             for _ in range(1000)]
    lo, hi = np.quantile(boots, [0.025, 0.975])
    return {"n_test": int(len(y_true)), "mae": round(mae, 3),
            "mae_ci95": [round(float(lo), 3), round(float(hi), 3)],
            "rmse": round(rmse, 3), "r2": round(float(r2), 4)}


def evaluate_split(name, train_idx, test_idx, X, y):
    results = {}
    mean_pred = np.full(len(test_idx), y[train_idx].mean())
    results["mean"] = metrics(y[test_idx], mean_pred)
    for model_name, model in [
        ("ridge", Ridge(alpha=10.0)),
        ("bagged_forest", BaggedForest()),
    ]:
        model.fit(X[train_idx], y[train_idx])
        pred = np.clip(model.predict(X[test_idx]), 0.0, 100.0)
        results[model_name] = metrics(y[test_idx], pred)
    return {"split": name, "n_train": int(len(train_idx)), "models": results}


def run_benchmark(rows):
    X = hashed_features(rows)
    y = np.array([r["yield"] for r in rows], dtype=np.float64)
    groups = np.array([r["group"] for r in rows])
    rng = np.random.default_rng(SEED)
    perm = rng.permutation(len(rows))
    cut = int(0.8 * len(rows))
    splits = [evaluate_split("random_80_20", perm[:cut], perm[cut:], X, y)]

    # Leave-one-group-out: every group is tested once, never trained on.
    logo_pred = {m: np.full(len(rows), np.nan)
                 for m in ("mean", "ridge", "bagged_forest")}
    for g in sorted(set(groups)):
        test_idx = np.where(groups == g)[0]
        train_idx = np.where(groups != g)[0]
        if len(train_idx) < 20 or len(test_idx) == 0:
            continue
        logo_pred["mean"][test_idx] = y[train_idx].mean()
        for model_name, model in [("ridge", Ridge(alpha=10.0)),
                                  ("bagged_forest", BaggedForest())]:
            model.fit(X[train_idx], y[train_idx])
            logo_pred[model_name][test_idx] = np.clip(
                model.predict(X[test_idx]), 0.0, 100.0)
    mask = ~np.isnan(logo_pred["mean"])
    splits.append({
        "split": "leave_one_group_out",
        "n_train": "all rows except held-out group, per fold",
        "models": {m: metrics(y[mask], logo_pred[m][mask]) for m in logo_pred},
    })
    return splits


def make_synthetic(path, n=1200):
    """Clearly labelled synthetic data. No chemistry is claimed from this.

    Yield is generated from hidden group, reactant-token and reagent-token
    effects plus an interaction and noise, so a model can learn something
    on random splits and must extrapolate on unseen groups.
    """
    rng = random.Random(SEED)
    scaffolds = [f"scaffold{chr(65 + i)}" for i in range(8)]
    scaffold_effect = {s: rng.uniform(-18, 18) for s in scaffolds}
    reactant_tokens = [f"aryl{i}" for i in range(20)]
    reagent_tokens = [f"ligand{i}" for i in range(10)] + \
                     [f"base{i}" for i in range(5)] + \
                     [f"additive{i}" for i in range(8)]
    token_effect = {t: rng.uniform(-12, 12)
                    for t in reactant_tokens + reagent_tokens}
    rows = []
    for i in range(n):
        s = rng.choice(scaffolds)
        a = rng.choice(reactant_tokens)
        lig, base, add = rng.choice(reagent_tokens[:10]), \
            rng.choice(reagent_tokens[10:15]), rng.choice(reagent_tokens[15:])
        interaction = 10.0 if (a in ("aryl3", "aryl7") and lig == "ligand2") else 0.0
        penalty = -25.0 if add == "additive5" else 0.0
        y = 55 + scaffold_effect[s] + token_effect[a] + token_effect[lig] \
            + token_effect[base] + token_effect[add] + interaction + penalty \
            + rng.gauss(0, 7)
        y = max(0.0, min(100.0, y))
        rows.append({
            "reactants": f"{s} {a}",
            "reagents": f"{lig} {base} {add}",
            "product": f"product_{s}_{a}",
            "yield": f"{y:.2f}",
            "group": s,
        })
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["reactants", "reagents", "product", "yield", "group"])
        writer.writeheader()
        writer.writerows(rows)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", help="reaction CSV to benchmark")
    ap.add_argument("--make-synthetic", metavar="PATH",
                    help="write labelled synthetic CSV, then benchmark it")
    ap.add_argument("--out", default="benchmark_results.json")
    args = ap.parse_args()

    synthetic = False
    csv_path = args.csv
    if args.make_synthetic:
        csv_path = make_synthetic(args.make_synthetic)
        synthetic = True
    if not csv_path:
        ap.error("give --csv or --make-synthetic")

    rows, derived_group, n_duplicates = load_csv(csv_path)
    if len(rows) < 50:
        raise SystemExit(f"only {len(rows)} usable rows, need at least 50")
    result = {
        "data": "SYNTHETIC, no chemistry result claimed" if synthetic else "user supplied CSV",
        "csv": os.path.basename(csv_path),
        "n_rows_used": len(rows),
        "n_exact_duplicates_removed": n_duplicates,
        "groups": sorted(set(r["group"] for r in rows)),
        "group_derived_from_product_prefix": derived_group,
        "yield_mean": round(float(np.mean([r["yield"] for r in rows])), 3),
        "yield_sd": round(float(np.std([r["yield"] for r in rows])), 3),
        "splits": run_benchmark(rows),
        "ai_declaration": "Directed by Muhammad Haseem Ajaz. AI assistance "
                          "from Muse (Meta AI) was used for literature search, "
                          "code and computation. Errors are ours.",
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
