"""CAFA-style protein function baseline harness.

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for code and drafting. Public sequences and annotation only.

Input TSV columns:
  accession   unique protein identifier
  sequence    amino acid sequence
  labels      semicolon separated GO terms or function labels, may be empty
  reviewed    true or false, optional
  cluster     homology cluster or family id, optional, used for group split
  date        annotation date or year, optional, used for time split

Model: amino acid composition plus dipeptide composition, cosine
k-nearest neighbour label voting. Pure Python standard library, no
installs, no network. This is an honest floor, not a competitive method.
Competitive CAFA methods use protein language models, homology transfer
and structure. Beating this baseline proves little. Failing to beat it
proves a new method is not ready.

Split logic, in order:
  1. time split if a usable date column exists (latest 25 percent test)
  2. homology-aware group split if a cluster column exists, so no cluster
     appears in both train and test
  3. deterministic hash split by accession otherwise

Metrics: per label precision, recall, F1, plus micro and macro averages
and an Fmax sweep over vote thresholds, in the spirit of CAFA scoring.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict

AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"
AA_INDEX = {a: i for i, a in enumerate(AMINO_ACIDS)}


def read_tsv(path):
    rows = []
    with open(path, newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        required = {"accession", "sequence", "labels"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing required columns: {sorted(missing)}")
        for row in reader:
            sequence = (row["sequence"] or "").strip().upper()
            if not sequence:
                continue
            labels = [x.strip() for x in (row["labels"] or "").split(";") if x.strip()]
            rows.append({
                "accession": row["accession"].strip(),
                "sequence": sequence,
                "labels": labels,
                "reviewed": (row.get("reviewed") or "").strip().lower() in ("true", "1", "yes"),
                "cluster": (row.get("cluster") or "").strip(),
                "date": (row.get("date") or "").strip(),
            })
    return rows


def features(sequence):
    """Composition plus dipeptide frequencies, L2 normalised."""
    vec = [0.0] * (20 + 400)
    valid = [c for c in sequence if c in AA_INDEX]
    if not valid:
        return vec
    for c in valid:
        vec[AA_INDEX[c]] += 1.0
    for a, b in zip(valid, valid[1:]):
        vec[20 + AA_INDEX[a] * 20 + AA_INDEX[b]] += 2.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b))


def hash_bucket(text, buckets=4):
    digest = hashlib.sha256(text.encode()).hexdigest()
    return int(digest[:8], 16) % buckets


def split_rows(rows, mode="auto"):
    labelled = [r for r in rows if r["labels"]]
    if mode == "auto":
        dates = sorted({r["date"] for r in labelled if r["date"]})
        clusters = {r["cluster"] for r in labelled if r["cluster"]}
        if len(dates) >= 4:
            mode = "time"
        elif len(clusters) >= 8:
            mode = "cluster"
        else:
            mode = "hash"
    if mode == "time":
        dates = sorted({r["date"] for r in labelled if r["date"]})
        cutoff = dates[max(0, int(len(dates) * 0.75) - 1)]
        train = [r for r in labelled if r["date"] and r["date"] <= cutoff]
        test = [r for r in labelled if r["date"] and r["date"] > cutoff]
        note = f"time split, train date <= {cutoff}, test date > {cutoff}"
    elif mode == "cluster":
        train = [r for r in labelled if hash_bucket(r["cluster"] or r["accession"]) != 0]
        test = [r for r in labelled if hash_bucket(r["cluster"] or r["accession"]) == 0]
        overlap = {r["cluster"] for r in train} & {r["cluster"] for r in test}
        assert not overlap, f"cluster leakage: {overlap}"
        note = "homology-aware group split by cluster, zero cluster overlap"
    else:
        train = [r for r in labelled if hash_bucket(r["accession"]) != 0]
        test = [r for r in labelled if hash_bucket(r["accession"]) == 0]
        note = "deterministic hash split by accession, leakage possible"
    if not train or not test:
        raise ValueError(f"split produced train={len(train)} test={len(test)}")
    return train, test, mode, note


def predict_scores(train, test, k=5):
    train_vecs = [features(r["sequence"]) for r in train]
    all_labels = sorted({label for r in train for label in r["labels"]})
    results = []
    for row in test:
        vec = features(row["sequence"])
        sims = sorted(
            ((cosine(vec, tv), i) for i, tv in enumerate(train_vecs)),
            reverse=True,
        )[:k]
        total_weight = sum(max(s, 0.0) for s, _ in sims) or 1.0
        scores = {}
        for label in all_labels:
            weight = sum(max(s, 0.0) for s, i in sims if label in train[i]["labels"])
            scores[label] = weight / total_weight
        results.append({"accession": row["accession"], "true": row["labels"], "scores": scores})
    return results, all_labels


def metrics_at_threshold(predictions, labels, threshold):
    per_label = {}
    tp_all = fp_all = fn_all = 0
    for label in labels:
        tp = fp = fn = 0
        for pred in predictions:
            predicted = pred["scores"].get(label, 0.0) >= threshold
            actual = label in pred["true"]
            if predicted and actual:
                tp += 1
            elif predicted and not actual:
                fp += 1
            elif actual and not predicted:
                fn += 1
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_label[label] = {
            "tp": tp, "fp": fp, "fn": fn,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        }
        tp_all += tp
        fp_all += fp
        fn_all += fn
    micro_p = tp_all / (tp_all + fp_all) if tp_all + fp_all else 0.0
    micro_r = tp_all / (tp_all + fn_all) if tp_all + fn_all else 0.0
    micro_f1 = 2 * micro_p * micro_r / (micro_p + micro_r) if micro_p + micro_r else 0.0
    macro_f1 = sum(v["f1"] for v in per_label.values()) / len(per_label) if per_label else 0.0
    return {
        "threshold": threshold,
        "micro_precision": round(micro_p, 4),
        "micro_recall": round(micro_r, 4),
        "micro_f1": round(micro_f1, 4),
        "macro_f1": round(macro_f1, 4),
        "per_label": per_label,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="protein TSV, see module docstring")
    parser.add_argument("--split", default="auto", choices=["auto", "time", "cluster", "hash"])
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--threshold", type=float, default=0.30)
    parser.add_argument("--output", default="results.json")
    args = parser.parse_args()

    rows = read_tsv(args.input)
    train, test, mode, note = split_rows(rows, args.split)
    predictions, labels = predict_scores(train, test, k=args.k)
    main_metrics = metrics_at_threshold(predictions, labels, args.threshold)
    sweep = [metrics_at_threshold(predictions, labels, t / 20) for t in range(1, 20)]
    best = max(sweep, key=lambda m: m["micro_f1"])
    label_counts = Counter(label for r in rows for label in r["labels"])

    report = {
        "input": args.input,
        "rows_total": len(rows),
        "rows_labelled": sum(1 for r in rows if r["labels"]),
        "rows_unlabelled": sum(1 for r in rows if not r["labels"]),
        "reviewed_rows": sum(1 for r in rows if r["reviewed"]),
        "train_size": len(train),
        "test_size": len(test),
        "split_mode": mode,
        "split_note": note,
        "k": args.k,
        "labels": labels,
        "label_counts": dict(label_counts),
        "metrics_at_threshold": main_metrics,
        "fmax_sweep_best": {
            "threshold": best["threshold"],
            "micro_precision": best["micro_precision"],
            "micro_recall": best["micro_recall"],
            "micro_f1": best["micro_f1"],
            "macro_f1": best["macro_f1"],
        },
        "predictions_sample": predictions[:10],
    }
    with open(args.output, "w") as handle:
        json.dump(report, handle, indent=2)
    print(f"rows={len(rows)} labelled={report['rows_labelled']} "
          f"unlabelled={report['rows_unlabelled']} reviewed={report['reviewed_rows']}")
    print(f"split={mode} train={len(train)} test={len(test)} ({note})")
    print(f"k={args.k} threshold={args.threshold} "
          f"micro P={main_metrics['micro_precision']} R={main_metrics['micro_recall']} "
          f"F1={main_metrics['micro_f1']} macroF1={main_metrics['macro_f1']}")
    print(f"Fmax sweep best: threshold={best['threshold']} microF1={best['micro_f1']}")
    for label, values in main_metrics["per_label"].items():
        print(f"  {label}: P={values['precision']} R={values['recall']} F1={values['f1']} "
              f"tp={values['tp']} fp={values['fp']} fn={values['fn']}")
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
