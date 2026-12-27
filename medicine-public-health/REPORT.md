# Medicine and public health, first attack

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane. Reproduction and benchmark only. Aggregate public
data only, no individual data, no diagnosis, no medical advice.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting. Haseem chooses the problems and approves every claim.

## Open problems checked, 27 Dec 2026

- Mortality forecasting: Lee and Carter (1992) extrapolation of
  age-specific death rates is still the benchmark. Retrospective US
  tests found it tended to under-predict life expectancy gains at
  long horizons, with intervals too broad under 40 years and too
  narrow beyond 50. Newer models, for example maximum entropy
  mortality (Pascariu et al., 2019), report about 33 percent better
  MASE than Lee-Carter on Human Mortality Database data. No model
  handles structural breaks and shocks well.
- Post-COVID recovery: WHO World Health Statistics 2025 reports
  global life expectancy fell 1.8 years between 2019 and 2021,
  reversing a decade of gains, with slower recovery since. GBD 2023
  estimates global life expectancy returned to 2019 levels by 2023
  in aggregate, while an Oxford and Max Planck preprint through
  2024 finds 31 of 34 high-income countries still below their
  pre-pandemic trend. Temporary shock or lasting scar is open.
- Shelf: antimicrobial resistance burden, pandemic early warning,
  healthy life expectancy gaps, cause-of-death data quality. Each
  needs a checkable dent and aggregate data before opening.

## Real data obtained

Via the GitHub connector, no exec scraping:

- datasets/life-expectancy-by-country, data/life-expectancy.csv
  (blob ea6ca1ad) and data/life-expectancy-regions.csv
  (blob 296a98c6). Life expectancy at birth, total, women and men,
  217 countries and territories plus regions, 1960 to 2024.
  Source World Bank World Development Indicators SP.DYN.LE00.IN,
  built on UN World Population Prospects. Licence CC BY 4.0.
- Caveats from the source README: period life expectancy is not a
  forecast for one person, war and famine make sudden holes, many
  figures are UN estimates where deaths are not all registered.

World life expectancy: 50.94 years in 1960, 72.87 in 2019, fell to
71.22 in 2021, back to 73.48 in 2024. Pakistan: 44.10 in 1960,
66.73 in 2019, 65.70 in 2020, 67.80 in 2024. United States: 69.77
in 1960, 78.79 in 2019, 76.33 in 2021, 78.89 in 2024.

## Forecast benchmark, fixed origins, no leakage

Panel of all countries with at least 31 years of history at each
origin. Origins 1990, 1995, 2000, 2005, 2010, 2014, 2019.
Horizons 1, 5 and 10 years. Each model sees only years up to the
origin. Models: persistence (last value), drift20 (mean annual
change over last 20 years, extrapolated), drift_all (same over all
history), trend20 (OLS linear trend on last 20 years, raw level),
ar1_change (AR(1) on annual changes over last 30 years, iterated,
phi clipped to plus or minus 0.9).

MAE in years, pooled over origins:

| model | h=1, n=1511 | h=5, n=1511 | h=10, n=1295 |
|---|---:|---:|---:|
| persistence | 0.5064 | 1.5666 | 2.8791 |
| drift20 | **0.4539** | 1.1709 | 2.2113 |
| drift_all | 0.4648 | 1.2202 | 2.2837 |
| trend20 | 1.0462 | 1.7144 | 2.7769 |
| ar1_change | 0.4664 | **1.0846** | **2.1181** |

Bias at h=10: persistence -2.5475 years (systematic under-prediction
of gains, matching the Lee-Carter retrospective finding in
miniature), drift20 +0.2681, ar1_change +0.0798.

RMSE tells a second story: ar1_change has the worst tail at every
horizon (h=5 RMSE 2.5708 against drift_all 2.0792) despite the
best MAE. Iterating a noisy change model wins on typical countries
and loses badly on shock countries. MAE and RMSE rank the models
differently, so any future claim must fix the metric in advance.

trend20 is the measured failure: fitting the raw level and
extrapolating it carries a jump-off level error into every horizon,
the exact flaw Lee (2000) warned about for Lee-Carter. Anchoring
on the last observed value, as drift models do, halves the error.

Per-origin h=5 MAE: ar1_change best at five of seven origins,
drift20 best at 1995 and 2019. The 2019 origin, whose h=5 target
is 2024 through the pandemic, is not the worst origin for any
model; 1990 and 1995 origins, covering HIV-era mortality reversals
in parts of Africa, are worse. Shocks are not new, only their
cause changes.

## Pandemic origin check, 2019 to 2024

drift20 from 2019 forecast world life expectancy 74.26 in 2024,
actual 73.48, error +0.78 years. Pakistan forecast 68.03, actual
67.80, error +0.23. United States forecast 79.34, actual 78.89,
error +0.45. Five years on, all three sit below the pre-pandemic
drift path in this vintage, consistent with the incomplete
recovery literature, but one vintage of revised UN estimates
cannot settle shock versus scar.

## Verdict

No mystery solved. Simple anchored drift is a strong baseline,
AR(1) on changes improves typical accuracy and worsens tails,
raw trend extrapolation fails for a known reason. Next dent fixed
in advance: a robust drift model, median annual change over 20
years with shock-year trimming, must beat drift20 MAE at h=5
(1.1709) and ar1_change RMSE at h=5 (2.5708) on the same origins,
or it is not helping. Age-specific Lee-Carter needs Human
Mortality Database access, which is registration gated, so it
waits for an approved download route.
