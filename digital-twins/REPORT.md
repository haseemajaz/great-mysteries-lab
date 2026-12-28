# Digital twins, lane 10, first attack

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane. Local simulation only.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for code, computation and drafting. Haseem
chooses the problems and approves every claim.

Date: 29 December 2026. Code: `experiment.py`. Data: `results.json`.
This is a simulation study. It is not a safety signoff, not a
validation on any real plant, and no detector here is cleared for
safety use.

## Question

Given a physical system and a digital twin that predicts it, how fast
can drift and faults be detected from the twin residual, and what
false alarm rate must be paid for that speed? Which detector, and
does the twin observer itself hide some faults?

## Setup

Plant, normalised first order thermal-like system, 1 step = 1 time
unit, 600 steps per run:

- `x[t+1] = a x[t] + b u[t] + w[t]`, nominal a = 0.95, b = 0.5,
  w ~ N(0, 0.02^2). Input u is a known random step signal redrawn
  every 50 steps from U(0.2, 1.8).
- Measurement `y[t] = x[t] + bias[t] + v[t]`, v ~ N(0, 0.05^2).

Twin: one step observer with nominal parameters and gain L = 0.3,
`xhat[t+1] = 0.95 xhat[t] + 0.5 u[t] + L (y[t] - xhat[t])`.
Residual `r[t] = y[t] - xhat[t]`, standardised by sd from 200
separate calibration runs: sd_r = 0.0597, residual lag 1
autocorrelation -0.009, so residuals are near white at this gain.

Detectors on identical runs: raw output threshold with no twin
(baseline), instant residual |r|/sd_r (twin, no memory), EWMA of
the standardised residual (lambda 0.1), two sided CUSUM (k = 0.5).

Faults injected at t = 300: parameter drift (a ramps 0.95 to 0.94
over 200 steps), sensor drift (bias ramps 0 to 0.15 over 200 steps),
actuator step (b 0.5 to 0.42), sensor step (bias 0 to 0.15).
400 nominal runs, 200 runs per fault, fixed seeds in code. A fifth
scenario has no fault but constant twin model error: true a =
0.9475, twin keeps 0.95.

ROC is exact empirical: episode score is the max statistic in
t in [300, 400) for fault runs and the same window for nominal runs,
every unique score is a threshold, AUC by Mann-Whitney ranks with
tie correction, cross checked against trapezoid area to 1e-9.
Full ROC point arrays are in `results.json`.

## Exact ROC results, AUC

| detector | param drift | sensor drift | actuator step | sensor step |
|---|---:|---:|---:|---:|
| raw, no twin | 0.471 | 0.518 | 0.420 | 0.498 |
| instant residual | 0.941 | 0.489 | 0.998 | 0.759 |
| EWMA residual | 0.999 | 0.601 | 1.000 | 0.972 |
| CUSUM residual | 0.996 | 0.565 | 1.000 | 0.969 |

TPR at FPR at most 0.01 tells the same story: EWMA reaches 0.985,
0.050, 1.000, 0.645 across the four faults; instant reaches 0.420,
0.000, 0.950, 0.065; raw never exceeds 0.020. Raw AUC below 0.5 on
actuator step is real: output falls toward its mean, so a two sided
raw threshold is anti-informative. Without the twin, legitimate
input moves swamp fault moves.

## Delay versus false alarm tradeoff

Alarms reset the detector with a 20 step refractory. False alarm
rate is alarm events per 1000 steps on nominal runs. Delay is steps
from onset to first post onset alarm, censored at 300. Restricted
mean delay counts undetected runs as 300, so a detector cannot look
fast by only catching easy runs. Full sweep in `results.json`.

Pooled restricted mean delay at matched false alarm budgets:

| detector | FAR at most 10 | FAR at most 3 | FAR at most 1 | FAR at most 0.3 |
|---|---:|---:|---:|---:|
| raw | 153.6 | 234.4 | 281.2 | 296.2 |
| instant | 56.9 | 85.7 | 142.2 | 155.5 |
| EWMA | 29.9 | 48.1 | 61.0 | 90.4 |
| CUSUM | 28.8 | 54.2 | 72.2 | 86.5 |

Memory is the whole game. At FAR at most 1 per 1000 steps, EWMA
restricted mean delay 61.0 against instant 142.2 and raw 281.2.
Tightening FAR from 10 to 0.3 per 1000 costs EWMA about 60 steps
of mean delay. CUSUM wins at the loosest and tightest budgets,
EWMA in between; neither dominates everywhere.

Operating point, lowest threshold with FAR at most 1 per 1000:

| detector | h | FAR | param med delay | sensor drift det / med | actuator med | sensor step det / med |
|---|---:|---:|---:|---:|---:|---:|
| raw | 2.0 | 0.50 | 223 | 0.135 / 99 | 142 | 0.070 / 110 |
| instant | 3.5 | 0.39 | 75 | 0.205 / 170 | 4 | 0.400 / 2 |
| EWMA | 3.0 | 0.99 | 34 | 0.925 / 157 | 4 | 1.000 / 9 |
| CUSUM | 6.0 | 0.69 | 37 | 0.795 / 178 | 4 | 0.970 / 6 |

Instant sensor step median delay 2 with only 0.400 detected is the
survivorship trap in one row: the observer absorbs the bias, the
residual transient decays, and runs that miss the first moments
never alarm. Median delay alone would have hidden that.

## Two failure modes that matter more than detector choice

1. Slow sensor drift is largely masked. AUC 0.565 to 0.601 in the
   first 100 steps for memory detectors, near chance for instant.
   The observer follows the biased sensor, so the residual stays
   small while the twin state itself drifts wrong. Lowering the
   observer gain helps only partly. EWMA gain sweep at matched
   FAR at most 1: L = 0.3 gives sensor drift detection 0.925,
   restricted mean delay 167.2; L = 0 (open loop twin) gives
   0.985 and 139.6, with parameter drift unchanged (38.0 to 39.2).
   Masking is real but secondary; the binding limit is drift size
   against noise, bias reaching only 0.075, about 1.3 sd_r, at
   step 100. Note the open loop residual is autocorrelated, so its
   EWMA threshold had to rise to 7.75 to hold the same FAR:
   standardising by sd alone does not calibrate false alarms when
   residuals correlate.
2. Twin model error floods alarms. With true a = 0.9475 against
   twin 0.95 and no fault, false alarms at the operating point jump
   from about 1 to 42.7 per 1000 steps for EWMA and 42.3 for CUSUM,
   at every observer gain tested (42.7 to 47.1). A constant small
   parameter error is indistinguishable from slow drift to a
   residual detector. Any deployment claim that quotes nominal FAR
   without a mismatch budget is quoting the wrong number.

## Falsifier

Candidate finding: at matched false alarm rate, residual memory
detectors beat instant and raw detectors by a wide margin, while
slow sensor drift and twin model error, not detector tuning, bound
real performance. This is falsified if, on held out seeds with
correlated disturbance, input measurement error, or a nonlinear
plant, EWMA restricted mean delay at FAR at most 1 per 1000 is not
at least 20 percent below instant, or if an adaptive twin that
re-estimates a online holds mismatch FAR under 5 per 1000 without
losing more than 10 percent delay on true parameter drift. The
second result would show the mismatch flood is fixable rather than
fundamental at this scale.

## Next criterion

Pre-register thresholds from calibration runs only, then test once
on new seeds plus correlated noise and input error. Pass mark:
EWMA pooled restricted mean delay at most 80 steps at FAR at most
1 per 1000, sensor drift detection at least 0.90 within 300 steps,
and mismatch FAR reported beside nominal FAR in every table. Then
attack the adaptive twin variant against the falsifier above.
Until a real plant or public benchmark dataset is used, all of
this stays a simulation result with solved 0 and claims 0.

## Limits

Linear plant, Gaussian white noise, input known exactly, fault
sizes chosen by us, one observer gain family, no missing data, no
quantisation, no safety analysis. Numbers will move on real data;
the masking and mismatch mechanisms are the parts expected to
survive contact with a real system, and even those are candidates,
not claims.
