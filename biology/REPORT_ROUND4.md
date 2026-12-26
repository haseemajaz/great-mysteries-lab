# Great Mysteries Lab, biology round four

Directed by Muhammad Haseem Ajaz. AI assistance from Muse (Meta AI) was
used for search, code and drafting, and is declared openly. Haseem is
the author and director. Muse is a declared tool, not an author.

## Accounting first

- Solved: 0
- Claims made: 0
- Money spent: $0
- Money earned: $0
- Public posts by this lane: 0, the parent declares
- Verification level: Level 1 computational benchmark on real data,
  plus a pre-registered kill-check protocol. No discovery.

## GLTP kill checks: protocol built and validated, sequence blocked

The three cheap checks from round three are now code, with verdicts
fixed before any candidate sequence is seen, in gltp_kill_checks.py:

1. Length: standalone GLTP 200 to 250 amino acids passes, 150 to 350
   weakens, outside kills standalone framing. Human GLTP is 209,
   fungal HET-C2 is 208 to 209, CPTP 214, from family literature
   checked 26 Dec 2026.
2. Transmembrane: soluble GLTP has zero predicted spans. Three or
   more predicted spans, polytopic, kills the soluble transfer
   hypothesis. Span caller is a Kyte-Doolittle window 19 scan,
   threshold 1.6, merged spans at least 15 residues.
3. Recognition centre: sequence motif DxxxNxxK, then W, then H in
   order, the GLTP superfamily signature, plus Trp or Tyr in the
   last 30 residues. Missing centre kills.

The A0A9X6NC32 sequence itself is still not obtainable through
allowed routes. Searches on 26 Dec 2026 return only the tardigrade
dark proteome preprint, GitHub code search returns zero hits, and
per-protein length, topology and motif residues sit in supplementary
tables not accessible as text. The preprint data availability names
UniProt proteome UP000192578 as the public source. One download in
Haseem Chrome, the UniProt entry or proteome FASTA, unblocks the
verdict, and the script then runs in seconds:
python3 gltp_kill_checks.py sequence.fasta

Validation done instead, honestly labelled:

- Synthetic controls: a motif-bearing soluble construct passes motif
  and topology, a polytopic construct with 4 predicted spans is
  killed, a motif-free construct is killed. The caller behaves as
  pre-registered.
- Real negative controls, our 500 reviewed yeast proteins: motif
  alone matches 17 of 500, a 3.4 percent false positive rate, so
  motif alone proves little. Zero predicted TM spans in 345 of 500,
  polytopic in 50, length 200 to 250 in 35. All three checks
  together pass in 0 of 500 yeast proteins. The combined protocol
  is specific on this control set, which is what a kill check needs.

Verdict on A0A9X6NC32 today: neither kill nor keep. Hypothesis stays
downgraded at an estimated 26 of 40, no lab spend, until the sequence
is fetched. Anyone claiming a verdict without the sequence is
guessing, and this lane does not guess.

## Yeast model: small further gain, selection bias stated

Same 217 labelled real yeast proteins, same 4-fold cluster-hash
out-of-fold protocol, fixed threshold 0.30 primary. Round three best
logistic rich OOF micro F1 0.4082 reproduced exactly at lambda 3.

| Model | OOF micro F1 at 0.30 | Macro F1 | Precision | Recall |
|---|---|---|---|---|
| Logistic rich lambda 0.3 | 0.3788 | 0.2832 | 0.3227 | 0.4587 |
| Logistic rich lambda 1 | 0.4039 | 0.3148 | 0.3810 | 0.4298 |
| Logistic rich lambda 3, round three | 0.4082 | 0.3101 | 0.4074 | 0.4091 |
| Logistic rich lambda 10 | 0.4206 | 0.3277 | 0.4046 | 0.4380 |
| Logistic rich lambda 30 | 0.4177 | 0.3385 | 0.3653 | 0.4876 |
| Logistic extra features lambda 10 | 0.3787 | 0.2756 | 0.3904 | 0.3678 |
| Standardised rich kNN | 0.3748 | 0.3026 | 0.3585 | 0.3926 |
| Probability blend 0.7 logistic, 0.3 kNN | 0.4237 | 0.3180 | 0.4348 | 0.4132 |

Honest reading:

- Stronger regularisation helps a little: lambda 10 gives 0.4206
  against 0.4082. The probability blend gives 0.4237. Both gains are
  small, about 0.013 to 0.016, on 217 proteins.
- These variants were selected by looking at the same OOF numbers,
  so the best-of-many figure is optimistic. Treat 0.42 as an upper
  estimate for this dataset and label scheme, not a stable gain.
  Nested tuning or new data is needed to confirm.
- Extra features failed: grouped tripeptides, hydrophobicity
  autocorrelation and composition extras dropped OOF F1 to 0.3532
  to 0.3787. More features, same small data, worse model. Recorded.
- Rank-normalised blends failed at fixed threshold, F1 0.194 to
  0.205, because rank scores sit above 0.30 for most proteins.
  Their sweeps, 0.3608 to 0.3750, still lose. Recorded as failure.
- Still weak in absolute terms. Kinase, ATPase and phosphatase
  remain the hard labels. GO labels remain blocked by the same one
  download named in round three.

## Next step

1. One download in Haseem Chrome: A0A9X6NC32 UniProt entry or
   UP000192578 proteome FASTA, plus the yeast GO and InterPro TSV.
   Then the GLTP verdict runs immediately and GO labels replace
   keyword categories.
2. Confirm lambda 10 and the probability blend by nested tuning or
   on the GO-labelled set, protocol fixed in advance.
3. No biology claim until then.

## Files

- gltp_kill_checks.py, pre-registered checks, rerunnable on a FASTA.
- gltp_kill_checks_results.json, synthetic and yeast control results.
- improve_round4.py, OOF variants, rerunnable.
- results_round4.json, all metrics including per-label F1.
- REPORT_ROUND4.md, this file.

## AI declaration

AI assistance from Muse (Meta AI) was used for literature search,
data route checking, code and drafting. Muhammad Haseem Ajaz directed
the work, chose the target and set the verification standard. All
numbers come from saved files in this folder or the cited sources,
and failures are reported as failures.
