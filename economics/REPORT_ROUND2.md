# Economics, round two: vacancy tightness nonlinear Phillips curve

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane. Benchmark only, criterion failed.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting. Haseem chooses the problems and approves every claim.

## Criterion fixed in advance

From REPORT.md: vacancy-to-unemployment tightness with a nonlinear
specification must beat AR1 annual inflation MAE 0.942 at 1 year and
1.242 at 2 years on fixed origins, or the nonlinear curve is not
helping us either.

## Data and a sample problem stated plainly

JOLTS job openings (FRED JTSJOL, BLS) start 2000-12, so tightness
theta = openings / unemployed persons (FRED UNEMPLOY, BLS) exists
only from 2000-12. Both series obtained via the GitHub connector
from pmichaillat/michez-rule raw files, 291 months to 2025-02,
underlying source BLS public domain. Theta ranges 0.153 (2009-07)
to 2.018 (2022-03), annual mean 1.205 in 2021, 1.867 in 2022,
1.531 in 2023, 1.155 in 2024. CPI and annual inflation as round one.

Consequence: vacancy models cannot run on the round-one 1990-2024
origins. The test runs annual origins where tightness exists with
at least 10 training pairs (2011-2023 at h1, 2012-2022 at h2), AR1
recomputed on identical origins, plus monthly YoY inflation at
12 and 24 months, origins 2010-01 onward, about 179 origins.
Literal comparison with 0.942 and 1.242 is reported too, with the
warning that the annual sample now includes the 2021-2022 surge,
so same-origin AR1 is the fair bar.

Specs fixed before running: AR1; AR1 + theta; AR1 + hinge
max(0, theta - 1); AR1 + theta + hinge; AR1 + log theta. Direct
h-step, expanding training, no leakage.

## In sample, the nonlinear curve looks strong

Monthly YoY inflation on theta and hinge, 291 months: slope below
theta = 1 is 0.29 (t 0.92), hinge coefficient 5.45 (t 8.38),
R2 0.512 against 0.393 for linear theta alone. Annual form,
2001-2024: hinge 5.92 (t 2.69), R2 0.573. This matches the
Benigno and Eggertsson inverse-L story in sample. It is also
exactly the kind of fit that can be one episode, 2021-2022,
wearing a curve.

## Out of sample, it fails

Annual inflation MAE, percentage points:

| horizon | origins | AR1 same origins | best tightness spec | fixed bar |
|---|---|---:|---:|---:|
| 1 year | 2011-2023, n=13 | 1.300 | 1.429 (log theta) | 0.942 |
| 2 years | 2012-2022, n=11 | 1.764 | 1.543 (theta + hinge) | 1.242 |

Monthly YoY inflation MAE, origins 2010-01 onward:

| horizon | n | AR1 | best tightness spec |
|---|---:|---:|---:|
| 12 months | 179 | 1.342 | 1.604 (theta) |
| 24 months | 177 | 1.424 | 1.497 (theta) |

Every tightness spec is worse than same-origin AR1 at annual h1
and at both monthly horizons. The one exception, annual h2,
beats same-origin AR1 (1.543 against 1.764) but still misses the
fixed 1.242 bar, rests on 11 origins, and is contradicted by
monthly h24 on 177 origins. Post hoc sensitivity, labelled as
such: origins ending 2019, hinge beats AR1 at annual h1
(0.668 against 0.721, n=9) but still loses monthly h12
(0.900 against 0.863, n=120). Small annual samples flatter,
monthly does not.

Why: estimated on pre-surge data, the hinge coefficient is fitted
mostly on 2018-2019 tightness with low inflation, then the surge
arrives with supply shocks the curve cannot separate, and the
disinflation after 2022 happens while theta stays above 1. The
model overpredicts after the peak. In-sample R2 0.51, out-of-sample
worse than AR1: a measured failure, same shape as round one where
unemployment also added nothing.

## Verdict

Criterion not met at either horizon, on the literal bar or the
fair same-origin bar at h1. Vacancy tightness in these simple
nonlinear forms does not help us forecast inflation. This does
not refute structural nonlinear Phillips models with expectations
and supply controls, it refutes the claim that theta alone, added
to AR1, forecasts better. Nothing solved, no claim.

Next dent, criterion fixed now: add supply and expectations
controls (energy price change, import prices or survey
expectations) to the hinge spec, and it must beat same-origin
AR1 monthly h12 MAE 1.342 and annual h1 same-origin 1.300, or
this lane drops Phillips forecasting and moves to the shelf.

Files: analysis_round2.py, results_round2.json,
results_round2_pre2020.json, jtsjol.csv, unemploy.csv.
