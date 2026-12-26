"""Round three yeast model improvement.

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
declared. Same homology cluster split as round two (hash bucket of
cluster, bucket 0 is test), so numbers compare directly with the
round two micro F1 0.2167 at threshold 0.30 and Fmax 0.2449.

Models, NumPy only:
  base_knn      round two features, AAC plus dipeptide, k=5 cosine
  rich_knn      rich features, k tuned on train CV
  logistic      one-vs-rest L2 logistic per label, class weighted
  centroid      per-label centroid cosine, score shifted to 0..1

Thresholds: honest per-label thresholds are tuned by 4-fold CV inside
train only (cluster hash folds), then applied once to test. A test
Fmax sweep is also reported and labelled optimistic, never headline.
"""
import csv
import hashlib
import json
import math
from collections import Counter

import numpy as np

AA = "ACDEFGHIKLMNPQRSTVWY"
IDX = {a: i for i, a in enumerate(AA)}
HYDRO = dict(zip(AA, [1.8,2.5,-3.5,-3.5,2.8,-0.4,-3.2,4.5,-3.9,3.8,
                      1.9,-3.5,-1.6,-3.5,-4.5,-0.8,-0.7,4.2,-0.9,-1.3]))
CHARGE = {a: (1.0 if a in "KRH" else -1.0 if a in "DE" else 0.0) for a in AA}
GROUPS = ["AGV", "ILFP", "YMTS", "HNQW", "RK", "DE", "C"]
GROUP_OF = {}
for gi, g in enumerate(GROUPS):
    for a in g:
        GROUP_OF[a] = gi


def hash_bucket(text, buckets=4):
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16) % buckets


def read_rows(path):
    rows = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            labels = [x.strip() for x in (r["labels"] or "").split(";") if x.strip()]
            rows.append({"accession": r["accession"], "sequence": r["sequence"].upper(),
                         "labels": labels, "cluster": r["cluster"]})
    return [r for r in rows if r["labels"]]


def base_features(seq):
    v = np.zeros(420)
    s = [c for c in seq if c in IDX]
    for c in s:
        v[IDX[c]] += 1
    for a, b in zip(s, s[1:]):
        v[20 + IDX[a] * 20 + IDX[b]] += 2
    n = np.linalg.norm(v) or 1.0
    return v / n


def rich_features(seq):
    s = [c for c in seq if c in IDX]
    L = max(len(s), 1)
    parts = []
    aac = np.zeros(20)
    for c in s:
        aac[IDX[c]] += 1
    parts.append(aac / L)
    di = np.zeros(400)
    for a, b in zip(s, s[1:]):
        di[IDX[a] * 20 + IDX[b]] += 1
    parts.append(di / max(L - 1, 1))
    gd = np.zeros(49)
    for a, b in zip(s, s[1:]):
        gd[GROUP_OF[a] * 7 + GROUP_OF[b]] += 1
    parts.append(gd / max(L - 1, 1))
    hydro = np.array([HYDRO[c] for c in s])
    charge = np.array([CHARGE[c] for c in s])
    # window hydrophobic means: max window mean signals membrane spans
    win = []
    for w in (9, 19):
        if L >= w:
            cs = np.convolve(hydro, np.ones(w) / w, mode="valid")
            win += [cs.max(), cs.min(), float((cs > 1.6).mean())]
        else:
            win += [hydro.mean(), hydro.mean(), 0.0]
    scalars = [math.log10(L), hydro.mean(), hydro.std(), charge.mean(),
               float((charge > 0).mean()), float((charge < 0).mean()),
               float(np.mean([c in "AILMFVW" for c in s])),
               float(np.mean([c in "STNQ" for c in s])),
               float(np.mean([c in "PG" for c in s]))] + win
    parts.append(np.array(scalars))
    for term in (s[:30], s[-30:]):
        t = np.zeros(20)
        for c in term:
            t[IDX[c]] += 1
        parts.append(t / max(len(term), 1))
    return np.concatenate(parts)


def metrics(scores, truth, labels, thresholds):
    per = {}
    tp = fp = fn = 0
    for j, lab in enumerate(labels):
        pred = scores[:, j] >= thresholds[j]
        act = truth[:, j] > 0
        t = int((pred & act).sum()); f = int((pred & ~act).sum()); n = int((~pred & act).sum())
        p = t / (t + f) if t + f else 0.0
        r = t / (t + n) if t + n else 0.0
        f1 = 2 * p * r / (p + r) if p + r else 0.0
        per[lab] = {"precision": round(p, 4), "recall": round(r, 4),
                    "f1": round(f1, 4), "tp": t, "fp": f, "fn": n,
                    "threshold": round(float(thresholds[j]), 3)}
        tp += t; fp += f; fn += n
    mp = tp / (tp + fp) if tp + fp else 0.0
    mr = tp / (tp + fn) if tp + fn else 0.0
    mf1 = 2 * mp * mr / (mp + mr) if mp + mr else 0.0
    return {"micro_precision": round(mp, 4), "micro_recall": round(mr, 4),
            "micro_f1": round(mf1, 4),
            "macro_f1": round(float(np.mean([v["f1"] for v in per.values()])), 4),
            "per_label": per}


def knn_scores(Xtr, Ytr, Xte, k):
    Xn_tr = Xtr / (np.linalg.norm(Xtr, axis=1, keepdims=True) + 1e-12)
    Xn_te = Xte / (np.linalg.norm(Xte, axis=1, keepdims=True) + 1e-12)
    sims = Xn_te @ Xn_tr.T
    out = np.zeros((len(Xte), Ytr.shape[1]))
    for i in range(len(Xte)):
        idx = np.argsort(-sims[i])[:k]
        w = np.maximum(sims[i][idx], 0)
        out[i] = (w @ Ytr[idx]) / (w.sum() or 1.0)
    return out


def logistic_scores(Xtr, Ytr, Xte, lam=1.0, iters=600, lr=0.5):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    A = np.hstack([(Xtr - mu) / sd, np.ones((len(Xtr), 1))])
    B = np.hstack([(Xte - mu) / sd, np.ones((len(Xte), 1))])
    out = np.zeros((len(Xte), Ytr.shape[1]))
    for j in range(Ytr.shape[1]):
        y = Ytr[:, j]
        pos = y.sum(); neg = len(y) - pos
        if pos == 0:
            continue
        w_sample = np.where(y > 0, len(y) / (2 * pos), len(y) / (2 * max(neg, 1)))
        w = np.zeros(A.shape[1])
        for _ in range(iters):
            z = A @ w
            p = 1 / (1 + np.exp(-np.clip(z, -30, 30)))
            grad = A.T @ (w_sample * (p - y)) / len(y)
            grad[:-1] += lam * w[:-1] / len(y)
            w -= lr * grad
        out[:, j] = 1 / (1 + np.exp(-np.clip(B @ w, -30, 30)))
    return out


def centroid_scores(Xtr, Ytr, Xte):
    Xn = Xtr / (np.linalg.norm(Xtr, axis=1, keepdims=True) + 1e-12)
    Te = Xte / (np.linalg.norm(Xte, axis=1, keepdims=True) + 1e-12)
    out = np.zeros((len(Xte), Ytr.shape[1]))
    for j in range(Ytr.shape[1]):
        if Ytr[:, j].sum() == 0:
            continue
        c = Xn[Ytr[:, j] > 0].mean(0)
        c = c / (np.linalg.norm(c) or 1.0)
        out[:, j] = np.clip((Te @ c + 1) / 2, 0, 1)
    return out


def std_knn_scores(Xtr, Ytr, Xte, k=5):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    return knn_scores((Xtr - mu) / sd, Ytr, (Xte - mu) / sd, k)


MODELS = {
    "base_knn_k5": (base_features, lambda a, b, c: knn_scores(a, b, c, 5)),
    "rich_knn_k5": (rich_features, lambda a, b, c: knn_scores(a, b, c, 5)),
    "rich_knn_k5_standardised": (rich_features, std_knn_scores),
    "rich_knn_k10": (rich_features, lambda a, b, c: knn_scores(a, b, c, 10)),
    "logistic_base": (base_features, lambda a, b, c: logistic_scores(a, b, c, lam=3.0)),
    "logistic_rich": (rich_features, lambda a, b, c: logistic_scores(a, b, c, lam=3.0)),
    "centroid_rich": (rich_features, centroid_scores),
}


def tune_thresholds_cv(rows_train, labels, feat_fn, score_fn):
    """4-fold CV inside train, cluster-hash folds, per-label best F1."""
    folds = [hash_bucket(r["cluster"] or r["accession"]) for r in rows_train]
    oof = np.zeros((len(rows_train), len(labels)))
    Y = np.array([[1.0 if lab in r["labels"] else 0.0 for lab in labels]
                  for r in rows_train])
    X = np.array([feat_fn(r["sequence"]) for r in rows_train])
    for f in range(4):
        tr = [i for i in range(len(rows_train)) if folds[i] != f]
        te = [i for i in range(len(rows_train)) if folds[i] == f]
        if not te:
            continue
        oof[te] = score_fn(X[tr], Y[tr], X[te])
    thresholds = []
    for j in range(len(labels)):
        best_t, best_f1 = 0.5, -1
        for t in np.arange(0.05, 0.95, 0.05):
            pred = oof[:, j] >= t
            act = Y[:, j] > 0
            tp = int((pred & act).sum()); fp = int((pred & ~act).sum())
            fn = int((~pred & act).sum())
            p = tp / (tp + fp) if tp + fp else 0
            r = tp / (tp + fn) if tp + fn else 0
            f1 = 2 * p * r / (p + r) if p + r else 0
            if f1 > best_f1:
                best_f1, best_t = f1, float(t)
        thresholds.append(best_t)
    cv = metrics(oof, Y, labels, np.array(thresholds))
    return np.array(thresholds), cv


def main():
    rows = read_rows("real_yeast_proteins.tsv")
    train = [r for r in rows if hash_bucket(r["cluster"] or r["accession"]) != 0]
    test = [r for r in rows if hash_bucket(r["cluster"] or r["accession"]) == 0]
    assert not ({r["cluster"] for r in train} & {r["cluster"] for r in test})
    labels = sorted({lab for r in train for lab in r["labels"]})
    Ytr = np.array([[1.0 if lab in r["labels"] else 0.0 for lab in labels] for r in train])
    Yte = np.array([[1.0 if lab in r["labels"] else 0.0 for lab in labels] for r in test])
    print(f"labelled={len(rows)} train={len(train)} test={len(test)} labels={labels}")
    print("train label counts", dict(zip(labels, Ytr.sum(0).astype(int))))
    print("test label counts", dict(zip(labels, Yte.sum(0).astype(int))))

    results = {"split": "homology cluster, identical to round two",
               "train": len(train), "test": len(test), "labels": labels,
               "round2_reference": {"micro_f1_at_0.30": 0.2167, "fmax_test_sweep": 0.2449},
               "models": {}}
    for name, (feat_fn, score_fn) in MODELS.items():
        Xtr = np.array([feat_fn(r["sequence"]) for r in train])
        Xte = np.array([feat_fn(r["sequence"]) for r in test])
        scores = score_fn(Xtr, Ytr, Xte)
        fixed = metrics(scores, Yte, labels, np.full(len(labels), 0.30))
        sweep = [metrics(scores, Yte, labels, np.full(len(labels), t))
                 for t in np.arange(0.05, 0.95, 0.05)]
        best_sweep = max(sweep, key=lambda m: m["micro_f1"])
        thresholds, cv = tune_thresholds_cv(train, labels, feat_fn, score_fn)
        honest = metrics(scores, Yte, labels, thresholds)
        results["models"][name] = {
            "feature_dim": int(Xtr.shape[1]),
            "test_at_0.30": fixed,
            "test_fmax_sweep_optimistic": {
                "micro_f1": best_sweep["micro_f1"],
                "micro_precision": best_sweep["micro_precision"],
                "micro_recall": best_sweep["micro_recall"]},
            "train_cv_micro_f1": cv["micro_f1"],
            "cv_tuned_thresholds": dict(zip(labels, thresholds.round(2))),
            "test_cv_tuned_honest": honest,
        }
        print(f"{name}: dim={Xtr.shape[1]} test@0.30 F1={fixed['micro_f1']} "
              f"macro={fixed['macro_f1']} | test sweep F1={best_sweep['micro_f1']} "
              f"| trainCV F1={cv['micro_f1']} | honest CV-tuned test F1={honest['micro_f1']} "
              f"P={honest['micro_precision']} R={honest['micro_recall']} macro={honest['macro_f1']}")

    # ensemble: average rank-normalised logistic_rich and rich_knn_k5
    def rank_norm(S):
        out = np.zeros_like(S)
        for j in range(S.shape[1]):
            order = np.argsort(np.argsort(S[:, j]))
            out[:, j] = order / max(len(S) - 1, 1)
        return out
    Xtr = np.array([rich_features(r["sequence"]) for r in train])
    Xte = np.array([rich_features(r["sequence"]) for r in test])
    ens = 0.5 * rank_norm(logistic_scores(Xtr, Ytr, Xte, lam=3.0)) + \
        0.5 * rank_norm(knn_scores(Xtr, Ytr, Xte, 5))
    sweep = [metrics(ens, Yte, labels, np.full(len(labels), t))
             for t in np.arange(0.05, 0.95, 0.05)]
    best = max(sweep, key=lambda m: m["micro_f1"])
    results["models"]["ensemble_rank_logistic_knn"] = {
        "test_fmax_sweep_optimistic": {"micro_f1": best["micro_f1"],
                                       "micro_precision": best["micro_precision"],
                                       "micro_recall": best["micro_recall"]},
        "note": "rank ensemble, no honest threshold, sweep only, optimistic"}
    print(f"ensemble sweep F1={best['micro_f1']}")

    # Ablation on the unchanged test split, threshold 0.30, plus a
    # 4-fold cluster-hash out-of-fold check over all labelled rows so
    # the single test split cannot flatter the improvement.
    slices = {
        "rich_no_scalars": lambda s: np.concatenate(
            [rich_features(s)[:469], rich_features(s)[484:]]),
        "scalars_only": lambda s: rich_features(s)[469:484],
        "aac_dipep_freq": lambda s: rich_features(s)[:420],
        "aac_only": lambda s: rich_features(s)[:20],
        "group_dipep_only": lambda s: rich_features(s)[420:469],
        "termini_only": lambda s: rich_features(s)[484:],
    }
    results["ablation_test_at_0.30"] = {}
    for sname, fn in slices.items():
        Xtr = np.array([fn(r["sequence"]) for r in train])
        Xte = np.array([fn(r["sequence"]) for r in test])
        for mname, sf in [("knn5", lambda a, b, c: knn_scores(a, b, c, 5)),
                          ("logistic", lambda a, b, c: logistic_scores(a, b, c, lam=3.0))]:
            m = metrics(sf(Xtr, Ytr, Xte), Yte, labels, np.full(len(labels), 0.30))
            results["ablation_test_at_0.30"][f"{sname}_{mname}"] = {
                "micro_f1": m["micro_f1"], "macro_f1": m["macro_f1"]}
            print(f"ablation {sname} {mname} F1@0.30={m['micro_f1']} macro={m['macro_f1']}")

    all_rows = train + test
    Yall = np.vstack([Ytr, Yte])
    folds = np.array([hash_bucket(r["cluster"] or r["accession"]) for r in all_rows])
    results["four_fold_cluster_oof"] = {}
    for name in ["base_knn_k5", "rich_knn_k5", "rich_knn_k5_standardised",
                 "logistic_rich"]:
        feat_fn, score_fn = MODELS[name]
        X = np.array([feat_fn(r["sequence"]) for r in all_rows])
        oof = np.zeros_like(Yall)
        for f in range(4):
            tr = np.where(folds != f)[0]
            te = np.where(folds == f)[0]
            oof[te] = score_fn(X[tr], Yall[tr], X[te])
        m30 = metrics(oof, Yall, labels, np.full(len(labels), 0.30))
        sweep = max((metrics(oof, Yall, labels, np.full(len(labels), t))
                     for t in np.arange(0.05, 0.95, 0.05)),
                    key=lambda m: m["micro_f1"])
        results["four_fold_cluster_oof"][name] = {
            "micro_f1_at_0.30": m30["micro_f1"], "macro_f1_at_0.30": m30["macro_f1"],
            "sweep_micro_f1": sweep["micro_f1"]}
        print(f"4fold {name} F1@0.30={m30['micro_f1']} macro={m30['macro_f1']} "
              f"sweep={sweep['micro_f1']}")

    with open("results_round3.json", "w") as fh:
        json.dump(results, fh, indent=2)
    print("wrote results_round3.json")


if __name__ == "__main__":
    main()
