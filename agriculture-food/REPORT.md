# Agriculture and food, first attack

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane. Benchmark and description only.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting. Haseem chooses the problems and approves every claim.

## Open problems checked, 27 Dec 2026

- Yield gap: the difference between actual yield and attainable
  yield in the same biophysical conditions. Mueller et al. (Nature,
  2012) found closing gaps to 100 percent of attainable could raise
  production 45 to 70 percent for most crops, with fertilizer,
  irrigation and climate controlling variability, and about 30
  percent cereal gains possible while cutting nutrient overuse.
- Yield stagnation risk: Gerber et al. (Nature Food, 2024), ten
  crops 1975 to 2010, found yield gaps widening for most annual
  crops, but rice and wheat with 84 and 56 percent of area under
  ceiling pressure, meaning actual yields closing on attainable
  yields, which correlates with later stagnation. The open problem
  is raising the ceiling itself, not only closing the gap.
- Food security is not yield alone: water sustainability, nutrient
  overuse, prices, trade and access all bind. A national average
  yield series cannot answer it, and this lane does not claim to.
- Shelf: climate shocks and yield volatility, soil carbon,
  post-harvest loss, seed systems. Each needs a checkable dent.

## Real data obtained

Via the GitHub connector, no exec scraping:

- rfordatascience/tidytuesday, data/2020/2020-09-01/
  cereal_crop_yield_vs_fertilizer_application.csv, blob
  8460011946b35230e63a9bcf44d0a1a8714ecb9f, 11,965 rows, 240
  entities, 1961 to 2018. Source Our World in Data crop yields,
  underlying FAO national average yields. OWID data is CC BY;
  the mirror repo has no licence file found, so attribution is
  kept here and in the file name record. The larger
  key_crop_yields.csv (1.19 MB) was too large for the connector
  and was not fetched by other routes.
- Analysis keeps 151 countries with at least 50 annual cereal
  yield observations. Regions and aggregates (no ISO code or
  OWID codes) are dropped. Yield is tonnes per hectare, national
  average across cereals, so crop mix shifts move it.

## Forecast benchmark, fixed origin, no leakage

Origins 2000 onward, expanding window, minimum 30 training years.
At origin t only data up to t is used. Horizons 1 and 5 years.
Models: persistence (last year), 5-year mean, full linear trend
extrapolation, damped trend (last value plus half the trend slope),
log trend, and AR(1) on first differences with drift.

| model | h1 MAE t/ha | h1 MAPE % | h5 MAE t/ha | h5 MAPE % |
|---|---:|---:|---:|---:|
| persistence | 0.2769 | 11.41 | 0.4807 | 17.49 |
| mean5 | 0.3285 | 12.32 | 0.5261 | 17.93 |
| linear trend | 0.4516 | 16.54 | 0.5781 | 20.52 |
| damped trend | 0.2754 | 11.40 | 0.4570 | 17.16 |
| log trend | 0.5155 | 17.70 | 0.6791 | 22.64 |
| AR(1) differences | 0.2639 | 10.70 | 0.4433 | 16.88 |

2,716 forecasts per model at h1, 2,112 at h5, 151 countries.
Persistence is the best model in only 31 of 151 countries at h1
and 12 of 151 at h5.

Verdict: naive trend extrapolation is a measured failure. Fitting
1961 to origin and projecting the line overshoots, worst for fast
growers (China log trend h1 MAE 1.2065 t/ha). Anchoring on the
last value and adding a damped or mean-reverting increment wins.
AR(1) on differences beats persistence by about 5 percent MAE at
h1 and 8 percent at h5. That is a small, real edge, not a yield
forecasting breakthrough: weather, prices and policy are absent,
and MAPE near 11 percent at one year is the honest scale of
national yield unpredictability in this data.

Pakistan h1 MAE: persistence 0.1189, AR(1) 0.0885 t/ha.
Pakistan h5 MAE: persistence 0.2594, AR(1) 0.1171 t/ha.

## Descriptive, selected countries

Cereal yield t/ha, 1961 to 2018: Pakistan 0.8564 to 3.1244,
India 0.9473 to 3.2479, Bangladesh 1.6811 to 4.7907, China
1.211 to 6.0814. Trend slope t/ha per year rose after 1990 in
Pakistan (0.0355 to 0.0509), India and Bangladesh, and fell in
China (0.1037 to 0.0656), consistent with ceiling pressure
arriving earlier where yields are already high. Nitrogen use
2017: Pakistan 107.71, India 100.08, Bangladesh 144.45, China
219.56 kg/ha. Association only, no causal claim.

The 95th percentile country cereal yield in 2018 is 7.751 t/ha
and Pakistan sits at 0.403 of it. That ratio is climate-blind
and crop-mix-blind, so it is not a yield gap estimate and must
not be quoted as one. A real gap needs attainable yield in
matched biophysical conditions, which this dataset does not have.

## Limits and next criterion

Data ends 2018, national averages hide regional and seasonal
variation, cereal mix changes contaminate the trend, and no
weather, irrigation, price or conflict variables are included.
Next dent, criterion fixed here: add lagged nitrogen fertilizer
and a pooled panel model with country effects, same fixed origins,
and it must beat AR(1) differences MAE 0.2639 at h1 and 0.4433 at
h5 out of sample, or the extra complexity is not helping. A
Pakistan-only update to 2024 needs the FAOSTAT pak_crops series
through an allowed route.

Files: analysis.py, results.json, cereal_yield_fertilizer.csv.
