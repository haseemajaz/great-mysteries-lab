# Education science, first attack

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane. Labelled synthetic model only, aggregate outcomes only,
no human data used.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting. Haseem chooses the problems and approves every claim.

## Open problems checked, 27 Dec 2026

- Optimal scheduling is not settled. Tabibian et al. (Optimizing
  Human Learning) derive optimal review intensity proportional to
  recall probability for exponential and power-law memory models, but
  the optimum depends on which memory model is true, and that is
  still contested per population and material.
- Prediction is not learning. Community SRS benchmarks on Anki data
  (open-spaced-repetition) rank FSRS-6 near log loss 0.346 and
  Duolingo half-life regression near 0.469 on about 350 million
  evaluated reviews, with a zero-parameter moving average near 0.337
  in one 2026 reading of the table. Better recall prediction does not
  by itself prove better long-term learning or transfer.
- Transfer and production gap: spaced flashcards build receptive
  knowledge well, far transfer to productive use and classroom
  outcomes is weaker and less measured. Meta-analytic spacing effects
  vary by domain, roughly g 0.28 in mathematics to larger in medical
  education, so one schedule for all subjects is not supported.
- Dropout-aware scheduling: 2025 work formalises scheduling under
  learner dropout hazard and argues fixed intervals are dominated
  when hazard is non-decreasing. Field evidence in low-bandwidth
  settings is thin.
- Shelf: interleaving versus blocking by domain, feedback timing,
  worked-example fading, AI tutor effect sizes with honest controls,
  assessment validity under AI assistance. Each needs a checkable
  dent before opening.

## Real data status

No real dataset used this round, stated plainly. Duolingo half-life
traces are public (13 million traces, MIT code repo
duolingo/halflife-regression) but the data file is 361 MB on Harvard
Dataverse, individual learner traces, not aggregate, and not
reachable through the GitHub connector as a bounded file. The Anki
SRS benchmark data is larger still and individual level. Aggregate
only was the rule for this lane, so the first attack is a labelled
synthetic model with exact recovery, which also fixes the protocol
before any real aggregate data is touched.

## Synthetic model, labelled

True model, chosen FSRS-style: retrievability
R(t,S) = (1 + t/(9S))^-1, so R = 0.9 at t = S days. Difficulty D in
[1,10]. Successful review grows stability by factor
1 + 2.5*(11-D)/10*(1-R). Lapse cuts stability to max(0.3, 0.35*S).
All numbers below are properties of this assumed model, not of real
learners.

## Exact recovery

Noiseless aggregate grid, 7 stabilities by 10 intervals: fitted
power exponent d = 1.000000000000 and scale 9.000000000000, max
absolute error 5.7e-15. Exact recovery works when the model family
is right. Best exponential fit to the same noiseless power data has
RMSE 0.0467, so the families are distinguishable in principle.

## Noisy logs, time split

4,000 synthetic items, 14 rounds, train rounds 0 to 9 (40,000
reviews), test rounds 10 to 13 (16,000 reviews). Fitted power
d = 1.003, scale 9.14, close to truth. Test log loss:

| model | log loss | RMSE |
|---|---:|---:|
| power, fitted | 0.3382 | 0.3158 |
| power, true params | 0.3382 | 0.3159 |
| exponential, fitted | 0.3387 | 0.3161 |
| constant train mean | 0.3753 | 0.3299 |
| power, median S for all | 0.5044 | 0.3953 |

Honest reading: at intervals near stability, exponential and power
curves are nearly indistinguishable in noise (0.3387 vs 0.3382).
Knowing each item stability matters far more (median-S model
collapses to 0.5044). Tail check on 200,000 fresh synthetic reviews
with wider intervals: at t/S above 10, power log loss 0.6321 vs
exponential 0.7178. Curve shape is only identifiable from long
intervals, which real schedulers rarely allow. That is a design
lesson for any real-data round: without long-delay probes, model
comparison is underpowered by construction.

## Scheduler simulation, 180 days, 3,000 items

| policy | reviews/item | final retention |
|---|---:|---:|
| fixed 1 day | 180.0 | 0.950 |
| fixed 3 days | 60.0 | 0.850 |
| fixed 7 days | 26.0 | 0.714 |
| fixed 14 days | 13.0 | 0.487 |
| threshold R 0.95 | 82.3 | 0.932 |
| threshold R 0.90 | 63.3 | 0.909 |
| threshold R 0.85 | 53.8 | 0.885 |
| threshold R 0.80 | 46.3 | 0.854 |
| threshold R 0.70 | 31.8 | 0.792 |

Threshold policies dominate fixed intervals in this model: R 0.80
beats fixed 3 days on retention (0.854 vs 0.850) with 23 percent
fewer reviews. With dropout hazard 0.005 per day (41 percent alive
at day 180), ranking among survivors is unchanged and R 0.90 keeps
alive retention 0.906; dropout mainly scales total benefit, it does
not flip the policy order in this simple hazard model. That
qualifies the dropout-aware literature claim inside our assumptions:
front-loading would need hazard rising with time or benefit counted
only for completers to change the optimum.

## Verdict and next criterion

No learning claim. The lane has a verified harness: exact recovery,
honest identifiability limit, scheduler tradeoff curve. Next dent,
criterion fixed now: obtain aggregate real data only (published
binned recall by interval, or aggregate tables from a public study),
fit power vs exponential with the tail rule above, and report which
family wins out of sample or that the aggregate bins cannot separate
them. If no aggregate source is reachable at $0, run a prospective
self-experiment design on paper with thresholds frozen, no human
subjects recruited by this lane.

Files: analysis.py, results.json. Seed fixed, reruns reproduce.
