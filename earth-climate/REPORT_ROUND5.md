# Earth and climate, round five, subsurface warm water volume

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
Benchmark on real public data. No climate claim beyond the numbers.

## Data

Target and round four predictors unchanged: NOAA Oceanic Nino
Index seasons, NOAA CPC SOI and central Pacific 850 hPa trade wind
anomaly. New predictor obtained through the GitHub connector from
hausfath/climate-dashboard, assets/data/enso_warm_water_volume.csv,
blob SHA c65f5cbabebe818dc0cb4f5fbf3aa537c5c9f724, file dated
2026-12-20 in its header. Source NOAA PMEL warm water volume,
volume of water warmer than 20 C between 5N and 5S, 120E to 80W,
anomaly in units of 1e14 cubic metres, 563 months 1980-01 to
2026-11, public domain source data. Saved as
enso_warm_water_volume.csv. This is the subsurface predictor round
four said was missing.

## Protocol

Same fixed origins as rounds three and four: monthly from 2000-01,
leads 1 to 12, direct OLS per lead, expanding training pairs with
target at or before the origin, no future data in any fit. Models:
persistence; full, the round four model unchanged; wwv_only, 3 month
mean WWV; ar_wwv, ONI plus WWV; oni_tend_wwv, ONI, ONI tendency,
WWV; full_wwv, full plus WWV; full_wwv_tend, full plus WWV and WWV
3 month tendency. Criterion fixed in round four, before this data
was obtained: a WWV model must reach lead 6 ACC above 0.5 overall
and spring origin lead 6 ACC above 0.4, else the horizon stands at
5 months. Code forecast_enso_round5.py, numbers
enso_round5_results.json. Round four numbers reproduced exactly for
persistence and full at every lead, a protocol check.

## Results, ACC by lead

Lead, n, persistence, full, wwv_only, ar_wwv, oni_tend_wwv,
full_wwv, full_wwv_tend:

1, 321, 0.9715, 0.9862, 0.3280, 0.9798, 0.9858, 0.9860, 0.9891
2, 320, 0.8931, 0.9389, 0.3827, 0.9201, 0.9370, 0.9377, 0.9496
3, 319, 0.7786, 0.8567, 0.3993, 0.8257, 0.8527, 0.8530, 0.8752
4, 318, 0.6450, 0.7462, 0.3834, 0.7063, 0.7405, 0.7379, 0.7688
5, 317, 0.5046, 0.6128, 0.3434, 0.5698, 0.6052, 0.5973, 0.6333
6, 316, 0.3685, 0.4627, 0.2917, 0.4274, 0.4560, 0.4392, 0.4774
7, 315, 0.2474, 0.3057, 0.2389, 0.2938, 0.3073, 0.2783, 0.3126
8, 314, 0.1460, 0.1512, 0.1935, 0.1876, 0.1819, 0.1427, 0.1686
9, 313, 0.0673, 0.0128, 0.1586, 0.1227, 0.1151, 0.0677, 0.0795
10, 312, -0.0110, -0.0971, 0.1360, 0.0977, 0.1144, 0.0618, 0.0637
11, 311, -0.0237, -0.1578, 0.1237, 0.0960, 0.1382, 0.0859, 0.0832
12, 310, -0.0414, -0.1609, 0.1200, 0.1034, 0.1550, 0.1086, 0.1043

## Criterion verdict: not met

Best WWV model at lead 6 is full_wwv_tend at ACC 0.4774, above
full 0.4627 and persistence 0.3685, below the 0.5 line. Spring
origin lead 6, n 81: persistence 0.0982, full 0.3866, wwv_only
0.3263, ar_wwv 0.3961, oni_tend_wwv 0.4558, full_wwv 0.4000,
full_wwv_tend 0.4438. The spring half of the criterion, above 0.4,
is met by oni_tend_wwv and full_wwv_tend. The overall half is met
by none. By the rule fixed in advance, the skill horizon stands at
5 months. Lead 5 improves to 0.6333 with full_wwv_tend against
persistence 0.5046, a margin gain inside the horizon. MAE at lead
6: persistence 0.7026, full 0.5812, full_wwv_tend 0.5724, best.

What WWV does do, measured: it is the only predictor family here
with positive ACC at leads 9 to 12, wwv_only 0.1586, 0.1360,
0.1237, 0.1200 where persistence and full are near zero or
negative. Subsurface memory is real at long lead in this test, but
its size is about 0.12 to 0.16 ACC, far below usable skill, and
adding it to the full model dilutes it. The parsimonious
oni_tend_wwv beats full_wwv at leads 6 to 12, so the SOI and trade
terms cost more than they add once WWV is present.

## Honest verdict

The predictor theory pointed to was obtained and tested under the
criterion fixed before seeing it. It helps, most clearly at spring
origins and at leads 9 to 12, and it does not extend the horizon.
Horizon stands at 5 months by ACC 0.5 convention. No ENSO forecast
claim is made. WWV publication lag is also real: the file is a
monthly product published in arrears, so an operational system
would often forecast from last month WWV, weaker than this test.

## Failures and next step

No run failures. A transcription error in the first draft of this
report table, lead 11 full copied from the round four ar1 line, was
caught against the JSON and corrected before delivery. Next dent options,
criterion to fix before running: western Pacific WWV split, which
literature argues carries the precursor signal; nonlinear or
regime split model on oni_tend_wwv; or accept the horizon and move
the lane to a different earth system target with a fresh criterion.
