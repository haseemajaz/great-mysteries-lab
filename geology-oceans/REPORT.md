# Geology and oceans, first attack

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), used for literature search,
hypothesis generation, code, computation and drafting.

## Accounting

Solved 0. Claims 0. Spent $0. Earned $0. Nothing posted by this lane.
No earthquake prediction claim. Forecast baselines only.

## Literature checked 27 Dec 2026

Earthquake prediction versus forecasting: deterministic prediction of
time, place and size has no reliable demonstrated record, the
Parkfield experiment arrived about a decade late, while probabilistic
forecasting works and is tested prospectively through CSEP. ETAS is
the standard operational forecasting benchmark, combining
Gutenberg-Richter magnitudes, Omori-Utsu aftershock decay and spatial
triggering, and no machine learning point process has been shown to
beat a well fit ETAS under fair prospective testing in the sources
checked. Simple models are strong baselines: a 2 parameter logistic
regression matched a large deep network on aftershock locations in
Mignan and Broccardo 2019.

Ocean circulation: the AMOC direct record is the RAPID array at
26.5N since 2004. Sources checked report a decline near 0.7 to 1.0
Sv per decade to 2023 or 2024, with the confidence interval including
zero once autocorrelation is allowed for, and reconstructions before
2004 disagree. IPCC AR6 judges weakening this century very likely and
abrupt collapse before 2100 unlikely with medium confidence. No ocean
data was obtained in this round, so no ocean number is claimed here.

## Data

Main series through the GitHub connector: datasets/earthquakes,
data/earthquakes-per-year.csv, blob
b0982eeba42bd67fe40140d1f23c5baa1e347908, saved as
earthquakes-per-year.csv with source-readme.md. Source is the USGS
ANSS Comprehensive Earthquake Catalog, magnitude 6 and above since
1900, US public domain, retrieved by that project 19 Dec 2026.
Complete years 1900 to 2025 used, 2026 excluded as incomplete.
Caveats from the source, kept: magnitude 7 and above close to
complete for most of the period, magnitude 6 not complete in early
decades, aftershocks counted as separate events, magnitudes rounded
to one decimal in the counts.

Event level check: first 1,001 earthquakes of the USGS significant
earthquakes catalogue segment 1965-01-02 to 1968-07-30, mirrored at
houyepu123/FIT3179_W9_HW database.csv, blob
cf4fda65a858f4205b2a1b890086d4f0ab937cf4, saved as
usgs_significant_1965_1968_segment.csv. The connector truncated the
full file, so this is a segment, stated plainly. Two nuclear
explosions in the segment excluded. Licence of the mirror unstated,
underlying USGS data public domain.

## Protocol

Code analysis.py, numbers results.json. Gutenberg-Richter b from
count ratios log10(N at or above M) = a - bM, by era. Aki maximum
likelihood b on the event segment, completeness magnitude 5.5, 0.1
binning correction. Forecast test fixed origin style: one year ahead
annual counts, expanding training only, no future data, methods
expanding mean, last 10 year mean and persistence, scored by MAE and
Poisson log score, 90 percent interval coverage under expanding mean.

## Results

Era means per year and b values:

1900-1949: M6+ 87.0, M7+ 13.84, M8+ 0.92, b 6 to 7 = 0.798,
b 7 to 8 = 1.177.
1950-1999: M6+ 135.9, M7+ 12.50, M8+ 0.68, b 6 to 7 = 1.036,
b 7 to 8 = 1.264.
1973-2025: M6+ 138.3, M7+ 13.75, M8+ 0.75, b 6 to 7 = 1.002,
b 7 to 8 = 1.261.
2000-2025: M6+ 149.1, M7+ 14.88, M8+ 1.08, b 6 to 7 = 1.001,
b 7 to 8 = 1.141.

Modern b between magnitude 6 and 7 is 1.00, the textbook value.
Between 7 and 8 it is steeper, 1.14 to 1.26, an M8 deficit relative
to a single power law, consistent with tapered Gutenberg-Richter
behaviour and small M8 counts. Early era b 6 to 7 of 0.80 is a
completeness artefact, missing M6 events, not physics.

Event segment Aki b = 0.749 plus or minus 0.024 at completeness 5.5,
mean magnitude 6.03, max 8.7. That disagrees with the count ratio
b of 1.00, which flags the segment: completeness at 5.5 in
1965-1968 is not credible and the significant catalogue selection
biases magnitudes upward. Recorded as a measured data failure, not a
b-value claim.

Trend: M7+ slope 1900-2025 is +0.05 per decade, t = 0.50, flat.
1973-2025 slope is +0.88 per decade, t = 2.67, but era choice drives
it, the full record does not support a long term rise claim.
Dispersion variance over mean: M7+ 1.24 full record and 1.08 modern,
close to Poisson. M6+ modern 6.47, far from Poisson, aftershock
clustering and recording changes.

Forecasts, M7+ one year ahead, 1970-2025, 56 forecasts: expanding
mean MAE 3.16, log score -2.760, interval coverage 0.91. Last 10
mean MAE 3.14, log score -2.790. Persistence MAE 4.00, log score
-3.138, clearly worst. M7+ 2000-2025: expanding and last 10 tie on
log score near -2.909, persistence -3.559. M8+ 1970-2025: last 10
log score -1.170, expanding -1.173, persistence -1.221.

Verdict: the honest baseline is a near constant Poisson rate, about
13.5 M7+ per year, and nothing here beats it. Last year count is a
bad forecast. That is the bar any ETAS or machine learning attempt in
this lane must beat out of sample, on log score, before any skill
language is used.

## Next criterion fixed

Round two must obtain event level modern catalogue data through an
allowed route, fit ETAS-lite temporal triggering, and beat the
expanding mean Poisson log score on held out years for M6+ counts,
or report failure. Ocean side: obtain RAPID monthly transport
through an allowed route and test trend significance with
autocorrelation aware errors against the published 0.7 Sv per decade,
or state data blocked. No deterministic prediction language at any
point.
