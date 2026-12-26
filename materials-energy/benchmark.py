"""Materials and energy first attack: battery degradation benchmark.

Real data: CALCE CS2 cells 35 to 38, via konkon3249/BatteryLifePrediction
on GitHub, fetched through the GitHub connector. Screening only.

Task: predict discharge capacity 100 cycles ahead from current cycle
features. Group split is leave-one-cell-out, so the test cell is never
seen in training. Baselines: persistence and training mean.
"""
import csv
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CELLS = ["CS2_35", "CS2_36", "CS2_37", "CS2_38"]
HORIZON = 100


def load(cell):
    rows = []
    with open(os.path.join(HERE, cell + ".csv")) as fh:
        for r in csv.DictReader(fh):
            try:
                rows.append([float(r[k]) for k in
                             ("cycle", "capacity", "resistance", "CCCT", "CVCT")])
            except (ValueError, TypeError):
                continue
    return np.array(rows)


def features(data):
    cycle, cap, res, ccct, cvct = data.T
    return np.column_stack([
        np.ones(len(data)), cycle / 1000.0, cap, res * 10.0,
        ccct / 1000.0, cvct / 1000.0, (cycle / 1000.0) ** 2, cap ** 2,
    ])


def ridge_fit(X, y, lam=1.0):
    A = X.T @ X + lam * np.eye(X.shape[1])
    A[0, 0] -= lam
    return np.linalg.solve(A, X.T @ y)


def metrics(y, p):
    err = p - y
    ss = 1.0 - float(err @ err) / float(((y - y.mean()) ** 2).sum())
    return {"mae_ah": float(np.abs(err).mean()),
            "rmse_ah": float(np.sqrt((err ** 2).mean())), "r2": ss,
            "n": int(len(y))}


def main():
    data = {c: load(c) for c in CELLS}
    summary = {}
    for c, d in data.items():
        cap0 = d[0, 1]
        # Sustained crossing: median of next 10 cycles below threshold.
        # Single-cycle dips in the raw data would otherwise trigger EOL
        # hundreds of cycles early (seen in CS2_37 and CS2_38).
        med = np.array([np.median(d[i:i + 10, 1]) for i in range(len(d))])
        below = np.where(med < 0.8 * cap0)[0]
        summary[c] = {
            "cycles": int(len(d)), "capacity_first_ah": float(cap0),
            "capacity_last_ah": float(d[-1, 1]),
            "eol80_cycle": int(d[below[0], 0]) if len(below) else None,
        }

    results = {}
    pooled = {"ridge": ([], []), "persistence": ([], []), "mean": ([], [])}
    for test in CELLS:
        Xtr, ytr = [], []
        for c in CELLS:
            if c == test:
                continue
            d = data[c]
            Xtr.append(features(d[:-HORIZON]))
            ytr.append(d[HORIZON:, 1])
        Xtr, ytr = np.vstack(Xtr), np.concatenate(ytr)
        d = data[test]
        Xte, yte = features(d[:-HORIZON]), d[HORIZON:, 1]
        w = ridge_fit(Xtr, ytr)
        preds = {"ridge": Xte @ w, "persistence": d[:-HORIZON, 1],
                 "mean": np.full(len(yte), ytr.mean())}
        results[test] = {k: metrics(yte, p) for k, p in preds.items()}
        for k, p in preds.items():
            pooled[k][0].append(yte)
            pooled[k][1].append(p)
    pooled = {k: metrics(np.concatenate(a), np.concatenate(b))
              for k, (a, b) in pooled.items()}

    # Early-life check: capacity slope over first 100 cycles vs EOL80.
    slopes, eols = [], []
    for c in CELLS:
        d = data[c]
        slopes.append(float(np.polyfit(d[:100, 0], d[:100, 1], 1)[0]))
        eols.append(summary[c]["eol80_cycle"])
    corr = float(np.corrcoef(slopes, eols)[0, 1])

    out = {"horizon_cycles": HORIZON, "cells": summary,
           "leave_one_cell_out": results, "pooled": pooled,
           "early_slope_per_cycle": dict(zip(CELLS, slopes)),
           "early_slope_vs_eol80_corr_n4": corr}
    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
