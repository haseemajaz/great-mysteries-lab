# Earth and climate, round four, ENSO predictors

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
Benchmark on real public data. No climate claim beyond the numbers.

## Data

Target unchanged from round three: NOAA Oceanic Nino Index, 922
seasons, 1950-01 to 2026-10, via datasets/el-nino-oni.

New predictors obtained through the GitHub connector from
hausfath/climate-dashboard, assets/data/enso_soi_trade_winds.csv,
blob SHA 4fd2c3350f2a2c8a3eeea21691fcf8a09d522865, file dated
2026-12-03 in its header. Source data NOAA CPC, public domain:
Southern Oscillation Index, standardized Tahiti minus Darwin sea
level pressure, 911 months 1951-01 to 2026-11, negative is El Nino
like; equatorial 850 hPa trade wind anomalies, 575 months 1979-01 to
2026-11. Saved as soi_trade_winds.csv. No subsurface ocean heat
content series was obtained this round, stated plainly.

## Protocol

Same fixed origins as round three: monthly from 2000-01, leads 1 to
12, direct OLS per lead, expanding training pairs with target at or
before the origin, so no future data enters any fit. Models:
persistence; ar1, ONI only; ar_soi, ONI plus 3 month mean SOI;
ar_soi_trade, plus 3 month mean central Pacific trade wind anomaly;
full, ONI, ONI 3 month tendency, 3 month SOI, current SOI, trade
wind. Skill convention ACC above 0.5. Code forecast_enso_round4.py,
numbers enso_round4_results.json. ONI overlap caveat from round
three still applies at short leads.

## Results, ACC by lead

Lead, n, persistence, ar1, ar_soi, ar_soi_trade, full:

1, 321, 0.9715, 0.9714, 0.9723, 0.9717, 0.9862
2, 320, 0.8931, 0.8921, 0.8950, 0.8918, 0.9389
3, 319, 0.7786, 0.7755, 0.7820, 0.7732, 0.8567
4, 318, 0.6450, 0.6388, 0.6521, 0.6343, 0.7462
5, 317, 0.5046, 0.4946, 0.5153, 0.4847, 0.6128
6, 316, 0.3685, 0.3536, 0.3789, 0.3330, 0.4627
7, 315, 0.2474, 0.2241, 0.2487, 0.1842, 0.3057
8, 314, 0.1460, 0.1043, 0.1277, 0.0415, 0.1512
9, 313, 0.0673, -0.0289, 0.0311, -0.0833, 0.0128
10, 312, 0.0110, -0.4193, -0.0260, -0.1720, -0.0971
11, 311, -0.0237, -0.1626, -0.0347, -0.2097, -0.1578
12, 310, -0.0414, -0.0606, -0.0129, -0.1971, -0.1609

MAE at lead 6: persistence 0.7026, ar1 0.5906, ar_soi 0.5959,
ar_soi_trade 0.6229, full 0.5812. Full MAE at leads 1 to 5: 0.1106,
0.2300, 0.3387, 0.4315, 0.5136, best of the five models at every
lead up to 6, worse than ar1 from lead 7 on.

Answer to the round three question: lead 6 to 9 ACC above 0.5 out of
sample was not reached. Best lead 6 ACC is full at 0.4627, up from
persistence 0.3685. Lead 7 best 0.3057, lead 8 best 0.1512, lead 9
best 0.0673. The skill horizon stays 5 months, though full at lead 5
is 0.6128 against persistence 0.5046, a real margin gain inside the
horizon. Most of that gain comes with the ONI tendency term in full,
not from SOI alone: ar_soi adds only about 0.01 to 0.02 ACC at
leads 4 to 7. Trade wind anomaly hurts at every lead from 3 on in
this linear setup, a measured failure, not evidence the winds carry
no information in richer models.

## Spring barrier split, leads 6 to 9

Origins in February to April, n about 80, against other origins,
n 235. ACC, spring then other:

Lead 6: persistence 0.0982 / 0.4676, full 0.3866 / 0.4977
Lead 7: persistence 0.0686 / 0.3254, full 0.2553 / 0.3372
Lead 8: persistence 0.0599 / 0.1886, full 0.1400 / 0.1646
Lead 9: persistence 0.0776 / 0.0642, full 0.0635 / -0.0053

The spring barrier is visible in our own numbers: at lead 6,
spring origins are near useless for persistence while other origins
sit just under the 0.5 line. Full partly repairs spring origins at
leads 6 and 7 but reaches 0.5 nowhere in the split.

## Honest verdict

Adding SOI helps slightly, trade winds hurt in linear form, and ONI
tendency helps most, yet the 5 month horizon does not move. This
matches the literature warning from round three that ENSO skill
claims beyond about 9 months are test period sensitive, and our
fixed origin test cannot support one. Subsurface heat content, the
predictor theory says should matter most at long lead, is still
missing from this lane.

## Failures and next step

First run of the script was too slow under shared CPU because
features were recomputed inside the origin loop; precomputing the
feature matrices fixed it, results unchanged in design. No
subsurface series obtained. Next: equatorial Pacific upper ocean
heat content or warm water volume from a public connector source,
same fixed origins, success criterion fixed now: lead 6 ACC above
0.5 overall and spring origin lead 6 ACC above 0.4, else the
horizon stands at 5 months.
