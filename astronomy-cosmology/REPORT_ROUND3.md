# Astronomy and cosmology, round three

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, hypothesis generation,
code, computation and drafting. Haseem chooses the problems, sets the
verification standard and approves every claim.

Date: 26 Dec 2026.

## Accounting first

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
Level: reproduction and benchmark only. No Hubble tension resolution,
no exoplanet discovery claim.

## Work 1: Hubble fit, fuller error treatment

Data: Pantheon+SH0ES.dat from PantheonPlusSH0ES/DataRelease on
GitHub, blob SHA cce857db0c15e9ce7a0e0ce77452b6ff62af969a, 1,701 rows,
fetched through the GitHub connector. No licence stated upstream, so
the raw table is not redistributed. The full covariance file in the
same folder, Pantheon+SH0ES_STAT+SYS.cov, is 33,284,960 bytes, too
large for the connector route available here, so it was not used.
That limit is stated plainly. Instead this round attacks the error
budget with bootstrap, survey jackknife, redshift cuts, q0
sensitivity, residual slope audit and TRGB route arithmetic.

Base ladder, same as round one: 496 Hubble flow rows, 77 calibrators,
M = -19.252 plus or minus 0.040 diagonal, H0 = 73.31 plus or minus
1.38 with M uncertainty, chi2 per dof 0.455. Calibrator chi2 per dof
is 0.167, so diagonal calibrator errors are conservative, which is
why the diagonal error looks larger than resampling errors below.

Fuller checks, exact:

- Bootstrap, 2,000 resamples of calibrators and Hubble flow rows
  together: mean 73.31, SD 0.60, 16th to 84th percentile 72.68 to
  73.93. Against Planck 67.36 plus or minus 0.54 that is a 7.3 sigma
  gap on bootstrap errors. This overstates tension if systematics
  correlate across rows, which diagonal resampling cannot see.
- Jackknife by survey, 16 surveys: removing any one survey moves H0
  only between 73.25 and 73.48. No single survey drives the ladder
  value in this sample.
- Redshift cuts: 0.01 to 0.15 gives 73.17 (n=705), 0.023 to 0.10
  gives 73.27 (n=411), 0.05 to 0.15 gives 73.36 (n=181). Extending
  the cosmographic fit to z below 0.5 gives 74.40 and to z below 2.3
  gives 75.07, which is model breakdown, not signal: the low-z
  cosmographic correction is invalid at high z. Recorded as a
  failure mode, not a result.
- q0 sensitivity on the base sample: q0 -0.8 gives 73.82, -0.55
  gives 73.31, -0.3 gives 72.80, 0 gives 72.18. Cosmology assumption
  moves H0 by about 0.5 per 0.25 in q0 here.
- Intrinsic scatter needed for chi2 per dof 1: zero. Chi2 per dof is
  already 0.455, diagonal errors already include systematics and are
  conservative for scatter purposes.
- Residual slopes, all consistent with zero: versus log10 z,
  -0.0002 plus or minus 0.034 mag per dex. Versus apparent magnitude,
  0.0094 plus or minus 0.0065. Versus host log mass, -0.0059 plus or
  minus 0.0085. No magnitude, redshift or host-mass trend in
  residuals hides the needed 0.176 mag inside this sample.

TRGB route arithmetic on the same Hubble flow intercept. Each camp
implies a supernova absolute magnitude M:

- Planck 67.36 implies M = -19.435, which is 0.184 mag brighter than
  the Cepheid M of -19.252.
- CCHP TRGB JWST only 68.81 implies M = -19.389, delta -0.137 mag.
- CCHP TRGB 2025 70.39 implies M = -19.340, delta -0.088 mag.
- SH0ES 2022 73.04 implies M = -19.260, delta -0.008 mag.
- H0 Distance Network 2026 73.50 implies M = -19.246, delta +0.006.

So the whole camp fight is a fight over about 0.09 to 0.18 mag in
calibration. Literature checked 26 Dec 2026: Freedman et al. 2025,
ApJ 985, 203, CCHP TRGB 70.39 plus or minus 1.22 stat plus or minus
1.33 sys plus or minus 0.70 supernova, JWST only TRGB 68.81, JAGB
67.80. A 2026 blinded TRGB analysis summarised in search results
gives 68.65, in 0.6 sigma agreement with early universe. Camps
compared honestly: Cepheid ladder near 73.0 to 73.5, TRGB between
68.7 and 70.4 depending on sample, early universe 67.4 to 68.5.
Our arithmetic reproduces the ladder end only. It is not
independent evidence for any camp.

Next step: obtain the full covariance by an approved download route
and refit with stat plus sys covariance, then a TRGB calibrator
table refit from primary CCHP data if publicly tabulated.

## Work 2: transit BLS, harder synthetic

Real Kepler light curves are FITS files at NASA MAST, not obtainable
through the GitHub connector route available here. Kaggle-style
preprocessed flux rows carry no period truth to score recovery
against. So this round made the synthetic harder instead, labelled
synthetic throughout, no discovery claim.

Setup: 27.4 days, 30 minute cadence, 300 ppm white noise, plus
AR(1) red noise sigma 300 ppm with 0.5 day correlation time, plus
sinusoidal stellar variability 500 to 2,000 ppm with periods 3 to
15 days, plus a 1 day mid-sector gap and random block gaps. Injected
periods 1.5 to 9 days, depths 400 to 3,000 ppm, duration 2.5 hours.
60 injected and 60 null curves per pipeline, seed 20261227.
Pipelines: raw BLS, and BLS after a 1 day rolling median detrend.
Same BLS code as round one.

Results, exact, at SDE 7:

- Round one white noise only: recovery 59 of 60, false positives
  3 of 60.
- Round three raw, no detrend: recovery 15 of 60 (25.0 percent),
  false positives 60 of 60. Null median max SDE 15.44, 1 percent
  threshold from nulls 21.43. Stellar variability completely breaks
  the raw detector and the SDE 7 threshold with it.
- Round three detrended: recovery 42 of 60 (70.0 percent), false
  positives 12 of 60 (20.0 percent). Null median max SDE 5.84, max
  12.43, 1 percent threshold from nulls 10.88. Detrending rescues
  most recovery but SDE 7 is still far too loose under red noise.
- Detrended by depth: 400 to 800 ppm recovered 5 of 16, 800 to
  1,500 ppm 9 of 12, 1,500 to 3,000 ppm 28 of 32. Shallow transits
  are where red noise wins.
- Raw by depth: 0 of 16, 1 of 12, 14 of 32.

Honest verdict: the round one 98.3 percent recovery was a white
noise number. Under realistic variability the same detector needs
detrending to reach 70 percent and a threshold near SDE 10.9, not
7, for about 1 percent false positives in this setup. That gap is
the measured result of this round. Next step: whitening or a
Gaussian process detrend, TLS-style template, then public Kepler
curves by an approved download route scored against catalogue truth.

## Files

- hubble_round3.py, hubble_round3_results.json
- transit_round3.py, transit_round3_results.json,
  transit_round3_injections.json
