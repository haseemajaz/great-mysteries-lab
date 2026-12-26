# Earth and climate, first attack

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting. Haseem chooses
the problems, sets the verification standard and approves every claim.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
Level 2 reproduction and benchmark on real public data. No climate
claim beyond the numbers below.

## Literature, checked 26 Dec 2026

- WMO State of the Global Climate 2025, released 23 Mar 2026: 2025 was
  about 1.43 plus or minus 0.13 degrees C above the 1850 to 1900
  average, second or third warmest in the 176 year record. 2024 remains
  warmest at about 1.55 degrees C. The eleven years 2015 to 2025 were
  the eleven warmest on record.
  https://reliefweb.int/report/world/state-global-climate-2025
- Copernicus ERA5, Jan 2026 release: 2025 at 1.47 degrees C above
  pre-industrial, 2024 at 1.60, long-term warming about 1.4 degrees C,
  2023 to 2025 the first three year average above 1.5 in ERA5.
- Global Carbon Budget, key targets 2025 page, budget as of Jan 2026:
  remaining budget for 1.5, 1.7 and 2 degrees C estimated at 170, 525
  and 1,055 billion tonnes CO2, roughly 4, 12 and 25 years at current
  emission levels. Fossil CO2 projected 38.1 Gt in 2025.
  https://globalcarbonbudget.org/key-targets-2025/
- Indicators of Global Climate Change update, Forster et al. 2025,
  gives a smaller 1.5 degree budget, 130 GtCO2 from 2025 at 50 percent
  probability, 80 at 67 percent, 30 at 83 percent. Method differences
  explain the gap with the Global Carbon Budget figure. Both say the
  1.5 degree budget is nearly used up.
- Checkable prediction benchmark chosen: ENSO forecasting. Literature
  skill convention is anomaly correlation above 0.5. A convolutional
  network held skill to 17 months, echo state networks report skill to
  about 18 to 21 months with a non-operational filter caveat, and a
  30 model comparison on 2012 to 2022 origins found no model above
  0.5 correlation beyond about 9 months and none distinguishable from
  climatology from lead 3 on that test period. ENSO skill claims are
  test period sensitive. That is the benchmark discipline this lane
  adopts: fixed origins, baselines first, significance stated.
  https://pinneapple-labs.github.io/PINNeAPPle/guides/enso_forecasting/

## Real data

NOAA Global Monitoring Laboratory Mauna Loa monthly CO2, fetched file
by file through the GitHub connector from datasets/co2-ppm,
data/co2-mm-mlo.csv. NOAA data is public domain United States
government data, the datasets repo packages it for reuse. No exec
scraping.

- 825 monthly rows, 1958-03 to 2026-11.
- First value 315.71 ppm, last value 429.18 ppm.
- Annual mean 1959: 315.98 ppm. Annual mean 2025: 427.35 ppm.
- Decade trends on annual means, ppm per year: 1960s 0.8087, 1970s
  1.2361, 1980s 1.6060, 1990s 1.5757, 2000s 2.0393, 2010s 2.4286,
  2016 to 2025 2.5213. Growth has roughly tripled since the 1960s.

## Forecast test

Rolling origin, expanding window refit at each origin, origins from
2016-01, horizons 1 and 12 months. Code forecast_co2.py, full numbers
results.json, data co2_mm_mlo.csv alongside.

Horizon 1 month, 130 origins, MAE ppm:
seasonal persistence 2.5725, persistence plus growth 0.5546,
linear only 9.7445, linear plus seasonal 9.7507,
quadratic plus seasonal 1.0261.

Horizon 12 months, 119 origins, MAE ppm:
seasonal persistence 2.4888, persistence plus growth 0.5433,
linear only 10.4348, linear plus seasonal 10.3887,
quadratic plus seasonal 1.1150.

Bias tells the story. Linear models fitted since 1958 underpredict by
about 10 ppm because growth accelerated. Quadratic plus seasonal
still underpredicts by about 1.0 to 1.1 ppm. The simple winner at
both horizons is last year same month plus the last decade mean
growth rate, MAE about 0.55 ppm, bias near zero.

## Honest verdict

At 1 and 12 month horizons, monthly CO2 is highly forecastable with a
trivial baseline, because trend plus seasonality dominates. That is
not climate prediction skill in the hard sense. It says nothing about
temperature, rainfall, ENSO phase or extremes, where the literature
benchmark above shows skill collapsing beyond a few months. The
useful dent here is discipline: any future model in this lane must
beat persistence plus growth on fixed origins before it earns
attention, and a long window linear trend is a measured failure, off
by about 10 ppm, because the system accelerated.

## Failures

- First growth baseline scaled growth by horizon, which was wrong
  because the seasonal base is always 12 months before target. Fixed,
  rerun, numbers above are from the fixed code.
- No temperature anomaly series fetched yet, CO2 only.
- ENSO benchmark is literature only, no Nino 3.4 series run yet.

## Next step

Fetch a Nino 3.4 monthly series from a public repo and run the same
fixed origin protocol at leads 1 to 12 against persistence and
climatology, correlation and MAE, spring barrier split. Then a global
temperature anomaly series with ENSO as a covariate, out of sample
only.
