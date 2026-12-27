# Astronomy and cosmology, round five

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, hypothesis generation,
code, computation and drafting. Haseem chooses the problems, sets the
verification standard and approves every claim.

Date: 27 Dec 2026.

## Accounting first

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
Synthetic benchmark and published-value arithmetic only. No Hubble
tension resolution, no exoplanet discovery claim.

## Work 1: joint GP plus transit fit, shallow recovery

Same harder synthetic curves and seed 20261227 as rounds three and
four: 60 null and 60 injected, red noise, stellar variability 500 to
2,000 ppm, gaps, periods 1.5 to 9 days, depths 400 to 3,000 ppm.
Round four GP detrend plus TLS recovered 44 of 60 at SDE 7 with
1 of 60 false positives, but only 3 of 16 in the 400 to 800 ppm
shallow bin. Detrending first can absorb part of a shallow transit
into the GP, so this round fits GP and transit jointly on the raw
flux.

Method: stage 1 is the round four GP detrend plus TLS periodogram,
top 20 distinct candidate frequencies per curve. Stage 2 profiles
penalised least squares over mean, inducing-point GP basis (same
length scale 0.75 day, spacing 0.2 day and ridge as round four) and
a trapezoid transit template, local grid in frequency, phase and
duration 1.75, 2.5 and 3.5 hours. Score is depth significance,
sqrt(objective reduction) divided by residual sigma, with the GP
basis projected out under its ridge penalty, so a template the GP
can mimic earns a smaller effective norm. Threshold is calibrated
on the 60 nulls, not assumed. Stage 1 reproduced round four exactly
inside this run: 44 of 60 recovered, 1 of 60 false positives.

Results, exact:

| pipeline | threshold | recovered | false positives | shallow 400-800 |
|---|---:|---:|---:|---:|
| round 4 GP TLS | SDE 7.00 | 44/60 | 1/60 | 3/16 |
| round 5 joint, null 99th pct | score 7.00 | 51/60 | 1/60 | 7/16 |
| round 5 joint, matched FP | score 7.08 | 51/60 | 1/60 | 7/16 |

By depth at the 99th percentile threshold: 400 to 800 ppm 7 of 16,
800 to 1,500 ppm 12 of 12, 1,500 to 3,000 ppm 32 of 32. Joint
recovery at any score is 53 of 60, against 49 of 60 correct period
at any SDE for round four GP TLS. Median depth error on recovered
injections is 3.6 percent. Null joint scores: median 5.58, maximum
7.50, so the score 7 threshold is a property of this synthetic
setup and candidate count, not a universal constant.

Failure anatomy, shallow bin: 9 misses. The true period was absent
from the top 20 candidates in 3 of 16 shallow cases, against 0 of 44
at greater depth, so candidate selection is now a binding shallow
constraint. Seven of the 9 misses have periods above 5.7 days, few
transits in 27.4 days, and oracle joint scores at the true period
are below threshold in most misses. One miss is instructive: depth
784 ppm, period 8.27 days, oracle score 8.18 above threshold, but
the true period never entered the candidate list, so the joint fit
never saw it. Oracle above threshold totals 50 of 60, slightly below
the 51 recovered, because the joint local grid also refines period
around candidates while the oracle holds the true period fixed.

Honest verdict: joint fitting is the first change in this lane that
moves shallow recovery, 3 of 16 to 7 of 16 at the same 1 of 60 false
positive count, and overall recovery 44 to 51 of 60. It does not
solve shallow transits: 9 of 16 still missed, mostly long period.
Next step: widen candidate generation for shallow signals, for
example joint scoring of a denser candidate list or a full joint
periodogram, then public Kepler curves by an approved download
route scored against catalogue truth. Runtime was 929 seconds under
shared CPU, recorded plainly.

## Work 2: TRGB calibrator arithmetic

No primary CCHP tables are available through the routes here, so
this is arithmetic on published values checked 27 Dec 2026, not a
refit. Inputs: CCHP TRGB HST+JWST H0 70.39 plus or minus 1.22 stat,
1.33 sys, 0.70 SN, 24 calibrators, JWST only TRGB 68.81 and JAGB
67.80 (Freedman et al 2025, ApJ 985, 203); I-band TRGB zero point
M_I -4.047 plus or minus 0.022 stat plus or minus 0.039 sys, total
0.045 mag (Freedman et al 2020); JWST F090W zero point -4.336, total
0.038 mag, and NGC 4258 maser anchor uncertainty 0.032 mag, via the
2026 distance ladder review found in search.

Sign convention: if the adopted TRGB absolute magnitude increases by
delta, a fainter tip, host distance moduli fall by delta, calibrated
supernova absolute magnitudes rise by delta, and H0 scales by
10 to the power delta over 5. Required shift from current H0 to a
target is delta = 5 log10(target divided by current).

| from | to | required zero point shift | in M_I total sigmas | implied M_I |
|---|---|---:|---:|---:|
| CCHP TRGB HST+JWST 70.39 | Planck 67.36 | -0.096 mag | 2.1 | -4.143 |
| CCHP TRGB HST+JWST 70.39 | SH0ES 73.04 | +0.080 mag | 1.8 | -3.967 |
| CCHP TRGB HST+JWST 70.39 | H0DN 73.50 | +0.094 mag | 2.1 | -3.953 |
| CCHP TRGB JWST only 68.81 | Planck 67.36 | -0.046 mag | 1.0 | -4.093 |
| CCHP TRGB JWST only 68.81 | SH0ES 73.04 | +0.130 mag | 2.9 | -3.917 |
| CCHP JAGB JWST only 67.80 | Planck 67.36 | -0.014 mag | 0.3 | -4.061 |
| CCHP JAGB JWST only 67.80 | SH0ES 73.04 | +0.162 mag | 3.6 | -3.885 |

Sensitivity at H0 70.39: a 0.01 mag zero point shift moves H0 by
0.46 percent, 0.32 units; 0.032 mag, the NGC 4258 anchor sigma,
moves it 1.48 percent, 1.04 units, most of the quoted 1.33 sys term;
0.04 mag moves 1.31 units; 0.10 mag moves 3.30 units. The CCHP
sigma_SN term 0.70 units equals 0.0215 mag on the mean of 24
calibrators, implying per supernova scatter about 0.105 mag, a
consistency check that passes. No single calibrator can bridge to
SH0ES: one of 24 hosts would need a 1.92 mag distance error, and
even six hosts would need 0.32 mag each in the same direction.

Verdict: CCHP sits about 2 zero point sigmas from both camps. The
required shifts, 0.08 to 0.10 mag, are larger than the anchor sigma
alone and larger than the F090W zero point total sigma 0.038 mag, so
no single named calibration term in the published budget quietly
explains the gap. That is arithmetic on published budgets, not
evidence for any camp and not a refit. Next step remains full
Pantheon covariance and primary CCHP calibrator tables by an
approved download route.

Sources checked 27 Dec 2026:
https://ui.adsabs.harvard.edu/abs/2025ApJ...985..203F/abstract
https://beta.iopscience.iop.org/article/10.3847/1538-4357/ab7339/pdf
https://arxiv.org/html/2606.26831

## Files

- transit_round5.py, transit_round5_results.json,
  transit_round5_injections.json, transit_round5.log
- hubble_round5.py, hubble_round5_results.json
