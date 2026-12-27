# Law and society, first attack

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane. Aggregate public data plus labelled synthetic
simulations only. No individual data, no legal advice, no policy
recommendation for any real jurisdiction.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting. Haseem chooses the problems and approves every claim.

## Open problems checked, 27 Dec 2026

- Recidivism fairness: ProPublica (2016) found COMPAS false positive
  rates 44.9 percent for Black defendants against 23.5 percent for
  white defendants in Broward County, false negative rates reversed.
  Northpointe replied the score was calibrated, predictive parity
  near equal. Chouldechova (Big Data, 2017) and Kleinberg,
  Mullainathan and Raghavan (ITCS, 2017) proved both cannot hold
  together when base rates differ, except for a perfect predictor.
  The open problem is not mathematical, it is which fairness
  definition a court should choose, and that choice is normative.
- Predictive policing: place based systems such as PredPol, later
  Geolitica, forecast where recorded crime will occur. The Markup
  (2023) checked 23,631 Geolitica predictions for Plainfield, New
  Jersey, and fewer than 0.5 percent matched a later reported crime
  in the predicted place and category. Lum and Isaac (2016) showed
  training on Oakland drug arrest records would send patrols to Black
  residents at about twice the rate of white residents despite
  similar estimated drug use, because records reflect where police
  already went. Geolitica wound down at the end of 2023. The EU AI
  Act has prohibited predicting an individual's offending based
  solely on profiling since 2 Feb 2025, per search results checked
  today. Accuracy definitions differ wildly across studies, which is
  itself the measurement problem.
- Crime trend forecasting: the FBI reported the 2025 US murder rate
  at 4.1 per 100,000, down 18.1 percent from 2024, the largest fall
  since national estimation began in 1936, after a 2020 to 2022 peak
  near 6.6. The 2021 FBI figure is flagged not comparable after the
  NIBRS transition cut coverage. Aggregate rates move in shocks that
  smooth models miss, which the benchmark below measures.

## Real data obtained

Via the GitHub connector, no exec scraping:

- akitaonrails/worldreports (MIT licence), country security files
  carrying World Bank WDI indicator VC.IHR.PSRC.P5, intentional
  homicide per 100,000, source UNODC. Ten countries kept:
  argentina, brasil, canada, chile, israel, russia, south-korea,
  spain, ukraine, usa. 174 country-years, 2005 to 2023, saved as
  homicide_panel.csv with provenance header. Poland excluded, its
  file uses police offences including attempts, a different
  definition. Australia excluded, its file carries no source note
  confirming the same indicator. Ukraine ends 2021 and Russia ends
  2021 in this source, holes kept as holes.
- Caveat: homicide is the best measured violent crime, still
  definition sensitive across countries. This is a forecast
  benchmark on aggregate rates, not a crime prediction system.

## Forecast benchmark, fixed origins, no leakage

Origins from 2013, at least 8 years history, models refit per origin
on past data only. MAE in homicides per 100,000.

Horizon 1 year, 90 forecasts:

| model | MAE | mean relative error |
|---|---:|---:|
| persistence | 0.4836 | 0.0878 |
| drift | 0.4890 | 0.0903 |
| log AR1 | 0.5688 | 0.1064 |
| AR1 | 0.6003 | 0.1108 |
| expanding mean | 1.2725 | 0.2355 |

Horizon 3 years, 70 forecasts:

| model | MAE | mean relative error |
|---|---:|---:|
| persistence | 1.0720 | 0.1621 |
| drift | 1.0964 | 0.1891 |
| expanding mean | 1.5167 | 0.2736 |
| AR1 | 1.5921 | 0.2502 |
| log AR1 | 1.6148 | 0.2496 |

Verdict: persistence wins at both horizons. Nothing here beats
"next year looks like this year", the same honest bar as the
economics and earth lanes. AR1 is worse than persistence, it
mean-reverts rates that in fact persist or trend. Drift is close
second and wins in trending countries, Russia and Ukraine, loses
where the trend breaks. Shock check: US rate 4.93 in 2019 to 6.35
in 2020, persistence error 1.42 per 100,000 in one year, about
three times the average h1 MAE. Any operational crime forecast that
does not publish its persistence baseline and shock errors is not
showing its work.

## Fairness impossibility, labelled synthetic

Two synthetic groups of 200,000 each, base rates 0.51 and 0.39,
the published Broward aggregate rates. Scores are true
probabilities by construction, outcome drawn Bernoulli(score), so
calibration holds exactly. Measured calibration gap across score
deciles and groups: at most 0.0088. Accuracy about 0.66 to 0.68,
near the published COMPAS figure, by design of the spread.

Same threshold 0.50 for both groups:

| group | flag rate | PPV | FPR | FNR |
|---|---:|---:|---:|---:|
| A, base 0.51 | 0.5209 | 0.6597 | 0.3617 | 0.3261 |
| B, base 0.39 | 0.2809 | 0.6288 | 0.1710 | 0.5477 |

Calibrated score, near equal PPV, and FPR still differs by a factor
of 2.1, FNR reversed. That is the ProPublica and Northpointe
collision reproduced from arithmetic alone, no biased data needed.

Forcing each fairness definition in turn, group thresholds:

| rule forced | thresholds A / B | result |
|---|---|---|
| equal FPR 0.25 | 0.5631 / 0.4461 | PPV splits 0.6956 vs 0.5896, FNR near equal 0.4510 vs 0.4394 |
| equal PPV 0.65 | 0.4821 / 0.5302 | FPR splits 0.3958 vs 0.1351, factor 2.9 |
| equal flag rate 0.40 | 0.5644 / 0.4306 | PPV splits 0.6965 vs 0.5787, FPR 0.2477 vs 0.2764 |

Every rule buys one equality by breaking another. Identity check:
PPV computed from base rate, FPR and FNR by the Chouldechova
identity matches measured PPV to 0.0001 in both groups. This
reproduces a theorem, it does not resolve which definition is
right. That choice belongs to courts and legislatures, stated
plainly.

## Patrol feedback loop, labelled synthetic

Two areas, identical true offence rate throughout. Recorded
offences proportional to patrol share, next patrol allocated from
recorded offences. Start 70/30.

- Proportional allocation: share stays exactly 70/30 forever. The
  loop freezes the initial inequality and reports it back as
  evidence, recorded offences ratio 70/30 with equal true rates.
- Proportional plus 20 percent random exploration: share decays to
  50.02/49.98 by round 30. Exploration is the repair in this model.
- Superlinear allocation, share proportional to recorded offences
  to the power 1.5, a hotspot-focus rule: share runs away to
  99.84/0.16 by round 5, effectively 100/0 after. Even with 20
  percent exploration it settles near 83.6/16.4, still far from the
  equal truth.
- Equal start 50/50 stays 50/50 under every rule tested. The harm
  enters through unequal starting data, then the allocation rule
  decides whether it freezes, decays, or runs away.

This is a mechanism demonstration, not evidence about any real
police force. Detection proportional to patrol is the strong
assumption, stated plainly. Victim-reported crime breaks it partly,
which is why homicide above is safer to benchmark than arrests.

## Failures and limits

- Panel is 10 countries, 174 rows, annual. Small. Brasil and Russia
  dominate pooled MAE by scale, relative error reported beside it.
- No Pakistan series obtained through the connector routes tried,
  stated plainly. A Pakistan aggregate series with a stated
  definition is the first data target next round.
- Synthetic fairness groups are not people and carry no race,
  gender or offence variables. Base rates borrowed from published
  aggregates only.
- Feedback model has two areas and one mechanism. Real systems add
  reporting, deterrence and displacement, none modelled here.

## Next dent, criterion fixed now

Round two must do one of: obtain a longer aggregate series, FBI or
UNODC, at least 40 annual points for one jurisdiction, and test
whether any model beats persistence h1 MAE out of sample with shock
years included, or it stands as unbeaten; or add victimisation
survey aggregates beside police records and measure the gap between
the two crime measures over time. Fairness work stays synthetic and
aggregate. No individual risk scoring in this lane, ever.

Files: analysis.py, results.json, homicide_panel.csv.
