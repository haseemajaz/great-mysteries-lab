#!/usr/bin/env python3
"""Deterministic dent for Riemann hypothesis lane. AI help declared.
Uses mpmath Hardy Z (siegelz), sign scan plus bisection, prime sieve,
logarithmic integral, and explicit formula partial sum for psi(x).
No claim of proof. Finite check only.
"""
import json, math
from mpmath import mp, mpf, siegelz, siegeltheta, zeta, li, log, pi, sqrt

mp.dps = 15

def hardy_z_rs(t):
    """Riemann-Siegel main sum plus first remainder term, float.
    Accurate enough to bracket zeros to T=200; brackets then refined
    with mpmath siegelz for T<=100."""
    theta = float(siegeltheta(t))
    N = int(math.sqrt(t/(2*math.pi)))
    total = 0.0
    for n in range(1, N+1):
        total += math.cos(theta - t*math.log(n)) / math.sqrt(n)
    total *= 2
    # first remainder term
    p = math.sqrt(t/(2*math.pi)) - N
    # C0(p) = cos(2pi(p^2-p-1/16)) / cos(2pi p)
    denom = math.cos(2*math.pi*p)
    if abs(denom) > 1e-6:
        c0 = math.cos(2*math.pi*(p*p - p - 1/16)) / denom
        total += ((-1)**(N-1)) * (t/(2*math.pi))**(-0.25) * c0
    return total

def find_zeros(T=200.0, step=0.05):
    zeros, brackets = [], []
    t_prev, z_prev = step, hardy_z_rs(step)
    t = 2*step
    while t <= T + 1e-12:
        z = hardy_z_rs(t)
        if (z_prev < 0 < z) or (z < 0 < z_prev):
            a, b = t_prev, t
            # refine with exact mpmath Hardy Z when bracket below 100,
            # otherwise bisect the Riemann-Siegel approximation
            if b <= 100:
                fa = siegelz(mpf(a))
                for _ in range(40):
                    m = (a+b)/2
                    fm = siegelz(mpf(m))
                    if (fa < 0 < fm) or (fm < 0 < fa):
                        b = m
                    else:
                        a, fa = m, fm
            else:
                fa = hardy_z_rs(a)
                for _ in range(50):
                    m = (a+b)/2
                    fm = hardy_z_rs(m)
                    if (fa < 0 < fm) or (fm < 0 < fa):
                        b = m
                    else:
                        a, fa = m, fm
            zeros.append(mpf((a+b)/2))
            brackets.append([float(t_prev), float(t)])
        t_prev, z_prev = t, z
        t = round(t+step, 10)
    return zeros, brackets

def N_smooth(T):
    # Riemann-von Mangoldt main term: T/(2pi) log(T/(2pi)) - T/(2pi) + 7/8
    T = mpf(T)
    return float(T/(2*pi)*log(T/(2*pi)) - T/(2*pi) + mpf(7)/8)

def sieve(n):
    is_p = [True]*(n+1)
    is_p[0:2] = [False, False]
    for i in range(2, int(n**0.5)+1):
        if is_p[i]:
            step = i
            start = i*i
            is_p[start:n+1:step] = [False]*(((n - start)//step)+1)
    return [i for i, v in enumerate(is_p) if v]

def psi_exact(x, primes):
    total = 0.0
    for p in primes:
        if p > x:
            break
        q = p
        while q <= x:
            total += math.log(p)
            if q > x // p:
                break
            q *= p
    return total

def main():
    zeros, brackets = find_zeros(200.0, 0.05)
    counts = {str(T): sum(1 for z in zeros if z <= T) for T in [50, 100, 150, 200]}
    known = {"50": 10, "100": 29, "150": 52, "200": 79}
    residuals = [float(abs(zeta(mpf('0.5') + 1j*z))) for z in zeros]
    # mpmath zetazero cross check for first 10 and count boundary
    from mpmath import zetazero
    cross = [float(zetazero(i).imag) for i in range(1, 11)]
    cross_err = max(abs(float(zeros[i]) - cross[i]) for i in range(10))

    primes = sieve(1000000)
    pi_table = []
    for x in [100, 1000, 10000, 100000, 1000000]:
        pix = sum(1 for p in primes if p <= x)
        Li = float(li(x) - li(2))  # offset logarithmic integral
        approx = float(x / log(x))
        pi_table.append({
            "x": x, "pi_x": pix, "Li_x": Li, "Li_minus_pi": Li - pix,
            "x_over_log_x": approx, "rel_err_Li": (Li - pix) / pix,
            "sqrt_x_log_x": float(sqrt(x) * log(x)),
            "abs_Li_minus_pi_over_sqrt_x_log_x": abs(Li - pix) / float(sqrt(x) * log(x)),
        })

    # Explicit formula: psi(x) approx x - sum_rho x^rho / rho - log(2pi)
    # Sum over conjugate pairs using found zeros, truncations shown.
    psi_table = []
    for x in [100, 1000, 10000]:
        exact = psi_exact(x, primes)
        row = {"x": x, "psi_exact": exact}
        for K in [10, 29, 79]:
            s = 0j
            for gamma in zeros[:K]:
                rho = complex(0.5, float(gamma))
                s += (x ** rho) / rho + (x ** rho.conjugate()) / rho.conjugate()
            approx = x - s.real - math.log(2 * math.pi)
            row[f"approx_K{K}"] = approx
            row[f"err_K{K}"] = approx - exact
        psi_table.append(row)

    results = {
        "accounting": {"solved": 0, "claims": 0, "cost_usd": 0, "ai_help_declared": True},
        "method": "Riemann-Siegel Hardy Z sign scan step 0.05 to T=200, brackets at or below 100 refined by 40 mpmath siegelz bisection steps at dps 15, higher brackets by Riemann-Siegel bisection",
        "zeros_found_to_200": len(zeros),
        "first_10_zero_heights": [float(z) for z in zeros[:10]],
        "brackets_first_10": brackets[:10],
        "counts": counts,
        "known_counts": known,
        "counts_match_known": counts == known,
        "N_smooth_main_term": {str(T): N_smooth(T) for T in [50, 100, 150, 200]},
        "max_abs_zeta_at_found_zeros": max(residuals),
        "max_abs_zeta_first_29_mpmath_refined": max(residuals[:29]),
        "cross_check_zetazero_first10_max_err": cross_err,
        "pi_vs_Li": pi_table,
        "psi_explicit_formula_partial": psi_table,
        "falsifier": "One verified nontrivial zero with real part not equal to 1/2",
        "note": "Finite numerical check only. It does not prove the hypothesis and does not test zeros off the line except by count agreement at these heights.",
    }
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
