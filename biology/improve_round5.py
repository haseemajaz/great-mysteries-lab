"""Round five yeast improvement with nested selection.

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
declared. Same 217 labelled real yeast proteins, same 4-fold
cluster-hash outer protocol, fixed threshold 0.30 primary. Round four
best blend OOF micro F1 0.4237 was selected on the same OOF numbers,
so round five asks whether the gain survives nested selection:
inside each outer training set, inner cluster folds choose lambda,
blend weight and kNN k, then the outer fold is scored once.
A vectorised logistic solver (all labels at once) replaces the
per-label loop and is checked against the round three solver.
"""
import json
import re
import numpy as np
from improve_round3 import (read_rows, hash_bucket, rich_features,
                            logistic_scores, std_knn_scores, metrics)


def fast_logistic_scores(Xtr, Ytr, Xte, lam=10.0, iters=300, lr=1.0):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    A = np.hstack([(Xtr - mu) / sd, np.ones((len(Xtr), 1))])
    B = np.hstack([(Xte - mu) / sd, np.ones((len(Xte), 1))])
    pos = Ytr.sum(0)
    neg = len(Ytr) - pos
    w_pos = len(Ytr) / (2 * np.maximum(pos, 1))
    w_neg = len(Ytr) / (2 * np.maximum(neg, 1))
    Wsample = np.where(Ytr > 0, w_pos, w_neg)
    W = np.zeros((A.shape[1], Ytr.shape[1]))
    for _ in range(iters):
        P = 1 / (1 + np.exp(-np.clip(A @ W, -30, 30)))
        grad = A.T @ (Wsample * (P - Ytr)) / len(Ytr)
        grad[:-1] += lam * W[:-1] / len(Ytr)
        W -= lr * grad
    return 1 / (1 + np.exp(-np.clip(B @ W, -30, 30)))


def blend_scores(Xtr, Ytr, Xte, lam, w, k):
    log = fast_logistic_scores(Xtr, Ytr, Xte, lam=lam)
    if w >= 1.0:
        return log
    return w * log + (1 - w) * std_knn_scores(Xtr, Ytr, Xte, k=k)


CANDIDATES = [(lam, w, 5) for lam in (3.0, 10.0, 30.0)
              for w in (0.6, 0.7, 1.0)]


def inner_components(X, Y, folds, idx):
    """Inner OOF logistic scores per lambda plus kNN, computed once."""
    inner = folds[idx]
    logs = {lam: np.zeros((len(idx), Y.shape[1])) for lam in (3.0, 10.0, 30.0)}
    knn = np.zeros((len(idx), Y.shape[1]))
    for f in sorted(set(inner.tolist())):
        tr = idx[inner != f]
        te_local = np.where(inner == f)[0]
        for lam in logs:
            logs[lam][te_local] = fast_logistic_scores(
                X[tr], Y[tr], X[idx[te_local]], lam=lam)
        knn[te_local] = std_knn_scores(X[tr], Y[tr], X[idx[te_local]], k=5)
    return logs, knn


def per_label_thresholds(scores, Y):
    th = []
    for j in range(Y.shape[1]):
        best_t, best_f1 = 0.30, -1
        for t in np.arange(0.05, 0.95, 0.05):
            pred = scores[:, j] >= t
            act = Y[:, j] > 0
            tp = int((pred & act).sum()); fp = int((pred & ~act).sum())
            fn = int((~pred & act).sum())
            p = tp / (tp + fp) if tp + fp else 0
            r = tp / (tp + fn) if tp + fn else 0
            f1 = 2 * p * r / (p + r) if p + r else 0
            if f1 > best_f1:
                best_f1, best_t = f1, float(t)
        th.append(best_t)
    return np.array(th)


EXPANDED = {
    "ribosomal": r"ribosomal|ribosome",
    "mitochondrial": r"mitochondrial",
    "kinase": r"kinase",
    "transporter": r"transporter|permease|channel|transport protein",
    "transcription": r"transcription|DNA-binding|RNA polymerase",
    "synthase": r"synthase|synthetase",
    "dehydrogenase": r"dehydrogenase",
    "ATPase": r"ATPase",
    "phosphatase": r"phosphatase",
    "transferase": r"transferase",
    "membrane": r"membrane",
    "nuclear": r"nuclear|nucleolar",
    "protease": r"protease|peptidase",
    "helicase": r"helicase",
    "polymerase": r"polymerase",
    "chaperone": r"chaperone|heat shock",
    "ligase": r"ligase",
    "oxidoreductase": r"oxidoreductase|reductase|oxidase",
    "hydrolase": r"hydrolase|lipase|esterase",
    "isomerase": r"isomerase|mutase",
}


def expanded_rows():
    rows = []
    header, seq = None, []
    with open("real_yeast_uniprot.fasta") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith(">"):
                if header:
                    rows.append((header, "".join(seq)))
                header, seq = line[1:], []
            elif line:
                seq.append(line)
    if header:
        rows.append((header, "".join(seq)))
    # clusters from the existing TSV, keyed by accession
    import csv
    cluster = {}
    with open("real_yeast_proteins.tsv") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            cluster[r["accession"]] = r["cluster"]
    out = []
    for header, sequence in rows:
        m = re.match(r"sp\|([^|]+)\|\S+ (.+?) OS=", header)
        if not m:
            continue
        acc, name = m.groups()
        labels = [c for c, p in EXPANDED.items() if re.search(p, name, re.I)]
        if labels:
            out.append({"accession": acc, "sequence": sequence,
                        "labels": labels, "cluster": cluster.get(acc, acc)})
    return out


def oof_fixed(rows, labels, cand):
    Y = np.array([[1.0 if l in r["labels"] else 0.0 for l in labels] for r in rows])
    folds = np.array([hash_bucket(r["cluster"] or r["accession"]) for r in rows])
    X = np.array([rich_features(r["sequence"]) for r in rows])
    out = np.zeros_like(Y)
    for f in range(4):
        tr, te = np.where(folds != f)[0], np.where(folds == f)[0]
        out[te] = blend_scores(X[tr], Y[tr], X[te], *cand)
    return metrics(out, Y, labels, np.full(len(labels), 0.30)), Y


def main():
    rows = read_rows("real_yeast_proteins.tsv")
    labels = sorted({l for r in rows for l in r["labels"]})
    Y = np.array([[1.0 if l in r["labels"] else 0.0 for l in labels] for r in rows])
    folds = np.array([hash_bucket(r["cluster"] or r["accession"]) for r in rows])
    X = np.array([rich_features(r["sequence"]) for r in rows])
    print(f"labelled={len(rows)} labels={labels} folds={np.bincount(folds)}")

    # solver check: fast vs round three per-label logistic, one fold
    tr, te = np.where(folds != 0)[0], np.where(folds == 0)[0]
    slow = logistic_scores(X[tr], Y[tr], X[te], lam=10.0)
    fast = fast_logistic_scores(X[tr], Y[tr], X[te], lam=10.0)
    solver_diff = float(np.abs(slow - fast).max())
    print(f"solver max abs diff fold0 lam10: {solver_diff:.2e}")

    results = {"protocol": "4-fold cluster-hash outer OOF, nested inner selection",
               "labelled": len(rows), "labels": labels,
               "round4_reference_oof_f1": 0.4237,
               "solver_max_abs_diff": solver_diff, "models": {}}

    fixed = {
        "round4_blend_log3_w0.7_k5": (3.0, 0.7, 5),
        "blend_log10_w0.6_k5": (10.0, 0.6, 5),
        "blend_log10_w0.7_k5": (10.0, 0.7, 5),
        "logistic_lam10_only": (10.0, 1.0, 5),
    }
    for name, cand in fixed.items():
        out = np.zeros_like(Y)
        for f in range(4):
            tr, te = np.where(folds != f)[0], np.where(folds == f)[0]
            out[te] = blend_scores(X[tr], Y[tr], X[te], *cand)
        m = metrics(out, Y, labels, np.full(len(labels), 0.30))
        results["models"][name] = {
            "oof_micro_f1_at_0.30": m["micro_f1"], "macro": m["macro_f1"],
            "precision": m["micro_precision"], "recall": m["micro_recall"],
            "per_label_f1": {k: v["f1"] for k, v in m["per_label"].items()}}
        print(name, m["micro_f1"], m["macro_f1"], m["micro_precision"], m["micro_recall"])

    # nested selection, fixed threshold and per-label threshold variants,
    # one pass, inner logistic scores cached per lambda
    nested_out = np.zeros_like(Y)
    nested_chosen = []
    for f in range(4):
        tr_idx = np.where(folds != f)[0]
        te_idx = np.where(folds == f)[0]
        logs, knn_inner = inner_components(X, Y, folds, tr_idx)
        best, best_f1, best_inner = None, -1, None
        for lam, w, k in CANDIDATES:
            inner = logs[lam] if w >= 1.0 else w * logs[lam] + (1 - w) * knn_inner
            m = metrics(inner, Y[tr_idx], labels, np.full(len(labels), 0.30))
            if m["micro_f1"] > best_f1:
                best, best_f1, best_inner = (lam, w, k), m["micro_f1"], inner
        th = per_label_thresholds(best_inner, Y[tr_idx])
        nested_chosen.append({"outer_fold": f, "lam": best[0], "w": best[1],
                              "k": best[2], "inner_oof_f1": best_f1,
                              "thresholds": dict(zip(labels, th.round(2).tolist()))})
        nested_out[te_idx] = blend_scores(X[tr_idx], Y[tr_idx], X[te_idx], *best)
        print("nested fold", f, "chosen", best, "inner", best_f1, flush=True)
    for variant in ("nested_fixed_0.30", "nested_per_label_thresholds"):
        out = nested_out
        chosen = nested_chosen
        if variant == "nested_fixed_0.30":
            m = metrics(out, Y, labels, np.full(len(labels), 0.30))
        else:
            # recompute foldwise with each fold thresholds
            tp = fp = fn = 0
            per = {}
            for f in range(4):
                te_idx = np.where(folds == f)[0]
                th = np.array([chosen[f]["thresholds"][l] for l in labels])
                mf = metrics(out[te_idx], Y[te_idx], labels, th)
                for l in labels:
                    d = per.setdefault(l, [0, 0, 0])
                    d[0] += mf["per_label"][l]["tp"]
                    d[1] += mf["per_label"][l]["fp"]
                    d[2] += mf["per_label"][l]["fn"]
            f1s = []
            for l, (a, b, c) in per.items():
                tp += a; fp += b; fn += c
                p = a / (a + b) if a + b else 0
                r = a / (a + c) if a + c else 0
                f1s.append(2 * p * r / (p + r) if p + r else 0)
            mp = tp / (tp + fp) if tp + fp else 0
            mr = tp / (tp + fn) if tp + fn else 0
            m = {"micro_f1": round(2 * mp * mr / (mp + mr), 4) if mp + mr else 0,
                 "macro_f1": round(float(np.mean(f1s)), 4),
                 "micro_precision": round(mp, 4), "micro_recall": round(mr, 4),
                 "per_label": {l: {"f1": round(f1s[i], 4)}
                               for i, l in enumerate(labels)}}
        results["models"][variant] = {
            "oof_micro_f1": m["micro_f1"], "macro": m["macro_f1"],
            "precision": m["micro_precision"], "recall": m["micro_recall"],
            "chosen_per_outer_fold": chosen,
            "per_label_f1": {k: v["f1"] for k, v in m["per_label"].items()}}
        print(variant, m["micro_f1"], m["macro_f1"], chosen)

    # expanded keyword labels, secondary, not comparable with 0.4237
    erows = expanded_rows()
    elabels = sorted({l for r in erows for l in r["labels"]})
    em, eY = oof_fixed(erows, elabels, (10.0, 0.6, 5))
    results["expanded_labels_secondary"] = {
        "labelled": len(erows), "labels": elabels,
        "label_counts": {l: int(eY[:, i].sum()) for i, l in enumerate(elabels)},
        "blend_log10_w0.6_k5_oof_f1_at_0.30": em["micro_f1"],
        "macro": em["macro_f1"], "precision": em["micro_precision"],
        "recall": em["micro_recall"],
        "note": "broader keyword categories from protein names, different task, not comparable with round four 0.4237"}
    print("expanded", len(erows), elabels, em["micro_f1"], em["macro_f1"])

    with open("results_round5.json", "w") as fh:
        json.dump(results, fh, indent=2)
    print("wrote results_round5.json")


if __name__ == "__main__":
    main()
