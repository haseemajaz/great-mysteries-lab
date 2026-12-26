# Earth and climate, round three, ENSO forecast benchmark

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
Benchmark on real public data. No climate claim beyond the numbers.

## Data

NOAA Oceanic Nino Index, three month running mean Nino 3.4 SST
anomaly, fetched through the GitHub connector from
datasets/el-nino-oni, data/seasons.csv, blob SHA
932ae6ee94e6712905e67e20dbe14996d811602b. NOAA data is public domain
United States government data, packaged by the datasets project.
922 seasons, centre months 1950-01 to 2026-10, latest ONI 2.73.
A synthetic looking event only ENSO repo was inspected and rejected.
Note the overlap: consecutive ONI values share two of three months,
so short lead skill is inflated by construction and stated as such.

## Protocol

Fixed monthly origins from 2000-01, leads 1 to 12 months, expanding
training data strictly before each origin. Forecasts: persistence,
calendar month climatology from prior years, and direct AR(1)
regression per lead. Metrics: anomaly correlation, ACC, and MAE in
degrees C. Skill convention ACC above 0.5. Code forecast_enso.py,
numbers enso_results.json, data oni_seasons.csv.

## Results

Lead, n, persistence ACC, persistence MAE, climatology MAE, AR ACC,
AR MAE:

1, 321, 0.9715, 0.1590, 0.6337, 0.9714, 0.1580
2, 320, 0.8931, 0.3043, 0.6317, 0.8921, 0.2983
3, 319, 0.7786, 0.4324, 0.6305, 0.7755, 0.4108
4, 318, 0.6450, 0.5405, 0.6298, 0.6388, 0.4967
5, 317, 0.5046, 0.6286, 0.6296, 0.4946, 0.5558
6, 316, 0.3685, 0.7026, 0.6296, 0.3537, 0.5906
7, 315, 0.2474, 0.7560, 0.6300, 0.2244, 0.6107
8, 314, 0.1460, 0.7950, 0.6307, 0.1055, 0.6216
9, 313, 0.0673, 0.8203, 0.6313, -0.0228, 0.6292
10, 312, 0.0110, 0.8462, 0.6315, -0.3639, 0.6338
11, 311, -0.0237, 0.8700, 0.6309, -0.1785, 0.6357
12, 310, -0.0414, 0.8884, 0.6303, -0.0634, 0.6376

Climatology ACC was about -0.27 at every lead, a calendar month mean
artefact on an anomaly series, while its MAE stayed near 0.63.

## Honest verdict

Persistence skill horizon is 5 months by the ACC 0.5 convention,
dropping below at lead 6, ACC 0.3685. AR damping improves MAE at
leads 3 to 8, best 0.5906 against climatology 0.6296 at lead 6, but
does not extend the correlation horizon. Beyond lead 8 nothing here
beats climatology on MAE. This is the hard counterpart to round one
CO2, where a trivial baseline held MAE 0.55 ppm at 12 months. ENSO
memory from its own index alone is about five months. Any model
claiming longer skill in this lane must beat these fixed origin
numbers, spring barrier split included.

## Failures and next step

No subsurface or wind predictors yet, index only. No spring barrier
split yet. Next: add SOI and subsurface proxies if a public series is
obtainable, split origins by season, and test whether lead 6 to 9
ACC can be pushed above 0.5 out of sample.
