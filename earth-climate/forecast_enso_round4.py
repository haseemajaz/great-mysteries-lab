import csv, json, math, os
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))

oni_rows = list(csv.DictReader(open('oni_seasons.csv')))
dates = [r['centre_month'][:7] for r in oni_rows]
y = np.array([float(r['oni']) for r in oni_rows])
months = np.array([int(d[5:7]) for d in dates])
idx = {d: i for i, d in enumerate(dates)}

soi = {}
trade = {}
for line in open('soi_trade_winds.csv'):
    if line.startswith('#') or line.startswith('month'):
        continue
    p = line.strip().split(',')
    if len(p) < 5:
        continue
    soi[p[0]] = float(p[1]) if p[1] else np.nan
    trade[p[0]] = float(p[3]) if p[3] else np.nan  # central Pacific 850 hPa

soi_arr = np.array([soi.get(d, np.nan) for d in dates])
trade_arr = np.array([trade.get(d, np.nan) for d in dates])

def roll3(a, i):
    v = a[i-2:i+1]
    return float(np.mean(v)) if not np.isnan(v).any() else np.nan

def features(i, kind):
    if kind == 'ar1':
        return [y[i]]
    if kind == 'ar_soi':
        return [y[i], roll3(soi_arr, i)]
    if kind == 'ar_soi_trade':
        return [y[i], roll3(soi_arr, i), roll3(trade_arr, i)]
    if kind == 'full':
        return [y[i], y[i] - y[i-3], roll3(soi_arr, i), soi_arr[i], roll3(trade_arr, i)]
    raise ValueError(kind)

MODELS = ['persistence', 'ar1', 'ar_soi', 'ar_soi_trade', 'full']
FEAT = {k: np.array([features(i, k) if i >= 3 else [np.nan] * len(features(3, k))
                     for i in range(len(y))], dtype=float) for k in MODELS[1:]}

def corr(a, b):
    a, b = np.array(a), np.array(b)
    if len(a) < 3 or a.std() == 0 or b.std() == 0:
        return float('nan')
    return float(np.corrcoef(a, b)[0, 1])

def mae(a, b):
    return float(np.mean(np.abs(np.array(a) - np.array(b))))

start = idx['2000-01']
out = {}
spring = {}
for lead in range(1, 13):
    obs = []
    origin_month = []
    preds = {m: [] for m in MODELS}
    for i in range(start, len(y) - lead):
        if i < 3 or np.isnan(FEAT['full'][i]).any():
            continue
        obs.append(y[i + lead])
        origin_month.append(months[i])
        preds['persistence'].append(y[i])
        for kind in MODELS[1:]:
            # training pairs with target at or before origin, expanding
            F = FEAT[kind][3:i - lead + 1]
            ok = ~np.isnan(F).any(axis=1)
            X = np.column_stack([np.ones(ok.sum()), F[ok]])
            T = y[3 + lead:i + 1][ok]
            beta, *_ = np.linalg.lstsq(X, T, rcond=None)
            preds[kind].append(float(np.dot(np.concatenate([[1.0], FEAT[kind][i]]), beta)))
    origin_month = np.array(origin_month)
    out[lead] = {'n': len(obs)}
    for m in MODELS:
        out[lead][m] = {'acc': round(corr(preds[m], obs), 4),
                        'mae': round(mae(preds[m], obs), 4)}
    if lead in (6, 7, 8, 9):
        spring[lead] = {}
        for label, mask in [('spring_origins_feb_apr', np.isin(origin_month, [2, 3, 4])),
                            ('other_origins', ~np.isin(origin_month, [2, 3, 4]))]:
            o = np.array(obs)[mask]
            spring[lead][label] = {'n': int(mask.sum())}
            for m in MODELS:
                p = np.array(preds[m])[mask]
                spring[lead][label][m] = {'acc': round(corr(p, o), 4),
                                          'mae': round(mae(p, o), 4)}
    print(lead, out[lead])

json.dump({
    'target': 'NOAA ONI via datasets/el-nino-oni seasons.csv',
    'predictors': 'NOAA CPC SOI and central Pacific 850 hPa trade wind anomaly via hausfath/climate-dashboard enso_soi_trade_winds.csv, blob 4fd2c3350f2a2c8a3eeea21691fcf8a09d522865, NOAA public domain source data',
    'oni_range': [dates[0], dates[-1]],
    'soi_range': ['1951-01', '2026-11'],
    'trade_range': ['1979-01', '2026-11'],
    'origins_from': '2000-01',
    'protocol': 'fixed monthly origins, direct OLS per lead, expanding training pairs with target at or before origin',
    'leads': out,
    'spring_barrier_split': spring,
}, open('enso_round4_results.json', 'w'), indent=2)
print('spring split leads 6-9:')
for lead in spring:
    print(lead, json.dumps(spring[lead]))
