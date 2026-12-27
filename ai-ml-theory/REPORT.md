# AI and ML theory, first attack

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
AI assistance declared. Haseem is author and director, Muse is the
declared AI tool for code, computation and drafting.

## Question

Can two known deep learning phenomena, grokking and double descent,
be reproduced in small exact-metric experiments with only NumPy?

## Grokking, modular addition

Setup: task (a + b) mod 53, all 2,809 pairs, train fraction 0.4
(1,123 train, 1,686 test, seed 7). One-hidden-layer ReLU MLP,
hidden 128, sparse one-hot first layer, full-batch AdamW,
learning rate 0.01, weight decay 2.0, 3,000 steps.

| step | train acc | train loss | test acc | test loss |
|---:|---:|---:|---:|---:|
| 1 | 0.0419 | 3.9279 | 0.0101 | 4.0041 |
| 50 | 0.8388 | 1.7802 | 0.0000 | 6.2939 |
| 100 | 1.0000 | 0.6936 | 0.0000 | 7.1788 |
| 500 | 1.0000 | 0.2323 | 0.0558 | 3.9775 |
| 1000 | 1.0000 | 0.1746 | 0.2005 | 3.0356 |
| 2000 | 1.0000 | 0.1280 | 0.4870 | 2.2276 |
| 3000 | 1.0000 | 0.0999 | 0.7171 | 1.6434 |

Verdict: delayed generalisation reproduced in direction. Train
accuracy reaches 1.0 by step 100 while test accuracy is exactly 0,
then test accuracy climbs to 0.7171 by step 3,000 with no new data.
This is partial grokking, not the near-1.0 test accuracy of the
original reports. Longer training, stronger weight decay or a
transformer may complete it. Earlier failed settings are recorded
in the run history: large initialisation memorised with test
accuracy 0 through step 500.

## Double descent, random ReLU features

Setup: n = 200 train, input dimension 50, linear teacher, label
noise sd 0.5, clean test set 2,000, random ReLU features, ridge
lambda 1e-6, 5 repetitions per width, mean reported.

| width | train MSE | clean test MSE |
|---:|---:|---:|
| 10 | 1.2497 | 1.0180 |
| 50 | 0.5424 | 0.7153 |
| 100 | 0.2566 | 0.7965 |
| 150 | 0.1028 | 1.4190 |
| 180 | 0.0368 | 3.5046 |
| 200 | 8.84e-09 | 83.1493 |
| 220 | 1.16e-12 | 3.8613 |
| 300 | 9.72e-15 | 0.7668 |
| 500 | 6.26e-16 | 0.3444 |
| 1000 | 7.26e-17 | 0.1981 |
| 2000 | 1.20e-17 | 0.1529 |

Verdict: double descent reproduced exactly in shape. Test MSE
falls to 0.7153 at width 50, peaks at 83.1493 at the interpolation
threshold width 200 = n, then falls again to 0.1529 at width 2,000,
below every under-parameterised width, while train MSE stays at
numerical zero. Peak height is seed-sensitive (sd 60.58 at width
200), stated plainly.

## Limits

One seed for grokking, synthetic teacher for double descent, no
claim about real data, transformers, or why grokking happens.
Reproduction only, no new theory.

## Next criterion

Grokking run to test accuracy above 0.95 with weight decay and
seed sweep fixed in advance, or report the MLP ceiling. Double
descent with label noise sweep and epoch-wise descent at fixed
width.

Files: experiment.py, results.json, run.log.
