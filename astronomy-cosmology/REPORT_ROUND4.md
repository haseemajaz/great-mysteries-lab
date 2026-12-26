# Astronomy and cosmology, round four

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, hypothesis generation,
code, computation and drafting. Haseem chooses the problems, sets the
verification standard and approves every claim.

Date: 26 Dec 2026.

## Accounting first

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
Benchmark and arithmetic only. No Hubble tension resolution, no
exoplanet discovery claim.

## Work 1: transit GP whitening and TLS template

Same harder synthetic curves and seed 20261227 as round three:
60 null and 60 injected, red noise, stellar variability 500 to
2,000 ppm, gaps, periods 1.5 to 9 days, depths 400 to 3,000 ppm.
Directly comparable with round three rolling-median BLS at
42 of 60 recovered and 12 of 60 false positives at SDE 7, with a
1 percent null threshold at SDE 10.88.

Pipelines: inducing-point GP detrend (squared-exponential kernel,
length scale 0.75 day, inducing points every 0.2 day, iterative
masking of negative outliers so transits are not absorbed) plus
BLS; the same GP detrend plus a trapezoid TLS-style matched
filter; and rolling-median detrend plus TLS as a control. A full
GP Cholesky took about 13 seconds per curve in a timing test, too
slow under shared CPU for 120 curves, so the inducing
approximation is used and declared.

Results at SDE 7, exact:

| pipeline | recovered | false positives | 1pct null thr | rec at thr |
|---|---:|---:|---:|---:|
| round 3 median BLS | 42/60 | 12/60 | 10.88 | not recorded |
| GP BLS | 43/60 | 1/60 | 7.04 | 43/60 |
| GP TLS | 44/60 | 1/60 | 7.01 | 44/60 |
| median TLS control | 41/60 | 10/60 | 9.62 | 35/60 |

The gain is the detrend, not the template. GP whitening cuts false
positives from 12 to 1 at the same threshold and brings the
1 percent null threshold back to SDE about 7.0, where round three
needed 10.88. Recovery rises only modestly, 42 to 43 with BLS and
44 with TLS. The TLS template alone on median detrending is worse
than BLS on the same detrend, 41 against 42 recovered and 10
false positives, so template shape is not the binding constraint
here. GP TLS found the correct period at any SDE in 49 of 60,
against 44 for GP BLS, so the template ranks the true period
first more often, but 5 of those sit below SDE 7.

By depth, GP TLS at SDE 7: 400 to 800 ppm recovered 3 of 16,
800 to 1,500 ppm 11 of 12, 1,500 to 3,000 ppm 30 of 32. Shallow
transits remain where red noise wins, worse than round three
median BLS at 5 of 16 in the shallow bin. Honest verdict: GP
whitening fixes the false positive problem and restores a sane
threshold, it does not fix shallow recovery. Next step: joint
GP plus transit model fit at candidate periods, then public
Kepler curves by an approved download route scored against
catalogue truth.

## Work 2: Hubble systematics budget

Arithmetic on the round one and three ladder intercept, M -19.252
at H0 73.31. For any camp value H, implied supernova absolute
magnitude M(H) = -19.252 + 5 log10(H / 73.31). Camp values checked
26 Dec 2026: Planck 2018, combined CMB and DESI DR2 BBN BAO via
H0 Distance Network 2026 (A and A 708, A166), Freedman et al 2025
CCHP TRGB and JAGB, Riess et al 2022 and 2025 SH0ES.

| camp | H0 | implied M | delta mag vs Cepheid M | sigma vs Planck | sigma vs H0DN |
|---|---:|---:|---:|---:|---:|
| Planck 2018 CMB | 67.36 +- 0.54 | -19.436 | -0.184 | 0.0 | 6.3 |
| Combined CMB | 67.24 +- 0.35 | -19.440 | -0.188 | 0.2 | 7.1 |
| DESI DR2 BBN BAO | 68.51 +- 0.58 | -19.399 | -0.147 | 1.4 | 5.0 |
| CCHP JAGB JWST | 67.80 +- 2.17 | -19.422 | -0.170 | 0.2 | 2.5 |
| CCHP TRGB JWST | 68.81 +- 2.22 | -19.390 | -0.138 | 0.6 | 2.0 |
| CCHP TRGB HST+JWST | 70.39 +- 1.94 | -19.340 | -0.088 | 1.5 | 1.5 |
| SH0ES 2022 | 73.04 +- 1.04 | -19.260 | -0.008 | 4.8 | 0.3 |
| SH0ES JWST | 73.49 +- 0.93 | -19.247 | +0.005 | 5.7 | 0.0 |
| H0DN 2026 | 73.50 +- 0.81 | -19.246 | +0.006 | 6.3 | 0.0 |
| This lab ladder | 73.31 +- 1.38 | -19.252 | 0.000 | 4.0 | 0.1 |

Budget verdict: reconciling Planck with SH0ES needs a 0.176 mag
calibration shift, Planck with H0DN needs 0.189 mag, a 9.12
percent distance shift. CCHP sits between camps at 0.088 to
0.170 mag from the Cepheid calibration, consistent with both
ends within its larger errors, 1.5 sigma from each at the
HST+JWST value. Internal systematics measured in round three are
far smaller: survey jackknife range 73.25 to 73.48, redshift cuts
73.17 to 73.36, q0 shift of 0.25 moves H0 about 0.5, bootstrap SD
0.60, residual slopes all consistent with zero. Sample selection
inside the ladder moves H0 by at most about 0.5, an order below
the 6.1 gap. The fight is 0.09 to 0.19 mag of absolute
calibration between camps, or early-universe physics, not
internal ladder selection. This arithmetic reproduces the ladder
end only and is not independent evidence for any camp.

Next step: full Pantheon covariance by an approved download route,
then a TRGB calibrator refit from primary CCHP tables.

## Files

- transit_round4.py, transit_round4_results.json,
  transit_round4_injections.json
- hubble_round4.py, hubble_round4_results.json
