"""Brunel diffusion-approximation mean field for g=5, eta=2.

Author/director: Muhammad Haseem Ajaz. AI assistance declared: Muse (Meta AI).
Self-consistent rate and ISI CV from Brunel (2000) Siegert-type formulas,
evaluated by fixed-grid quadrature. No simulation data used.
"""
import json
import math

import numpy as np
from scipy.special import erf

TAU = 0.020          # s
T_REF = 0.002        # s
J = 0.1              # mV
CE = 1000
GAMMA = 0.25
G = 5.0
ETA = 2.0
THETA = 20.0
V_RESET = 10.0
NU_THR = THETA / (J * CE * TAU)       # Hz
NU_EXT = ETA * NU_THR                 # Hz per external synapse


def stats(nu):
    mu = TAU * J * CE * (NU_EXT + (1 - GAMMA * G) * nu)
    var = TAU * J**2 * CE * (NU_EXT + (1 + GAMMA * G**2) * nu) / 2
    sigma = math.sqrt(var)
    yr, yt = (V_RESET - mu) / sigma, (THETA - mu) / sigma
    x = np.linspace(yr, yt, 20001)
    f = np.exp(x**2) * (1 + erf(x))
    integral = np.trapz(f, x)
    rate = 1.0 / (T_REF + TAU * math.sqrt(math.pi) * integral)
    # Inner integral for CV, on a grid extending far below yr.
    y = np.linspace(yr - 8, yt, 40001)
    inner_vals = np.exp(y**2) * (1 + erf(y)) ** 2
    inner_cum = np.concatenate(
        [[0.0], np.cumsum(0.5 * (inner_vals[1:] + inner_vals[:-1]) * np.diff(y))]
    )
    inner_at_x = np.interp(x, y, inner_cum)
    i2 = np.trapz(np.exp(x**2) * inner_at_x, x)
    cv = math.sqrt(2 * math.pi * (rate * TAU) ** 2 * i2)
    return mu, sigma, yr, yt, rate, cv


rows = []
for nu in [1, 5, 10, 20, 30, 35, 37.6, 40, 50, 80]:
    mu, sigma, yr, yt, rate, cv = stats(nu)
    rows.append(dict(nu_in=nu, mu=mu, sigma=sigma, y_reset=yr, y_theta=yt,
                     rate_out=rate, cv=cv))
    print(rows[-1])

# Fixed point by bisection on rate(nu) - nu.
lo, hi = 0.1, 200.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if stats(mid)[4] > mid:
        lo = mid
    else:
        hi = mid
nu_star = 0.5 * (lo + hi)
mu, sigma, yr, yt, rate, cv = stats(nu_star)
result = dict(nu_thr_hz=NU_THR, nu_ext_hz=NU_EXT, fixed_point_rate_hz=rate,
              mu_mv=mu, sigma_mv=sigma, y_reset=yr, y_theta=yt, cv=cv,
              scan=rows)
print(json.dumps({k: v for k, v in result.items() if k != "scan"}, indent=2))
with open("meanfield_round2.json", "w") as fh:
    json.dump(result, fh, indent=2)
