"""Economics round two. Vacancy tightness nonlinear Phillips curve.
Criterion fixed in REPORT.md: beat AR1 annual MAE 0.942 at 1 year and
1.242 at 2 years, or the nonlinear curve is not helping.
JOLTS openings start 2000-12, so vacancy models cannot run on the
1990-2024 origins. Test therefore: (a) annual, origins where tightness
exists and at least 10 training pairs, AR1 recomputed on identical
origins, literal 0.942/1.242 also reported; (b) monthly YoY inflation
h=12,24 months, same-origin AR1. Specs fixed before running:
ar1; ar1+theta; ar1+hinge max(0,theta-1); ar1+theta+hinge; ar1+log theta.
theta = JOLTS openings / unemployed persons (both thousands, BLS via
FRED series JTSJOL and UNEMPLOY, mirrored in pmichaillat/michez-rule).
Author: Muhammad Haseem Ajaz. AI assistance declared: Muse (Meta AI).
"""
import csv, json, math
import numpy as np

BASE = "/home/hatch/workspace/great-mysteries-lab/economics/"

def load(name):
    with open(BASE + name) as f:
        return list(csv.DictReader(f))

def ols(X, y):
    X = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = max(len(y) - X.shape[1], 1)
    s2 = float(resid @ resid) / dof
    try:
        se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    except np.linalg.LinAlgError:
        se = np.full(len(beta), float("nan"))
    ss = float(((y - y.mean()) ** 2).sum())
    r2 = 1 - float(resid @ resid) / ss if ss > 0 else float("nan")
    return beta, se, r2

# --- data ---
cpi = load("cpi_us.csv")
months = [(r["Date"][:7], float(r["Index"])) for r in cpi if r["Index"]]
by_month = dict(months)
yoy = {}
for ym, v in months:
    prev = f"{int(ym[:4]) - 1}-{ym[5:]}"
    if prev in by_month:
        yoy[ym] = 100.0 * (v / by_month[prev] - 1)
ann_idx = {}
for ym, v in months:
    ann_idx.setdefault(int(ym[:4]), []).append(v)
ann_idx = {y: float(np.mean(v)) for y, v in ann_idx.items() if len(v) == 12}
ann_infl = {y: 100.0 * (ann_idx[y] / ann_idx[y - 1] - 1)
            for y in sorted(ann_idx) if y - 1 in ann_idx}

openings = {r["observation_date"][:7]: float(r["JTSJOL"])
            for r in load("jtsjol.csv") if r["JTSJOL"] not in ("", ".")}
unemp_lvl = {r["observation_date"][:7]: float(r["UNEMPLOY"])
             for r in load("unemploy.csv") if r["UNEMPLOY"] not in ("", ".")}
theta_m = {ym: openings[ym] / unemp_lvl[ym]
           for ym in sorted(openings) if ym in unemp_lvl}
# annual tightness: mean of monthly theta, full years only
ann_theta = {}
for ym, t in theta_m.items():
    ann_theta.setdefault(int(ym[:4]), []).append(t)
ann_theta = {y: float(np.mean(v)) for y, v in ann_theta.items() if len(v) == 12}

SPECS = {
    "ar1": lambda th: [],
    "ar1_theta": lambda th: [th],
    "ar1_hinge1": lambda th: [max(0.0, th - 1.0)],
    "ar1_theta_hinge1": lambda th: [th, max(0.0, th - 1.0)],
    "ar1_log_theta": lambda th: [math.log(th)],
}

def bench(yser, thser, origins, horizons, min_train):
    """Direct h-step, expanding training, keys are sortable period ids.
    yser/thser dicts keyed by int index; origins/horizons in index units."""
    out = {}
    for h in horizons:
        errs = {k: [] for k in SPECS}
        used = []
        for o in origins:
            if o + h not in yser or o not in yser or o not in thser:
                continue
            pairs = [t for t in sorted(yser)
                     if t <= o and t - h in yser and t - h in thser]
            if len(pairs) < min_train:
                continue
            used.append(o)
            actual = yser[o + h]
            for name, feat in SPECS.items():
                X = np.array([[yser[t - h]] + feat(thser[t - h]) for t in pairs])
                Y = np.array([yser[t] for t in pairs])
                beta, _, _ = ols(X, Y)
                x = np.array([1.0, yser[o]] + feat(thser[o]))
                errs[name].append(abs(float(x @ beta) - actual))
        out[f"h{h}"] = {k: round(float(np.mean(v)), 4) if v else None
                        for k, v in errs.items()}
        out[f"h{h}"]["n_origins"] = len(used)
        out[f"h{h}"]["origins"] = [used[0], used[-1]] if used else None
    return out

results = {"data": {
    "openings_months": len(openings),
    "openings_range": [min(openings), max(openings)],
    "theta_months": len(theta_m),
    "theta_range": [min(theta_m), max(theta_m)],
    "theta_min": [min(theta_m, key=theta_m.get), round(min(theta_m.values()), 3)],
    "theta_max": [max(theta_m, key=theta_m.get), round(max(theta_m.values()), 3)],
    "annual_theta_years": [min(ann_theta), max(ann_theta)],
    "annual_theta_2021_2024": {str(y): round(ann_theta[y], 3)
                               for y in (2021, 2022, 2023, 2024)},
}}

# annual: origins 2012..2023 (h1), min 10 training pairs
results["annual"] = bench(ann_infl, ann_theta, range(2005, 2024), (1, 2), 10)

# monthly: index months since 2000-01
def midx(ym):
    return (int(ym[:4]) - 2000) * 12 + int(ym[5:]) - 1
yoy_i = {midx(k): v for k, v in yoy.items()}
theta_i = {midx(k): v for k, v in theta_m.items()}
# origins 2010-01 (120) to 2024-12 (299)
results["monthly_yoy"] = bench(yoy_i, theta_i, range(120, 300), (12, 24), 60)

# in-sample nonlinear Phillips, monthly: yoy on theta, hinge; and change form
common = sorted(set(yoy_i) & set(theta_i))
th = np.array([theta_i[i] for i in common])
yy = np.array([yoy_i[i] for i in common])
ins = {}
for name, X in {
    "theta": th.reshape(-1, 1),
    "theta_hinge1": np.column_stack([th, np.maximum(0, th - 1)]),
    "hinge1_only": np.maximum(0, th - 1).reshape(-1, 1),
}.items():
    beta, se, r2 = ols(X, yy)
    ins[name] = {"beta": [round(float(b), 4) for b in beta],
                 "t": [round(float(b / s), 2) for b, s in zip(beta, se)],
                 "r2": round(r2, 4), "n": len(yy)}
# annual in-sample
yrs = sorted(set(ann_infl) & set(ann_theta))
tha = np.array([ann_theta[y] for y in yrs])
ya = np.array([ann_infl[y] for y in yrs])
beta, se, r2 = ols(np.column_stack([tha, np.maximum(0, tha - 1)]), ya)
ins["annual_theta_hinge1"] = {"beta": [round(float(b), 4) for b in beta],
                              "t": [round(float(b / s), 2) for b, s in zip(beta, se)],
                              "r2": round(r2, 4), "n": len(ya),
                              "years": [yrs[0], yrs[-1]]}
results["in_sample_phillips"] = ins

# verdict vs fixed criterion
a = results["annual"]
results["criterion"] = {
    "fixed_ar1_mae_h1": 0.942, "fixed_ar1_mae_h2": 1.242,
    "annual_same_origin_ar1_h1": a["h1"]["ar1"],
    "annual_same_origin_ar1_h2": a["h2"]["ar1"],
    "best_nonlinear_h1": min(a["h1"][k] for k in SPECS if k != "ar1"),
    "best_nonlinear_h2": min(a["h2"][k] for k in SPECS if k != "ar1"),
}
with open(BASE + "results_round2.json", "w") as f:
    json.dump(results, f, indent=2)
print(json.dumps(results, indent=2))
