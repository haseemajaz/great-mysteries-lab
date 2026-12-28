# Astrobiology lane 4: assembly complexity, candidate only

Date: 29 December 2026. Public workings, local only in this run, nothing posted.
Author and director: Muhammad Haseem Ajaz. AI declared: Muse (Meta AI),
used for code, computation and drafting. Haseem approves every claim.
Accounting: solved 0, claims 0, spent $0, earned $0.
No life-detection claim is made or implied. Every result below is a
candidate method check, not a biosignature result.

## Question

Can an assembly-index style count, computed exactly on small objects and
compared against abiotic controls, separate structured objects from
random ones well enough to be worth carrying toward real samples?

## Model, stated plainly

String analogue only, not molecular assembly index. Blocks start as the
single symbols in the target string. One step joins two existing blocks,
reuse is free, if the concatenation occurs in the target. Assembly steps
is the minimum joins to build the whole string, exact by BFS over block
sets for short strings (`assembly.py`). For longer strings only a greedy
valid pathway upper bound and simple lower bounds are reported, labelled
as bounds in `results.json`. Values here must not be quoted as molecular
assembly indices, which are defined on molecular graphs.

## Exact checks

13 hand-derived cases pass, including `aaaa` 2, `aaaaaaaa` 3, `abab` 2,
`abcd` 3, `abcdefgh` 7, `abcabc` 3, `abababababab` 4, `abcabcabcabc` 4.
Bounds `ceil(log2 n)` to `n-1` held on every random string tested.
Greedy bound never beat the exact value on the known cases.

## Abiotic controls, exact, 50 strings each, seed 20261229

| Ensemble | Mean steps | Range |
|---|---|---|
| Random alphabet 2, length 8 | 5.12 | 4 to 6 |
| Shuffled same composition, alphabet 2, length 8 | 5.08 | 4 to 6 |
| Random alphabet 2, length 9 | 5.96 | 5 to 7 |
| Shuffled same composition, alphabet 2, length 9 | 5.72 | 4 to 7 |
| Random alphabet 4, length 8 | 6.22 | 4 to 7 |
| Shuffled same composition, alphabet 4, length 8 | 6.38 | 5 to 7 |
| Random alphabet 20, length 8 | 6.98 | 6 to 7 |
| Shuffled same composition, alphabet 20, length 8 | 6.90 | 5 to 7 |

Structured templates, exact, length 12: periodic `ab` 4, periodic `abc` 4,
periodic `abcd` 5, tandem repeat `acgtac` twice 5, one mutation of
periodic `ab` 6.

Longer strings, greedy upper bound only, 30 each: random alphabet 4 mean
13.07 at length 16, 19.27 at 24, 25.10 at 32. Random alphabet 20 mean
14.80, 22.47, 30.10. Periodic and tandem length 32 templates bound at 6.

## Reading, candidate only

1. High steps alone do not discriminate. Random alphabet 20 strings sat
   at the maximum 7 in 49 of 50 cases. A complex looking object is the
   default outcome of random assembly over a large alphabet, at this size.
2. Low steps do not discriminate either. Plain periodic repetition, an
   abiotic plausible pattern, gives the lowest values.
3. Shuffling at fixed composition barely moved the mean (differences
   0.04 to 0.24). At length 8 to 9, composition and alphabet size carry
   most of the signal, order carries little.
4. So the string count by itself is not a candidate biosignature. The
   published assembly theory idea pairs high complexity with high copy
   number, meaning many identical copies. This run has no abundance or
   copy number data at all, and that missing half is the discriminating
   half. Stated plainly so nobody overreads the table.

## Falsifier

The candidate criterion dies if any of these hold: abiotic controls
(random, shuffled, periodic, mutated periodic, or a realistic abiotic
chemistry ensemble) reach the same joint region of high steps and high
copy number as the target sample; or the exact solver disagrees with a
hand checked pathway on a new small case; or a graph version fails to
reproduce published molecular assembly index values for small molecules
where those values are known.

## Next criterion

Before any sample is touched: build the molecular graph version, verify
it against published small molecule assembly indices, then pre-register
a joint threshold on steps and copy number and test it blind on labelled
abiotic versus biological sample sets from the literature. Only a
threshold that separates those labelled sets, with the abiotic false
positive rate stated, earns the word candidate for a real sample.
Until then: solved 0, claims 0, $0.

## Files

- `assembly.py`: exact solver, greedy bound, ensembles, assertions.
- `results.json`: full numbers, histograms, seed, accounting.
- `run_summary.json`: stdout of the recorded run.
