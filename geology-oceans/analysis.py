"""Geology and oceans lane, first attack.

Gutenberg-Richter fit and honest forecast baselines on real public
earthquake counts. No prediction claim. AI assistance declared in
REPORT.md.
"""
import csv
import json
import math
import statistics as st
from collections import Counter

ROWS = []
with open("earthquakes-per-year.csv") as f:
    for r in csv.DictReader(f):
        if r["complete_year"] == "true":
            ROWS.append({
                "year": int(r["year"]),
                "m6": int(r["magnitude_6_plus"]),
                "m7": int(r["magnitude_7_plus"]),
                "m8": int(r["magnitude_8_plus"]),
            })


def era(y0, y1):
    sel = [r for r in ROWS if y0 <= r["year"] <= y1]
    out = {"years": [y0, y1], "n_years": len(sel)}
    for k in ("m6", "m7", "m8"):
        vals = [r[k] for r in sel]
        out[k + "_mean"] = sum(vals) / len(vals)
        out[k + "_total"] = sum(vals)
    # b from count ratios, log10(N>=M) = a - b M
    out["b_6_to_7"] = math.log10(out["m6_total"] / out["m7_total"])
    out["b_7_to_8"] = math.log10(out["m7_total"] / out["m8_total"])
    out["b_6_to_8"] = math.log10(out["m6_total"] / out["m8_total"]) / 2
    return out


def poisson_logpmf(k, lam):
    return k * math.log(lam) - lam - math.lgamma(k + 1)


def forecast_eval(key, first_year, train_start):
    """One year ahead, expanding training, no future data."""
    methods = ["expanding_mean", "last10_mean", "persistence"]
    agg = {m: {"ae": [], "logscore": []} for m in methods}
    cover = []
    for r in ROWS:
        y = r["year"]
        if y < first_year:
            continue
        train = [x[key] for x in ROWS if train_start <= x["year"] < y]
        if len(train) < 20:
            continue
        lam = {
            "expanding_mean": sum(train) / len(train),
            "last10_mean": sum(train[-10:]) / 10,
            "persistence": max(train[-1], 0.5),
        }
        for m in methods:
            agg[m]["ae"].append(abs(r[key] - lam[m]))
            agg[m]["logscore"].append(poisson_logpmf(r[key], lam[m]))
        # 90 percent Poisson interval under expanding mean, normal approx
        mu = lam["expanding_mean"]
        lo, hi = mu - 1.645 * math.sqrt(mu), mu + 1.645 * math.sqrt(mu)
        cover.append(1 if lo <= r[key] <= hi else 0)
    out = {"key": key, "first_forecast_year": first_year,
           "train_start": train_start, "n_forecasts": len(cover),
           "interval90_coverage_expanding": sum(cover) / len(cover)}
    for m in methods:
        out[m] = {"mae": sum(agg[m]["ae"]) / len(agg[m]["ae"]),
                  "mean_logscore": sum(agg[m]["logscore"]) / len(agg[m]["logscore"])}
    return out


def trend(key, y0, y1):
    sel = [r for r in ROWS if y0 <= r["year"] <= y1]
    xs = [r["year"] for r in sel]
    ys = [r[key] for r in sel]
    mx, my = st.mean(xs), st.mean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    slope = sxy / sxx
    resid = [y - (my + slope * (x - mx)) for x, y in zip(xs, ys)]
    s2 = sum(e * e for e in resid) / (len(xs) - 2)
    se = math.sqrt(s2 / sxx)
    return {"key": key, "years": [y0, y1], "mean": my,
            "var_over_mean": st.variance(ys) / my,
            "slope_per_decade": slope * 10, "slope_se_per_decade": se * 10,
            "t": slope / se}


def event_segment():
    mags, years = [], []
    with open("usgs_significant_1965_1968_segment.csv") as f:
        for r in csv.DictReader(f):
            if r.get("Type") != "Earthquake":
                continue
            try:
                mags.append(float(r["Magnitude"]))
                years.append(int(r["Date"].split("/")[-1]))
            except (ValueError, KeyError):
                pass
    mc = 5.5
    sel = [m for m in mags if m >= mc]
    # Aki maximum likelihood b, 0.1 binning correction
    b = math.log10(math.e) / (st.mean(sel) - (mc - 0.05))
    return {"n_events": len(mags), "years": [min(years), max(years)],
            "mc": mc, "n_above_mc": len(sel), "mean_mag": st.mean(sel),
            "b_aki_mle": b, "b_se_approx": b / math.sqrt(len(sel)),
            "max_mag": max(mags),
            "counts_by_rounded_mag": dict(sorted(Counter(
                round(m) for m in mags).items()))}


def main():
    res = {
        "source": "datasets/earthquakes data/earthquakes-per-year.csv, "
                  "USGS ANSS ComCat M6+ since 1900, public domain, "
                  "blob b0982eeba42bd67fe40140d1f23c5baa1e347908",
        "complete_years": [ROWS[0]["year"], ROWS[-1]["year"]],
        "eras": [era(1900, 1949), era(1950, 1999), era(1973, 2025),
                 era(2000, 2025)],
        "trends": [trend("m7", 1900, 2025), trend("m7", 1973, 2025),
                   trend("m6", 1973, 2025)],
        "forecasts": [forecast_eval("m7", 1970, 1900),
                      forecast_eval("m7", 2000, 1973),
                      forecast_eval("m8", 1970, 1900)],
        "event_segment": event_segment(),
    }
    with open("results.json", "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
