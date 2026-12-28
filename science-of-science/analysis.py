"""Science of science lane 7: preregistered extension of Nobel age-at-award.

Criteria in PREREGISTRATION.md (SHA256 recorded in results.json) were
written and hashed before this code was run. Data reused unchanged from
../history-philosophy-science/nobel.csv. Age is prize year minus birth
year. Discovery year is absent, so no true lag is tested. Pure stdlib.
"""
import csv, json, statistics, hashlib, os
from collections import Counter
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "..", "history-philosophy-science", "nobel.csv")
rows = list(csv.DictReader(open(CSV, encoding="utf-8")))

def age(r):
    try:
        return int(r["year"]) - int(r["birth_date"][:4])
    except Exception:
        return None

sci = [r for r in rows if r["laureate_type"] == "Individual"
       and r["category"] in ("Physics", "Chemistry", "Medicine")
       and age(r) is not None]
ERAS = {"early_1901_1949": (1901, 1949), "mid_1950_1979": (1950, 1979),
        "late_1980_2016": (1980, 2016)}
def era(rs, lo, hi):
    return [r for r in rs if lo <= int(r["year"]) <= hi]
def shared(r):
    return r["prize_share"] != "1/1"

def summ(rs):
    a = sorted(age(r) for r in rs); n = len(a)
    q = statistics.quantiles(a, n=4, method="inclusive")
    return {"n": n, "mean_age": round(statistics.mean(a), 2),
            "median_age": statistics.median(a),
            "sd_age": round(statistics.stdev(a), 2),
            "q1": q[0], "q3": q[2], "iqr": round(q[2] - q[0], 2),
            "share_lt_40": round(sum(x < 40 for x in a) / n, 4),
            "share_ge_60": round(sum(x >= 60 for x in a) / n, 4),
            "share_ge_70": round(sum(x >= 70 for x in a) / n, 4),
            "share_shared": round(sum(shared(r) for r in rs) / n, 4),
            "share_female": round(sum(r["sex"] == "Female" for r in rs) / n, 4)}

def invert(m):
    n = len(m); a = [row[:] + [1.0 if i == j else 0.0 for j in range(n)]
                      for i, row in enumerate(m)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(a[i][c])); a[c], a[p] = a[p], a[c]
        d = a[c][c]; a[c] = [x / d for x in a[c]]
        for i in range(n):
            if i != c and a[i][c]:
                f = a[i][c]; a[i] = [x - f * y for x, y in zip(a[i], a[c])]
    return [row[n:] for row in a]

def ols(X, y):
    """Return coefficients, standard errors, n, residual sd."""
    k = len(X[0]); n = len(y)
    xtx = [[sum(X[i][a] * X[i][b] for i in range(n)) for b in range(k)]
           for a in range(k)]
    xty = [sum(X[i][a] * y[i] for i in range(n)) for a in range(k)]
    inv = invert(xtx)
    beta = [sum(inv[a][b] * xty[b] for b in range(k)) for a in range(k)]
    resid = [y[i] - sum(X[i][a] * beta[a] for a in range(k)) for i in range(n)]
    s2 = sum(e * e for e in resid) / (n - k)
    se = [(s2 * inv[a][a]) ** 0.5 for a in range(k)]
    return beta, se, n, s2 ** 0.5

def slope(rs):
    b, se, n, _ = ols([[1.0, (int(r["year"]) - 1950) / 10] for r in rs],
                      [age(r) for r in rs])
    return {"slope_years_per_decade": round(b[1], 3),
            "se_per_decade": round(se[1], 3), "n": n}

out = {"preregistration_sha256": hashlib.sha256(
           open(os.path.join(HERE, "PREREGISTRATION.md"), "rb").read()).hexdigest(),
       "csv_sha256": hashlib.sha256(open(CSV, "rb").read()).hexdigest(),
       "science_n": len(sci), "eras": {}, "era_by_category": {},
       "era_slopes": {}}
for name, (lo, hi) in ERAS.items():
    rs = era(sci, lo, hi)
    out["eras"][name] = summ(rs)
    out["era_slopes"][name] = slope(rs)
    out["era_by_category"][name] = {
        c: summ([r for r in rs if r["category"] == c])
        for c in ("Physics", "Chemistry", "Medicine")}

# P1 sharing penalty, adjusted
X = [[1.0, (int(r["year"]) - 1950) / 10, 1.0 if shared(r) else 0.0,
      1.0 if r["category"] == "Chemistry" else 0.0,
      1.0 if r["category"] == "Medicine" else 0.0] for r in sci]
b, se, n, rsd = ols(X, [age(r) for r in sci])
names = ["intercept_at_1950_physics_solo", "per_decade", "shared",
         "chemistry_vs_physics", "medicine_vs_physics"]
p1 = {nm: {"coef": round(b[i], 3), "se": round(se[i], 3),
           "ci95": [round(b[i] - 1.96 * se[i], 3),
                    round(b[i] + 1.96 * se[i], 3)]}
      for i, nm in enumerate(names)}
p1.update({"n": n, "residual_sd": round(rsd, 2),
           "solo_mean_age_raw": round(statistics.mean(
               [age(r) for r in sci if not shared(r)]), 2),
           "shared_mean_age_raw": round(statistics.mean(
               [age(r) for r in sci if shared(r)]), 2),
           "n_solo": sum(not shared(r) for r in sci),
           "n_shared": sum(shared(r) for r in sci)})
c, lo95 = b[2], b[2] - 1.96 * se[2]
p1["verdict"] = ("supported" if c >= 1.0 and lo95 > 0
                 else "falsified" if c <= 0 else "inconclusive")
out["P1_sharing_penalty"] = p1

# P2 acceleration, late slope minus mid slope
mid = out["era_slopes"]["mid_1950_1979"]["slope_years_per_decade"]
late = out["era_slopes"]["late_1980_2016"]["slope_years_per_decade"]
diff = round(late - mid, 3)
out["P2_acceleration"] = {
    "mid_slope": mid, "late_slope": late, "late_minus_mid": diff,
    "verdict": ("supported" if diff >= 0.5
                else "falsified" if diff <= 0 else "inconclusive")}

# P3 right tail, share aged 70 or more
e70 = out["eras"]["early_1901_1949"]["share_ge_70"]
l70 = out["eras"]["late_1980_2016"]["share_ge_70"]
out["P3_right_tail"] = {
    "early_share_ge_70": e70, "mid_share_ge_70":
        out["eras"]["mid_1950_1979"]["share_ge_70"],
    "late_share_ge_70": l70,
    "late_over_early_ratio": round(l70 / e70, 2) if e70 else None,
    "late_minus_early_pp": round(100 * (l70 - e70), 1),
    "verdict": ("supported" if e70 and l70 >= 3 * e70 and l70 - e70 >= 0.10
                else "falsified" if l70 <= e70 else "inconclusive")}

# P4 category convergence, range of category means
def cat_range(name):
    ms = [out["era_by_category"][name][c]["mean_age"]
          for c in ("Physics", "Chemistry", "Medicine")]
    return round(max(ms) - min(ms), 2)
er, lr = cat_range("early_1901_1949"), cat_range("late_1980_2016")
out["P4_category_convergence"] = {
    "early_range_years": er,
    "mid_range_years": cat_range("mid_1950_1979"),
    "late_range_years": lr, "early_minus_late": round(er - lr, 2),
    "verdict": ("supported" if er - lr >= 2.0
                else "falsified" if lr >= er else "inconclusive")}

# Sensitivity: exact age at 10 Dec of prize year vs year difference
diffs = []
for r in sci:
    try:
        bd = date.fromisoformat(r["birth_date"])
    except Exception:
        continue
    exact = int(r["year"]) - bd.year - ((12, 10) < (bd.month, bd.day))
    diffs.append(exact - age(r))
out["age_sensitivity_exact_at_10_dec"] = {
    "n": len(diffs), "mean_exact_minus_year_diff": round(
        statistics.mean(diffs), 3),
    "share_one_year_younger": round(sum(d == -1 for d in diffs) / len(diffs), 4)}

ids = Counter(r["laureate_id"] for r in sci)
out["repeat_science_laureates"] = {
    "ids_with_2_or_more_science_prizes": sum(v >= 2 for v in ids.values()),
    "extra_rows_from_repeats": sum(v - 1 for v in ids.values() if v >= 2)}

json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
