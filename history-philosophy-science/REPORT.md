# History and philosophy of science, first attack: recognition lag and reproducibility

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and drafting.

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
Date: 27 Dec 2026.

## Question

How long does science take to recognise its own best work, and how
often does published work hold up when repeated? Two checkable dents:
measure the Nobel recognition trend on public data, and tabulate the
reproducibility crisis numbers from the literature with criteria stated.

## Data

Nobel laureates via GitHub connector, Suraj-Patro /
Nobel_Prize_Winners_Visual_History, datasets/nobel.csv, blob
2661d7e73abd94ce0e1d8edcfea0789d12d7dae5, sourced from the Nobel
Foundation API. 911 rows, 1901 to 2016, 879 individuals with birth
year, 588 in Physics, Chemistry and Medicine. CSV SHA256
e0d748a3c25b5ccee6f0dfd6aac5340d3a14c91bc1928ec0c7ae7eb746fa692f.
Age is prize year minus birth year, so within one year of true age.

Honest limit stated plainly: discovery year is not in this dataset,
so true discovery-to-prize lag cannot be computed here. Age at award
is a recognition-lag proxy only. Published lag estimates below come
from studies that coded discovery years by hand.

Attempted and failed: Reproducibility Project Psychology raw data via
connector, CenterForOpenScience/rpp data_allformats/RPPdataConverted.csv
is a symlink the connector cannot follow, blob
6c8ce0b93b9a83ac42669745bd1054da7c22a687. Not bypassed. Reproducibility
numbers below are literature values, not recomputed.

## Results, Nobel recognition proxy

- Science laureates mean age at award 57.1, median 56, n 588.
  All categories mean 59.5, median 60, n 879. This matches the
  published figure of mean age 59 for 1901 to 2016 (Bjoerk 2019).
- Trend: science age at award rises 1.76 years per decade,
  standard error 0.14. Physics fastest at 2.11 per decade,
  Chemistry 1.87, Medicine 1.27. Peace falls 0.97 per decade,
  Economics flat at 0.31 with standard error 0.66.
- Era split: science mean age 50.6 in 1901 to 1949 against 63.2 in
  1980 to 2016. Share aged 60 or more rises 21.5 percent to
  61.4 percent. Share under 40 falls 16.5 percent to 1.6 percent.
- Decade means, science: 1930s 47.8, 1950s 51.4, 1970s 56.8,
  1990s 61.1, 2000s 65.9, 2010 to 2016 67.2.
- Sharing: science laureates sharing the prize rise from 39.9 percent
  early to 91.7 percent late. Team science is now the norm at the top.
- Women: 4.9 percent of individual laureates 1901 to 1949,
  7.5 percent 1980 to 2016. Slow change, stated without adornment.
- Anchors: youngest science laureate William Lawrence Bragg, Physics
  1915, age 25 by year difference. Oldest Raymond Davis Jr., Physics
  2002, age 88.

## Literature check, true discovery lag

- Bjoerk 2019, Scientometrics: mean age at prize-winning research
  44.1 plus or minus 9.7, mean wait from research to prize
  22.3 plus or minus 10.8 years.
- Polemis and Stengos 2021: average lag exceeds 16 years across
  Physics, Chemistry and Medicine, crossed 20 years on average since
  1985 in earlier work they cite. Sharing delays award about
  1.2 years, theoretical discoveries add about 3.3 years.
- Jones and Weinberg 2011: mean age at great achievement rose about
  6 years over the twentieth century, robust to demographics.
- Sleeping beauties: Ke et al. 2015, PNAS, over 22 million papers,
  delayed recognition is common, top cases sleep 50 to 100 years,
  Einstein Podolsky Rosen 1935 not widely cited until about 1994.
  Van Raan 2004 rate about 0.01 percent under strict thresholds,
  Ke estimate at least 100 times higher. Threshold choice drives
  the headline, a philosophy-of-measurement lesson in itself.

Our proxy trend, plus 1.76 years per decade in age at award, is
consistent with rising lag plus later discovery age combined. It
cannot separate the two. No new lag claim is made.

## Literature check, reproducibility numbers

Criteria differ by project, so these are not a league table.

| Project | Field | Tested | Replicated | Effect size |
|---|---|---|---|---|
| Open Science Collaboration 2015 | Psychology | 100 studies, 97 originally significant | 36 percent significant again, 39 percent judged replicated, 47 percent original inside replication CI | about half |
| Camerer et al. 2016 | Experimental economics | 18 | 61 percent, 11 of 18 | 66 percent of original |
| Camerer et al. 2018 | Nature and Science social science | 21 | 62 percent, 13 of 21 | about 50 percent |
| Many Labs 2, Klein et al. 2018 | Psychology | 28 effects | 54 percent | median d 0.60 to 0.15 |
| Errington et al. 2021 | Cancer biology | 50 experiments, 112 effects | 46 percent of effects, 40 percent of positive effects | median 85 percent smaller |
| Begley and Ellis 2012 | Preclinical cancer, industry | 53 landmark papers | 11 percent, 6 of 53 confirmed | not reported |

Reading: replication rates cluster roughly 36 to 62 percent in open
projects, lower in preclinical biomedicine, and surviving effects
shrink to about half. The 36 percent headline does not mean 64 percent
of psychology is false. Sample, criterion and power all move the number.

## Verdict

Recognition is slowing by every proxy we can compute, sharing is near
universal in science prizes, and published effects replicate at
roughly one half to two thirds rate with halved magnitudes. None of
this is new. The dent is a clean, reproducible baseline with limits
stated, ready for a sharper test.

## Next criterion, fixed in advance

Code discovery years for a defined subset, for example Physics
1980 to 2016 from Nobel advanced information, and test whether lag
still rises after controlling for age at discovery and sharing.
Success means a slope with standard error reported either way, not a
preferred sign. Second dent: obtain RPP data by an allowed route and
recompute the 36 percent and effect shrinkage from raw rows.

## Files

- analysis.py, results.json, nobel.csv in this folder.
- Sources: Nobel Foundation API via the mirror above. OSC 2015,
  Science 349, aac4716. Camerer et al. 2016, Science 351, 1433.
  Camerer et al. 2018, Nature Human Behaviour. Errington et al. 2021,
  eLife. Begley and Ellis 2012, Nature 483. Bjoerk 2019,
  Scientometrics 119, 931. Polemis and Stengos 2021, MPRA 106083.
  Ke et al. 2015, PNAS. Van Raan 2004, Scientometrics.
