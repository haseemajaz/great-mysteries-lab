# Science of science, lane 7: preregistered extension of Nobel recognition

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for code, computation and drafting.

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
Date: 29 Dec 2026.

## Setup

Data reused unchanged from ../history-philosophy-science/nobel.csv
(911 rows, 1901 to 2016, SHA256
e0d748a3c25b5ccee6f0dfd6aac5340d3a14c91bc1928ec0c7ae7eb746fa692f).
Science is Physics, Chemistry and Medicine individuals, n 588. Age is
prize year minus birth year. Discovery year is absent, so this tests
age at award, a recognition proxy, never true discovery-to-prize lag.

PREREGISTRATION.md was written and hashed before the extension code
ran (SHA256
9523c8bd24e7dc423def586a72ecaf7605c5191ef5f3b11e4cd3b74b7ef8daea).
Eras, tests, thresholds and verdict rules below are exactly as fixed
there. Nothing was changed after seeing results.

## Era splits, science overall

| Era | n | Mean | Median | SD | IQR | Under 40 | 60+ | 70+ | Shared | Female |
|---|---|---|---|---|---|---|---|---|---|---|
| 1901 to 1949 | 158 | 50.61 | 50 | 10.28 | 15.00 | 16.5% | 21.5% | 4.4% | 39.9% | 2.5% |
| 1950 to 1979 | 176 | 54.15 | 54 | 10.88 | 14.25 | 7.4% | 31.3% | 8.5% | 81.3% | 1.7% |
| 1980 to 2016 | 254 | 63.17 | 63 | 11.81 | 18.00 | 1.6% | 61.4% | 31.5% | 91.7% | 4.3% |

Era slopes, years per decade: early 0.382 (SE 0.558), mid 2.524
(SE 0.925), late 3.102 (SE 0.668). The rise is not steady across the
century. It is near flat early, then steep. Late category means
converge: Physics 63.27 (n 88), Chemistry 63.32 (n 81), Medicine
62.93 (n 85), against early Physics 46.79, Chemistry 50.24, Medicine
54.54. Late female share is Medicine 11.8 percent (10 of 85),
Chemistry 1.2 percent (1 of 81), Physics 0 percent (0 of 88).

## Preregistered verdicts

P1 Sharing penalty: FALSIFIED. Raw shared laureates are older, mean
58.19 (n 439) against solo 53.86 (n 149), a 4.33 year gap. But
sharing rises with era, so after controlling for decade and category
the shared coefficient flips to -2.741 years (SE 1.221, 95 percent
interval -5.133 to -0.348). The preregistered rule required at least
+1.0 with the interval above 0. It fails outright. Reading, stated
carefully: this does not refute the published finding that sharing
delays the prize after discovery, because age at award mixes age at
discovery with lag, and teams may do prize work younger. It does kill
the naive claim that shared laureates are older once era is held
fixed. Caveat: the model forces one linear trend while era slopes
show a bend, and late solo laureates are rare, so the size -2.741 is
specification sensitive. The sign flip itself is the robust lesson:
era confounding reverses the raw gap.

P2 Acceleration: SUPPORTED on the fixed rule, weakly. Late slope
3.102 minus mid slope 2.524 is +0.578 years per decade, above the
+0.5 threshold. But the standard errors are 0.668 and 0.925, so the
difference is well inside noise. Criterion met, evidence thin. No
acceleration claim is made beyond that sentence.

P3 Right-tail growth: SUPPORTED, strongly. Aged 70 or more rises
4.4 percent early to 8.5 percent mid to 31.5 percent late. Late over
early is 7.11 times, +27.1 percentage points, against thresholds of
3 times and +10 points. Recognition at the top now routinely arrives
after 70, which was rare before 1950. Spread widens with it: SD
10.28 to 11.81, IQR 15.00 to 18.00.

P4 Category convergence: SUPPORTED, strongly. Range of category mean
ages falls 7.75 years early to 5.50 mid to 0.39 late, a 7.36 year
narrowing against a 2.0 threshold. Physics, once the young prize,
now matches Chemistry and Medicine almost exactly. Whatever drives
later recognition acts across all three sciences, not one field.

## Checks

Exact age at 10 December of prize year differs from year-difference
age by -0.053 years on average; 5.27 percent are one year younger.
No verdict can turn on that. Repeat science laureates: 3 ids, 3 extra
rows of 588, immaterial. Adjusted model: +1.943 years per decade
(SE 0.163), Chemistry +2.116 and Medicine +2.771 against Physics
across the whole period, residual SD 10.96.

## Verdict

Two strong patterns, one weak, one falsified. The age distribution
shifted right, grew a long old tail, and converged across fields,
while the sharing story reversed under era control. None of this is
new science and no lag claim is made. The dent is a preregistered
test, reported whole, including the failure.

## Falsifier and next criterion, fixed in advance

Falsifier for the convergence and tail readings: extend the same
table to 2017 to 2025 from the Nobel Foundation API. If the late-era
category range reopens above 3 years or the 70+ share falls back
under 20 percent, both readings are era artefacts, not trends.

Next criterion: rerun P1 with era indicators instead of a linear
trend, plus a shared-by-era interaction, thresholds stated before
running. If the shared coefficient stays negative in at least two
eras, the age-at-award sharing penalty is dead for good and only
hand-coded discovery years can test the true lag version. That
discovery-year coding, Physics 1980 to 2016 from Nobel advanced
information, remains the decisive dent from the first attack.

## Files

PREREGISTRATION.md, analysis.py, results.json in this folder. Data and
sources as in ../history-philosophy-science/REPORT.md.
