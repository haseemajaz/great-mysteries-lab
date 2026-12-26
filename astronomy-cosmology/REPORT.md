# Astronomy and cosmology, first attack

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, hypothesis generation,
code, computation and drafting. Haseem chooses the problems, sets the
verification standard and approves every claim.

Date: 26 Dec 2026. Lane added 26 Dec 2026 at Haseem direction to add
more subjects, public by default, workings declared as they happen.

## Accounting first

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
Level: reproduction and benchmark only. No Hubble tension resolution,
no exoplanet discovery, no dark matter or dark energy claim.

## Literature check, 26 Dec 2026

Sources are search results read 26 Dec 2026, mostly secondary
summaries of primary papers, cited with the numbers they quote.
Recheck primary papers before any claim language.

### Hubble tension

Early universe, inferred through flat Lambda-CDM:

- Planck 2018 CMB: H0 = 67.36 plus or minus 0.54 km/s/Mpc
  (Planck Collaboration 2020, A and A 641, A6).
- SPT-3G alone: 66.66 plus or minus 0.60 (Camphuis et al. 2025/2026).
- Planck, ACT and SPT combined: about 67.2 plus or minus 0.4,
  quoted as 67.24 plus or minus 0.35 by the H0 Distance Network 2026.
- ACT DR6 plus Planck plus DESI DR2 BAO: 68.43 plus or minus 0.27
  (Louis et al. 2025).
- DESI DR2 BAO plus primordial nucleosynthesis, no CMB anisotropy:
  68.51 plus or minus 0.58.

Local distance ladder:

- SH0ES 2022 Cepheids calibrating Type Ia supernovae:
  73.04 plus or minus 1.04 (Riess et al. 2022).
- SH0ES with a fourth anchor: 73.17 plus or minus 0.86
  (Breuval et al. 2024).
- SH0ES expanded with JWST 2025: 73.49 plus or minus 0.93 from
  Cepheids, 73.18 plus or minus 0.88 with TRGB calibrations added
  (Riess et al. 2025).
- H0 Distance Network community combination 2026:
  73.50 plus or minus 0.81, reported 7.1 sigma from the combined CMB
  value in flat Lambda-CDM.
- Chicago-Carnegie Hubble Program TRGB 2025:
  70.39 plus or minus 1.22 statistical plus or minus 1.33 systematic,
  JWST-only TRGB 68.81 and JAGB 67.80. This sits between the camps
  and is the honest complication inside the ladder side.
- Ladder-free routes are broader: megamasers 73.9 plus or minus 3.0,
  lensed quasar time delays about 71.6 with errors near 3.5,
  GW170817 standard siren 70.0 with errors +12 and -8.

Gap: about 5 to 7 sigma depending on the pair compared, about
9 percent in H0. Nobody knows whether the answer is a systematic
error on one side or physics missing from the model. JWST
re-observation ruled out unrecognised Cepheid crowding in HST
photometry at high significance, mean distance difference
-0.01 plus or minus 0.03 mag in the summary read.

### Dark energy

DESI DR2, three years, more than 14 million galaxies and quasars,
posted March 2025, published Physical Review D October 2025:
combined with CMB and supernovae it prefers evolving dark energy
over a constant at 2.8 to 4.2 sigma depending on the supernova
sample, below the 5 sigma discovery bar. Best fits have w0 above -1
and wa below 0, for example DESI plus CMB plus DES-SN5YR gives
w0 = -0.752 plus or minus 0.057, wa about -0.86 at 4.2 sigma.
A November 2025 DES recalibration, DES-Dovekie, lowered that
combination to 3.2 sigma. Status: a hint that bends with calibration,
not a detection. DESI completed its five year map in April 2026
with more than 47 million galaxies and quasars per summaries read,
full results expected 2027.

### Dark matter

No non-gravitational detection accepted as of December 2026 in the
summaries read. LZ, 4.2 tonne-years, 280 live days, no excess,
strongest spin-independent WIMP-nucleon limit
2.2e-48 cm2 at 40 GeV/c2 (LZ Collaboration, Physical Review Letters
135, 011802, 2025). December 2025 LZ analysis of 417 live days:
no WIMP signal, search extended down to 3 GeV/c2, boron-8 solar
neutrino recoils at 4.5 sigma, the neutrino fog arriving as a real
background. XENONnT limit 1.7e-47 cm2 at 30 GeV/c2. Shelf status:
limits only, no checkable dent available to this lab yet beyond
benchmarks on public data.

### Exoplanet transit benchmarks

Hippke and Heller 2019, transit least squares paper: injection and
retrieval of Earth-size planets, 110 ppm white noise per 30 minute
cadence, 80 day K2-like curves. SDE threshold 7 gives a 1 percent
false positive rate for both BLS and TLS. Recovery about 76 percent
for box least squares and about 93 percent for transit least
squares. A TESS BLS study on about 30,000 artificial light curves
reported SDE thresholds 7.29, 6.34 and 5.61 for 0.1, 1 and 5 percent
statistical false positive rates over all sectors. These are the
benchmark numbers our synthetic run is compared against, with
different setup stated plainly below.

## Work 1: Hubble constant from real Pantheon+SH0ES data

Data obtained by an allowed route: GitHub connector read of
PantheonPlusSH0ES/DataRelease, file
Pantheon+_Data/4_DISTANCES_AND_COVAR/Pantheon+SH0ES.dat, blob SHA
cce857db0c15e9ce7a0e0ce77452b6ff62af969a, 1,701 rows. The upstream
repository states no licence, so the raw table is not redistributed
in this repo. Only derived numbers are published, and hubble_fit.py
takes a local copy path to reproduce.

Selection: Hubble flow rows 0.023 < zHD < 0.15, not calibrators,
496 rows, z from 0.02303 to 0.1494. Fit
mu = 5 log10(z (1 + 0.775 z)) + a, weighted, diagonal errors only.
The 0.775 coefficient is the cosmographic correction for q0 = -0.55.

Results:

- Route 1, calibrated moduli MU_SH0ES: H0 = 73.26 plus or minus 0.29
  km/s/Mpc, diagonal errors only, chi2 per dof 0.446. The error is
  understated because the full covariance matrix was not used, and
  MU_SH0ES already carries the SH0ES calibration. This reproduces
  the ladder end, it is not an independent measurement.
- Route 2, ladder arithmetic: calibrator absolute magnitude
  M = -19.252 plus or minus 0.040 from 77 calibrator rows, then
  H0 = 73.31 plus or minus 1.38 including the M uncertainty,
  chi2 per dof 0.455. Consistent with SH0ES 2022, 73.04 plus or
  minus 1.04, as it must be, same calibration family.
- Reconciliation scale: moving 73.04 down to 67.36 needs a distance
  modulus shift of 0.176 mag. That is the size of systematic error
  or new physics the tension requires, stated as one number.

Synthetic systematic check, clearly labelled synthetic: a noiseless
ladder with input H0 = 67.36 recovers 67.36000000000045, exact
recovery is the code check. Applying a calibrator bias of
-0.176 mag recovers 73.04 exactly. A sub-0.2 mag calibration offset
is sufficient to manufacture the whole tension, which is why the
field audits calibration so hard. This shows sensitivity, it does
not show that such a bias exists.

Failures and limits: full stat plus sys covariance not used, so
route 1 error is too small. Cosmographic correction fixed at
q0 = -0.55 rather than fitting cosmology. No independent calibration,
so no new H0 information. Next step: fit with the full covariance
if it can be obtained by an allowed route, and repeat route 2 with
TRGB calibrations to see the CCHP middle value from inside the data.

## Work 2: transit detection BLS on synthetic light curves

All light curves synthetic, generated in transit_bls.py, seed
20261226, no discovery claim. TESS-like sector: 27.4 days, 30 minute
cadence, white noise 300 ppm, transit duration 2.5 hours, injected
periods 1.5 to 9 days, depths 400 to 3,000 ppm. BLS by phase folding
into 300 bins, box widths 2 to 12 bins, two stage frequency grid.
60 injected curves and 60 null curves. Recovery means found period
within 1 percent of injected. SDE is peak score standardised by
periodogram median and MAD.

Results, exact:

- Null curves: 60, median max SDE 4.82, maximum 7.45.
  SDE threshold for about 1 percent false positives from these
  nulls: 7.31. At the literature threshold SDE 7, false positives
  were 3 of 60, a 5.0 percent rate in this small null sample, worse
  than the 1 percent Hippke and Heller report for their setup.
  Small null count is the limit, 60 curves cannot measure a
  1 percent rate precisely.
- Injected curves: 60. Period recovered within 1 percent in 59,
  and all 59 also passed SDE 7. Recovery rate at SDE 7:
  59 of 60, 98.3 percent. One detection at SDE 7 had the wrong
  period. Half or double period aliases: 0.
- By depth at SDE 7: 400 to 800 ppm, 12 of 12. 800 to 1,500 ppm,
  16 of 16. 1,500 to 3,000 ppm, 31 of 32. The single miss was a
  deep injection, so period or phase geometry, not depth, caused it.
  Details per injection in transit_injections.json.
- Median depth error on recovered injections: 2.65 percent.

Comparison: Hippke and Heller 2019 got about 76 percent BLS recovery
at SDE 7 for Earth-size depths near 84 ppm at 110 ppm noise over
80 days. Our depths are much larger and baseline shorter, so rates
are not directly comparable. The point of this run is a working,
measured detector with a false positive rate from nulls, ready to
point at public Kepler or TESS light curves next.

Failure recorded: first BLS version used one fine frequency grid
over 240 curves and did not finish under shared CPU. Replaced with
a two stage grid and 120 curves total. Runtime is still minutes,
recorded as a limit.

## Next steps

1. Hubble: full covariance fit, TRGB calibration route, and a
   blinded offset audit, how large a magnitude-dependent bias would
   need to hide in residuals to move H0 by 0.176 mag.
2. Transit: run the same BLS on public Kepler light curves with
   known planets, measure recovery against catalogue truth, then
   TLS-style limb darkened template to chase the 76 to 93 percent
   gap in the literature benchmark.
3. Dark sector shelf: reading only until a public dataset gives a
   checkable dent, for example DESI BAO tables for a w0 wa refit.

## Files

- hubble_fit.py, hubble_results.json
- transit_bls.py, transit_results.json, transit_injections.json
- README.md
