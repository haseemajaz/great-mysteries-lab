"""Build a real yeast protein dataset for the baseline harness.

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for code and drafting. Public sequences and annotation only.

Source: real_yeast_uniprot.fasta in this folder, 500 reviewed
Saccharomyces cerevisiae S288c UniProtKB/Swiss-Prot entries, obtained
26 Dec 2026 through the GitHub connector from
dimiboeckaerts/ProteinLanguageWorkshop, file uniprot_yeast.fasta
(MIT licensed repository, sequences originally UniProt, CC BY 4.0).
UniProt REST was also checked by browser search and open on the same
day and confirmed reviewed yeast entries carry GO terms and InterPro
cross references under CC BY 4.0, but the full GO label table could not
be saved through the allowed routes, see REPORT_ROUND2.md.

Labels here are therefore coarse function categories derived by fixed
keyword rules from the UniProt protein name in each FASTA header. They
are real annotation, not GO terms, and they are incomplete: a protein
with no keyword match is unlabelled here even though UniProt knows
more about it. The model sees sequence only, never the name, so there
is no name leakage into features. Label incompleteness will depress
precision, because some true functions are missing from the label set.

Homology clusters: connected components of proteins whose 3-mer cosine
similarity is at least 0.60. This is a homology proxy, not a true
family assignment. The harness cluster split then keeps every cluster
entirely in train or test.
"""
import csv
import math
import re
from collections import Counter

CATEGORIES = {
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
}


def parse_fasta(path):
    rows = []
    header = None
    seq_parts = []
    with open(path) as handle:
        for line in handle:
            line = line.strip()
            if line.startswith(">"):
                if header:
                    rows.append((header, "".join(seq_parts)))
                header = line[1:]
                seq_parts = []
            elif line:
                seq_parts.append(line)
    if header:
        rows.append((header, "".join(seq_parts)))
    parsed = []
    for header, sequence in rows:
        match = re.match(r"sp\|([^|]+)\|(\S+) (.+?) OS=", header)
        if not match:
            continue
        accession, entry, name = match.groups()
        labels = [cat for cat, pattern in CATEGORIES.items()
                  if re.search(pattern, name, re.IGNORECASE)]
        parsed.append({
            "accession": accession,
            "entry": entry,
            "name": name,
            "sequence": sequence,
            "labels": labels,
        })
    return parsed


def kmer_vector(sequence, k=3):
    counts = Counter(sequence[i:i + k] for i in range(len(sequence) - k + 1))
    norm = math.sqrt(sum(v * v for v in counts.values())) or 1.0
    return {key: value / norm for key, value in counts.items()}


def cosine_sparse(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(value * b.get(key, 0.0) for key, value in a.items())


def cluster_rows(rows, threshold=0.60):
    parent = list(range(len(rows)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    vectors = [kmer_vector(r["sequence"]) for r in rows]
    edges = 0
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if cosine_sparse(vectors[i], vectors[j]) >= threshold:
                edges += 1
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[ri] = rj
    groups = {}
    for i, row in enumerate(rows):
        groups.setdefault(find(i), []).append(i)
    ordered = sorted(groups.values(), key=lambda g: (-len(g), rows[g[0]]["accession"]))
    for number, group in enumerate(ordered):
        for i in group:
            rows[i]["cluster"] = f"cluster_{number:03d}"
    return ordered, edges


def main():
    rows = parse_fasta("real_yeast_uniprot.fasta")
    groups, edges = cluster_rows(rows)
    with open("real_yeast_proteins.tsv", "w", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["accession", "sequence", "labels", "reviewed", "cluster", "date"])
        for row in rows:
            writer.writerow([row["accession"], row["sequence"],
                             ";".join(row["labels"]), "true", row["cluster"], ""])
    labelled = [r for r in rows if r["labels"]]
    counts = Counter(label for r in rows for label in r["labels"])
    sizes = sorted((len(g) for g in groups), reverse=True)
    print(f"rows={len(rows)} labelled={len(labelled)} unlabelled={len(rows) - len(labelled)}")
    print(f"label_counts={dict(sorted(counts.items()))}")
    print(f"clusters={len(groups)} similarity_edges={edges} largest_clusters={sizes[:10]}")
    print(f"multi_member_clusters={sum(1 for s in sizes if s > 1)} "
          f"proteins_in_multi={sum(s for s in sizes if s > 1)}")


if __name__ == "__main__":
    main()
