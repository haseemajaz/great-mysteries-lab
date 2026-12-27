import csv, json, os
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))

oni_rows = list(csv.DictReader(open('oni_seasons.csv')))
dates = [r['centre_month'][:7] for r in oni_rows]
y = np.array([float(r['oni']) for r in oni_rows])
months = np.array([int(d[5:7]) for d in dates])
idx = {d: i for i, d in enumerate(dates)}

soi, trade, wwv = {}, {}, {}
for line in open('soi_trade_winds.csv'):
    if line.startswith('#') or line.startswith('month'):
        continue
    p = line.strip().split(',')
    if len(p) < 5:
        continue
    soi[p[0]] = float(p[1]) if p[1] else np.nan
    trade[p[0]] = float(p[3]) if p[3] else np.nan
for line in open('enso_warm_water_volume.csv'):
    if line.startswith('#') or line.startswith('month'):
        continue
    p = line.strip().split(',')
    if len(p) < 2 or not p[1]:
        continue
    wwv[p[0]] = float(p[1])

soi_arr = np.array([soi.get(d, np.nan) for d in dates])
trade_arr = np.array([trade.get(d, np.nan) for d in dates])
wwv_arr = np.array([wwv.get(d, np.nan) for d in dates])

def roll3(a, i):
    v = a[i-2:i+1]
    return float(np.mean(v)) if not np.isnan(v).any() else np.nan

def features(i, kind):
    if kind == 'full':  # round four full, unchanged
        return [y[i], y[i]-y[i-3], roll3(soi_arr, i), soi_arr[i], roll3(trade_arr, i)]
    if kind == 'ar_wwv':
        return [y[i], roll3(wwv_arr, i)]
    if kind == 'wwv_only':
        return [roll3(wwv_arr, i)]
    if kind == 'full_wwv':
        return [y[i], y[i]-y[i-3], roll3(soi_arr, i), soi_arr[i],
                roll3(trade_arr, i), roll3(wwv_arr, i)]
    if kind == 'full_wwv_tend':
        return [y[i], y[i]-y[i-3], roll3(soi_arr, i), soi_arr[i],
                roll3(trade_arr, i), roll3(wwv_arr, i), wwv_arr[i]-wwv_arr[i-3]]
    if kind == 'oni_tend_wwv':  # parsimonious: tendency plus subsurface
        return [y[i], y[i]-y[i-3], roll3(wwv_arr, i)]
    raise ValueError(kind)

MODELS = ['persistence', 'full', 'wwv_only', 'ar_wwv', 'oni_tend_wwv',
          'full_wwv', 'full_wwv_tend']
FEAT = {}
for k in MODELS[1:]:
    width = len(features(400, k))
    FEAT[k] = np.array([features(i, k) if i >= 3 else [np.nan]*width
                        for i in range(len(y))], dtype=float)

def corr(a, b):
    a, b = np.array(a), np.array(b)
    return float(np.corrcoef(a, b)[0, 1]) if a.std() and b.std() else float('nan')

def mae(a, b):
    return float(np.mean(np.abs(np.array(a)-np.array(b))))

start = idx['2000-01']
out, spring = {}, {}
for lead in range(1, 13):
    obs, origin_month = [], []
    preds = {m: [] for m in MODELS}
    for i in range(start, len(y)-lead):
        if np.isnan(FEAT['full_wwv_tend'][i]).any():
            continue
        obs.append(y[i+lead]); origin_month.append(months[i])
        preds['persistence'].append(y[i])
        for kind in MODELS[1:]:
            F = FEAT[kind][3:i-lead+1]
            ok = ~np.isnan(F).any(axis=1)
            X = np.column_stack([np.ones(ok.sum()), F[ok]])
            T = y[3+lead:i+1][ok]
            beta, *_ = np.linalg.lstsq(X, T, rcond=None)
            preds[kind].append(float(np.dot(np.concatenate([[1.0], FEAT[kind][i]]), beta)))
    origin_month = np.array(origin_month)
    out[lead] = {'n': len(obs)}
    for m in MODELS:
        out[lead][m] = {'acc': round(corr(preds[m], obs), 4),
                        'mae': round(mae(preds[m], obs), 4)}
    if lead in (5, 6, 7, 8, 9):
        spring[lead] = {}
        for label, mask in [('spring_origins_feb_apr', np.isin(origin_month, [2, 3, 4])),
                            ('other_origins', ~np.isin(origin_month, [2, 3, 4]))]:
            o = np.array(obs)[mask]
            spring[lead][label] = {'n': int(mask.sum())}
            for m in MODELS:
                p = np.array(preds[m])[mask]
                spring[lead][label][m] = {'acc': round(corr(p, o), 4),
                                          'mae': round(mae(p, o), 4)}
    print(lead, out[lead]['n'],
          {m: out[lead][m]['acc'] for m in MODELS})

# Criterion fixed in round four: lead 6 ACC above 0.5 overall and
# spring origin lead 6 ACC above 0.4, for a WWV model.
wwv_models = ['wwv_only', 'ar_wwv', 'oni_tend_wwv', 'full_wwv', 'full_wwv_tend']
criterion = {}
for m in wwv_models:
    criterion[m] = {
        'lead6_acc': out[6][m]['acc'],
        'spring_lead6_acc': spring[6]['spring_origins_feb_apr'][m]['acc'],
        'met': bool(out[6][m]['acc'] > 0.5 and
                    spring[6]['spring_origins_feb_apr'][m]['acc'] > 0.4),
    }
print('criterion', criterion)

json.dump({
    'target': 'NOAA ONI via datasets/el-nino-oni seasons.csv',
    'predictors': 'SOI and trade wind as round four; WWV anomaly NOAA PMEL via hausfath/climate-dashboard enso_warm_water_volume.csv blob c65f5cbabebe818dc0cb4f5fbf3aa537c5c9f724, file dated 2026-12-20, source wwv.dat, public domain source data',
    'wwv_range': [min(wwv), max(wwv)], 'wwv_months': len(wwv),
    'origins_from': '2000-01',
    'protocol': 'fixed monthly origins, direct OLS per lead, expanding training pairs with target at or before origin, same origins as round four',
    'criterion_fixed_round4': 'WWV model lead 6 ACC above 0.5 overall and spring origin lead 6 ACC above 0.4',
    'criterion': criterion,
    'leads': out, 'spring_barrier_split': spring,
}, open('enso_round5_results.json', 'w'), indent=1)
