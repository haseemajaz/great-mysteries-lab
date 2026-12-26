# Economics, first attack

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane. Reproduction and benchmark only.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting. Haseem chooses the problems and approves every claim.

## Open problems checked, 26 Dec 2026

- Phillips curve shape: Haschka (Research in Economics, 2024) finds
  the US inflation-unemployment relationship weakened since the 1980s,
  with globalisation and anchored expectations as candidate causes.
  Benigno and Eggertsson (June 2025) argue a nonlinear inverse-L curve
  in vacancy tightness explains the 2020s surge that a flat linear
  curve missed. A 2026 preprint (not peer reviewed) finds the US slope
  more than doubles in tight labour markets. No consensus form.
- Forecast skill: official forecasters beat a naive last-year rule
  one year ahead in published scorecards, but average misses remain
  about 0.7 to 1.4 points for growth and inflation. Beating
  persistence out of sample is the honest bar.
- Shelf: growth slowdowns, debt sustainability, inequality dynamics,
  monetary transmission lags. Each needs a checkable dent before
  opening.

## Real data obtained

Via the GitHub connector, no exec scraping:

- datasets/cpi-us, data/cpiai.csv: US CPI monthly, 1,366 months,
  1913-01 to 2026-11. Source BLS. Licence PDDL v1.0 per repo README.
  October 2025 is missing in the source, so year-on-year inflation is
  matched by calendar date, not row offset, and annual average
  inflation ends in 2024. Latest YoY inflation 3.677 percent,
  2026-11.
- datasets/employment-us, data/aat1.csv: BLS annual unemployment
  rate, 1941 to 2025 in file, matched annual sample 1941 to 2024.
  US federal government work, public domain per repo README.
- datasets/gdp-us, data/quarter.csv: US real GDP growth, chained,
  319 quarters from 1947. Source assumed public domain US federal
  government per repo README. Latest 4.3 percent annualised,
  2026-07 quarter in file.

## Phillips curve stability test

Annual inflation (annual average CPI) on annual unemployment, OLS:

| era | n | slope | t | R2 | corr | accel. slope | accel. t |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1948-1969 | 22 | -1.005 | -2.63 | 0.257 | -0.507 | -0.359 | -0.58 |
| 1970-1989 | 20 | -0.028 | -0.05 | 0.000 | -0.012 | -1.177 | -3.88 |
| 1990-2019 | 30 | -0.129 | -0.98 | 0.033 | -0.181 | -0.148 | -1.08 |
| 2020-2024 | 5 | -0.891 | -1.61 | 0.462 | -0.680 | 0.090 | 0.10 |
| 1948-2024 | 77 | 0.134 | 0.68 | 0.006 | 0.078 | -0.282 | -1.75 |
| 1990-2024 | 35 | -0.320 | -2.17 | 0.125 | -0.353 | -0.118 | -0.73 |

Verdict: no stable linear Phillips curve in annual US data. The
levels slope is strong only in 1948-1969, zero in 1970-1989 when
supply shocks dominated, and weak after 1990. The accelerationist
form (change in inflation on unemployment) is strong only in
1970-1989. Full-sample levels slope is even positive, driven by era
means, a textbook warning against pooling regimes. This reproduces
the literature flattening and instability, it does not resolve it.
Annual data, no expectations, no supply controls, no vacancy
tightness measure: all stated limits.

## Forecast benchmark, fixed origins, no leakage

Models refit on data up to each origin only. MAE in percentage
points.

Annual inflation, origins 1990-2024:

| horizon | persistence | expanding mean | AR1 | AR1 + unemployment |
|---|---:|---:|---:|---:|
| 1 year | 1.113 | 1.260 | 0.942 | 1.071 |
| 2 years | 1.469 | 1.289 | 1.242 | 1.618 |
| 3 years | 1.352 | 1.320 | 1.260 | 1.540 |

Adding unemployment to the inflation forecast makes it worse at
every horizon. The Phillips variable does not help forecast annual
inflation out of sample in this simple form. That is the measured
failure of this lane, consistent with the flat-curve literature.

Annual unemployment: AR1 MAE 0.781 at 1 year beats persistence
0.837, but at 3 years the expanding mean 1.310 beats both.

Monthly YoY inflation, origins from 2000-01, about 310 origins:
AR1 MAE 0.323 at 1 month, 0.960 at 6 months, 1.311 at 12 months,
against persistence 0.325, 1.024, 1.559. Small, real gains.

Quarterly real GDP growth, origins from 1990: persistence is bad,
MAE 2.876 at 1 quarter. Expanding mean 2.198 and AR1 2.175 barely
differ. Growth is close to unforecastable beyond its mean at this
resolution, recessions included in the origins.

## Honest verdict

Nothing solved, no claim. The lab can now reproduce the two central
facts: an unstable Phillips relationship and forecast errors near
1 point at annual horizons, with simple AR models beating naive
rules by small margins and unemployment adding nothing to inflation
forecasts. Next dent: vacancy-to-unemployment tightness and a
nonlinear specification tested out of sample against the AR1
benchmark above, success criterion fixed in advance, beat AR1 MAE
0.942 at 1 year and 1.242 at 2 years on fixed origins, or the
nonlinear curve is not helping us either.

Files: analysis.py, results.json, cpi_us.csv,
employment_us_aat1.csv, gdp_us_quarter.csv, source READMEs alongside.
