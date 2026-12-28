# Neuromorphic computing, first attack (lane 9)

Accounting: solved 0, claims 0, spent $0, earned $0. Local only,
nothing posted by this lane.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for code, computation and drafting. Haseem chooses
the problems and approves every claim.

## Question and setup, 29 Dec 2026

Does a spiking neural network (SNN) beat an artificial neural network
(ANN) on energy at matched accuracy on the same task, and where does
the tradeoff break?

Task: clearly labelled synthetic 8x8 pattern classification, 10
classes, 3 sub-prototypes per class, pixel flips, gain and background
noise, 2,500 train and 1,000 test. Chance is 10 percent, majority
class 11.8 percent. Static rate coding is close to a worst case for an
SNN because the input has no temporal structure, and the task is easy.
Both limits bind every number below.

Method: ANN 64-128-10, ReLU, Adam in pure NumPy, 3 seeds, test
accuracy 97.70 percent (sd 0.24). The SNN is an ANN-to-SNN conversion
using the identical weights: integrate-and-fire hidden neurons (leak
factor 1, reset by subtraction, at most one spike per step), threshold
theta at the 99.5th percentile of train hidden activations (about
3.32), deterministic accumulator rate encoding of the input, output
layer a non-spiking integrator read by argmax. No Poisson randomness,
so runs are reproducible exactly.

Energy is a proxy, not a hardware measurement: ANN multiply-accumulate
at 4.6 pJ, SNN synaptic operation (one accumulate per spike per
non-zero outgoing weight) at 0.9 pJ, the 45 nm figures from Horowitz
(ISSCC 2014). Raw operation counts are in results.json so the result
can be re-priced. A second ratio adds one neuron update per input and
hidden neuron per time step, a cost many papers omit.

Candidate claim C was fixed in experiment.py before results were read:
some swept configuration reaches at least ANN accuracy minus 1
percentage point with synaptic energy at most 0.5 times the ANN.

## Results: simulation length is the whole story

ANN baseline: 9,472 MACs, 43,571 pJ proxy, 97.70 percent.

| T steps | SNN acc % | gap pp | SOPs/sample | energy ratio | ratio with neuron updates |
|---:|---:|---:|---:|---:|---:|
| 2 | 61.67 | -36.03 | 2,350 | 0.049 | 0.056 |
| 3 | 96.73 | -0.97 | 4,976 | 0.103 | 0.115 |
| 5 | 97.67 | -0.03 | 9,379 | 0.194 | 0.214 |
| 10 | 98.03 | +0.33 | 21,026 | 0.434 | 0.474 |
| 25 | 97.80 | +0.10 | 60,267 | 1.245 | 1.344 |
| 50 | 97.70 | 0.00 | 125,075 | 2.584 | 2.782 |
| 100 | 97.70 | 0.00 | 255,186 | 5.271 | 5.668 |

Claim C passes on this task: T=3 is just inside the accuracy bar at
0.103 times the ANN energy proxy, and T=5 is robustly matched
(-0.03 pp) at 0.194 times. But read the operation counts, not only
the ratio. At T=5 the SNN does 9,379 SOPs against the ANN's 9,472
MACs, almost the same count, so nearly all of the 5x energy win is
the assumed accumulate-versus-multiply price ratio (0.9 against
4.6 pJ), not fewer operations. Break-even at T=5 is an accumulate
price of about 1.01 times a MAC: if routing, memory access and neuron
updates push the true per-SOP cost near the per-MAC cost, the win
vanishes. At T=3 the break-even is 1.90 times, but accuracy there is
borderline against the bar. And the window is narrow: by T=25 the
SNN uses 1.25 times the ANN energy for the same accuracy, and longer
simulation only gets worse, because rate coding pays linearly in T
for precision this task does not need. The accuracy cliff between
T=2 (61.67 percent) and T=3 (96.73 percent) shows how little temporal
precision an easy static task needs, which flatters the SNN.

## Sparsity sweeps: threshold and pruning do not rescue long T

Threshold sweep at T=25, theta multiplier lambda:

| lambda | acc % | hidden spikes/sample | SOPs | energy ratio |
|---:|---:|---:|---:|---:|
| 0.5 | 97.07 | 1,380 | 66,492 | 1.373 |
| 1 | 97.80 | 758 | 60,267 | 1.245 |
| 2 | 97.83 | 356 | 56,249 | 1.162 |
| 4 | 97.93 | 155 | 54,238 | 1.120 |
| 8 | 97.43 | 56 | 53,247 | 1.100 |

Raising the threshold 8x cuts hidden spikes 13.6x and even helps
accuracy slightly up to lambda 4, yet total SOPs fall only 12
percent. The reason is accounting, not dynamics: the input layer is
52,689 of 60,267 SOPs at T=25 (87 percent), because 412 input spikes
each fan out to 128 hidden neurons. Hidden sparsity cannot fix an
input-encoding cost. Any energy claim for a converted dense network
that reports only hidden firing rates is hiding the dominant term.

Weight sparsity sweep at T=25, magnitude pruning of the first layer
applied identically to ANN and SNN, no retraining:

| sparsity | ANN acc % | SNN acc % | ANN pJ | SNN pJ | SNN/ANN |
|---:|---:|---:|---:|---:|---:|
| 0 | 97.70 | 97.80 | 43,571 | 54,240 | 1.245 |
| 0.50 | 97.10 | 97.43 | 24,730 | 30,478 | 1.232 |
| 0.75 | 94.73 | 95.10 | 15,309 | 18,330 | 1.197 |
| 0.90 | 84.10 | 84.43 | 9,655 | 10,068 | 1.043 |
| 0.95 | 69.27 | 69.77 | 7,774 | 6,932 | 0.892 |
| 0.99 | 31.23 | 31.83 | 6,265 | 4,333 | 0.692 |

Pruning helps both models almost equally and the SNN-to-ANN energy
ratio stays above 1 until sparsity 0.95, where accuracy has already
collapsed to about 70 percent. Sparsity is not a specifically
neuromorphic advantage in this setup; a sparse ANN captures it too.
The SNN tracks the pruned ANN within 0.6 pp at every level, which is
the conversion working as intended.

## Exact checks, all pass

- Integrate-and-fire under constant current in exact rational
  arithmetic: spike count equals floor(T x I / theta) and residual
  membrane equals T x I minus count x theta, over a grid of currents,
  thresholds and horizons where the one-spike cap does not bind.
- Leaky neuron without spikes matches the geometric series
  I (1 - alpha^T) / (1 - alpha) to 1e-12.
- Zero weights give zero hidden spikes; zero input gives zero input
  spikes.
- Deterministic encoder count is within 1 of T x rate for every
  feature and test sample.
- SOP count recounted by explicit loops matches the vectorised count;
  ANN MAC count recounted from non-zero weights.
- SNN output weights equal ANN weights times theta to 1e-12, so the
  comparison really is the same network.
- Convergence: at T=500 on 200 test samples, SNN logits match ANN
  logits with mean absolute difference 0.052, max 1.890, inside the
  derived bound 2.869 that includes quantisation and threshold
  clipping (0.51 percent of hidden activations exceed theta and are
  rate-capped, which is why the max difference does not go to zero).
- Deterministic rerun gives identical spike counts.

## Verdict, falsifier and next criterion

Verdict: on an easy static task, a converted SNN can match ANN
accuracy at about one fifth of the synaptic energy proxy, but only
inside a short simulation window (T of 3 to 10), only under a
favourable accumulate-versus-multiply price ratio, and with operation
counts no better than the ANN at the robust operating point. This is
not evidence of a general neuromorphic energy advantage, and no such
claim is made. Solved 0, claims 0.

Falsifier: the energy win is falsified for this setup if the true
all-in cost per synaptic operation (accumulate plus routing, memory
and neuron update) reaches about 1.01 times the all-in MAC cost at
T=5, or 1.90 times at the borderline T=3. It is also falsified as a
general claim if, on a harder task, matched accuracy needs T of 25 or
more, where this same network already loses by 1.25x.

Next criterion, fixed here: repeat on a real dataset obtained through
an allowed route (MNIST or Fashion-MNIST) and on one temporal or
event-style task where spike timing carries information, with a
directly trained SNN (surrogate gradient, spike-count penalty) beside
the conversion, Poisson encoding as well as deterministic, neuron
updates counted, 3 seeds. The lane conclusion upgrades only if some
configuration holds accuracy within 1 pp of the same-size ANN at
0.5 times the energy proxy or less under those harsher conditions.
Otherwise the standing conclusion is that the win above is an
artefact of an easy static task plus a price ratio.

Files: experiment.py, results.json, run.log.
