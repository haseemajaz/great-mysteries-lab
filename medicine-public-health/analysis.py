"""Life expectancy forecast benchmark, aggregate public data only.

Data: datasets/life-expectancy-by-country via GitHub connector,
World Bank WDI SP.DYN.LE00.IN, CC BY 4.0, 1960 to 2024.
Fixed origins, no leakage: each model sees only years up to origin.
Models: persistence, drift20 (mean annual change, last 20 years),
drift_all, trend20 (OLS linear trend, last 20 years), ar1_change
(AR(1) on annual changes, last 30 years, iterated).
"""
import csv, json, math, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))

def load(fname, code_key):
    series = defaultdict(dict)
    names = {}
    with open(os.path.join(HERE, fname)) as f:
        for row in csv.DictReader(f):
            if row["life_expectancy"] == "":
                continue
            series[row[code_key]][int(row["year"])] = float(row["life_expectancy"])
            names[row[code_key]] = row.get("country") or row.get("region")
    return series, names

countries, cnames = load("life-expectancy.csv", "country_code")
regions, rnames = load("life-expectancy-regions.csv", "region_code")

def forecasts(s, origin, horizons):
    """Return {model: {h: value}} using only years <= origin."""
    years = sorted(y for y in s if y <= origin)
    if len(years) < 31 or years[-1] != origin:
        return None
    last = s[origin]
    out = {"persistence": {}, "drift20": {}, "drift_all": {},
           "trend20": {}, "ar1_change": {}}
    ch20 = [s[y] - s[y - 1] for y in years[-20:] if y - 1 in s]
    chall = [s[y] - s[y - 1] for y in years[1:] if y - 1 in s]
    d20 = sum(ch20) / len(ch20)
    dall = sum(chall) / len(chall)
    # OLS trend last 20 years
    xs = years[-20:]; ys = [s[y] for y in xs]
    mx = sum(xs) / len(xs); my = sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    intercept = my - slope * mx
    # AR(1) on changes, last 30 changes
    ch = [s[y] - s[y - 1] for y in years[-30:] if y - 1 in s]
    x, yv = ch[:-1], ch[1:]
    mx2 = sum(x) / len(x); my2 = sum(yv) / len(yv)
    denom = sum((v - mx2) ** 2 for v in x)
    phi = sum((a - mx2) * (b - my2) for a, b in zip(x, yv)) / denom if denom else 0.0
    phi = max(-0.9, min(0.9, phi))
    c = my2 - phi * mx2
    level, last_change = last, ch[-1]
    ar_path = {}
    for h in range(1, max(horizons) + 1):
        last_change = c + phi * last_change
        level += last_change
        ar_path[h] = level
    for h in horizons:
        out["persistence"][h] = last
        out["drift20"][h] = last + d20 * h
        out["drift_all"][h] = last + dall * h
        out["trend20"][h] = intercept + slope * (origin + h)
        out["ar1_change"][h] = ar_path[h]
    return out

ORIGINS = [1990, 1995, 2000, 2005, 2010, 2014, 2019]
HORIZONS = [1, 5, 10]
errors = defaultdict(lambda: defaultdict(list))  # model -> h -> errors
per_origin = {}
for origin in ORIGINS:
    oe = defaultdict(lambda: defaultdict(list))
    for code, s in countries.items():
        fc = forecasts(s, origin, HORIZONS)
        if fc is None:
            continue
        for h in HORIZONS:
            if origin + h not in s:
                continue
            for model, vals in fc.items():
                e = vals[h] - s[origin + h]
                errors[model][h].append(e)
                oe[model][h].append(e)
    per_origin[origin] = {
        m: {str(h): {"n": len(v[h]),
                     "mae": round(sum(abs(e) for e in v[h]) / len(v[h]), 4) if v[h] else None,
                     "bias": round(sum(v[h]) / len(v[h]), 4) if v[h] else None}
            for h in HORIZONS}
        for m, v in oe.items()}

panel = {}
for model, byh in errors.items():
    panel[model] = {}
    for h in HORIZONS:
        es = byh[h]
        panel[model][str(h)] = {
            "n": len(es),
            "mae": round(sum(abs(e) for e in es) / len(es), 4),
            "rmse": round(math.sqrt(sum(e * e for e in es) / len(es)), 4),
            "bias": round(sum(es) / len(es), 4),
        }

# Named series detail: world, Pakistan, United States
detail = {}
for code, s, names in [("WLD", regions.get("WLD", {}), rnames),
                       ("PAK", countries.get("PAK", {}), cnames),
                       ("USA", countries.get("USA", {}), cnames)]:
    yrs = sorted(s)
    detail[code] = {
        "name": names.get(code),
        "first": [yrs[0], s[yrs[0]]], "last": [yrs[-1], s[yrs[-1]]],
        "2019": s.get(2019), "2020": s.get(2020), "2021": s.get(2021),
        "2024": s.get(2024),
        "min_year_since_2015": min(((s[y], y) for y in yrs if y >= 2015))[1],
    }
    fc = forecasts(s, 2019, [1, 2, 3, 4, 5])
    if fc:
        detail[code]["origin2019_drift20_forecast"] = {
            str(2019 + h): round(fc["drift20"][h], 3) for h in fc["drift20"]}
        detail[code]["origin2019_actual"] = {
            str(y): s[y] for y in range(2020, 2025) if y in s}

results = {"origins": ORIGINS, "horizons": HORIZONS,
           "panel_all_origins": panel, "per_origin": per_origin,
           "detail": detail,
           "countries_in_file": len(countries)}
with open(os.path.join(HERE, "results.json"), "w") as f:
    json.dump(results, f, indent=1)
print(json.dumps(panel, indent=1))
print(json.dumps(detail, indent=1))
for origin in ORIGINS:
    print(origin, {m: per_origin[origin][m]["5"]["mae"] for m in per_origin[origin]})
