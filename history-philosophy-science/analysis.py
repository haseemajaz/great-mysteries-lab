"""Scientometrics first attack: Nobel recognition lag proxy + reproducibility table.

Data: nobel.csv fetched 27 Dec 2026 via GitHub connector
(Suraj-Patro/Nobel_Prize_Winners_Visual_History, datasets/nobel.csv,
blob 2661d7e73abd94ce0e1d8edcfea0789d12d7dae5), itself sourced from
the Nobel Foundation API. Coverage 1901 to 2016 in this snapshot.
Discovery year is NOT in the dataset, so true discovery-to-prize lag
cannot be computed here. Age at award is used as a recognition-lag
proxy and compared with published lag estimates. No claim beyond that.
"""
import csv, json, statistics, hashlib, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "nobel.csv"), encoding="utf-8")))
sha = hashlib.sha256(open(os.path.join(HERE, "nobel.csv"), "rb").read()).hexdigest()

def age(r):
    try:
        by = int(r["birth_date"][:4]); return int(r["year"]) - by
    except Exception:
        return None

ind = [r for r in rows if r["laureate_type"] == "Individual" and age(r) is not None]
sci = [r for r in ind if r["category"] in ("Physics", "Chemistry", "Medicine")]

def summ(rs):
    a = [age(r) for r in rs]
    return {"n": len(a), "mean_age": round(statistics.mean(a), 2),
            "median_age": statistics.median(a),
            "share_age_ge_60": round(sum(x >= 60 for x in a) / len(a), 4),
            "share_age_lt_40": round(sum(x < 40 for x in a) / len(a), 4)}

def ols(xs, ys):
    n = len(xs); mx = statistics.mean(xs); my = statistics.mean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    slope = sxy / sxx
    resid = [y - (my + slope * (x - mx)) for x, y in zip(xs, ys)]
    se = (sum(e * e for e in resid) / (n - 2) / sxx) ** 0.5
    return {"slope_years_per_decade": round(slope * 10, 3),
            "se_per_decade": round(se * 10, 3), "n": n}

out = {"source_blob": "2661d7e73abd94ce0e1d8edcfea0789d12d7dae5",
       "csv_sha256": sha, "rows_total": len(rows),
       "year_min": min(int(r["year"]) for r in rows),
       "year_max": max(int(r["year"]) for r in rows),
       "individuals_with_age": len(ind), "science_individuals": len(sci),
       "all": summ(ind), "science": summ(sci), "by_category": {}, "by_decade_science": {}}

for cat in sorted(set(r["category"] for r in ind)):
    rs = [r for r in ind if r["category"] == cat]
    out["by_category"][cat] = summ(rs)
    out["by_category"][cat]["trend"] = ols([int(r["year"]) for r in rs], [age(r) for r in rs])

for dec in range(1900, 2020, 10):
    rs = [r for r in sci if dec <= int(r["year"]) < dec + 10]
    if rs: out["by_decade_science"][str(dec)] = summ(rs)

out["science_trend"] = ols([int(r["year"]) for r in sci], [age(r) for r in sci])
out["science_early_1901_1949"] = summ([r for r in sci if int(r["year"]) < 1950])
out["science_late_1980_2016"] = summ([r for r in sci if int(r["year"]) >= 1980])

# Sharing: prize_share like 1/2, 1/3. Fraction of science laureates sharing.
def shares(rs):
    return round(sum(r["prize_share"] != "1/1" for r in rs) / len(rs), 4)
out["science_shared_early"] = shares([r for r in sci if int(r["year"]) < 1950])
out["science_shared_late"] = shares([r for r in sci if int(r["year"]) >= 1980])

# Women share by era, all categories
for label, rs in [("women_1901_1949", [r for r in ind if int(r["year"]) < 1950]),
                  ("women_1980_2016", [r for r in ind if int(r["year"]) >= 1980])]:
    out[label] = {"n": len(rs), "share_female": round(
        sum(r["sex"] == "Female" for r in rs) / len(rs), 4)}

# Youngest and oldest science laureates (checkable anchors)
srt = sorted(sci, key=age)
out["youngest_science"] = {k: srt[0][k] for k in ("full_name", "year", "category")}
out["youngest_science"]["age"] = age(srt[0])
out["oldest_science"] = {k: srt[-1][k] for k in ("full_name", "year", "category")}
out["oldest_science"]["age"] = age(srt[-1])

json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
