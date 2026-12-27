"""Perovskite energy-above-hull: random split vs composition holdout.

Data: Perovskite_Stability_with_features.csv from
github.com/irfan786khan/Hybrid-RF-LSTM-Model (blob
51a2646e37e68b371d9192b9ca7f33bb89214837), itself sourced from a Kaggle
perovskite stability dataset. Licence of the underlying data is not
stated, so the CSV is not redistributed here. Place it at
perovskite.csv beside this script to rerun. All 1,929 rows are oxide
perovskites (X site = O), not halide solar-cell compositions.
"""
import csv, hashlib, io, json, math, os, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "perovskite.csv")
TARGET = "energy_above_hull (meV/atom)"
DROP = {"Material Composition", "A site #1", "A site #2", "A site #3",
        "B site #1", "B site #2", "B site #3", "X site", TARGET}


def load():
    raw = open(PATH, "rb").read()
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    feats = [k for k in rows[0] if k not in DROP]
    X = np.array([[float(r[k]) if r[k] not in ("", None) else np.nan
                   for k in feats] for r in rows])
    y = np.array([float(r[TARGET]) for r in rows])
    return rows, feats, X, y, hashlib.sha256(raw).hexdigest()


def ridge_fit(Xtr, ytr, lam=10.0):
    mu, sd = np.nanmean(Xtr, 0), np.nanstd(Xtr, 0)
    sd[sd == 0] = 1.0
    Z = np.nan_to_num((Xtr - mu) / sd)
    ym = ytr.mean()
    A = Z.T @ Z + lam * np.eye(Z.shape[1])
    w = np.linalg.solve(A, Z.T @ (ytr - ym))
    return mu, sd, ym, w


def ridge_pred(model, Xte):
    mu, sd, ym, w = model
    return ym + np.nan_to_num((Xte - mu) / sd) @ w


def metrics(y, p):
    e = p - y
    ss = 1 - float(e @ e) / float(((y - y.mean()) ** 2).sum())
    return {"mae": float(np.abs(e).mean()),
            "rmse": float(math.sqrt((e @ e) / len(y))), "r2": ss,
            "n": int(len(y))}


def run_split(X, y, train_idx, test_idx, log_target=False):
    yt = np.log1p(y) if log_target else y
    model = ridge_fit(X[train_idx], yt[train_idx])
    p = ridge_pred(model, X[test_idx])
    if log_target:
        p = np.expm1(p)
    return metrics(y[test_idx], p), metrics(
        y[test_idx], np.full(len(test_idx), y[train_idx].mean()))


def main():
    rows, feats, X, y, sha = load()
    out = {"rows": len(rows), "features": len(feats), "csv_sha256": sha,
           "target_mean": float(y.mean()), "target_median": float(np.median(y)),
           "zero_hull_fraction": float((y == 0).mean())}
    variants = {"all_features": X,
                "no_formation_energy": X[:, [i for i, f in enumerate(feats)
                                             if not f.startswith("formation_energy")]]}
    rng = random.Random(20261227)
    idx = list(range(len(rows))); rng.shuffle(idx)
    folds = [idx[i::5] for i in range(5)]
    for name, Xv in variants.items():
        for logt in (False, True):
            key = f"{name}_{'log' if logt else 'raw'}"
            # random 5-fold pooled
            preds, base = np.zeros(len(y)), np.zeros(len(y))
            for f in folds:
                te = np.array(f); tr = np.array([i for i in idx if i not in set(f)])
                yt = np.log1p(y) if logt else y
                p = ridge_pred(ridge_fit(Xv[tr], yt[tr]), Xv[te])
                preds[te] = np.expm1(p) if logt else p
                base[te] = y[tr].mean()
            out[key] = {"random_5fold": metrics(y, preds),
                        "random_5fold_mean_baseline": metrics(y, base)}
            for group_key in ("B site #1", "A site #1"):
                groups = {}
                for i, r in enumerate(rows):
                    groups.setdefault(r[group_key], []).append(i)
                per, pooled_p, pooled_y = {}, [], []
                for g, members in sorted(groups.items()):
                    if len(members) < 50:
                        continue
                    te = np.array(members)
                    tr = np.array([i for i in range(len(rows)) if i not in set(members)])
                    m, b = run_split(Xv, y, tr, te, logt)
                    per[g] = {"ridge": m, "mean_baseline": b}
                    yt = np.log1p(y) if logt else y
                    p = ridge_pred(ridge_fit(Xv[tr], yt[tr]), Xv[te])
                    pooled_p.extend(np.expm1(p) if logt else p)
                    pooled_y.extend(y[te])
                out[key][f"leave_one_{group_key}_out"] = {
                    "per_group": per,
                    "pooled": metrics(np.array(pooled_y), np.array(pooled_p))}
    json.dump(out, open(os.path.join(HERE, "results_round2.json"), "w"), indent=1)
    for k, v in out.items():
        if isinstance(v, dict) and "random_5fold" in v:
            print(k, "random R2", round(v["random_5fold"]["r2"], 4),
                  "MAE", round(v["random_5fold"]["mae"], 2),
                  "| B-out R2", round(v["leave_one_B site #1_out"]["pooled"]["r2"], 4),
                  "MAE", round(v["leave_one_B site #1_out"]["pooled"]["mae"], 2),
                  "| A-out R2", round(v["leave_one_A site #1_out"]["pooled"]["r2"], 4),
                  "MAE", round(v["leave_one_A site #1_out"]["pooled"]["mae"], 2))


if __name__ == "__main__":
    main()
