# Preregistration, science of science lane 7, extension test

Written and hashed BEFORE the extension code was run, 29 Dec 2026.
Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for code, computation and drafting.
Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.

## Data, fixed in advance

Reuse only ../history-philosophy-science/nobel.csv (911 rows, 1901 to
2016, Nobel Foundation API via the mirror recorded there, SHA256
e0d748a3c25b5ccee6f0dfd6aac5340d3a14c91bc1928ec0c7ae7eb746fa692f).
Science means Physics, Chemistry, Medicine individuals with birth
year. Age is prize year minus birth year, as in the first attack, so
within one year of true age. Discovery year is absent, so no true
discovery-to-prize lag is tested here. Age at award is a proxy only.

Eras, fixed: early 1901 to 1949, mid 1950 to 1979, late 1980 to 2016.
The mid era and all tests below were not computed in the first attack.

## Primary tests and decision rules, fixed in advance

P1 Sharing penalty. OLS on science laureates: age on decades since
1950, a shared-prize indicator (prize_share not 1/1), and Chemistry
and Medicine indicators with Physics as reference. Supported only if
the shared coefficient is at least +1.0 year AND its 95 percent
interval (coefficient plus or minus 1.96 standard errors) lies wholly
above 0. Falsified if the coefficient is 0 or negative. Anything else
is inconclusive. The +1.0 threshold is set near the published sharing
delay of about 1.2 years cited in the first attack.

P2 Acceleration. Separate OLS age-on-year slopes, in years per decade,
for mid and late eras. Supported only if late slope minus mid slope
is at least +0.5 years per decade. Falsified if late slope is equal
to or below mid slope. Anything else is inconclusive. Standard errors
reported either way; no significance claim from the difference alone.

P3 Right-tail growth. Share of science laureates aged 70 or more,
late era against early era. Supported only if the late share is at
least 3 times the early share AND at least 10 percentage points
higher. Falsified if the late share is equal to or below the early
share. Anything else is inconclusive.

P4 Category convergence. Range (largest minus smallest) of the three
science category mean ages, late era against early era. Supported
only if the late range is at least 2.0 years smaller than the early
range. Falsified if the late range is equal to or larger than the
early range. Anything else is inconclusive.

## Descriptive extension, no decision rule

Three-era splits overall and by category: n, mean, median, standard
deviation, quartiles, shares under 40, 60 or more, 70 or more, shared
share, female share in science. Era slopes with standard errors.
Sensitivity: exact age at 10 December of prize year (ceremony date)
against year-difference age, mean and mean absolute difference.
Repeat laureates in science by laureate_id, counted, not modelled.

## Reporting rule

Report every primary test with its exact numbers and verdict under
the rules above, supported, falsified or inconclusive, whichever it
is. No test, era, threshold or subset is changed after seeing results.
No solved or novelty claim whatever the outcome.
