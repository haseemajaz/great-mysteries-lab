"""Generate a clearly synthetic protein TSV for harness testing only.

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI).

These sequences are invented. Labels use a SYN prefix so they can never be
mistaken for real Gene Ontology terms. Performance on this file says the
harness runs and the split logic works. It says nothing about biology.
"""
import csv
import random

AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"

# Each synthetic function class has a composition bias and a motif.
# Cluster variants mutate the motif, so a homology-aware split is harder
# than a random split, which is the point of the demonstration.
CLASSES = {
    "SYN:0001_enzyme_like": {"bias": "GHSTDE", "motif": "GHSxG"},
    "SYN:0002_binding_like": {"bias": "WYFRK", "motif": "WxxR"},
    "SYN:0003_membrane_like": {"bias": "AILMVF", "motif": "AILxAIL"},
    "SYN:0004_structural_like": {"bias": "GPAS", "motif": "GxxGxxG"},
}


def mutate_motif(motif, rng, rate=0.25):
    out = []
    for char in motif:
        if char == "x" or rng.random() < rate:
            out.append(rng.choice(AMINO_ACIDS))
        else:
            out.append(char)
    return "".join(out)


def make_sequence(label, cluster_variant, rng):
    spec = CLASSES[label]
    length = rng.randint(120, 260)
    pool = AMINO_ACIDS + spec["bias"] * 3
    seq = [rng.choice(pool) for _ in range(length)]
    motif = mutate_motif(spec["motif"], rng, rate=0.15 + 0.1 * cluster_variant)
    for _ in range(rng.randint(1, 3)):
        pos = rng.randint(0, length - len(motif))
        seq[pos:pos + len(motif)] = list(motif)
    # Random point noise so near duplicates do not leak the answer.
    for i in range(length):
        if rng.random() < 0.08:
            seq[i] = rng.choice(AMINO_ACIDS)
    return "".join(seq)


def main(path="synthetic_proteins.tsv", n=600, seed=20261226):
    rng = random.Random(seed)
    labels = list(CLASSES)
    rows = []
    for i in range(n):
        label = labels[i % len(labels)]
        cluster_id = f"{label.split('_')[0]}_cluster_{rng.randint(0, 11)}"
        variant = int(cluster_id.rsplit("_", 1)[1]) % 3
        protein_labels = [label]
        if rng.random() < 0.15:
            extra = rng.choice([x for x in labels if x != label])
            protein_labels.append(extra)
        rows.append({
            "accession": f"SYNPROT{i:04d}",
            "sequence": make_sequence(label, variant, rng),
            "labels": ";".join(protein_labels),
            "reviewed": "true" if rng.random() < 0.4 else "false",
            "cluster": cluster_id,
            "date": str(rng.randint(2018, 2026)),
        })
    # Add unlabelled rows, the dark proteome stand-ins. Never scored.
    for j in range(60):
        label = rng.choice(labels)
        rows.append({
            "accession": f"SYNUNKNOWN{j:04d}",
            "sequence": make_sequence(label, 1, rng),
            "labels": "",
            "reviewed": "false",
            "cluster": f"unknown_cluster_{rng.randint(0, 9)}",
            "date": "2026",
        })
    rng.shuffle(rows)
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(
            handle, delimiter="\t",
            fieldnames=["accession", "sequence", "labels", "reviewed", "cluster", "date"],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {path}: {len(rows)} rows, {n} labelled, 60 unlabelled, seed={seed}")


if __name__ == "__main__":
    main()
