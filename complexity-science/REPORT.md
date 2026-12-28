# Complexity science lane 5: tipping-point early warning signals

Date: 29 December 2026. Local only, nothing posted.
Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for code, computation and drafting.
Accounting: solved 0, claims 0, spent $0, earned $0.

## Question

Do the classic critical-slowing-down indicators, rolling variance and
lag-1 autocorrelation, actually separate trajectories that tip from
trajectories that do not, at a false alarm rate low enough to act on,
and with usable lead time? Tested in simulation only. No real-world
tipping claim is made or implied.

## Setup

Model: fold (saddle-node) normal form with additive white noise,
dx = (mu(t) - x^2) dt + sigma dW, sigma = 0.15, sampled every 0.1
time units to t = 100. Stable branch x* = sqrt(mu); restoring rate
-2 sqrt(mu) tends to 0 as mu tends to 0.

Three classes, 600 trajectories each, seed 20261229, same start:

- Tipping: mu falls linearly 1.00 to -0.25; mu = 0 at t = 80.
  All 600 collapsed (x below -1) by t = 100, median collapse t = 87.25;
  14 of 600 (2.3 percent) collapsed early, before mu reached 0.
- Near-miss control (the hard control): mu falls 1.00 to 0.20, never tips.
- Stationary control (the easy control): mu = 1.00 constant, never tips.

Indicators: rolling windows of 150 samples (15 time units), step 5,
linearly detrended inside each window; variance and lag-1
autocorrelation per window. Median levels at t = 70, tipping versus
near-miss versus stationary: variance 0.00871, 0.00641, 0.00508;
autocorrelation 0.876, 0.836, 0.795. The signals move as theory says.
The question is whether they separate individual trajectories.

Primary detector, fixed before running: score
S = 0.5 log(var / var_base) + 0.5 (ac1 - ac1_base) / 0.15, baselines
from each trajectory's first 3 windows. Alarm confirmed when S stays
at or above threshold theta for 3 consecutive windows, and must be
confirmed by t = 75, so lead time before mu = 0 is at least 5.
Theta was calibrated on a separate calibration half (300 per class)
to a 5 percent pooled false alarm target, giving theta = 1.094, then
applied unchanged to the held-out test half. Windows touching the
post-collapse clip are censored, never used as signal.

## Results

ROC AUC, tipping versus pooled controls (full 600 versus 1,200):

| Score | AUC |
|---|---|
| Combined level, persistence max by t = 75 (primary) | 0.727 (bootstrap 95% CI 0.701 to 0.751) |
| Variance level ratio alone | 0.774 |
| Autocorrelation level rise alone | 0.661 |
| Kendall tau of variance, windows to t = 70 | 0.688 |
| Kendall tau of autocorrelation, windows to t = 70 | 0.681 |
| Kendall tau combined | 0.690 (bootstrap 95% CI 0.665 to 0.715) |

Primary detector AUC against near-miss controls alone is 0.669, and
against stationary controls alone 0.785. Pooling flatters it; the
near-miss number is the honest one. Full-sample ROC points for the
primary detector: true positive rate 0.36 at false positive rate
0.119, and 0.60 at false positive rate 0.298. Useful separation
only arrives at false alarm rates nobody would act on.

Held-out test half at the calibrated theta = 1.094 (exact counts):

- Detection before collapse, confirmed by t = 75: 54 of 300 tipping
  trajectories, 18.0 percent (Wilson 95% CI 14.1 to 22.7 percent).
- False alarms, near-miss: 25 of 300, 8.33 percent (5.7 to 12.0).
- False alarms, stationary: 6 of 300, 2.0 percent (0.9 to 4.3).
- False alarms, pooled: 31 of 600, 5.17 percent (3.7 to 7.2).
- Lead time among the 54 detected: median 18.6 time units before
  mu = 0 (IQR 10.2 to 27.3, range 5.1 to 54.6); median 25.1 before
  actual collapse. This median is conditional on the minority that
  were detected at all, so it must not be quoted without the 18
  percent detection rate beside it.

Calibration half, for reference: detection 67 of 300 (22.3 percent),
pooled false alarms 29 of 600 (4.83 percent). Held-out performance
is worse, as expected, and the gap is stated, not hidden.

Robustness of primary AUC: sigma 0.10 gives 0.724 pooled and 0.664
against near-miss; sigma 0.20 gives 0.723 and 0.636 (300 per class).
Window 100 samples gives 0.683 pooled, window 200 gives 0.754, on
the main data. Longer windows help somewhat; noise level barely
moves pooled AUC but erodes the near-miss margin.

## Verdict against the falsifier

Falsifier set in code before running: the combined alarm counts as
useful in this system only if held-out AUC exceeds 0.60, detection
by t = 75 at the 5 percent calibration threshold reaches at least
30 percent, and held-out pooled false alarm rate stays at or below
10 percent. Outcome: AUC passes (0.727), false alarms pass
(5.17 percent), detection fails (18.0 percent). So the claim that
this combined variance plus autocorrelation alarm is useful at a
5 percent false alarm rate is falsified in this system. The
indicators carry real signal (AUC clearly above 0.5, levels move as
theory predicts) but not enough, in this form, to warn on most
individual trajectories. Variance alone (AUC 0.774) beat the
combination; autocorrelation dragged it down. That is a candidate
for a pre-registered next round, not a result to claim now, since
picking the best score after seeing this table would be cherry-picking.

Limits: one model, white noise only, no observation noise, no
coloured noise, one ramp rate, known baseline period, simulated
data with a clean bifurcation. Real systems violate several of
these at once, usually in the direction of worse performance.

## Next criterion

Before any real-world wording: repeat with coloured (autocorrelated)
noise, observation noise, and ramp rates halved and doubled, same
frozen score and threshold rule, plus a pre-registered variance-only
detector. Pass only if held-out AUC against near-miss controls stays
at or above 0.80 and detection at 5 percent false alarms reaches at
least 30 percent in every condition. Only then test on a real series
with a known transition and matched non-transition segments, with
the threshold frozen in advance.

## Files

- `analysis.py`: full simulation, indicators, ROC, calibration and
  held-out evaluation. Run `python3 analysis.py`.
- `results.json`: every number above, ROC curve points, robustness
  sweeps, falsifier and next criterion in machine-readable form.
