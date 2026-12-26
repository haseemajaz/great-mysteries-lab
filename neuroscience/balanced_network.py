"""Brunel (2000) balanced LIF network reproduction.
Author/director: Muhammad Haseem Ajaz. AI assistance declared: Muse (Meta AI).
No human data. Synthetic simulation only."""
import json, math
import numpy as np
from scipy.special import erfcx

rng_global = np.random.default_rng(20261226)
NE, NI = 2000, 500
N = NE + NI
CE, CI = 200, 50          # in-degrees (10 percent)
J = 0.2                   # mV, scaled so CE*J matches Brunel CE=1000,J=0.1 within factor
TAU = 20.0                # ms
THETA, VRESET = 20.0, 10.0
TAU_RP = 2.0
DELAY = 1.5
DT = 0.5
T = 2000.0
BURN = 500.0
NU_THR = THETA / (J * CE * TAU / 1000.0)  # Hz per external synapse

def build_W(g, rng):
    W = np.zeros((N, N), dtype=np.float32)
    for i in range(N):
        e = rng.choice(NE, CE, replace=False)
        W[i, e] += J
        ii = NE + rng.choice(NI, CI, replace=False)
        W[i, ii] -= g * J
    return W

def simulate(g, eta, seed):
    rng = np.random.default_rng(seed)
    W = build_W(g, rng)
    steps = int(T / DT)
    delay_steps = int(round(DELAY / DT))
    buf = [np.zeros(N, dtype=np.float32) for _ in range(delay_steps + 1)]
    V = rng.uniform(VRESET, THETA, N).astype(np.float64)
    refr = np.zeros(N)
    decay = math.exp(-DT / TAU)
    ext_rate = CE * eta * NU_THR / 1000.0  # spikes per ms per neuron
    spike_times = [[] for _ in range(N)]
    pop_counts = []  # per step E spikes
    for s in range(steps):
        t = s * DT
        inp = buf[s % len(buf)].copy()
        buf[s % len(buf)][:] = 0
        ext = rng.poisson(ext_rate * DT, N) * J
        active = refr <= 0
        V[active] = V[active] * decay + inp[active] + ext[active]
        refr -= DT
        fired = (V >= THETA) & active
        if fired.any():
            V[fired] = VRESET
            refr[fired] = TAU_RP
            buf[(s + delay_steps) % len(buf)] += W[:, fired].sum(axis=1)
            if t >= BURN:
                for i in np.nonzero(fired)[0]:
                    spike_times[i].append(t)
        if t >= BURN:
            pop_counts.append(int(fired[:NE].sum()))
    dur = (T - BURN) / 1000.0
    rates = np.array([len(x) / dur for x in spike_times])
    cvs = []
    for x in spike_times[:NE]:
        if len(x) > 5:
            isi = np.diff(x)
            cvs.append(isi.std() / isi.mean())
    # population synchrony: 2 ms bins, Fano factor vs Poisson expectation
    pc = np.array(pop_counts, dtype=float).reshape(-1, 4).sum(axis=1)  # 2ms bins
    fano = pc.var() / pc.mean() if pc.mean() > 0 else float('nan')
    # pairwise correlation, 100 E neurons, 10 ms bins
    bins = int((T - BURN) / 10)
    counts = np.zeros((100, bins))
    for i in range(100):
        for t in spike_times[i]:
            counts[i, min(bins - 1, int((t - BURN) / 10))] += 1
    cc = np.corrcoef(counts)
    iu = np.triu_indices(100, 1)
    pair = float(np.nanmean(cc[iu]))
    return dict(g=g, eta=eta, rate_E=float(rates[:NE].mean()), rate_I=float(rates[NE:].mean()),
                cv_E=float(np.mean(cvs)), cv_E_median=float(np.median(cvs)),
                pop_fano_2ms=float(fano), pair_corr_10ms=pair,
                frac_silent_E=float((rates[:NE] == 0).mean()))

def siegert_rate(mu, sigma):
    """LIF rate Hz, diffusion approx, Brunel 2000 eq. mu,sigma in mV units (mean, sd of V)."""
    if sigma <= 0:
        return 0.0
    def F(x):
        # integral_0^x exp(u^2)(1+erf u) du via erfcx trick numeric quad simple
        us = np.linspace(0, x, 400)
        return np.trapz(np.exp(us**2) * (1 + np.vectorize(math.erf)(us)), us) if x > 0 else \
            -np.trapz(np.exp(us**2) * (1 + np.vectorize(math.erf)(us)), us)
    a = (VRESET - mu) / sigma
    b = (THETA - mu) / sigma
    val = F(b) - F(a)
    if val <= 0:
        return 0.0
    return 1000.0 / (TAU_RP + TAU * math.sqrt(math.pi) * val)

def mean_field(g, eta):
    """Self-consistent diffusion approx, same mu/sigma form for E and I (same inputs)."""
    nu = 10.0
    for _ in range(60):
        # mean membrane (relative): tau * [CE J (nu+nu_ext) - CI g J nu]/1000 ... in mV
        nu_ext = eta * NU_THR
        mu = TAU / 1000.0 * (CE * J * (nu + nu_ext) - CI * g * J * nu)
        var = TAU / 2000.0 * (CE * J**2 * (nu + nu_ext) + CI * (g * J)**2 * nu)
        sigma = math.sqrt(max(var, 1e-9))
        new = siegert_rate(mu, sigma)
        if abs(new - nu) < 1e-4:
            nu = new; break
        nu = 0.5 * nu + 0.5 * new
    return dict(g=g, eta=eta, mf_rate_Hz=float(nu), mf_mu_mV=float(mu), mf_sigma_mV=float(sigma))

if __name__ == "__main__":
    regimes = [(3, 2, "synchronous regular"), (5, 2, "asynchronous irregular"),
               (6, 4, "synchronous irregular fast"), (4.5, 0.9, "synchronous irregular slow")]
    out = []
    for g, eta, name in regimes:
        r = simulate(g, eta, seed=1000 + int(g * 10))
        r["regime"] = name
        r.update({k: v for k, v in mean_field(g, eta).items() if k not in ("g", "eta")})
        print(r, flush=True)
        out.append(r)
    json.dump(out, open("results.json", "w"), indent=2)
