"""Split conformal prediction benchmark on real public data already in the lab.

Datasets (provenance in REPORT.md):
 1. Cereal yield vs nitrogen fertilizer (OWID/FAO via agriculture-food lane)
 2. Life expectancy panel (World Bank via medicine-public-health lane), lag-1 task
 3. Mauna Loa monthly CO2 (NOAA via earth-climate lane), chronological break test

Method: split conformal, absolute-residual score, exact finite-sample
quantile k = ceil((n_cal+1)(1-alpha)), k-th smallest calibration score.
Comparators: naive empirical quantile (no +1 correction), Gaussian interval.
Also normalized (locally weighted) conformal on cereal.
Numpy only. Fixed seeds. No em dash anywhere in outputs.
"""
import csv, json, math, os
import numpy as np

LAB = os.path.expanduser("~/workspace/great-mysteries-lab")
OUT = os.path.join(LAB, "statistics-data")
rng_global = np.random.default_rng(20261227)


def ridge_fit(X, y, lam=1.0):
    Xb = np.column_stack([np.ones(len(X)), X])
    A = Xb.T @ Xb + lam * np.eye(Xb.shape[1]); A[0, 0] -= lam
    return np.linalg.solve(A, Xb.T @ y)


def ridge_pred(w, X):
    return np.column_stack([np.ones(len(X)), X]) @ w


def conformal_q(scores, alpha):
    n = len(scores)
    k = int(math.ceil((n + 1) * (1 - alpha)))
    if k > n:
        return math.inf, k
    return float(np.sort(scores)[k - 1]), k


def naive_q(scores, alpha):
    return float(np.quantile(scores, 1 - alpha, method="higher"))


def run_split(X, y, idx_tr, idx_cal, idx_te, alphas=(0.10, 0.05), scale_model=False):
    mu, sd = X[idx_tr].mean(0), X[idx_tr].std(0) + 1e-12
    Z = (X - mu) / sd
    w = ridge_fit(Z[idx_tr], y[idx_tr])
    pred = ridge_pred(w, Z)
    res = np.abs(y - pred)
    if scale_model:
        # fit log residual magnitude on train, predict scale everywhere
        ws = ridge_fit(Z[idx_tr], np.log(res[idx_tr] + 1e-6))
        scale = np.exp(ridge_pred(ws, Z)) + 1e-6
    else:
        scale = np.ones(len(y))
    scores = res / scale
    out = {}
    for a in alphas:
        q, k = conformal_q(scores[idx_cal], a)
        qn = naive_q(scores[idx_cal], a)
        cov = float(np.mean(scores[idx_te] <= q))
        cov_n = float(np.mean(scores[idx_te] <= qn))
        # Gaussian comparator: train residual sd, z for 1-alpha two-sided
        from statistics import NormalDist
        z = NormalDist().inv_cdf(1 - a / 2)
        half_g = z * float(np.std(y[idx_tr] - pred[idx_tr]))
        cov_g = float(np.mean(res[idx_te] <= half_g))
        out[str(a)] = dict(
            k=k, n_cal=int(len(idx_cal)), theoretical_coverage=k / (len(idx_cal) + 1),
            coverage=cov, coverage_naive_quantile=cov_n, coverage_gaussian=cov_g,
            mean_width=float(np.mean(2 * q * scale[idx_te])),
            width_gaussian=float(2 * half_g))
    return out, pred, scores


def repeated_random(X, y, reps=200, scale_model=False, seed=1):
    rng = np.random.default_rng(seed)
    n = len(y); rows = []
    for r in range(reps):
        idx = rng.permutation(n)
        ntr, ncal = int(0.4 * n), int(0.3 * n)
        o, _, _ = run_split(X, y, idx[:ntr], idx[ntr:ntr + ncal], idx[ntr + ncal:],
                            scale_model=scale_model)
        rows.append(o)
    agg = {}
    for a in ("0.1", "0.05"):
        agg[a] = {key: float(np.mean([r[a][key] for r in rows]))
                  for key in rows[0][a] if key not in ("k", "n_cal")}
        agg[a]["coverage_sd_across_splits"] = float(np.std([r[a]["coverage"] for r in rows]))
        agg[a]["coverage_min"] = float(np.min([r[a]["coverage"] for r in rows]))
        agg[a]["coverage_max"] = float(np.max([r[a]["coverage"] for r in rows]))
        agg[a]["n_cal"] = rows[0][a]["n_cal"]
    return agg


# ---------- 1. Cereal yield ----------
rows = []
with open(os.path.join(LAB, "agriculture-food/cereal_yield_fertilizer.csv")) as f:
    for r in csv.DictReader(f):
        fert = r["Nitrogen fertilizer use (kilograms per hectare)"]
        yld = r["Cereal yield (tonnes per hectare)"]
        if fert and yld:
            rows.append((r["Entity"], int(r["Year"]), float(yld), float(fert)))
ent = np.array([r[0] for r in rows]); year = np.array([r[1] for r in rows], float)
y_c = np.array([r[2] for r in rows]); fert = np.array([r[3] for r in rows])
X_c = np.column_stack([np.log1p(fert), (year - 1990) / 30.0])
cereal = dict(n=len(y_c), countries=int(len(set(ent.tolist()))),
              year_min=int(year.min()), year_max=int(year.max()))
cereal["plain"] = repeated_random(X_c, y_c, seed=11)
cereal["normalized"] = repeated_random(X_c, y_c, seed=11, scale_model=True)

# conditional coverage, one large pooled design: 200 splits, pool test outcomes
def pooled_conditional(X, y, groups_fn, reps=200, seed=11, scale_model=False):
    rng = np.random.default_rng(seed); n = len(y)
    hits, grp = [], []
    for r in range(reps):
        idx = rng.permutation(n); ntr, ncal = int(0.4 * n), int(0.3 * n)
        tr, cal, te = idx[:ntr], idx[ntr:ntr + ncal], idx[ntr + ncal:]
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-12; Z = (X - mu) / sd
        w = ridge_fit(Z[tr], y[tr]); pred = ridge_pred(w, Z)
        res = np.abs(y - pred)
        if scale_model:
            ws = ridge_fit(Z[tr], np.log(res[tr] + 1e-6))
            scale = np.exp(ridge_pred(ws, Z)) + 1e-6
        else:
            scale = np.ones(n)
        q, _ = conformal_q((res / scale)[cal], 0.10)
        hits.append((res / scale)[te] <= q)
        grp.append(groups_fn(te, pred))
    hits = np.concatenate(hits); grp = np.concatenate(grp)
    return {str(g): dict(coverage=float(hits[grp == g].mean()), n=int((grp == g).sum()))
            for g in sorted(set(grp.tolist()), key=str)}

fert_q = np.quantile(fert, [0.25, 0.5, 0.75])
cereal["conditional_fertilizer_quartile_plain"] = pooled_conditional(
    X_c, y_c, lambda te, pred: np.searchsorted(fert_q, fert[te]))
cereal["conditional_fertilizer_quartile_normalized"] = pooled_conditional(
    X_c, y_c, lambda te, pred: np.searchsorted(fert_q, fert[te]), scale_model=True)
# country-blocked split: whole countries in test, exchangeability broken by cluster
rng = np.random.default_rng(7); countries = np.array(sorted(set(ent.tolist())))
blocked = []
for r in range(100):
    rng.shuffle(countries)
    te_c = set(countries[:int(0.3 * len(countries))].tolist())
    cal_c = set(countries[int(0.3 * len(countries)):int(0.6 * len(countries))].tolist())
    te = np.array([e in te_c for e in ent]); cal = np.array([e in cal_c for e in ent])
    tr = ~(te | cal)
    o, _, _ = run_split(X_c, y_c, np.where(tr)[0], np.where(cal)[0], np.where(te)[0])
    blocked.append(o)
cereal["country_blocked"] = {
    a: dict(coverage=float(np.mean([b[a]["coverage"] for b in blocked])),
            coverage_sd=float(np.std([b[a]["coverage"] for b in blocked])),
            mean_width=float(np.mean([b[a]["mean_width"] for b in blocked])))
    for a in ("0.1", "0.05")}

# ---------- 2. Life expectancy lag-1 ----------
le = {}
with open(os.path.join(LAB, "medicine-public-health/life-expectancy.csv")) as f:
    for r in csv.DictReader(f):
        if r["life_expectancy"]:
            le.setdefault(r["country_code"], []).append((int(r["year"]), float(r["life_expectancy"])))
Xl, yl, yr_l, cc_l = [], [], [], []
for code, series in le.items():
    series.sort()
    for (y0, v0), (y1, v1) in zip(series, series[1:]):
        if y1 == y0 + 1:
            Xl.append([v0, (y1 - 1990) / 30.0]); yl.append(v1); yr_l.append(y1); cc_l.append(code)
X_l, y_l, yr_l, cc_l = np.array(Xl), np.array(yl), np.array(yr_l), np.array(cc_l)
life = dict(n=len(y_l), countries=int(len(set(cc_l.tolist()))))
life["random_split"] = repeated_random(X_l, y_l, seed=21)
# chronological: train <=1995, calibrate 1996-2005, test 2006+ (contains COVID shock)
tr = np.where(yr_l <= 1995)[0]; cal = np.where((yr_l >= 1996) & (yr_l <= 2005))[0]
te = np.where(yr_l >= 2006)[0]
o, _, _ = run_split(X_l, y_l, tr, cal, te)
life["chronological"] = o
life["chronological_sizes"] = dict(train=len(tr), cal=len(cal), test=len(te))
# chronological excluding COVID years from test, to isolate the shock
te2 = np.where((yr_l >= 2006) & (yr_l <= 2019))[0]
o2, _, _ = run_split(X_l, y_l, tr, cal, te2)
life["chronological_test_to_2019"] = o2

# ---------- 3. CO2 chronological ----------
co2 = []
with open(os.path.join(LAB, "earth-climate/co2_mm_mlo.csv")) as f:
    for r in csv.DictReader(f):
        if float(r["Average"]) > 0:
            co2.append((float(r["Decimal Date"]), float(r["Average"])))
t = np.array([c[0] for c in co2]); y_co2 = np.array([c[1] for c in co2])
frac = t % 1.0
X_co2 = np.column_stack([(t - 1990) / 30.0, ((t - 1990) / 30.0) ** 2,
                         np.sin(2 * np.pi * frac), np.cos(2 * np.pi * frac),
                         np.sin(4 * np.pi * frac), np.cos(4 * np.pi * frac)])
n = len(y_co2)
tr, cal, te = np.arange(0, int(0.5 * n)), np.arange(int(0.5 * n), int(0.75 * n)), np.arange(int(0.75 * n), n)
o, _, _ = run_split(X_co2, y_co2, tr, cal, te)
co2res = dict(n=n, chronological=o,
              chronological_years=dict(train_end=float(t[tr[-1]]), cal_end=float(t[cal[-1]]),
                                       test_end=float(t[te[-1]])))
co2res["random_split"] = repeated_random(X_co2, y_co2, reps=200, seed=31)
# linear-only features chronological, trend acceleration exposed
o_lin, _, _ = run_split(X_co2[:, [0, 2, 3]], y_co2, tr, cal, te)
co2res["chronological_linear_only"] = o_lin

# CO2 growth-rate task: predict 12-month change from its own lags.
# More realistic forecaster, chronological split still breaks exchangeability.
g = y_co2[12:] - y_co2[:-12]
tg = t[12:]
# rebuild cleanly: row i predicts g[i] from g[i-12], g[i-1]
idx = np.arange(12, len(g))
Xg = np.column_stack([g[idx-12], g[idx-1], np.sin(2*np.pi*(tg[idx]%1)), np.cos(2*np.pi*(tg[idx]%1))])
yg = g[idx]; tg2 = tg[idx]
ng = len(yg)
trg, calg, teg = np.arange(0,int(0.5*ng)), np.arange(int(0.5*ng),int(0.75*ng)), np.arange(int(0.75*ng),ng)
og,_,_ = run_split(Xg, yg, trg, calg, teg)
co2res["growth_chronological"] = og
co2res["growth_random_split"] = repeated_random(Xg, yg, reps=200, seed=41)
co2res["growth_n"] = int(ng)

# ---------- 4. Calibration lottery, exact Beta check ----------
# For n_cal and alpha, conditional coverage given calibration set is
# Beta(k, n+1-k) under iid continuous scores. Report sd, no simulation needed.
lottery = {}
for ncal in (19, 49, 99, 499, 1999):
    for a in (0.10, 0.05):
        k = int(math.ceil((ncal + 1) * (1 - a)))
        mean = k / (ncal + 1)
        sd = math.sqrt(k * (ncal + 1 - k) / ((ncal + 1) ** 2 * (ncal + 2)))
        lottery[f"n{ncal}_alpha{a}"] = dict(k=k, mean_coverage=mean, sd_conditional_coverage=sd)

results = dict(cereal=cereal, life_expectancy=life, co2=co2res, calibration_lottery=lottery)
with open(os.path.join(OUT, "results.json"), "w") as f:
    json.dump(results, f, indent=1)
print(json.dumps(results, indent=1))
