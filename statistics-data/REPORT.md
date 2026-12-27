# Statistics and data, first attack, conformal prediction

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
Benchmark and exactness check on real public data. No new theorem.

## Question

Conformal prediction promises distribution-free prediction intervals
with finite-sample coverage, for any model, provided calibration and
test data are exchangeable. This lane checks the promise exactly on
real data already in the lab, and then breaks the assumption on
purpose three ways: clustered data, chronological data, and
heteroscedastic subgroups.

## Method in one paragraph

Split conformal: fit ridge regression on a training split, compute
absolute residuals on a separate calibration split of size n, take
the k-th smallest with k = ceil((n+1)(1-alpha)), and report
prediction plus or minus that value. Under exchangeability the test
score rank among n+1 scores is uniform, so exact marginal coverage
is k/(n+1), which lies in [1-alpha, 1-alpha+1/(n+1)). The +1 is the
whole finite-sample correction. Conditional coverage at every x is
impossible distribution-free (Gibbs, Cherian and Candes 2025, JRSS B;
Lei et al. 2018). Comparators: naive empirical quantile without the
+1, and a Gaussian interval from training residual sd. Normalized
conformal divides scores by a fitted residual-scale model.

## Data, all real, all already public in this lab

1. Cereal yield vs nitrogen fertilizer, Our World in Data / FAO via
   the agriculture-food lane. Complete cases only: 2,838 rows, 182
   countries, 2002 to 2017 (fertilizer missing before that in the
   file, stated plainly). Features: log fertilizer, year.
2. Life expectancy panel, World Bank SP.DYN.LE00.IN, CC BY 4.0, via
   the medicine-public-health lane. Lag-1 task: predict this year
   from last year and year. 13,853 country-years, 217 countries.
3. Mauna Loa monthly CO2, NOAA public domain via the earth-climate
   lane, 825 months. Two tasks: level from time trend plus seasonal
   harmonics, and 12-month growth from its own lags.

## Results, marginal coverage is exact when exchangeable

200 repeated random 40/30/30 splits each, mean coverage:

| dataset | alpha | theory k/(n+1) | conformal | naive quantile | Gaussian |
|---|---|---|---|---|---|
| cereal | 0.10 | 0.9002 | 0.8999 | 0.8987 | 0.9234 |
| cereal | 0.05 | 0.9507 | 0.9503 | 0.9492 | 0.9536 |
| life exp | 0.10 | 0.9001 | 0.8996 | 0.8994 | 0.9763 |
| life exp | 0.05 | 0.9502 | 0.9495 | 0.9493 | 0.9817 |
| CO2 level | 0.10 | 0.9032 | 0.9045 | 0.9003 | 0.9066 |
| CO2 growth | 0.10 | 0.9004 | 0.9004 | 0.9004 | 0.8892 |

The guarantee lands on its theoretical value to about a tenth of a
point on every dataset, with a weak ridge model. The naive quantile
sits consistently a tenth or two below target, exactly the missing
+1. Gaussian intervals over-cover life expectancy badly (0.976 at
nominal 0.90, width 4.52 years vs conformal 1.46) because residuals
are heavy tailed, and under-cover CO2 growth. Conformal width is
near Gaussian width where residuals are tame and far narrower where
they are not.

## Break 1, conditional coverage fails, normalization partly repairs

Pooled over 200 cereal splits at nominal 0.90, coverage by fertilizer
quartile, plain conformal: 0.977, 0.947, 0.905, 0.771. Marginal 0.90
hides 0.77 on high-fertilizer farms and 0.98 on low-fertilizer
farms. This is the known impossibility showing up in real data, not
a bug. Normalized conformal (scale model on log residual) compresses
the range to 0.881, 0.919, 0.933, 0.868 at similar mean width
(4.13 vs 4.09 t/ha), and at alpha 0.05 it is also narrower
(4.91 vs 5.16). Better conditional behaviour, still not exact
conditional coverage, and nobody should claim it is.

## Break 2, clustering

Country-blocked cereal splits (whole countries held out, 100 reps):
coverage 0.892 at nominal 0.90, sd across splits 0.045, against
random-split sd 0.014. Mean coverage nearly survives, reliability
per split does not. Exchangeability across rows is false when rows
share a country.

## Break 3, time

Chronological splits, no shuffling:

- Life expectancy, train to 1995, calibrate 1996 to 2005, test 2006
  onward: coverage 0.843 at nominal 0.90, 0.917 at 0.95. Restrict
  test to 2006 to 2019 and coverage is 0.930, over-covering. The
  COVID mortality shock is what breaks it. One structural break
  costs about 9 points of coverage.
- CO2 growth, train first half, calibrate next quarter, test last
  quarter: 0.741 at nominal 0.90, 0.876 at 0.95. Growth volatility
  and level shifted; calibration residuals from decades earlier are
  too small. Random split on the same task: 0.9004, exact.
- CO2 level with quadratic trend: coverage 0.014 at nominal 0.90.
  The quadratic extrapolates badly (test bias about -7.4 ppm with
  ridge, -11.2 unregularized), and conformal cannot rescue a model
  whose errors grow systematically outside the calibration era.
  Recorded as a model failure exposed by the interval, not hidden
  by it. Gaussian interval covered 0.000.

## The calibration lottery, exact

Conditional on one calibration set, true coverage is Beta(k, n+1-k)
under iid continuous scores. Standard deviation of the coverage you
actually bought: n=19, alpha 0.10, sd 0.065; n=99, sd 0.030;
n=499, sd 0.013; n=1999, sd 0.0067. Small calibration sets give an
exact average and a lottery ticket. Minimum n for a finite interval
is (1-alpha)/alpha: 9 at alpha 0.10, 19 at 0.05, 99 at 0.01.

## Honest verdict

The theorem is exactly right and exactly scoped. Marginal coverage
matched k/(n+1) on three unrelated real datasets. Every failure
came from violating the one assumption or asking for conditional
coverage the method never promised. Practical rule for this lab:
conformal intervals on any forecast we publish, random or blocked
calibration matched to the deployment shift, subgroup coverage
reported beside marginal, and chronological recalibration for time
series (adaptive conformal is the next step).

## Next criterion, fixed in advance

Adaptive conformal (online alpha update) on CO2 growth and life
expectancy chronological tasks must restore long-run coverage to
within 2 points of nominal 0.90 without mean width growing more
than 25 percent over the static interval, or the repair is not
helping on our data. Mondrian (group-conditional) conformal on
cereal fertilizer quartiles must bring every quartile within 3
points of 0.90.

## Files

- analysis.py, numpy only, fixed seeds, reruns in about 20 seconds
- results.json, every number above

## Sources

- Vovk, Gammerman and Shafer 2005, Algorithmic Learning in a Random World
- Lei, G'Sell, Rinaldo, Tibshirani and Wasserman 2018, JASA,
  distribution-free predictive inference
- Gibbs, Cherian and Candes 2025, JRSS B 87(4), conformal prediction
  with conditional guarantees
- Romano, Patterson and Candes 2019, conformalized quantile regression
- Data provenance as in the agriculture-food, medicine-public-health
  and earth-climate lane reports in this repository
