"""Round four yeast improvement, OOF protocol identical to round three.

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
declared. Primary metric: 4-fold cluster-hash out-of-fold micro F1 at
fixed threshold 0.30 over all 217 labelled proteins. Round three best
logistic rich OOF 0.4082. Sweep numbers labelled optimistic.
"""
import json
import numpy as np
from improve_round3 import (read_rows, hash_bucket, rich_features,
                            base_features, knn_scores, logistic_scores,
                            std_knn_scores, metrics, GROUP_OF, AA, IDX,
                            HYDRO)

def extra_features(seq):
    s = [c for c in seq if c in IDX]
    L = max(len(s), 1)
    tri = np.zeros(343)
    for a, b, c in zip(s, s[1:], s[2:]):
        tri[GROUP_OF[a] * 49 + GROUP_OF[b] * 7 + GROUP_OF[c]] += 1
    tri /= max(L - 2, 1)
    # physicochemical autocorrelation at lags 1..5 (hydrophobicity)
    h = np.array([HYDRO[c] for c in s]); h = h - h.mean()
    ac = []
    for lag in range(1, 6):
        ac.append(float((h[:-lag] * h[lag:]).mean() / (h.var() + 1e-9)) if L > lag else 0.0)
    # charge patterning, disorder proxy, aromatic and proline runs
    frac = lambda chars: float(np.mean([c in chars for c in s]))
    extra = np.array(ac + [frac("FWY"), frac("P"), frac("DEKR"),
                           frac("STNQ"), frac("AILMFV")])
    return np.concatenate([rich_features(seq), tri, extra])

def rank_norm(S):
    out = np.zeros_like(S)
    for j in range(S.shape[1]):
        out[:, j] = np.argsort(np.argsort(S[:, j])) / max(len(S) - 1, 1)
    return out

def main():
    rows = read_rows("real_yeast_proteins.tsv")
    labels = sorted({lab for r in rows for lab in r["labels"]})
    Y = np.array([[1.0 if lab in r["labels"] else 0.0 for lab in labels] for r in rows])
    folds = np.array([hash_bucket(r["cluster"] or r["accession"]) for r in rows])
    print(f"labelled={len(rows)} labels={labels} fold sizes={np.bincount(folds)}")

    rich = np.array([rich_features(r["sequence"]) for r in rows])
    extra = np.array([extra_features(r["sequence"]) for r in rows])

    def oof(X, score_fn):
        out = np.zeros_like(Y)
        for f in range(4):
            tr, te = np.where(folds != f)[0], np.where(folds == f)[0]
            out[te] = score_fn(X[tr], Y[tr], X[te])
        return out

    candidates = {}
    for lam in (0.3, 1.0, 3.0, 10.0, 30.0):
        candidates[f"logistic_rich_lam{lam}"] = oof(
            rich, lambda a, b, c, lam=lam: logistic_scores(a, b, c, lam=lam))
    for lam in (1.0, 3.0, 10.0):
        candidates[f"logistic_extra_lam{lam}"] = oof(
            extra, lambda a, b, c, lam=lam: logistic_scores(a, b, c, lam=lam))
    knn_oof = oof(rich, std_knn_scores)
    candidates["std_knn_rich"] = knn_oof
    best_log = candidates["logistic_rich_lam3.0"]
    for w in (0.3, 0.5, 0.7):
        candidates[f"blend_logistic{w}_knn"] = w * rank_norm(best_log) + (1 - w) * rank_norm(knn_oof)
    # probability blend without rank norm
    candidates["blend_prob_0.7log_0.3knn"] = 0.7 * best_log + 0.3 * knn_oof

    results = {"protocol": "4-fold cluster-hash OOF, fixed threshold 0.30 primary",
               "labelled": len(rows), "labels": labels,
               "round3_reference_oof_f1": 0.4082, "models": {}}
    for name, scores in candidates.items():
        m = metrics(scores, Y, labels, np.full(len(labels), 0.30))
        sweep = max((metrics(scores, Y, labels, np.full(len(labels), t))
                     for t in np.arange(0.05, 0.95, 0.05)), key=lambda x: x["micro_f1"])
        results["models"][name] = {
            "oof_micro_f1_at_0.30": m["micro_f1"], "oof_macro_f1_at_0.30": m["macro_f1"],
            "oof_precision_at_0.30": m["micro_precision"],
            "oof_recall_at_0.30": m["micro_recall"],
            "sweep_micro_f1_optimistic": sweep["micro_f1"],
            "per_label_f1_at_0.30": {k: v["f1"] for k, v in m["per_label"].items()}}
        print(f"{name}: OOF F1@0.30={m['micro_f1']} macro={m['macro_f1']} "
              f"P={m['micro_precision']} R={m['micro_recall']} sweep={sweep['micro_f1']}")
    with open("results_round4.json", "w") as fh:
        json.dump(results, fh, indent=2)
    print("wrote results_round4.json")

if __name__ == "__main__":
    main()
