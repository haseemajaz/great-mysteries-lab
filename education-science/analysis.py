"""Education science first attack. Labelled synthetic spaced repetition.

Aggregate only. No human data. True model: power-law forgetting
R(t,S) = (1 + t/(9S))^-d with d=1, so R(S,S)=0.9 by construction.
Stability S in days, difficulty D in [1,10].
On successful review at retrievability R:
  S' = S * (1 + a*(11-D)/10 * (1-R))   a=2.5 true
On lapse: S' = max(0.3, S * b), b=0.35 true.
Tests: (1) exact noiseless recovery of d and scale, (2) model
comparison on noisy synthetic review logs, time split,
(3) scheduler simulation retention per review, with dropout hazard.
"""
import json
import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(20261227)
TRUE = dict(d=1.0, scale=9.0, a=2.5, b=0.35)

def R_power(t, S, d=1.0, scale=9.0):
    return (1.0 + t / (scale * S)) ** (-d)

# 1. Exact recovery, noiseless aggregate grid
S_grid = np.array([0.5, 1, 2, 5, 10, 30, 90.0])
t_grid = np.array([0.25, 0.5, 1, 2, 4, 7, 14, 30, 60, 120.0])
TT, SS = np.meshgrid(t_grid, S_grid)
y = R_power(TT, SS)
def sse(theta):
    d, scale = theta
    return float(np.sum((R_power(TT, SS, d, scale) - y) ** 2))
res = minimize(sse, x0=np.array([0.7, 5.0]), method="Nelder-Mead",
               options=dict(xatol=1e-12, fatol=1e-18, maxiter=5000))
exact = dict(d_hat=float(res.x[0]), scale_hat=float(res.x[1]),
             sse=float(res.fun), max_abs_err=float(np.max(np.abs(
                 R_power(TT, SS, res.x[0], res.x[1]) - y))))
# exponential fit to same noiseless power data, best possible
def sse_exp(theta):
    h = theta[0]
    return float(np.sum((2.0 ** (-TT / (h * SS)) - y) ** 2))
res_e = minimize(sse_exp, x0=np.array([5.0]), method="Nelder-Mead")
exact["exp_best_h_over_S"] = float(res_e.x[0])
exact["exp_sse"] = float(res_e.fun)
exact["exp_rmse"] = float(np.sqrt(res_e.fun / y.size))

# 2. Noisy synthetic review logs
N_ITEMS = 4000
D = rng.uniform(1, 10, N_ITEMS)
S = np.exp(rng.normal(np.log(3.0), 0.7, N_ITEMS)) * (11 - D) / 6.0
rows = []  # t, S_at_review, D, outcome, order
for rnd in range(14):
    # review interval: lognormal around stability, wide spread
    t = S * np.exp(rng.normal(0.0, 0.9, N_ITEMS))
    t = np.clip(t, 0.05, 365)
    p = R_power(t, S)
    ok = (rng.random(N_ITEMS) < p).astype(float)
    for i in range(N_ITEMS):
        rows.append((rnd, t[i], S[i], D[i], ok[i]))
    grow = 1 + TRUE["a"] * (11 - D) / 10.0 * (1 - p)
    S = np.where(ok > 0.5, S * grow, np.maximum(0.3, S * TRUE["b"]))
rows = np.array(rows)
train = rows[rows[:, 0] < 10]
test = rows[rows[:, 0] >= 10]

def metrics(p, yv):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return dict(logloss=float(-np.mean(yv * np.log(p) + (1 - yv) * np.log(1 - p))),
                rmse=float(np.sqrt(np.mean((p - yv) ** 2))),
                mean_pred=float(np.mean(p)), mean_outcome=float(np.mean(yv)))

def fit_power(data):
    t, s, yv = data[:, 1], data[:, 2], data[:, 4]
    def nll(th):
        d, scale = np.exp(th)
        p = np.clip(R_power(t, s, d, scale), 1e-9, 1 - 1e-9)
        return -np.sum(yv * np.log(p) + (1 - yv) * np.log(1 - p))
    r = minimize(nll, x0=np.log([0.8, 7.0]), method="Nelder-Mead")
    return np.exp(r.x)

def fit_exp(data):
    t, s, yv = data[:, 1], data[:, 2], data[:, 4]
    def nll(th):
        h = np.exp(th[0])
        p = np.clip(2.0 ** (-t / (h * s)), 1e-9, 1 - 1e-9)
        return -np.sum(yv * np.log(p) + (1 - yv) * np.log(1 - p))
    r = minimize(nll, x0=np.log([5.0]), method="Nelder-Mead")
    return float(np.exp(r.x[0]))

d_hat, scale_hat = fit_power(train)
h_hat = fit_exp(train)
models = {}
models["power_fitted"] = metrics(R_power(test[:, 1], test[:, 2], d_hat, scale_hat), test[:, 4])
models["power_true"] = metrics(R_power(test[:, 1], test[:, 2]), test[:, 4])
models["exp_fitted"] = metrics(2.0 ** (-test[:, 1] / (h_hat * test[:, 2])), test[:, 4])
models["constant_train_mean"] = metrics(np.full(len(test), train[:, 4].mean()), test[:, 4])
# difficulty-blind: replace S with median S, power true
models["power_median_S"] = metrics(R_power(test[:, 1], np.median(train[:, 2])), test[:, 4])

# 3. Scheduler simulation, 180 days, aggregate outcomes
def simulate(policy, seed, dropout_daily=0.0, n=3000, horizon=180):
    r = np.random.default_rng(seed)
    Dd = r.uniform(1, 10, n)
    Ss = np.exp(r.normal(np.log(3.0), 0.7, n)) * (11 - Dd) / 6.0
    due = np.zeros(n)  # next review day
    alive = np.ones(n, bool)
    reviews = 0
    for day in range(horizon):
        if dropout_daily > 0:
            alive &= r.random(n) > dropout_daily
        idx = np.where(alive & (due <= day))[0]
        if len(idx) == 0:
            continue
        elapsed = np.maximum(day - (due[idx] - interval_for(policy, Ss[idx])), 0.05) \
            if day > 0 else np.full(len(idx), 0.05)
        # elapsed since last review tracked via last array instead
        elapsed = np.maximum(day - last[idx], 0.05)
        p = R_power(elapsed, Ss[idx])
        ok = r.random(len(idx)) < p
        grow = 1 + TRUE["a"] * (11 - Dd[idx]) / 10.0 * (1 - p)
        Ss[idx] = np.where(ok, Ss[idx] * grow, np.maximum(0.3, Ss[idx] * TRUE["b"]))
        reviews += len(idx)
        last[idx] = day
        due[idx] = day + interval_for(policy, Ss[idx])
    # final retention at horizon for alive, and for all if no dropout
    elapsed = np.maximum(horizon - last, 0.05)
    ret_all = float(np.mean(R_power(elapsed, Ss)))
    ret_alive = float(np.mean(R_power(elapsed[alive], Ss[alive]))) if alive.any() else None
    return dict(reviews_per_item=reviews / n, final_retention_all=ret_all,
                final_retention_alive=ret_alive, alive_frac=float(np.mean(alive)),
                median_final_S=float(np.median(Ss)))

def interval_for(policy, S):
    if policy.startswith("fixed"):
        return np.full_like(S, float(policy[5:]))
    # threshold R*: solve (1+t/(9S))^-1 = R*  => t = 9S(1/R* - 1)
    rstar = float(policy[1:])
    return 9.0 * S * (1.0 / rstar - 1.0)

sched = {}
for pol in ["fixed1", "fixed3", "fixed7", "fixed14", "R0.95", "R0.9", "R0.85", "R0.8", "R0.7"]:
    last = np.full(3000, -1.0)
    sched[pol] = simulate(pol, seed=7)
sched_dropout = {}
for pol in ["fixed3", "fixed7", "R0.9", "R0.8", "R0.7"]:
    last = np.full(3000, -1.0)
    sched_dropout[pol] = simulate(pol, seed=7, dropout_daily=0.005)

# 2b. Tail discrimination: wide interval spread, fresh seed
r2 = np.random.default_rng(99)
S2 = np.exp(r2.normal(np.log(5), 0.8, 200000))
t2 = S2 * np.exp(r2.normal(0.5, 1.2, 200000))
p2 = R_power(t2, S2)
y2 = (r2.random(len(S2)) < p2).astype(float)
tail = {}
for name, m in [("all", np.ones(len(S2), bool)), ("t_over_S_gt_3", t2 / S2 > 3),
                ("t_over_S_gt_10", t2 / S2 > 10), ("t_over_S_lt_1", t2 / S2 < 1)]:
    tail[name] = dict(n=int(m.sum()),
                      power_logloss=metrics(p2[m], y2[m])["logloss"],
                      exp_logloss=metrics(2.0 ** (-t2[m] / (h_hat * S2[m])), y2[m])["logloss"],
                      mean_outcome=float(np.mean(y2[m])))

out = dict(true=TRUE, exact_recovery=exact, tail_discrimination=tail,
           fitted=dict(d=float(d_hat), scale=float(scale_hat), exp_h=float(h_hat),
                       n_train=len(train), n_test=len(test)),
           models=models, scheduler=sched, scheduler_dropout_0p005=sched_dropout)
print(json.dumps(out, indent=1))
with open("results.json", "w") as f:
    json.dump(out, f, indent=1)
