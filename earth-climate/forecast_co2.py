"""Earth and climate lane, first attack.

Author and director: Muhammad Haseem Ajaz.
AI assistance declared: Muse (Meta AI), code and computation.

Real data: NOAA Mauna Loa monthly CO2 via datasets/co2-ppm on GitHub.
Rolling origin forecast test, horizons 1 and 12 months, origins from
2016-01. Models refit on expanding window at each origin.
"""
import csv
import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).parent


def load():
    rows = []
    with open(HERE / "co2_mm_mlo.csv") as f:
        for r in csv.DictReader(f):
            avg = float(r["Average"])
            if avg <= 0:
                continue
            y, m = r["Date"].split("-")
            rows.append((int(y), int(m), float(r["Decimal Date"]), avg))
    return rows


def features(t, kind):
    cols = [np.ones_like(t), t - 2000.0]
    if kind in ("quad_seasonal",):
        cols.append((t - 2000.0) ** 2)
    if kind in ("linear_seasonal", "quad_seasonal"):
        for k in (1, 2):
            cols.append(np.sin(2 * math.pi * k * t))
            cols.append(np.cos(2 * math.pi * k * t))
    return np.column_stack(cols)


def fit_predict(t_train, y_train, t_test, kind):
    X = features(t_train, kind)
    coef, *_ = np.linalg.lstsq(X, y_train, rcond=None)
    return features(np.array([t_test]), kind) @ coef


def main():
    rows = load()
    t = np.array([r[2] for r in rows])
    y = np.array([r[3] for r in rows])
    dates = [(r[0], r[1]) for r in rows]

    # Decade trend on deseasonalised annual means
    annual = {}
    for yr, mo, tt, val in rows:
        annual.setdefault(yr, []).append(val)
    annual = {yr: float(np.mean(v)) for yr, v in annual.items() if len(v) == 12}
    yrs = np.array(sorted(annual), dtype=float)
    vals = np.array([annual[int(v)] for v in yrs])
    decade_trends = {}
    for start in range(1960, 2020, 10):
        m = (yrs >= start) & (yrs < start + 10)
        slope = np.polyfit(yrs[m], vals[m], 1)[0]
        decade_trends[f"{start}s"] = round(float(slope), 4)
    m = yrs >= 2016
    decade_trends["2016_to_latest_full_year"] = round(
        float(np.polyfit(yrs[m], vals[m], 1)[0]), 4)

    results = {
        "data": {
            "source": "NOAA Global Monitoring Laboratory Mauna Loa monthly CO2, via github.com/datasets/co2-ppm data/co2-mm-mlo.csv",
            "rows": len(rows),
            "first": f"{dates[0][0]}-{dates[0][1]:02d}",
            "last": f"{dates[-1][0]}-{dates[-1][1]:02d}",
            "first_ppm": float(y[0]),
            "last_ppm": float(y[-1]),
            "annual_mean_1959": annual.get(1959),
            "annual_mean_latest_full_year": annual[int(yrs[-1])],
            "latest_full_year": int(yrs[-1]),
        },
        "decade_trends_ppm_per_year": decade_trends,
        "forecast_test": {},
    }

    start_idx = next(i for i, d in enumerate(dates) if d >= (2016, 1))
    for horizon in (1, 12):
        errors = {k: [] for k in
                  ("seasonal_persistence", "persistence_plus_growth",
                   "linear_only", "linear_seasonal", "quad_seasonal")}
        for i in range(start_idx, len(rows) - horizon):
            target = i + horizon
            t_tr, y_tr = t[:i + 1], y[:i + 1]
            growth = float(np.mean(np.diff(y_tr[-121:]))) * 12  # ppm per year, last 10y
            errors["seasonal_persistence"].append(y[target - 12] - y[target])
            # Base value is 12 months before target at any horizon,
            # so add one full year of growth.
            errors["persistence_plus_growth"].append(
                y[target - 12] + growth - y[target])
            for kind in ("linear_only", "linear_seasonal", "quad_seasonal"):
                pred = fit_predict(t_tr, y_tr, t[target], kind)[0]
                errors[kind].append(pred - y[target])
        results["forecast_test"][f"horizon_{horizon}_months"] = {
            "origins": len(errors["quad_seasonal"]),
            "models": {
                k: {
                    "mae_ppm": round(float(np.mean(np.abs(v))), 4),
                    "rmse_ppm": round(float(np.sqrt(np.mean(np.square(v)))), 4),
                    "bias_ppm": round(float(np.mean(v)), 4),
                } for k, v in errors.items()
            },
        }

    (HERE / "results.json").write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
