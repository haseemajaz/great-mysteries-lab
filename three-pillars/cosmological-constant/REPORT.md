# Cosmological Constant: Three Pillars Lane

Great Mysteries Lab. Public, local, 0 USD. AI declared.
Solved: 0. Claims: 0. No posting, submission, or spend in this lane.
Date of live check: 29 Dec 2026.

## Headline result

Using the rounded observed reference rho_obs = (2.3 meV)^4, the naive
cutoff estimate rho_raw = E_cut^4 overshoots observation by:

| Cutoff | E_cut | log10(rho_raw / rho_obs) | log10(rho_zp / rho_obs) |
|---|---|---:|---:|
| Planck mass | 1.220890e19 GeV | 122.900 | 120.701 |
| Reduced Planck mass | 2.435323e18 GeV | 120.099 | 117.901 |
| TeV scale | 1 TeV | 58.553 | 56.355 |
| QCD scale | 200 MeV | 43.757 | 41.559 |
| QCD scale, alt | 300 MeV | 44.462 | 42.263 |
| Electron mass | 0.51099895 MeV | 33.387 | 31.188 |

Here rho_zp = E_cut^4 / (16 pi^2) is the zero point integral for one
bosonic degree of freedom with a hard momentum cutoff. The prefactor
removes only 2.199 dex. It does not change the problem.

So the famous 10^120 figure is not one exact number. It is the reduced
Planck raw ratio, 10^120.099, or the Planck mass one-boson ratio,
10^120.701. The Planck mass raw ratio is 10^122.900. Live sources give
the same spread: 50 to 122 orders depending on cutoff and regulator,
about 120 to 122 in older Planck cutoff estimates, and closer to 60
when Lorentz invariance is imposed through dimensional regularisation.
See sources below.

The checkable point that survives every regulator choice in this table:
even the electron mass threshold alone overshoots by 33.387 dex raw,
31.188 dex with the one-boson prefactor. The problem does not need an
extrapolation to the Planck scale. Known physics thresholds already
require cancellation to about 1 part in 10^33, before QCD, electroweak,
or Planck scale contributions are added.

## The paradox, exact

General relativity allows a cosmological constant Lambda. In a flat
universe it acts as a constant vacuum energy density:

rho_Lambda = Lambda c^4 / (8 pi G), with pressure p = - rho_Lambda c^2,
so equation of state w = p / (rho c^2) = -1.

Observation gives a small positive value. Planck 2018 baseline, still
the reference value found in the 2024 to 2026 live search, gives
Omega_Lambda = 0.6847 plus or minus 0.0073 and
H0 = 67.36 plus or minus 0.54 km/s/Mpc (Planck Collaboration 2018,
arXiv:1807.06209). That implies, by the Route B calculation in
analysis.py:

- rho_Lambda = 5.8355e-27 kg/m^3 mass equivalent
- rho_Lambda = 5.2447e-10 J/m^3
- fourth root = 2.239 meV, i.e. rho_Lambda approx (2.24 meV)^4
- Lambda = 1.089e-52 per m^2

The rounded reference (2.3 meV)^4 used for the ratio table gives
2.79841e-11 eV^4 = 2.79841e-47 GeV^4, 5.8353e-10 J/m^3, and
6.4926e-27 kg/m^3. It is 1.113 times the Route B density, exactly the
fourth power of 2.3 / 2.239. That agreement is the independent unit
conversion check: natural units to SI by rho = E^4 / (hbar c)^3, and
cosmology to SI by rho_crit = 3 H0^2 / (8 pi G), land on the same
density up to the stated rounding of 2.3 meV. Round trip back to eV^4
recovers the input with relative error 3.5e-16.

Quantum field theory says empty space has zero point fluctuations for
every field mode. Summed to a cutoff E_cut, one bosonic degree of
freedom contributes of order E_cut^4 / (16 pi^2). Fermions contribute
with the opposite sign. Phase transitions also shift the vacuum energy
by amounts set by their scale to the fourth power: QCD by about
(200 MeV)^4, electroweak by about (100 GeV to 1 TeV)^4 in round terms.

Paradox: the observed total is (2.24 meV)^4, while each known
contribution, taken alone, is larger by 31 to 121 orders of magnitude
in the table above. Either almost exact cancellation occurs between
large terms of opposite sign, or vacuum energy does not gravitate in
the naive way, or dark energy is not vacuum energy at all, or the
value is selected environmentally from many possibilities. No accepted
mechanism currently derives 2.24 meV from known physics without
putting in a comparably tuned input.

## Why it is a contradiction, and what kind

It is not a logical inconsistency inside quantum field theory alone.
Without gravity, the absolute zero of energy can be shifted by a
renormalisation counterterm and no laboratory experiment notices.
Casimir measurements detect differences in vacuum energy when geometry
changes, not the absolute value.

Gravity changes that. In general relativity, absolute energy density
and pressure source curvature. So the counterterm, the zero point sum,
and every threshold shift must together land on (2.24 meV)^4 today.
That is a naturalness and radiative stability problem: integrate out
the electron, then QCD, then heavier states, and each step shifts the
vacuum energy by far more than the final answer. Keeping the total
fixed requires retuning the bare term at each step to 1 part in
10^33, then 10^44, then 10^59, then up to about 10^121 at the Planck
scale, using the zp column. Supersymmetry would cancel boson against
fermion contributions if unbroken, but no superpartners are observed
below the TeV scale, leaving a residual of TeV order, still about
56 dex too large. Weinberg's 1989 no-go result says, under general
assumptions, a dynamical adjustment field cannot cancel the vacuum
energy to zero in flat space without fine tuning of its own.

There is also the coincidence problem, separate from the magnitude
problem: rho_Lambda is the same order as the present matter density,
Omega_Lambda about 0.685 against Omega_m about 0.315, even though
matter dilutes as the universe expands and a true constant does not.
Why the two are comparable in the present era is unexplained by a
bare constant.

## Current status, live check 29 Dec 2026

1. Magnitude problem: unsolved. Live review sources still state a
   discrepancy of 60 to 120 orders of magnitude, with the exact count
   depending on cutoff and regulator. No accepted derivation of the
   observed value exists. Solved count for this lane stays 0.

2. Planck constraints: the 2024 to 2026 search found no new Planck
   release replacing the Planck 2018 baseline
   Omega_Lambda = 0.6847 plus or minus 0.0073. Planck PR4 reanalyses
   reported in 2026 find parameters consistent with PR3 within about
   1 sigma for large data combinations, with a weaker lensing anomaly
   and, in one PR4 plus lensing plus non-CMB combination, a preference
   for dynamical dark energy of about 1.5 to 1.8 sigma. That is a hint
   level result, not a replacement cosmology.

3. DESI dynamical dark energy: provisional, not a discovery.
   DESI Data Release 2, March 2025, arXiv:2503.14738, using more than
   14 million galaxies and quasars, prefers evolving dark energy in
   the w0, wa parametrisation w(a) = w0 + wa (1 - a) at 3.1 sigma for
   DESI BAO plus CMB, and 2.8 to 4.2 sigma when supernova samples are
   added, depending on the sample: Pantheon+ 2.8, Union3 3.8,
   DES Year 5 4.2. DESI BAO alone remains consistent with Lambda CDM.
   Best fits favour w0 greater than -1 and wa less than 0, for example
   w0 = -0.752 plus or minus 0.057, wa about -0.86 for the DES Year 5
   combination, which crosses w = -1 in the past. That crossing is
   hard for a single simple scalar field.
   In 2026 reporting, a DES supernova recalibration, DES-Dovekie,
   lowered the strongest combination from 4.2 sigma to 3.2 sigma,
   described by its authors as only a weak preference. All of this is
   below the 5 sigma discovery threshold, depends on combining data
   sets and on the w0, wa form, and is conditional on no unknown
   systematic error. If confirmed at 5 sigma by independent data, a
   pure constant Lambda is ruled out and the magnitude problem must be
   restated for a dynamical field. If it fades, Lambda CDM stands and
   the magnitude and coincidence problems remain exactly as above.
   Either outcome leaves the 10^33 to 10^121 cancellation question
   untouched. DESI tests whether dark energy changes. It does not
   explain why its scale is meV.

## Computation

Files in this folder:

- analysis.py: all arithmetic, definitions stated in the docstring.
- results.json: machine readable output, including every ratio,
  sensitivity, and both unit conversion routes.

Sensitivity is exact and brutal: ratio scales as E_cut^4, so
d log10 ratio / d log10 E_cut = 4. Doubling the cutoff multiplies the
ratio by 16, plus 1.204 dex. A 10 percent higher cutoff multiplies it
by 1.4641, plus 0.166 dex. One decade in cutoff is 4 dex in ratio.
That is why quoting 10^120 without naming the cutoff and prefactor is
not a checkable claim, and why the table above names both.

## Checkable dent

This lane does not solve the problem. It makes one dent that anyone
can verify in minutes by running analysis.py:

1. The discrepancy is regulator and cutoff dependent in its headline
   exponent, 120.099, 120.701, or 122.900 for the three Planck scale
   conventions in the table, and about 56 to 59 dex at the TeV scale.
   Any future claim in this lab must state cutoff, prefactor, and
   observed reference before quoting an exponent.

2. The minimum unavoidable tuning, from the electron threshold alone,
   is 31.188 dex with the one-boson prefactor and 33.387 dex raw.
   A proposed mechanism that only addresses Planck scale physics and
   does not survive integrating out known thresholds, electron first,
   then QCD at 41.559 dex, then TeV at 56.355 dex, without retuning,
   has not dented the problem. That is a concrete pass or fail test
   for any candidate idea brought to this lane.

3. The observational fork is sharp and dated: DESI style evidence
   must reach 5 sigma with independent data and survive supernova
   recalibration, or w = -1 stands. Track the sigma value and the
   sample dependence, not headlines. At the 29 Dec 2026 check it is
   3.2 sigma for the recalibrated strongest combination, provisional.

Next step, local only: apply the threshold survival test in point 2
to candidate mechanisms one by one, starting with unbroken versus
broken supersymmetry and dimensional regularisation, and record at
which threshold each one first requires retuning. No posting,
submission, or spend without separate approval.

## Sources, live search 29 Dec 2026

- Cosmological constant problem, discrepancy range and regulator
  dependence: https://en.wikipedia.org/wiki/Cosmological_constant_problem
- Bousso review, 60 to 120 orders, cancellation to 1 part in 10^120:
  https://ar5iv.labs.arxiv.org/html/1203.0307
- Bernard and LeClair, observed rho_Lambda and 10^120 factor:
  https://arxiv.org/pdf/1211.4848
- Planck PR4 dynamical dark energy reanalysis, 2026:
  https://arxiv.org/html/2604.03756
- DESI evolving dark energy summary, DR2 sigma values and 2026
  recalibration to 3.2 sigma:
  https://anomalyregistry.com/case/ar-0778/evolving-dark-energy/
- DESI DR2 summary, BAO alone consistent with Lambda CDM:
  https://math.observer/breakthroughs/desi-dr2-evolving-dark-energy-2025/
- Planck 2018 parameters as cited in text: arXiv:1807.06209
- DESI DR2 BAO and cosmological constraints as cited in text:
  arXiv:2503.14738
