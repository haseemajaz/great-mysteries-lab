"""Three cheap GLTP kill checks for A0A9X6NC32, ready to run.

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI)
declared. Usage: python3 gltp_kill_checks.py sequence.fasta
Pre-registered verdicts from round three:
  length: standalone GLTP domain 200 to 250 aa. Outside 150 to 350
    weakens, far outside kills standalone GLTP framing.
  transmembrane: soluble GLTP has zero TM helices. Polytopic
    (3 or more predicted spans) kills soluble transfer hypothesis.
  recognition centre: GLTP motif DxxxNxxK ... W ... H in sequence
    order, plus a Trp or Tyr near C terminus. Missing centre kills.
Sequence not obtainable through allowed routes on 26 Dec 2026, so
this script is validated on labelled synthetic controls and on the
real yeast set as a negative-control distribution.
"""
import json
import re
import sys
import numpy as np
from improve_round3 import HYDRO, IDX

MOTIF = re.compile(r"D...N..K.{10,120}W.{5,80}H")

def tm_spans(seq, window=19, threshold=1.6):
    s = [c for c in seq if c in IDX]
    if len(s) < window:
        return 0, []
    h = np.array([HYDRO[c] for c in s])
    cs = np.convolve(h, np.ones(window) / window, mode="valid")
    spans, in_span = [], False
    for i, v in enumerate(cs):
        if v > threshold and not in_span:
            start, in_span = i, True
        elif v <= threshold and in_span:
            spans.append([start, i + window]); in_span = False
    if in_span:
        spans.append([start, len(s)])
    # merge overlaps, drop spans shorter than 15
    merged = []
    for sp in spans:
        if merged and sp[0] <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], sp[1])
        else:
            merged.append(sp)
    merged = [sp for sp in merged if sp[1] - sp[0] >= 15]
    return len(merged), merged

def check(name, seq):
    seq = "".join(c for c in seq.upper() if c in IDX)
    n_tm, spans = tm_spans(seq)
    m = MOTIF.search(seq)
    cterm_aromatic = any(c in "WY" for c in seq[-30:])
    verdicts = {
        "length_aa": len(seq),
        "length_pass_200_250": 200 <= len(seq) <= 250,
        "length_weak_150_350": 150 <= len(seq) <= 350,
        "tm_spans_predicted": n_tm, "tm_span_ranges": spans,
        "soluble_pass_zero_tm": n_tm == 0,
        "polytopic_kill": n_tm >= 3,
        "recognition_motif_found": bool(m),
        "recognition_motif_span": [m.start(), m.end()] if m else None,
        "cterm_trp_tyr": cterm_aromatic,
    }
    if verdicts["polytopic_kill"] or not m:
        verdicts["verdict"] = "KILL soluble GLTP transfer hypothesis"
    elif verdicts["length_pass_200_250"] and n_tm == 0 and cterm_aromatic:
        verdicts["verdict"] = "KEEP, all three cheap checks pass"
    else:
        verdicts["verdict"] = "WEAKEN, reframe before lab spend"
    return {"name": name, **verdicts}

def read_fasta(path):
    name, seq, out = None, [], []
    for line in open(path):
        line = line.strip()
        if line.startswith(">"):
            if name: out.append((name, "".join(seq)))
            name, seq = line[1:].split()[0], []
        elif line:
            seq.append(line)
    if name: out.append((name, "".join(seq)))
    return out

if __name__ == "__main__":
    if len(sys.argv) > 1:
        results = [check(n, s) for n, s in read_fasta(sys.argv[1])]
    else:
        # labelled synthetic controls: motif-bearing soluble-length
        # construct, polytopic construct, motif-free construct
        filler = "AEKLSQNT" * 12
        synthetic_keep = filler[:48] + "DAAANA AK".replace(" ", "") + filler[:40] + "W" + filler[:30] + "H" + filler[:40] + "Y"
        synthetic_poly = ("AILMFVW" * 6 + "DEKR" * 4) * 4
        synthetic_nomatch = filler * 3
        results = [check("synthetic_keep_control", synthetic_keep),
                   check("synthetic_polytopic_control", synthetic_poly),
                   check("synthetic_no_motif_control", synthetic_nomatch)]
        # negative control distribution on real yeast proteins
        yeast = read_fasta("real_yeast_uniprot.fasta")
        ychecks = [check(n, s) for n, s in yeast]
        results.append({"yeast_negative_controls": len(ychecks),
                        "motif_found": sum(c["recognition_motif_found"] for c in ychecks),
                        "zero_tm": sum(c["soluble_pass_zero_tm"] for c in ychecks),
                        "polytopic": sum(c["polytopic_kill"] for c in ychecks),
                        "length_200_250": sum(c["length_pass_200_250"] for c in ychecks),
                        "all_three_pass": sum(c["verdict"].startswith("KEEP") for c in ychecks)})
    print(json.dumps(results, indent=2))
    with open("gltp_kill_checks_results.json", "w") as fh:
        json.dump(results, fh, indent=2)
