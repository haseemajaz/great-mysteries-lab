"""Law and society, first attack. Aggregate public data plus labelled
synthetic fairness and feedback-loop simulations. No individual data,
no legal advice. Author: Muhammad Haseem Ajaz, AI help declared."""
import csv, json, math, random
from collections import defaultdict

HERE = __file__.rsplit('/', 1)[0]

# ---------- 1. Homicide forecast benchmark, fixed origins ----------
rows = [r for r in csv.DictReader(
    [l for l in open(HERE + '/homicide_panel.csv') if not l.startswith('#')])]
series = defaultdict(dict)
for r in rows:
    series[r['country']][int(r['year'])] = float(r['homicide_per_100k'])

def ols(xs, ys):
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    den = sum((x-mx)**2 for x in xs)
    b = sum((x-mx)*(y-my) for x, y in zip(xs, ys))/den if den else 0.0
    return my - b*mx, b

def forecast(models, hist, h):
    """hist: sorted [(year, value)] up to origin. Direct h-step."""
    vals = [v for _, v in hist]
    out = {}
    out['persistence'] = vals[-1]
    out['expanding_mean'] = sum(vals)/len(vals)
    if len(vals) >= 6:
        # AR1 direct: regress v[t] on v[t-h]
        xs = vals[:-h]; ys = vals[h:]
        a, b = ols(xs, ys)
        out['ar1'] = a + b*vals[-1]
        # drift: last value plus h * mean annual change
        ch = [(vals[i+1]-vals[i]) for i in range(len(vals)-1)]
        out['drift'] = vals[-1] + h*sum(ch)/len(ch)
        # log AR1, rates are positive and skewed
        lx = [math.log(v) for v in xs]; ly = [math.log(v) for v in ys]
        a, b = ols(lx, ly)
        out['log_ar1'] = math.exp(a + b*math.log(vals[-1]))
    return {k: max(v, 0.0) for k, v in out.items() if k in models}

MODELS = ['persistence', 'expanding_mean', 'ar1', 'drift', 'log_ar1']
bench = {}
for h in (1, 3):
    errs = defaultdict(list); rel = defaultdict(list); by_country = {}
    for c, s in sorted(series.items()):
        years = sorted(s)
        cerr = defaultdict(list)
        for origin in years:
            target = origin + h
            if target not in s or origin < 2013:
                continue
            hist = [(y, s[y]) for y in years if y <= origin]
            if len(hist) < 8:
                continue
            # require consecutive recent history, no gap at origin
            if hist[-1][0] != origin or hist[-2][0] != origin - 1:
                continue
            f = forecast(MODELS, hist, h)
            for m, v in f.items():
                e = abs(v - s[target])
                errs[m].append(e); cerr[m].append(e)
                rel[m].append(e / s[target])
        by_country[c] = {m: round(sum(v)/len(v), 4) for m, v in cerr.items() if v}
    bench[f'h{h}'] = {
        'n_forecasts': {m: len(v) for m, v in errs.items()},
        'mae_per_100k': {m: round(sum(v)/len(v), 4) for m, v in errs.items()},
        'mean_relative_error': {m: round(sum(v)/len(v), 4) for m, v in rel.items()},
        'mae_by_country': by_country,
    }

# shock check: US 2020 jump, persistence error at origin 2019
us = series['usa']
shock = {'usa_2019': us[2019], 'usa_2020': us[2020],
         'persistence_abs_error_2020': round(abs(us[2020]-us[2019]), 3),
         'usa_2021': us[2021], 'usa_2023': us[2023]}

# ---------- 2. Fairness impossibility, labelled synthetic ----------
# Two synthetic groups, base rates 0.51 and 0.39 (the published Broward
# aggregate rates), same calibrated score distribution shape. Score is
# a true probability: outcome drawn Bernoulli(score). Calibration holds
# by construction. Threshold rules then cannot equalise everything.
rng = random.Random(20261227)
def make_group(base, n=200000):
    # Beta score distribution with mean = base, moderate spread
    a = base * 6.0; b = (1 - base) * 6.0
    people = []
    for _ in range(n):
        s = rng.betavariate(a, b)
        y = 1 if rng.random() < s else 0
        people.append((s, y))
    return people

groups = {'A_base_0.51': make_group(0.51), 'B_base_0.39': make_group(0.39)}

def metrics(people, thr):
    tp = sum(1 for s, y in people if s >= thr and y)
    fp = sum(1 for s, y in people if s >= thr and not y)
    fn = sum(1 for s, y in people if s < thr and y)
    tn = sum(1 for s, y in people if s < thr and not y)
    return {
        'flag_rate': round((tp+fp)/len(people), 4),
        'ppv': round(tp/(tp+fp), 4) if tp+fp else None,
        'npv': round(tn/(tn+fn), 4) if tn+fn else None,
        'fpr': round(fp/(fp+tn), 4),
        'fnr': round(fn/(fn+tp), 4),
        'accuracy': round((tp+tn)/len(people), 4),
        'base_rate_empirical': round((tp+fn)/len(people), 4),
    }

def thr_for(people, key, target):
    lo, hi = 0.01, 0.99
    for _ in range(40):
        mid = (lo+hi)/2
        v = metrics(people, mid)[key]
        # ppv rises with threshold; fpr and flag_rate fall
        if key == 'ppv':
            lo, hi = (mid, hi) if v < target else (lo, mid)
        else:
            lo, hi = (lo, mid) if v < target else (mid, hi)
    return round((lo+hi)/2, 4)

fair = {}
# Rule 1: same threshold both groups (calibration-friendly)
fair['same_threshold_0.50'] = {g: metrics(p, 0.50) for g, p in groups.items()}
# Rule 2: group thresholds chosen to equalise FPR at 0.25
t = {g: thr_for(p, 'fpr', 0.25) for g, p in groups.items()}
fair['equal_fpr_0.25'] = {'thresholds': t,
                          **{g: metrics(p, t[g]) for g, p in groups.items()}}
# Rule 3: group thresholds chosen to equalise PPV at 0.65
t = {g: thr_for(p, 'ppv', 0.65) for g, p in groups.items()}
fair['equal_ppv_0.65'] = {'thresholds': t,
                          **{g: metrics(p, t[g]) for g, p in groups.items()}}
# Rule 4: demographic parity, equal flag rate 0.40
t = {g: thr_for(p, 'flag_rate', 0.40) for g, p in groups.items()}
fair['equal_flag_rate_0.40'] = {'thresholds': t,
                                **{g: metrics(p, t[g]) for g, p in groups.items()}}
# calibration check: mean score vs outcome rate in score deciles, pooled
cal = []
allp = [(s, y, g) for g, p in groups.items() for s, y in p]
for lo in [i/10 for i in range(10)]:
    for g in groups:
        sub = [(s, y) for s, y, gg in allp if gg == g and lo <= s < lo+0.1]
        if len(sub) > 500:
            cal.append({'bin': f'{lo:.1f}-{lo+0.1:.1f}', 'group': g, 'n': len(sub),
                        'mean_score': round(sum(s for s, _ in sub)/len(sub), 4),
                        'outcome_rate': round(sum(y for _, y in sub)/len(sub), 4)})
fair['calibration_bins'] = cal
# exact identity check, Chouldechova: PPV from p, FPR, FNR
ident = {}
for g, p in groups.items():
    m = metrics(p, 0.50); base = m['base_rate_empirical']
    ppv_id = base*(1-m['fnr']) / (base*(1-m['fnr']) + (1-base)*m['fpr'])
    ident[g] = {'ppv_measured': m['ppv'], 'ppv_from_identity': round(ppv_id, 4)}
fair['identity_check'] = ident

# ---------- 3. Patrol feedback loop, labelled synthetic ----------
# Two areas, identical true offence rate. Recorded offences are found
# in proportion to patrol share. Predictor allocates next patrol in
# proportion to recorded offences. Starting patrol is unequal.
def feedback(rounds=30, true_rate=100.0, start=(0.7, 0.3), explore=0.0, exponent=1.0):
    share = list(start); hist = [tuple(share)]
    for _ in range(rounds):
        recorded = [true_rate * share[i] for i in range(2)]  # detection ∝ patrol
        tot = sum(recorded)
        w = [recorded[i]**exponent for i in range(2)]; tw = sum(w)
        nxt = [(1-explore)*w[i]/tw + explore/2 for i in range(2)]
        share = nxt; hist.append(tuple(round(x, 4) for x in share))
    return hist

fb = {
    'pure_feedback_start_70_30': feedback(),
    'with_20pct_exploration': feedback(explore=0.20),
    'equal_start_50_50': feedback(start=(0.5, 0.5)),
    'superlinear_exponent_1.5': feedback(exponent=1.5),
    'superlinear_with_20pct_exploration': feedback(exponent=1.5, explore=0.20),
    'note': 'True offence rate identical in both areas throughout. '
            'Recorded offences proportional to patrol share.',
}

results = {'homicide_forecast_benchmark': bench, 'us_shock': shock,
           'fairness_synthetic': fair, 'feedback_loop_synthetic': fb,
           'panel': {'countries': sorted(series),
                     'rows': sum(len(s) for s in series.values())}}
json.dump(results, open(HERE + '/results.json', 'w'), indent=1)
print(json.dumps({'bench': bench, 'shock': shock}, indent=1))
print(json.dumps({k: v for k, v in fair.items() if k != 'calibration_bins'}, indent=1))
print('calibration max gap', max(abs(c['mean_score']-c['outcome_rate']) for c in cal))
print('feedback pure final', fb['pure_feedback_start_70_30'][-1],
      'explore final', fb['with_20pct_exploration'][-1])
