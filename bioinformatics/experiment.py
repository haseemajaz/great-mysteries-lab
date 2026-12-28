"""Great Mysteries Lab lane 11, bioinformatics holdout test.

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for code and drafting. Public $0 local work. Solved 0, claims 0, $0.
No human genetic data. No posting.

Blocker, stated plainly: no chromosome annotated DNA sequence file is
already local in the lab folders. The only local sequence data found was
../biology/real_yeast_uniprot.fasta and real_yeast_proteins.tsv, 500
reviewed Saccharomyces cerevisiae S288c protein entries (non-human,
UniProt CC BY 4.0 via an MIT licensed repository, see
../biology/make_real_yeast.py), with no chromosome field. A real
chromosome holdout is therefore impossible from local data alone.

Two tests run instead, kept separate:
A. Labelled synthetic DNA chromosomes. Label is planted motif presence.
   Train chromosomes have background GC 0.32 to 0.48. Held out synthetic
   chromosomes have background GC 0.60 to 0.66, outside the train range.
   A random window split is run for contrast. Models: 3-mer multinomial
   naive Bayes, and a GC fraction only Gaussian naive Bayes.
B. Real yeast protein sequence holdout by homology cluster (the cluster
   field already in the local TSV). Label is the coarse mitochondrial
   keyword label already in that file. Model: amino acid 2-mer
   multinomial naive Bayes. A random protein split is run for contrast.

Controls for both: train labels shuffled 20 times, and sequences shuffled
within each sequence (composition preserved, order destroyed) 20 times.
Metrics: AUC, balanced accuracy, accuracy, F1, and confusion counts at
posterior threshold 0.5. Pure standard library, deterministic seeds.
"""
import csv
import json
import math
import os
import random
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261229


def metrics(y, score):
    pos = [s for t, s in zip(y, score) if t == 1]
    neg = [s for t, s in zip(y, score) if t == 0]
    wins = 0.0
    for p in pos:
        for n in neg:
            wins += 1.0 if p > n else 0.5 if p == n else 0.0
    auc = wins / (len(pos) * len(neg)) if pos and neg else None
    tp = sum(1 for t, s in zip(y, score) if t == 1 and s >= 0.5)
    fn = len(pos) - tp
    fp = sum(1 for t, s in zip(y, score) if t == 0 and s >= 0.5)
    tn = len(neg) - fp
    sens = tp / len(pos) if pos else 0.0
    spec = tn / len(neg) if neg else 0.0
    prec = tp / (tp + fp) if tp + fp else 0.0
    f1 = 2 * prec * sens / (prec + sens) if prec + sens else 0.0
    return {
        "n_test": len(y), "n_positive": len(pos), "prevalence": len(pos) / len(y),
        "auc": auc, "balanced_accuracy": (sens + spec) / 2,
        "accuracy": (tp + tn) / len(y), "f1": f1,
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
    }




DNA_CODE = {"A": 0, "C": 1, "G": 2, "T": 3}
AA_CODE = {a: i for i, a in enumerate("ACDEFGHIKLMNPQRSTVWY")}


def dna_3mer_counts(seq):
    counts = {}
    code = 0
    run = 0
    for ch in seq:
        v = DNA_CODE.get(ch)
        if v is None:
            run = 0
            code = 0
            continue
        code = ((code << 2) | v) & 63
        run += 1
        if run >= 3:
            counts[code] = counts.get(code, 0) + 1
    return counts


def protein_2mer_counts(seq):
    counts = {}
    prev = None
    for ch in seq:
        v = AA_CODE.get(ch)
        if v is not None and prev is not None:
            code = prev * 20 + v
            counts[code] = counts.get(code, 0) + 1
        prev = v
    return counts


class MultinomialNB:
    def fit(self, X, y, alpha=1.0):
        self.classes = [0, 1]
        self.log_prior = []
        self.log_prob = []
        d = max((max(x) + 1 for x in X if x), default=0)
        for c in self.classes:
            rows = [x for x, t in zip(X, y) if t == c]
            self.log_prior.append(math.log(len(rows) / len(y)))
            totals = [alpha] * d
            for row in rows:
                for j, v in row.items():
                    if j >= len(totals):
                        totals.extend([alpha] * (j + 1 - len(totals)))
                    totals[j] += v
            denom = sum(totals)
            self.log_prob.append([math.log(v / denom) for v in totals])
        return self

    def predict_score(self, X):
        out = []
        for row in X:
            ll = []
            for ci in range(2):
                s = self.log_prior[ci]
                lp = self.log_prob[ci]
                s += sum(v * lp[j] for j, v in row.items() if j < len(lp))
                ll.append(s)
            m = max(ll)
            e = [math.exp(v - m) for v in ll]
            out.append(e[1] / sum(e))
        return out


class GaussianNB1D:
    def fit(self, x, y):
        self.stats = []
        self.log_prior = []
        for c in (0, 1):
            vals = [v for v, t in zip(x, y) if t == c]
            mu = statistics.mean(vals)
            var = statistics.pvariance(vals) + 1e-9
            self.stats.append((mu, var))
            self.log_prior.append(math.log(len(vals) / len(y)))
        return self

    def predict_score(self, x):
        out = []
        for v in x:
            ll = []
            for ci, (mu, var) in enumerate(self.stats):
                ll.append(self.log_prior[ci] - 0.5 * math.log(2 * math.pi * var)
                          - (v - mu) ** 2 / (2 * var))
            m = max(ll)
            e = [math.exp(s - m) for s in ll]
            out.append(e[1] / sum(e))
        return out


def summarise_control(aucs, observed):
    return {
        "repeats": len(aucs),
        "auc_mean": statistics.mean(aucs),
        "auc_sd": statistics.pstdev(aucs),
        "auc_min": min(aucs), "auc_max": max(aucs),
        "empirical_p_auc_ge_observed": (1 + sum(1 for a in aucs if a >= observed)) / (len(aucs) + 1),
    }


# ---- A. Synthetic DNA chromosomes (labelled synthetic) ----
def synthetic():
    rng = random.Random(SEED)
    motif = "TATAAA"
    train_gc = [0.32, 0.34, 0.36, 0.38, 0.40, 0.42, 0.44, 0.46, 0.48]
    hold_gc = [0.60, 0.63, 0.66]
    data = []  # (chrom_id, gc_target, seq, label, split)
    for split, gcs in (("train", train_gc), ("holdout", hold_gc)):
        for ci, gc in enumerate(gcs):
            for _ in range(150):
                label = rng.randint(0, 1)
                bases = []
                for _ in range(400):
                    if rng.random() < gc:
                        bases.append(rng.choice("GC"))
                    else:
                        bases.append(rng.choice("AT"))
                if label:
                    for _ in range(6):
                        start = rng.randrange(0, 400 - len(motif))
                        bases[start:start + len(motif)] = list(motif)
                data.append((f"{split}_chr{ci + 1}", gc, "".join(bases), label, split))

    cache = {}

    def run(train_rows, test_rows, shuffle_labels=False, shuffle_seqs=False, rng2=None):
        def feats(rows):
            if shuffle_seqs:
                out = []
                for r in rows:
                    chars = list(r[2])
                    rng2.shuffle(chars)
                    out.append(dna_3mer_counts("".join(chars)))
                return out
            out = []
            for r in rows:
                key = id(r)
                if key not in cache:
                    cache[key] = dna_3mer_counts(r[2])
                out.append(cache[key])
            return out
        y_train = [r[3] for r in train_rows]
        if shuffle_labels:
            y_train = y_train[:]
            rng2.shuffle(y_train)
        model = MultinomialNB().fit(feats(train_rows), y_train)
        return metrics([r[3] for r in test_rows], model.predict_score(feats(test_rows)))

    train = [r for r in data if r[4] == "train"]
    hold = [r for r in data if r[4] == "holdout"]
    holdout = run(train, hold)

    rng_split = random.Random(SEED + 1)
    idx = list(range(len(data)))
    rng_split.shuffle(idx)
    cut = int(0.75 * len(idx))
    random_split = run([data[i] for i in idx[:cut]], [data[i] for i in idx[cut:]])

    # GC only model on the chromosome holdout.
    gc_frac = lambda rows: [(r[2].count("G") + r[2].count("C")) / len(r[2]) for r in rows]
    gc_model = GaussianNB1D().fit(gc_frac(train), [r[3] for r in train])
    gc_only = metrics([r[3] for r in hold], gc_model.predict_score(gc_frac(hold)))

    label_aucs, seq_aucs = [], []
    for rep in range(20):
        label_aucs.append(run(train, hold, shuffle_labels=True,
                              rng2=random.Random(SEED + 100 + rep))["auc"])
        seq_aucs.append(run(train, hold, shuffle_seqs=True,
                            rng2=random.Random(SEED + 200 + rep))["auc"])
    return {
        "data": "labelled synthetic DNA, not a real genome",
        "motif_planted_in_positive_windows": motif,
        "motif_copies_per_positive_window": 6,
        "window_length_bp": 400, "windows_per_chromosome": 150,
        "train_chromosomes_gc_target": train_gc,
        "holdout_chromosomes_gc_target": hold_gc,
        "n_train_windows": len(train), "n_holdout_windows": len(hold),
        "kmer3_chromosome_holdout": holdout,
        "kmer3_random_window_split": random_split,
        "gc_only_chromosome_holdout": gc_only,
        "shuffled_train_labels_control": summarise_control(label_aucs, holdout["auc"]),
        "shuffled_sequences_control": summarise_control(seq_aucs, holdout["auc"]),
    }


# ---- B. Real yeast protein cluster holdout (local public non-human) ----
def yeast():
    path = os.path.join(HERE, "..", "biology", "real_yeast_proteins.tsv")
    with open(path) as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    for r in rows:
        r["y"] = 1 if "mitochondrial" in r["labels"].split(";") else 0

    cache = {}

    def run(train_rows, test_rows, shuffle_labels=False, shuffle_seqs=False, rng2=None):
        def feats(rs):
            if shuffle_seqs:
                out = []
                for r in rs:
                    chars = list(r["sequence"])
                    rng2.shuffle(chars)
                    out.append(protein_2mer_counts("".join(chars)))
                return out
            out = []
            for r in rs:
                key = id(r)
                if key not in cache:
                    cache[key] = protein_2mer_counts(r["sequence"])
                out.append(cache[key])
            return out
        y_train = [r["y"] for r in train_rows]
        if shuffle_labels:
            y_train = y_train[:]
            rng2.shuffle(y_train)
        model = MultinomialNB().fit(feats(train_rows), y_train)
        return metrics([r["y"] for r in test_rows], model.predict_score(feats(test_rows)))

    clusters = sorted(set(r["cluster"] for r in rows))
    rng_c = random.Random(SEED + 2)
    rng_c.shuffle(clusters)
    test_clusters = set(clusters[:int(0.20 * len(clusters))])
    train = [r for r in rows if r["cluster"] not in test_clusters]
    test = [r for r in rows if r["cluster"] in test_clusters]
    cluster_holdout = run(train, test)

    rng_r = random.Random(SEED + 3)
    idx = list(range(len(rows)))
    rng_r.shuffle(idx)
    cut = int(0.80 * len(idx))
    random_split = run([rows[i] for i in idx[:cut]], [rows[i] for i in idx[cut:]])

    label_aucs, seq_aucs = [], []
    for rep in range(20):
        label_aucs.append(run(train, test, shuffle_labels=True,
                              rng2=random.Random(SEED + 300 + rep))["auc"])
        seq_aucs.append(run(train, test, shuffle_seqs=True,
                            rng2=random.Random(SEED + 400 + rep))["auc"])
    return {
        "data": "real local public non-human: 500 reviewed Saccharomyces cerevisiae "
                "S288c proteins, ../biology/real_yeast_proteins.tsv, no chromosome field",
        "label": "coarse mitochondrial keyword label already in local TSV",
        "n_proteins": len(rows), "n_positive_total": sum(r["y"] for r in rows),
        "n_clusters_total": len(clusters),
        "n_train_proteins": len(train), "n_test_proteins": len(test),
        "n_test_clusters": len(test_clusters),
        "note": "491 clusters for 500 proteins, so clusters are near singletons and "
                "this holdout is close to a random split. It is not a chromosome holdout.",
        "kmer2_cluster_holdout": cluster_holdout,
        "kmer2_random_split": random_split,
        "shuffled_train_labels_control": summarise_control(label_aucs, cluster_holdout["auc"]),
        "shuffled_sequences_control": summarise_control(seq_aucs, cluster_holdout["auc"]),
    }


def main():
    results = {
        "lane": "Great Mysteries Lab lane 11, bioinformatics",
        "ai_declared": "AI assistance from Muse (Meta AI) used for code and drafting, "
                       "directed by Muhammad Haseem Ajaz",
        "status": {"solved": 0, "claims": 0, "earnings_usd": 0, "posted": False},
        "human_genetic_data_used": False,
        "blocker": "No chromosome annotated DNA is already local in the lab folders, "
                   "so a real chromosome holdout cannot be run from local data. "
                   "Synthetic DNA is labelled synthetic. Real local data is yeast "
                   "protein only, with no chromosome field.",
        "seed": SEED,
        "synthetic_chromosome_holdout": synthetic(),
        "real_yeast_cluster_holdout": yeast(),
        "falsifier": "The transferable motif signal reading is falsified if, on a "
                     "pre-registered untouched held out chromosome, 3-mer AUC is at or "
                     "below the shuffled label control maximum, or GC only matches or "
                     "beats the k-mer model. The yeast reading is falsified the same "
                     "way against its shuffled controls.",
        "next_criterion": "Obtain a licence clear public non-human genome with "
                          "chromosome annotation into the lab folder, pre-register one "
                          "held out chromosome before fitting, and require AUC above "
                          "0.70, above the shuffled label 95th percentile, and at least "
                          "0.05 above GC only, before any biological claim. Until then "
                          "solved 0, claims 0, $0.",
    }
    with open(os.path.join(HERE, "results.json"), "w") as handle:
        json.dump(results, handle, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
