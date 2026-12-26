# Materials and energy, first attack

Accounting: solved 0, claims 0, spent $0, earned $0. Screening and
prediction only. Nothing posted by this lane.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting.

## Literature checked 26 Dec 2026

Perovskite stability. Efficiency is largely settled, lifetime is not.
Search results report single-junction cells above 26 percent and
perovskite-silicon tandems above 34 percent in 2026, with the best
operational stability around 24,000 hours at 26 percent efficiency,
about 2.7 years, against 25 to 30 year silicon warranties. A June
2026 Joule study found standard 65 to 85 C accelerated tests cause
degradation not seen outdoors, while 2.3 sun illumination reproduced
outdoor mechanisms but is not yet precise enough for lifetime
prediction. The bottleneck is lifetime prediction itself.

Battery degradation. Severson et al. 2019: 124 LFP/graphite cells,
cycle lives 150 to 2,300, early-cycle features predict life with
about 15 percent error, about 8 percent with more data. A 2026
reproduction reports held-out RMSE 189.4 cycles and MAPE 11.82
percent with elastic net, random forest worse at 292.2. BatteryLife
2025 integrates 16 datasets, 59 chemical systems, 421 protocols.
BatLiNet reports about 10 percent error from the first 100 cycles
across diverse conditions.

Superconductivity. No room-temperature ambient-pressure
superconductor is known. Highest reproduced Tc is about 250 K in
LaH10 at about 170 GPa. Ambient-pressure record was 133 K from 1993,
with a March 2026 pressure-quench report of 151 K in the mercury
cuprate, not yet independently repeated in the sources found.
LK-99 was refuted. A 2025 LaSc2H24 preprint claiming onset up to
298 K at 260 GPa is unreproduced, and a second group failed to
synthesize it. Screening claims in this field need independent
reproduction before any language beyond candidate.

## Benchmark on real data

Data: CALCE CS2 cells 35, 36, 37, 38, obtained through the GitHub
connector from konkon3249/BatteryLifePrediction, whose readme states
the datasets are obtained from CALCE. Four cells, 831 to 958 cycles
each, capacity falling from about 1.13 Ah to 0.17 to 0.33 Ah.
Sustained end of life at 80 percent of first capacity: cycles 516,
484, 554 and 570.

Task: predict capacity 100 cycles ahead from current cycle, capacity,
resistance, constant-current and constant-voltage charge times.
Group split is leave-one-cell-out. The test cell is never in training.

Pooled results, 3,261 predictions:

| model | MAE Ah | RMSE Ah | R2 |
|---|---:|---:|---:|
| ridge, 8 features | 0.0313 | 0.0414 | 0.9611 |
| persistence | 0.0830 | 0.1130 | 0.7099 |
| training mean | 0.1677 | 0.2110 | -0.0104 |

Per-cell ridge R2 ranges 0.9344 to 0.9723. The model beats
persistence by about 2.7 times on MAE on unseen cells. Honest limit:
100-cycle-ahead capacity from current capacity is an easy task
compared with early-life prediction of total cycle life, which is
where the literature benchmark sits. Four cells is a small sample.

Early-life check: capacity slope over the first 100 cycles against
sustained EOL80 across the four cells gives correlation -0.06.
With n=4 that is no signal, stated plainly. The Severson result
needs voltage-curve difference features and many more cells.

## Failures recorded

Single-cycle capacity dips in the raw data trigger a naive EOL
definition hundreds of cycles early in two cells. Fixed with a
sustained crossing rule, median of next 10 cycles. A superconductor
Tc dataset repo found by search contained no data files. Perovskite
and superconductor public datasets were not obtained through allowed
routes in this round, so no benchmark is claimed for them.

## Next step

Battery: Severson-style early-cycle features on a larger public set,
group split by charging protocol. Perovskite: public stability
dataset with composition groups held out. Superconductivity: Tc
screening benchmark with composition-family split, candidate language
only, reproduction required before any claim.
