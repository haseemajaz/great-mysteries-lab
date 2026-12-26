# Robotics and linguistics, first attack

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI) did literature search, code, computation and drafting.

## Literature check, 26 Dec 2026

Robotics: A-star is complete and optimal on a grid with an admissible
heuristic. RRT is probabilistically complete and not optimal, RRT-star
is asymptotically optimal. A 2026 benchmark on Moving AI maps found
search beats sampling in 2D, samplers failing in narrow mazes, while
sampling wins in 3D clutter. A comparative study, 5 Aug 2026, found
A-star nearly optimal in static environments and weak in dynamic ones.

Linguistics: Zipf law f(r) proportional to r^-s with s near 1, Heaps
law V(n) proportional to n^beta with beta below 1, typically 0.4 to
0.6 for English. EMNLP 2025 findings report word Zipf alpha averages
0.952 English, 0.959 German, 1.043 Russian, 0.962 Spanish, 0.963
French across long literary works. Log-log OLS slopes are window
sensitive and biased against maximum likelihood, stated as a caveat
on every number below.

## Robotics benchmark

60 by 60 grid, 8-connected, no corner cutting, start corner to goal
corner, 10 maps per obstacle density. A-star optimum verified exactly
against Dijkstra on every solvable map, 36 of 36. RRT and RRT-star
plan in continuous space with 10 percent goal bias, step 3.0, at most
3,000 iterations. Ratio is sampling path length divided by the grid
optimum, so a ratio below 1 would mean the continuous path beat the
grid path. None did.

| density | solvable | A-star expanded med | Dijkstra expanded med | RRT success | RRT ratio med | RRT-star success | RRT-star ratio med |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | 10/10 | 60 | 3,600 | 10/10 | 1.1507 | 10/10 | 1.0677 |
| 0.1 | 10/10 | 600 | 3,256 | 10/10 | 1.1138 | 10/10 | 1.0481 |
| 0.2 | 9/10 | 1,054 | 2,936 | 6/9 | 1.1331 | 6/9 | 1.0156 |
| 0.3 | 7/10 | 1,134 | 2,627 | 4/7 | 1.1089 | 4/7 | 1.0234 |

Median times under shared CPU: A-star 0.85 to 102.63 ms. RRT 3.85 ms
open rising to 2,171 ms at density 0.3, RRT-star 13.26 ms rising to
4,499 ms. Rewiring buys path quality, ratio near 1.02 at high
density, and costs about double the time. Success collapses for both
samplers as density rises, while A-star answers every solvable map
and proves the unsolvable ones.

Narrow passage, wall with a 2-cell gap: A-star and Dijkstra optimum
both 84.0244, A-star expanded 140 nodes. RRT and RRT-star succeeded
10 of 10 each here, because goal bias plus a wide open approach makes
this gap easy. That contradicts the maze finding in the literature
only in degree: our gap is 2 cells in an otherwise empty map.

Verdict: in 2D grid worlds search wins on optimality, completeness
and time, matching the literature. Sampling earns its place in high
dimensional or continuous spaces, which this benchmark does not test.
No claim.

## Linguistics benchmark

Public domain books fetched through the GitHub connector from
GITenberg Project Gutenberg mirrors: Pride and Prejudice and Alice's
Adventures in Wonderland in English, Candide in French. Gutenberg
header and footer stripped, tokens are Unicode letter sequences,
lowercased. French and Spanish first choices failed through the
connector, symbolic link targets, Candide succeeded.

| book | language | tokens | types | hapax frac | Zipf s ranks 10-1000 | R2 | Heaps beta | Heaps K | Heaps R2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pride and Prejudice | English | 122,834 | 6,263 | 0.3776 | 1.1333 | 0.9982 | 0.6184 | 5.43 | 0.9960 |
| Alice in Wonderland | English | 27,354 | 2,574 | 0.4336 | 1.1555 | 0.9911 | 0.5913 | 6.36 | 0.9984 |
| Candide | French | 38,112 | 5,702 | 0.5621 | 1.1177 | 0.9952 | 0.7217 | 3.12 | 0.9990 |

Window sensitivity is real in our own numbers: Pride and Prejudice
s is 1.0932 on ranks 1 to 1,000, 1.1333 on 10 to 1,000, 1.3776 on
10 to all. Candide bends the other way in the tail, 0.9976 on
10 to all, with hapax fraction 0.5621 against English 0.38 to 0.43.
French vocabulary grows faster here, Heaps beta 0.7217 against
English 0.59 to 0.62, at similar token counts Candide has more than
double Alice types. Morphology and the older French orthography in
the edition both plausibly contribute, not separated here.

The naive link beta near 1/s fails: 1/s is 0.87 to 0.89, measured
beta is 0.59 to 0.72. That relation needs s above 1 in the tail
regime and iid sampling assumptions real books violate. Reported as
measured, no law claimed beyond the fits.

## Failures

First robotics run timed out at 280 seconds under shared CPU with
20 maps per density and 6,000 RRT iterations, no checkpointing.
Rerun at 10 maps and 3,000 iterations finished. Times are wall clock
under contention, expanded counts and ratios are stable.

## Next step

Robotics: 3D voxel against sampling where the literature says
sampling wins, and a 2-link arm in configuration space. Linguistics:
Urdu and German public domain texts, maximum likelihood power law
fits beside OLS, lemmatisation effect on French beta.
