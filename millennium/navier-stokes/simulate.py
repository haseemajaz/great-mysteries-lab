"""Deterministic spectral Navier-Stokes checks. AI help declared.
2D Taylor-Green vs analytic decay, and 3D Taylor-Green pseudo-spectral
run checking divergence, energy dissipation identity, enstrophy budget.
No claim about the Clay problem. Periodic box [0,2pi)^d, mean densities.
"""
import json, numpy as np

def wavenumbers(n):
    k = np.fft.fftfreq(n, d=1.0/n)  # integer modes
    return k

def dealias_mask_2d(n):
    k = wavenumbers(n)
    kx, ky = np.meshgrid(k, k, indexing="ij")
    kmax = n/3.0
    return (np.abs(kx) < kmax) & (np.abs(ky) < kmax), kx, ky

def rhs2d(uh, vh, kx, ky, mask, nu):
    k2 = kx**2 + ky**2
    u = np.fft.ifft2(uh).real; v = np.fft.ifft2(vh).real
    ux = np.fft.ifft2(1j*kx*uh).real; uy = np.fft.ifft2(1j*ky*uh).real
    vx = np.fft.ifft2(1j*kx*vh).real; vy = np.fft.ifft2(1j*ky*vh).real
    fh = np.fft.fft2(u*ux + v*uy) * mask
    gh = np.fft.fft2(u*vx + v*vy) * mask
    # Leray projection: subtract k (k.f)/|k|^2
    with np.errstate(divide="ignore", invalid="ignore"):
        dot = np.where(k2 > 0, (kx*fh + ky*gh)/np.where(k2>0, k2, 1), 0)
    duh = -fh + kx*dot - nu*k2*uh
    dvh = -gh + ky*dot - nu*k2*vh
    return duh*mask, dvh*mask

def run2d(n=64, nu=0.1, T=1.0, dt=0.002):
    mask, kx, ky = dealias_mask_2d(n)
    x = np.linspace(0, 2*np.pi, n, endpoint=False)
    X, Y = np.meshgrid(x, x, indexing="ij")
    u0 = np.sin(X)*np.cos(Y); v0 = -np.cos(X)*np.sin(Y)
    uh = np.fft.fft2(u0); vh = np.fft.fft2(v0)
    steps = int(round(T/dt))
    for _ in range(steps):
        k1u, k1v = rhs2d(uh, vh, kx, ky, mask, nu)
        k2u, k2v = rhs2d(uh+dt/2*k1u, vh+dt/2*k1v, kx, ky, mask, nu)
        k3u, k3v = rhs2d(uh+dt/2*k2u, vh+dt/2*k2v, kx, ky, mask, nu)
        k4u, k4v = rhs2d(uh+dt*k3u, vh+dt*k3v, kx, ky, mask, nu)
        uh += dt/6*(k1u+2*k2u+2*k3u+k4u); vh += dt/6*(k1v+2*k2v+2*k3v+k4v)
    u = np.fft.ifft2(uh).real; v = np.fft.ifft2(vh).real
    decay = np.exp(-2*nu*T)
    ua = u0*decay; va = v0*decay
    err = float(np.sqrt(np.mean((u-ua)**2 + (v-va)**2)))
    div = np.fft.ifft2(1j*kx*uh + 1j*ky*vh).real
    E = 0.5*float(np.mean(u**2+v**2)); Ea = 0.25*decay**2
    # vorticity omega = vx - uy ; analytic omega = 2 sin x sin y decay
    om = np.fft.ifft2(1j*kx*vh - 1j*ky*uh).real
    enst = 0.5*float(np.mean(om**2)); enst_a = 0.5*decay**2
    return dict(n=n, nu=nu, T=T, dt=dt, steps=steps,
                velocity_l2_error_vs_analytic=err,
                max_abs_divergence=float(np.max(np.abs(div))),
                energy=E, energy_analytic=Ea, energy_abs_error=abs(E-Ea),
                enstrophy=enst, enstrophy_analytic=enst_a,
                enstrophy_abs_error=abs(enst-enst_a),
                max_abs_vorticity=float(np.max(np.abs(om))),
                bkm_integral_approx=float(2*(1-decay)/(2*nu)))  # int 2 exp(-2 nu t) dt

def rhs3d(Uh, K, k2, mask, nu):
    # Uh shape (3,n,n,n), K list of 3 arrays
    u = [np.fft.ifftn(Uh[i]).real for i in range(3)]
    Fh = []
    for i in range(3):
        adv = sum(u[j]*np.fft.ifftn(1j*K[j]*Uh[i]).real for j in range(3))
        Fh.append(np.fft.fft2 if False else np.fft.fftn(adv)*mask)
    Fh = np.array(Fh)
    with np.errstate(divide="ignore", invalid="ignore"):
        dot = np.where(k2 > 0, sum(K[i]*Fh[i] for i in range(3))/np.where(k2>0, k2, 1), 0)
    dUh = np.array([-Fh[i] + K[i]*dot - nu*k2*Uh[i] for i in range(3)])*mask
    return dUh

def diagnostics3d(Uh, K, k2, mask, nu):
    n = Uh.shape[1]
    u = np.array([np.fft.ifftn(Uh[i]).real for i in range(3)])
    div = np.fft.ifftn(sum(1j*K[i]*Uh[i] for i in range(3))).real
    E = 0.5*float(np.mean(np.sum(u**2, axis=0)))
    # mean |grad u|^2 via Parseval: sum k2 |Uh|^2 / n^6
    grad2 = float(np.sum(k2*np.sum(np.abs(Uh)**2, axis=0))/n**6)
    # vorticity in Fourier
    Wh = np.array([1j*(K[1]*Uh[2]-K[2]*Uh[1]),
                   1j*(K[2]*Uh[0]-K[0]*Uh[2]),
                   1j*(K[0]*Uh[1]-K[1]*Uh[0])])
    om = np.array([np.fft.ifftn(Wh[i]).real for i in range(3)])
    enst = 0.5*float(np.mean(np.sum(om**2, axis=0)))
    dUh = rhs3d(Uh, K, k2, mask, nu)
    # dE/dt = mean(u . du/dt) via Parseval
    dEdt = float(np.real(np.sum(np.conj(Uh)*dUh))/n**6)
    eps = nu*grad2
    # enstrophy budget: dZ/dt = mean(omega . domega/dt); domega/dt = curl(rhs)
    dWh = np.array([1j*(K[1]*dUh[2]-K[2]*dUh[1]),
                    1j*(K[2]*dUh[0]-K[0]*dUh[2]),
                    1j*(K[0]*dUh[1]-K[1]*dUh[0])])
    dZdt = float(np.real(np.sum(np.conj(Wh)*dWh))/n**6)
    # palinstrophy dissipation term nu * mean |grad omega|^2, stretching = dZdt + that
    gradom2 = float(np.sum(k2*np.sum(np.abs(Wh)**2, axis=0))/n**6)
    return dict(energy=E, dissipation_rate=eps, dEdt=dEdt,
                energy_identity_residual=abs(dEdt+eps),
                enstrophy=enst, dZdt=dZdt,
                vortex_stretching_production=dZdt+nu*gradom2,
                enstrophy_viscous_loss=nu*gradom2,
                max_abs_divergence=float(np.max(np.abs(div))),
                max_abs_vorticity=float(np.max(np.sqrt(np.sum(om**2, axis=0)))),
                max_abs_velocity=float(np.max(np.sqrt(np.sum(u**2, axis=0)))))

def run3d(n=32, nu=0.05, T=2.0, dt=0.01):
    k = wavenumbers(n)
    K = np.meshgrid(k, k, k, indexing="ij")
    k2 = sum(ki**2 for ki in K)
    kmax = n/3.0
    mask = np.ones_like(k2, dtype=bool)
    for ki in K: mask &= (np.abs(ki) < kmax)
    x = np.linspace(0, 2*np.pi, n, endpoint=False)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    # Taylor-Green 3D initial data, divergence free
    u0 = np.sin(X)*np.cos(Y)*np.cos(Z)
    v0 = -np.cos(X)*np.sin(Y)*np.cos(Z)
    w0 = np.zeros_like(X)
    Uh = np.array([np.fft.fftn(u0), np.fft.fftn(v0), np.fft.fftn(w0)])*mask
    hist = [dict(t=0.0, **diagnostics3d(Uh, K, k2, mask, nu))]
    steps = int(round(T/dt)); bkm = 0.0; prev_om = hist[0]["max_abs_vorticity"]
    max_res = hist[0]["energy_identity_residual"]; max_div = hist[0]["max_abs_divergence"]
    for s in range(1, steps+1):
        k1 = rhs3d(Uh, K, k2, mask, nu)
        k2r = rhs3d(Uh+dt/2*k1, K, k2, mask, nu)
        k3 = rhs3d(Uh+dt/2*k2r, K, k2, mask, nu)
        k4 = rhs3d(Uh+dt*k3, K, k2, mask, nu)
        Uh = Uh + dt/6*(k1+2*k2r+2*k3+k4)
        if s % 20 == 0 or s == steps:
            d = diagnostics3d(Uh, K, k2, mask, nu)
            hist.append(dict(t=round(s*dt, 6), **d))
            max_res = max(max_res, d["energy_identity_residual"])
            max_div = max(max_div, d["max_abs_divergence"])
            bkm += 0.5*(prev_om + d["max_abs_vorticity"])*(20*dt if s % 20 == 0 else dt)
            prev_om = d["max_abs_vorticity"]
    # energy budget integral check by trapezoid on sampled dissipation
    ts = np.array([h["t"] for h in hist]); eps = np.array([h["dissipation_rate"] for h in hist])
    integ = float(np.trapz(eps, ts))
    return dict(n=n, nu=nu, T=T, dt=dt, steps=steps, history=hist,
                max_energy_identity_residual_sampled=max_res,
                max_abs_divergence_sampled=max_div,
                energy_initial=hist[0]["energy"], energy_final=hist[-1]["energy"],
                dissipation_integral_trapezoid_sampled=integ,
                energy_budget_residual_sampled=abs(hist[0]["energy"]-hist[-1]["energy"]-integ),
                bkm_integral_sampled=bkm,
                enstrophy_initial=hist[0]["enstrophy"], enstrophy_final=hist[-1]["enstrophy"],
                enstrophy_max_sampled=max(h["enstrophy"] for h in hist))

if __name__ == "__main__":
    r2 = run2d(); r3 = run3d()
    out = dict(solved=0, claims=0, ai_help_declared=True, cost_usd=0,
               two_dimensional_taylor_green=r2, three_dimensional_taylor_green=r3)
    with open("results.json", "w") as f: json.dump(out, f, indent=2)
    print(json.dumps({k: v for k, v in out.items() if k != "three_dimensional_taylor_green"}, indent=2))
    print({k: v for k, v in r3.items() if k != "history"})
    for h in r3["history"]: print(h)
