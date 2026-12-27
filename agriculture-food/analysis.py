"""Agriculture and food first attack: cereal yield forecast benchmark.

Real data: cereal_yield_fertilizer.csv, Our World in Data / FAO via
rfordatascience/tidytuesday (2020-09-01), fetched through the GitHub
connector. Fixed-origin expanding-window forecasts, no leakage:
at origin year t only observations up to t are used.
"""
import csv, json, math, statistics
from collections import defaultdict

ROWS = list(csv.DictReader(open("cereal_yield_fertilizer.csv")))
Y = "Cereal yield (tonnes per hectare)"
F = "Nitrogen fertilizer use (kilograms per hectare)"

series = defaultdict(dict)
fert = defaultdict(dict)
for r in ROWS:
    code = r["Code"]
    if len(code) != 3 or code.startswith("OWID"):
        continue  # countries only, drop regions and aggregates
    if r[Y]:
        series[r["Entity"]][int(r["Year"])] = float(r[Y])
    if r[F]:
        fert[r["Entity"]][int(r["Year"])] = float(r[F])

# keep countries with a long, mostly complete run
series = {e: s for e, s in series.items() if len(s) >= 50}
print("countries kept:", len(series))

def ols(xs, ys):
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    sxx = sum((x-mx)**2 for x in xs)
    b = sxy/sxx if sxx else 0.0
    return my - b*mx, b

def forecasts(s, t, h):
    """Predict year t+h from data up to t. Returns dict model->value."""
    yrs = sorted(y for y in s if y <= t)
    vals = [s[y] for y in yrs]
    out = {}
    out["persistence"] = vals[-1]
    out["mean5"] = statistics.mean(vals[-5:])
    a, b = ols(yrs, vals)
    out["linear_trend"] = a + b*(t+h)
    out["damped_trend"] = vals[-1] + 0.5*b*h
    a2, b2 = ols(yrs, [math.log(v) for v in vals])
    out["log_trend"] = math.exp(a2 + b2*(t+h))
    # AR(1) on first differences with drift, iterated
    d = [vals[i+1]-vals[i] for i in range(len(vals)-1)]
    md = statistics.mean(d)
    num = sum((d[i]-md)*(d[i-1]-md) for i in range(1, len(d)))
    den = sum((x-md)**2 for x in d)
    phi = num/den if den else 0.0
    last, step = vals[-1], d[-1]
    for _ in range(h):
        step = md + phi*(step-md)
        last += step
    out["ar1_diff"] = last
    return out

MODELS = ["persistence", "mean5", "linear_trend", "damped_trend",
          "log_trend", "ar1_diff"]
results = {}
for h in (1, 5):
    errs = defaultdict(list); pct = defaultdict(list)
    per_country = {}
    for e, s in series.items():
        ce = defaultdict(list)
        for t in range(2000, 2019-h):
            if t not in s or t+h not in s:
                continue
            if len([y for y in s if y <= t]) < 30:
                continue
            f = forecasts(s, t, h)
            for m in MODELS:
                errs[m].append(abs(f[m]-s[t+h]))
                pct[m].append(abs(f[m]-s[t+h])/s[t+h]*100)
                ce[m].append(abs(f[m]-s[t+h]))
        if ce["persistence"]:
            per_country[e] = {m: round(statistics.mean(v), 4)
                              for m, v in ce.items()}
    results[f"h{h}"] = {
        "n_forecasts_per_model": len(errs["persistence"]),
        "mae_t_per_ha": {m: round(statistics.mean(errs[m]), 4) for m in MODELS},
        "mape_pct": {m: round(statistics.mean(pct[m]), 2) for m in MODELS},
        "countries_where_persistence_best_mae": sum(
            1 for e, v in per_country.items()
            if min(v, key=v.get) == "persistence"),
        "countries_scored": len(per_country),
        "selected_country_mae": {e: per_country.get(e) for e in
                                 ["Pakistan", "India", "Bangladesh", "China"]},
    }

# descriptive yield levels and growth slowdown, selected entities
desc = {}
for e in ["Pakistan", "India", "Bangladesh", "China"]:
    s = series[e]
    a1, b1 = ols([y for y in s if y <= 1990], [s[y] for y in s if y <= 1990])
    a2, b2 = ols([y for y in s if y > 1990], [s[y] for y in s if y > 1990])
    desc[e] = {"1961": s[1961], "1990": s.get(1990), "2018": s[2018],
               "slope_1961_1990_t_ha_yr": round(b1, 4),
               "slope_1991_2018_t_ha_yr": round(b2, 4),
               "fert_kg_ha_latest": (max(fert[e].items()) if fert[e] else None)}

# crude attainable proxy: 95th percentile country yield in 2018.
# Climate-blind, reported only to show why it is not a yield gap.
y2018 = sorted(s[2018] for s in series.values() if 2018 in s)
p95 = y2018[int(0.95*len(y2018))]
desc["p95_country_yield_2018"] = round(p95, 3)
desc["pakistan_ratio_to_p95_2018"] = round(series["Pakistan"][2018]/p95, 3)

out = {"countries": len(series), "benchmark": results, "descriptive": desc}
json.dump(out, open("results.json", "w"), indent=2)
print(json.dumps(out, indent=2))
