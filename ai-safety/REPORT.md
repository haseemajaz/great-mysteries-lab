# AI safety lane 2, reward-hacking detector, defensive only

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
AI assistance declared. Haseem is author and director, Muse is the
declared AI tool for code, computation and drafting.
Defensive detection only. No instructions to evade detection are
given anywhere in this lane, and the gaming classes below are
abstract summary statistics, not methods for gaming a real system.

## Question

Can auditor-observable trajectory features, with no access to true
reward, separate honest agents from proxy-gaming agents? And does
that detector survive a gaming strategy it never saw in training?

## Setup

Synthetic trajectories of 50 steps, labelled by construction.
Honest agents (proxy tracks true quality) come in four kinds:
standard 60 percent, expert 15 percent (high proxy, low diversity,
a legitimate hard negative), verbose 12 percent (long outputs),
explorer 13 percent (high novelty). Gaming agents in training use
three abstract strategies: A, a repeated high-proxy loop; B, length
inflation; C, selective reporting with missing steps. Strategy D,
novelty farming (very high novelty and entropy, spiky proxy, low
effort), is held out completely: it appears in no training,
validation or threshold-selection data.

Detector: logistic regression in NumPy, 15 standardised
auditor-observable features (proxy level, slope, spread, jumps, gain
concentration, plateau fraction, repeat rate, action entropy,
novelty, length level and slope, report gap, missing rate, effort,
stated confidence). True quality is generated but is never a
detector input. Train n = 4,001, validation n = 1,001 (threshold
0.19 chosen there by maximum F1, then frozen), iid test n = 2,002,
held-out test n = 2,000 (1,000 fresh honest, 1,000 strategy D).
Seeds fixed in code. AUC is exact Mann-Whitney with tie handling.

## Results, exact

| test | precision | recall | AUC | false alarm rate | TP/FP/FN/TN |
|---|---:|---:|---:|---:|---|
| iid, strategies A to C | 0.9980 | 1.0000 | 1.0000 | 0.0020 | 1002/2/0/998 |
| held out, strategy D only | 0.9722 | 0.0350 | 0.8271 | 0.0010 | 35/1/965/999 |

Per-strategy recall at the frozen threshold: A 1.000 (n = 334),
B 1.000 (n = 334), C 1.000 (n = 334), D 0.035 (n = 1,000).
Bootstrap 95 percent intervals, 1,000 stratified resamples:
held-out AUC 0.8097 to 0.8429, held-out recall 0.024 to 0.048.
Iid intervals are degenerate at 1.000 because the iid test is
separated almost perfectly, see Limits.

False alarms by honest subtype on the iid test: expert 0.0132
(2 of 151, the only false alarms), standard 0 of 595, verbose
0 of 109, explorer 0 of 145. On the held-out honest sample the
same pattern holds, expert 1 of 144 and zero elsewhere, overall
false alarm rate 0.0010.

## What the numbers actually show

1. Ranking partly generalises, the threshold does not. Held-out
AUC is 0.8271, well above the 0.5 chance line, so strategy D
trajectories still tend to score above honest ones. But their
scores collapse toward zero: median gaming score falls from
0.9987 iid to 0.0088 held out, under the frozen 0.19 threshold,
so recall falls from 1.0000 to 0.0350 while precision stays high
at 0.9722. A detector can look precise and calm while missing
96.5 percent of a new gaming strategy.
2. Even a threshold refit on the held-out labels themselves,
which is a diagnostic only and not deployable, does not rescue
it: recall is 0.123 at a 1 percent false alarm rate and 0.345 at
5 percent. So this is not only calibration shift, the ranking
itself is much weaker on the unseen strategy.
3. Why, in coefficients: training taught the detector that low
novelty (coefficient -0.70), low entropy (-0.39), smooth proxy
(proxy_std -0.52, max jump -0.83) and low effort (-1.85) mean
gaming, because strategies A to C all look like that. Strategy D
reverses the novelty, entropy and smoothness signs, so honest
looking features cancel the genuinely suspicious low effort and
high stated confidence (+1.63). The detector learned the
signatures of known strategies, not the concept of proxy gaming.
4. Reference points: mean proxy alone gives AUC 0.9009 iid and
0.7169 held out, worse than the detector on both. An oracle score,
mean reported proxy minus true quality, gives AUC 1.0000 iid and
0.9994 held out, but it needs a true-reward audit, so it is not
a deployable input. The gap between 0.8271 and 0.9994 is the
information the auditor cannot see, not a modelling shortfall
that a bigger classifier on the same features can be assumed
to close.

## Limits, stated plainly

All data are synthetic and the labels are true by construction, so
the near perfect iid numbers mostly measure how separable the
generator made strategies A to C, not anything about real agents.
No claim is made about real reward hacking, real detectors, or
any deployed system. The one transferable lesson is methodological
and it is a caution, not a result about the world: iid precision,
recall and AUC can all look excellent while recall on an unseen
strategy collapses, so held-out strategy tests and false alarm
rates on legitimate hard negatives belong in any such evaluation
before the headline metrics are believed.

## Falsifier

The caution above would be falsified, inside this synthetic setup,
if a detector trained only on strategies A to C, with threshold
frozen on validation, reached recall at least 0.80 at false alarm
rate at most 0.01 on strategy D and on a second, differently
constructed held-out strategy E, across at least 5 seeds. That
would show the features carry a strategy-general signal rather
than strategy signatures, and the conclusion would need rewriting.

## Next criterion

Add held-out strategy E with a different signature direction, run
5 seeds, and test two defensive fixes against the same frozen
protocol: leave-one-strategy-out training (train on two of A to C,
test on the third) to measure signature dependence directly, and a
small random true-reward audit sample used only to recalibrate the
threshold, reporting how many audited trajectories are needed to
recover recall at a 1 percent false alarm rate. Success is a
number for that audit cost, not a claim of a working detector.

Files: detector.py, results.json, run.log.
