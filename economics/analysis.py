"""Economics lane first attack. Real US macro data via GitHub connector.
Phillips curve stability by era + fixed-origin forecast benchmarks.
Author: Muhammad Haseem Ajaz. AI assistance declared: Muse (Meta AI).
"""
import csv, json, math
import numpy as np

BASE = "/home/hatch/workspace/great-mysteries-lab/economics/"

def load_csv(name):
    with open(BASE + name) as f:
        return list(csv.DictReader(f))

cpi = load_csv("cpi_us.csv")
emp = load_csv("employment_us_aat1.csv")
gdp = load_csv("gdp_us_quarter.csv")

# monthly CPI YoY inflation computed from index (not the MoM column)
months = [(r["Date"][:7], float(r["Index"])) for r in cpi if r["Index"]]
by_month = dict(months)  # Oct 2025 missing in source, match by date not offset
yoy = []
for ym, v in months:
    prev = f"{int(ym[:4]) - 1}-{ym[5:]}"
    if prev in by_month:
        yoy.append((ym, 100.0 * (v / by_month[prev] - 1)))
# annual average index -> annual inflation
ann_idx = {}
for ym, v in months:
    ann_idx.setdefault(int(ym[:4]), []).append(v)
ann_idx = {y: float(np.mean(v)) for y, v in ann_idx.items() if len(v) == 12}
ann_infl = {y: 100.0 * (ann_idx[y] / ann_idx[y-1] - 1)
            for y in sorted(ann_idx) if y - 1 in ann_idx}
unemp = {int(r["year"]): float(r["unemployed_percent"]) for r in emp}
years = sorted(y for y in unemp if y in ann_infl)
infl = np.array([ann_infl[y] for y in years])
u = np.array([unemp[y] for y in years])
yrs = np.array(years)

def ols(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = max(len(y) - X.shape[1], 1)
    s2 = float(resid @ resid) / dof
    cov = s2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    ss = float(((y - y.mean()) ** 2).sum())
    r2 = 1 - float(resid @ resid) / ss if ss > 0 else float("nan")
    return beta, se, r2

results = {"data": {
    "cpi_months": len(months), "cpi_range": [months[0][0], months[-1][0]],
    "unemp_years": [int(yrs.min()), int(yrs.max())], "n_annual": len(years),
    "gdp_quarters": len(gdp),
    "latest_yoy_inflation": [yoy[-1][0], round(yoy[-1][1], 3)],
    "latest_unemp": [int(yrs.max()), float(u[-1])],
}}

# Phillips curve by era: inflation on unemployment; accelerationist: d-infl on u
eras = [(1948, 1969), (1970, 1989), (1990, 2019), (2020, 2024),
        (1948, 2024), (1990, 2024)]
phillips = {}
for a, b in eras:
    m = (yrs >= a) & (yrs <= b)
    beta, se, r2 = ols(u[m].reshape(-1, 1), infl[m])
    corr = float(np.corrcoef(u[m], infl[m])[0, 1])
    # accelerationist on same window (needs lag inflation)
    idx = [i for i in range(1, len(years)) if a <= years[i] <= b]
    dinfl = np.array([infl[i] - infl[i-1] for i in idx])
    uu = np.array([u[i] for i in idx])
    b2, se2, r22 = ols(uu.reshape(-1, 1), dinfl)
    phillips[f"{a}-{b}"] = {
        "n": int(m.sum()), "slope": round(float(beta[1]), 4),
        "slope_se": round(float(se[1]), 4),
        "t": round(float(beta[1] / se[1]), 2), "r2": round(r2, 4),
        "corr": round(corr, 4),
        "accel_slope": round(float(b2[1]), 4),
        "accel_t": round(float(b2[1] / se2[1]), 2),
        "accel_r2": round(r22, 4),
        "mean_infl": round(float(infl[m].mean()), 3),
        "mean_u": round(float(u[m].mean()), 3),
    }
results["phillips"] = phillips

# Fixed-origin annual forecast benchmark. Origins 1990..2024, horizons 1..3.
# Models refit on data up to origin only (expanding). No leakage.
def forecast_bench(series_dict, extra_dict=None, origins=range(1990, 2025),
                   horizons=(1, 2, 3)):
    ys = sorted(series_dict)
    out = {}
    for h in horizons:
        errs = {"persistence": [], "expanding_mean": [], "ar1": [],
                "ar1_plus_u": []}
        for o in origins:
            if o + h not in series_dict or o not in series_dict:
                continue
            train_y = [y for y in ys if y <= o]
            if len(train_y) < 25:
                continue
            ytr = np.array([series_dict[y] for y in train_y])
            actual = series_dict[o + h]
            errs["persistence"].append(abs(series_dict[o] - actual))
            errs["expanding_mean"].append(abs(ytr.mean() - actual))
            # direct h-step AR1: y_{t} on y_{t-h}
            pairs = [(series_dict[y - h], series_dict[y])
                     for y in train_y if y - h in series_dict]
            X = np.array([p[0] for p in pairs]).reshape(-1, 1)
            Y = np.array([p[1] for p in pairs])
            beta, _, _ = ols(X, Y)
            pred = beta[0] + beta[1] * series_dict[o]
            errs["ar1"].append(abs(pred - actual))
            if extra_dict is not None:
                pairs2 = [(series_dict[y - h], extra_dict[y - h],
                           series_dict[y]) for y in train_y
                          if y - h in series_dict and y - h in extra_dict]
                X2 = np.array([[p[0], p[1]] for p in pairs2])
                Y2 = np.array([p[2] for p in pairs2])
                b2, _, _ = ols(X2, Y2)
                pred2 = b2[0] + b2[1] * series_dict[o] + b2[2] * extra_dict[o]
                errs["ar1_plus_u"].append(abs(pred2 - actual))
        out[f"h{h}"] = {k: (round(float(np.mean(v)), 4) if v else None)
                        for k, v in errs.items()}
        out[f"h{h}"]["n_origins"] = len(errs["persistence"])
    return out

results["forecast_annual_inflation"] = forecast_bench(ann_infl, unemp)
results["forecast_annual_unemployment"] = forecast_bench(unemp)

# Monthly YoY inflation, origins 2000-01.., horizons 1,6,12 months
ym = [d for d, _ in yoy]
yv = np.array([v for _, v in yoy])
monthly = {}
for h in (1, 6, 12):
    errs = {"persistence": [], "expanding_mean": [], "ar1": []}
    for i in range(len(ym)):
        if ym[i] < "2000-01" or i + h >= len(ym) or i < 240:
            continue
        actual = yv[i + h]
        errs["persistence"].append(abs(yv[i] - actual))
        errs["expanding_mean"].append(abs(yv[:i+1].mean() - actual))
        X = yv[:i+1-h].reshape(-1, 1)
        Y = yv[h:i+1]
        beta, _, _ = ols(X, Y)
        errs["ar1"].append(abs(beta[0] + beta[1] * yv[i] - actual))
    monthly[f"h{h}"] = {k: round(float(np.mean(v)), 4)
                        for k, v in errs.items()}
    monthly[f"h{h}"]["n_origins"] = len(errs["persistence"])
results["forecast_monthly_yoy_inflation"] = monthly

# Quarterly real GDP growth (change-chained, annualised percent)
gq = [(r["date"][:7], float(r["change-chained"])) for r in gdp
      if r["change-chained"]]
gv = np.array([v for _, v in gq])
gdp_bench = {}
for h in (1, 4):
    errs = {"persistence": [], "expanding_mean": [], "ar1": []}
    for i in range(len(gq)):
        if gq[i][0] < "1990-01" or i + h >= len(gq) or i < 80:
            continue
        actual = gv[i + h]
        errs["persistence"].append(abs(gv[i] - actual))
        errs["expanding_mean"].append(abs(gv[:i+1].mean() - actual))
        beta, _, _ = ols(gv[:i+1-h].reshape(-1, 1), gv[h:i+1])
        errs["ar1"].append(abs(beta[0] + beta[1] * gv[i] - actual))
    gdp_bench[f"h{h}"] = {k: round(float(np.mean(v)), 4)
                          for k, v in errs.items()}
    gdp_bench[f"h{h}"]["n_origins"] = len(errs["persistence"])
results["forecast_gdp_growth"] = gdp_bench
results["gdp_latest"] = [gq[-1][0], gq[-1][1]]

with open(BASE + "results.json", "w") as f:
    json.dump(results, f, indent=2)
print(json.dumps(results, indent=2))
