# Robotics and linguistics, round two

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI) did code, computation and drafting.

## Robotics: 3D voxel against sampling

24 by 24 by 24 voxels, 26-connected, no corner cutting, corner to
corner, 8 maps per density. A-star optimum verified exactly against
Dijkstra on 3 maps per density, 12 of 12. RRT and RRT-star continuous,
10 percent goal bias, step 2.5, at most 4,000 iterations. All 32 maps
solvable in 3D, unlike 2D at density 0.3, because the third dimension
opens routes around random obstacles.

| density | A-star expanded med | Dijkstra expanded med | RRT success | RRT ratio med | RRT-star success | RRT-star ratio med |
|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | 24 | 13,824 | 8/8 | 1.2324 | 8/8 | 1.1413 |
| 0.1 | 965 | 12,453 | 8/8 | 1.2726 | 8/8 | 1.1545 |
| 0.2 | 1,715 | 11,035 | 6/8 | 1.3022 | 6/8 | 1.1037 |
| 0.3 | 3,027 | 9,608 | 5/8 | 1.2884 | 5/8 | 1.1384 |

Verdict: the literature expectation that sampling wins in 3D clutter
does not hold at this scale. A-star still answers every map with the
exact optimum, expanding at most about a third of the free voxels,
while sampler success falls to 5 of 8 at density 0.3 and successful
paths stay 10 to 30 percent long. Sampling should win when the state
space cannot be gridded, higher dimension or continuous dynamics, not
merely at 3 dimensions with 13,824 cells. Times are wall clock under
shared CPU and not compared. First run was killed for slowness and
rerun with Dijkstra verification on a subset, recorded plainly.

## Linguistics: Urdu and German, MLE beside OLS

German: Der Prozess by Franz Kafka, Project Gutenberg 69327 via
GITenberg connector, public domain. Urdu: 70 files spread across the
Makhzan corpus (zeerakahmed/makhzan), analysis only, raw text not
republished per its licence, stored here as token ids and counts only.
MLE is Clauset discrete power law on word frequencies, xmin chosen by
KS distance, implied Zipf s equals 1/(alpha-1).

| corpus | tokens | types | hapax | OLS s | MLE alpha | xmin | implied s | Heaps beta |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pride and Prejudice, English | 122,834 | 6,263 | 0.3776 | 1.1333 | 1.9217 | 30 | 1.0850 | 0.6314 |
| Alice, English | 27,354 | 2,574 | 0.4336 | 1.1555 | 2.2123 | 44 | 0.8249 | 0.6482 |
| Candide, French | 38,112 | 5,702 | 0.5621 | 1.1177 | 1.8759 | 16 | 1.1417 | 0.7322 |
| Der Prozess, German | 73,871 | 8,204 | 0.5405 | 1.1256 | 1.9268 | 24 | 1.0790 | 0.6887 |
| Makhzan sample, Urdu | 47,222 | 6,746 | 0.5068 | 0.9124 | 2.0482 | 35 | 0.9540 | 0.7645 |

German behaves like French, hapax 0.54, beta 0.69, richer inflection
than English. Urdu is the outlier on OLS s at 0.9124, below 1, while
MLE implied s is 0.954, closest to classic Zipf 1 of any corpus here.
Caveats: Urdu sample mixes many authors and genres from 70 files, not
one book, which flattens the head and inflates beta to 0.7645. MLE
tails are small, 113 to 502 types, so alpha is uncertain. OLS and MLE
disagree most on the smallest corpus, Alice, 1.1555 against 0.8249,
confirming round one window sensitivity warning.

## Next step

Robotics: 2-link arm configuration space and 6D planning where
gridding fails. Linguistics: single-author Urdu book text, bootstrap
intervals on MLE alpha, lemmatisation effect.
