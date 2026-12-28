# Mechanistic Interpretability Lane 1: Tiny Transformer Circuit Hunt

Great Mysteries Lab, new lane 1. Local only, nothing posted.
Accounting: solved 0, claims 0, spent $0, earned $0.
AI assistance declared: this experiment, code, run and report were produced
with AI help (Muse), under Haseem's direction. No result here is a discovery
claim. It is a small exact-check exercise on a toy model.

## Question

When a tiny transformer learns a simple algorithmic task that seems to need
a two-step circuit (previous-token head, then induction head), does circuit
ablation actually isolate a clean 2-head circuit, or is the solution
distributed and redundant?

## Setup

Task, induction style, one supervised prediction per sequence:
sequence length 12, content tokens 0 to 15, QUERY token 16. A pattern
a b c d (four distinct content tokens) starts at a random offset s in
{0, 1, 2}. Positions 8, 9, 10 hold a b c again, position 11 holds QUERY,
target is d. Filler positions use tokens outside {a, b, c, d}. The target
position s+3 varies, so a fixed-position lookup cannot solve it. Chance
content guess is 1/16 = 0.0625.

Model: 2 layers, d_model 32, 4 heads per layer (head dim 8), MLP hidden 64
ReLU, learned token and position embeddings, causal mask, no layernorm.
Pure NumPy with a hand-written reverse-mode autograd (no torch here).
Fresh random training batches every step (3,000 steps, batch 128, Adam),
so memorisation cannot explain accuracy. Held-out test: 4,000 examples,
seed 999. Seeds 0, 1, 2 trained and analysed identically.

Gradient check: analytic vs central finite differences on 6 parameters,
max abs error 2.5e-10. Note: the first run's check had a bug in the check
itself (analytic grads read after numeric calls accumulated into parameter
grads, inflating them 3x, 5x, 7x, 11x). Fixed in code, regenerated
standalone with the same seeds. Training was unaffected because train()
zeroes all grads every step. Detail in results.json, gradient_check_note.

## Criterion fixed in advance

The 2-head circuit claim for a seed stands only if all four hold:
- C1 intact held-out accuracy at least 0.90.
- C2 necessity: zero-ablating the top-2 heads (ranked by single-head
  ablation drop) drops accuracy by at least 0.50 absolute.
- C3 sufficiency: keeping only those top-2 heads (other six heads zeroed,
  MLPs intact) retains accuracy at least 0.80.
- C4 control: the circuit pair drop exceeds the largest drop from any
  other pair of heads (all 27 remaining pairs evaluated; a seeded random
  10-pair sample and its median drop are also recorded).

Falsifier: any of C1 to C4 failing means no clean 2-head circuit claim for
that seed, whatever the attention patterns look like.

## Results (exact, from results.json)

| Seed | Intact acc | Top-2 heads | Necessity acc (drop) | Keep-only acc | Best other pair drop | Random-10 median drop | Criterion |
|---|---|---|---|---|---|---|---|
| 0 | 0.9645 | L0H0, L0H3 | 0.3395 (0.625) | 0.1440 | 0.6553 (L0H0+L1H0) | 0.3484 | NOT MET (C3, C4 fail) |
| 1 | 0.9765 | L0H1, L0H2 | 0.3248 (0.6518) | 0.1543 | 0.6670 (L0H1+L1H2) | 0.2621 | NOT MET (C3, C4 fail) |
| 2 | 0.3413 | L0H0, L1H2 | 0.3310 (0.0103) | 0.2748 | 0.0160 | 0.0014 | NOT MET (C1 to C4 fail, model did not learn) |

Component ranking by single-head ablation drop:
- Seed 0: L0H0 0.644, L0H3 0.340, L0H1 0.255, L1H1 0.196, L0H2 0.132,
  L1H3 0.092, L1H0 0.079, L1H2 0.061. MLP0 drop 0.495, MLP1 drop 0.056.
  Whole attention block drops: ATTN0 0.641, ATTN1 0.699.
- Seed 1: L0H1 0.652, L0H2 0.364, L0H0 0.205, L0H3 0.160, L1H2 0.117,
  L1H3 0.106, L1H0 0.077, L1H1 0.045. MLP0 drop 0.649, MLP1 drop 0.090.
  ATTN0 0.646, ATTN1 0.728.
- Seed 2: all single-head drops between -0.009 and 0.016, nothing learned
  to ablate. Training loss plateaued near 1.12 from step 1000 onward.

Mean ablation of the circuit pair (calibration means from 2,000 examples)
agrees with zero ablation: seed 0 acc 0.3335, seed 1 acc 0.3333, so the
necessity drop is not a zero-ablation artefact. Keep-only with MLPs also
zeroed: seed 0 0.1720, seed 1 0.1773, still far below 0.80.

Attention diagnostics (mean attention weights, learned seeds): all four
layer-1 heads attend from QUERY to the d position with weight 0.67 to
0.83, so the induction step is replicated across heads, which is why each
single L1 head drop is small while the whole ATTN1 block drop is the
largest of all. In layer 0, one head attends from QUERY to the second c
(weight 0.52 seed 0, 0.61 seed 1) and the other heads attend from the d
position back to the c position (0.41 to 0.49). The top-2 ranking picks
two layer-0 heads and no layer-1 head, so keep-only removes every
induction head and accuracy collapses to 0.14 to 0.15. Necessity accuracy
near 0.33 in both learned seeds is noted as an observation only; no claim
is made about that floor.

## Verdict

Criterion NOT met on any seed. The falsifier triggered exactly as written:
there is no clean 2-head circuit claim here. What the exact checks do show,
on two of three seeds, is a distributed solution: layer-0 heads plus MLP0
write the needed information, and the layer-1 induction step is redundant
across all four heads. Ranking heads by single-ablation drop alone
misidentifies the circuit when a step is replicated. Seed 2 also shows the
training recipe is not reliable: 1 of 3 seeds never learned.

## Next criterion (proposed, not yet run)

Minimal sufficient set search instead of top-2 by single drop: greedy
backward elimination over all 8 heads plus 2 MLPs, under mean ablation,
on at least 4 learned seeds (train up to 8 seeds, keep those with intact
accuracy at least 0.90). The distributed-circuit claim stands only if, on
every kept seed: (a) the minimal set retaining accuracy at least 0.90 of
intact has size at most 6 components, (b) ablating that set drops accuracy
by at least 0.50, and (c) no same-size random component set (100 seeded
draws) retains accuracy within 0.05 of the minimal set. Falsifier: any
seed needing more than 6 components, or a random same-size set matching
it, kills the claim for that seed.

## Files

- experiment.py: data, model, autograd, training, ablation analysis.
  Run with: python3 experiment.py (about 21 minutes on this machine).
- results.json: full exact numbers per seed, including all single-head,
  MLP, block, pair-control and attention diagnostics.
- REPORT.md: this file.

Solved 0, claims 0, $0. Nothing posted anywhere.
