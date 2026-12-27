"""Space engineering first attack: Lambert solver + transfer optimisation.
Two-body, impulsive burns only. Exact checks: RK4 propagation of Lambert
solution to arrival point, energy/angular momentum conservation, Hohmann
analytic special case, bi-elliptic crossover root.
Units km, s, km/s. mu Earth 398600.4418 km3/s2, Sun 1.32712440018e11.
"""
import json, math, random
MU_E = 398600.4418
MU_S = 1.32712440018e11

def stumpff(z):
    if z > 1e-6:
        s = math.sqrt(z); return (1-math.cos(s))/z, (s-math.sin(s))/s**3
    if z < -1e-6:
        s = math.sqrt(-z); return (math.cosh(s)-1)/(-z), (math.sinh(s)-s)/s**3
    # series, avoids cancellation near parabolic
    C = 0.5 - z/24 + z*z/720 - z**3/40320
    S = 1/6 - z/120 + z*z/5040 - z**3/362880
    return C, S

def lambert(r1, r2, dt, mu, long_way=False):
    """Universal-variable Lambert (Bate, Mueller, White). Planar vectors.
    Returns v1, v2, z, iterations. Bisection bracket then Newton polish."""
    R1 = math.hypot(*r1); R2 = math.hypot(*r2)
    cosd = (r1[0]*r2[0]+r1[1]*r2[1])/(R1*R2)
    cosd = max(-1.0, min(1.0, cosd))
    cross = r1[0]*r2[1]-r1[1]*r2[0]
    # transfer angle: prograde short way if cross>0 and not long_way etc.
    dtheta = math.acos(cosd)
    if (cross < 0) != long_way:
        dtheta = 2*math.pi - dtheta
    if abs(math.sin(dtheta)) < 1e-12:
        raise ValueError("180 deg singular")
    A = math.sin(dtheta)*math.sqrt(R1*R2/(1-cosd))
    def tof(z):
        C, S = stumpff(z)
        if C <= 0: return None, None, None
        y = R1 + R2 + A*(z*S-1)/math.sqrt(C)
        if y < 0: return None, None, None
        x = math.sqrt(y/C)
        return (x**3*S + A*math.sqrt(y))/math.sqrt(mu), y, x
    # tof increases with z on single-rev branch; bracket
    # scan for bracket: tof increases with z, y<0 (None) below feasible z
    lo = hi = None; prev_z = prev_f = None
    zscan = -60.0
    while zscan < 4*math.pi**2:
        fscan, _, _ = tof(zscan)
        if fscan is not None:
            if prev_f is not None and prev_f <= dt <= fscan:
                lo, hi = prev_z, zscan; break
            if prev_f is None and fscan >= dt:
                lo, hi = zscan-0.5, zscan; break
            prev_z, prev_f = zscan, fscan
        zscan += 0.25
    if lo is None: raise ValueError("no bracket")
    it = 0
    for it in range(200):
        mid = 0.5*(lo+hi); fm, y, x = tof(mid)
        if fm is None: hi = mid; continue
        if fm < dt: lo = mid
        else: hi = mid
        if hi-lo < 1e-13: break
    z = 0.5*(lo+hi); f, y, x = tof(z)
    fg = 1 - y/R1; g = A*math.sqrt(y/mu); gdot = 1 - y/R2
    v1 = [(r2[i]-fg*r1[i])/g for i in range(2)]
    v2 = [(gdot*r2[i]-r1[i])/g for i in range(2)]
    return v1, v2, z, it, dtheta

def propagate_rk4(r, v, dt, mu, steps=None):
    if steps is None: steps = max(2000, int(abs(dt)/2))
    h = dt/steps; x, y = r; vx, vy = v
    def acc(x, y):
        rn = (x*x+y*y)**1.5; return -mu*x/rn, -mu*y/rn
    for _ in range(steps):
        ax, ay = acc(x, y)
        x2, y2, vx2, vy2 = x+vx*h/2, y+vy*h/2, vx+ax*h/2, vy+ay*h/2
        ax2, ay2 = acc(x2, y2)
        x3, y3, vx3, vy3 = x+vx2*h/2, y+vy2*h/2, vx+ax2*h/2, vy+ay2*h/2
        ax3, ay3 = acc(x3, y3)
        x4, y4, vx4, vy4 = x+vx3*h, y+vy3*h, vx+ax3*h, vy+ay3*h
        ax4, ay4 = acc(x4, y4)
        x += h/6*(vx+2*vx2+2*vx3+vx4); y += h/6*(vy+2*vy2+2*vy3+vy4)
        vx += h/6*(ax+2*ax2+2*ax3+ax4); vy += h/6*(ay+2*ay2+2*ay3+ay4)
    return [x, y], [vx, vy]

def energy(r, v, mu): return 0.5*(v[0]**2+v[1]**2)-mu/math.hypot(*r)
def angmom(r, v): return r[0]*v[1]-r[1]*v[0]

def hohmann(r1, r2, mu):
    at = (r1+r2)/2
    dv1 = math.sqrt(mu*(2/r1-1/at))-math.sqrt(mu/r1)
    dv2 = math.sqrt(mu/r2)-math.sqrt(mu*(2/r2-1/at))
    tof = math.pi*math.sqrt(at**3/mu)
    return dv1, dv2, tof

def bielliptic(r1, r2, rb, mu):
    a1, a2 = (r1+rb)/2, (rb+r2)/2
    dv1 = math.sqrt(mu*(2/r1-1/a1))-math.sqrt(mu/r1)
    dv2 = math.sqrt(mu*(2/rb-1/a2))-math.sqrt(mu*(2/rb-1/a1))
    dv3 = abs(math.sqrt(mu/r2)-math.sqrt(mu*(2/r2-1/a2)))
    tof = math.pi*(math.sqrt(a1**3/mu)+math.sqrt(a2**3/mu))
    return dv1+dv2+dv3, tof

def main():
    out = {}
    # 1. Lambert random verification by independent RK4 propagation
    random.seed(20261227); errs, verrs, edrift, hdrift, zs = [], [], [], [], []
    for trial in range(60):
        R1 = random.uniform(6600, 50000); R2 = random.uniform(6600, 50000)
        th = random.uniform(0.3, 2.8)
        r1 = [R1, 0.0]; r2 = [R2*math.cos(th), R2*math.sin(th)]
        # dt near Hohmann-like scale, varied
        dt = random.uniform(0.4, 1.8)*math.pi*math.sqrt(((R1+R2)/2)**3/MU_E)
        v1, v2, z, it, dth = lambert(r1, r2, dt, MU_E)
        rp, vp = propagate_rk4(r1, v1, dt, MU_E, steps=20000)
        errs.append(math.hypot(rp[0]-r2[0], rp[1]-r2[1]))
        verrs.append(math.hypot(vp[0]-v2[0], vp[1]-v2[1]))
        edrift.append(abs(energy(rp, vp, MU_E)-energy(r1, v1, MU_E)))
        hdrift.append(abs(angmom(rp, vp)-angmom(r1, v1)))
        zs.append(z)
    out["lambert_random60"] = dict(max_pos_err_km=max(errs), mean_pos_err_km=sum(errs)/len(errs),
        max_vel_err_km_s=max(verrs), max_energy_drift=max(edrift), max_h_drift=max(hdrift),
        z_min=min(zs), z_max=max(zs), hyperbolic=sum(1 for z in zs if z < 0))
    # 2. LEO to GEO Hohmann analytic
    dv1, dv2, tof = hohmann(6778, 42164, MU_E)
    out["leo_geo_hohmann"] = dict(r1_km=6778, r2_km=42164, dv1=dv1, dv2=dv2, dv_total=dv1+dv2, tof_h=tof/3600)
    # Lambert at 170 deg, Hohmann tof scaled, dv vs circular
    th = math.radians(170); r1 = [6778, 0]; r2 = [42164*math.cos(th), 42164*math.sin(th)]
    v1, v2, z, it, dth = lambert(r1, r2, tof, MU_E)
    vc1 = [0, math.sqrt(MU_E/6778)]; vc2 = [-math.sin(th)*math.sqrt(MU_E/42164), math.cos(th)*math.sqrt(MU_E/42164)]
    out["leo_geo_lambert170"] = dict(dv_dep=math.hypot(v1[0]-vc1[0], v1[1]-vc1[1]),
        dv_arr=math.hypot(v2[0]-vc2[0], v2[1]-vc2[1]), z=z)
    # 3. Earth-Mars Hohmann heliocentric
    AU = 149597870.7
    dv1, dv2, tof = hohmann(AU, 1.523679*AU, MU_S)
    out["earth_mars_hohmann"] = dict(dv1_km_s=dv1, dv2_km_s=dv2, tof_days=tof/86400)
    # 4. Bi-elliptic crossover: limiting rb->inf vs Hohmann, normalised r1=1 mu=1
    def hoh_norm(R):
        d1, d2, _ = hohmann(1, R, 1.0); return d1+d2
    def bipar_norm(R): return (math.sqrt(2)-1)*(1+1/math.sqrt(R))
    lo, hi = 5.0, 30.0
    for _ in range(100):
        mid = (lo+hi)/2
        if hoh_norm(mid) < bipar_norm(mid): lo = mid
        else: hi = mid
    out["bielliptic_crossover_R"] = (lo+hi)/2
    # Hohmann dv peak: derivative root scan
    Rs = [1+0.001*i for i in range(1, 40000)]
    Rpeak = max(Rs, key=hoh_norm)
    out["hohmann_dv_peak_R"] = Rpeak; out["hohmann_dv_peak_norm"] = hoh_norm(Rpeak)
    # finite rb examples ratio 20
    h_dv = sum(hohmann(7000, 140000, MU_E)[:2]); h_tof = hohmann(7000, 140000, MU_E)[2]
    b_dv, b_tof = bielliptic(7000, 140000, 700000, MU_E)
    out["ratio20"] = dict(hohmann_dv=h_dv, hohmann_tof_h=h_tof/3600,
                          bielliptic_rb700k_dv=b_dv, bielliptic_tof_days=b_tof/86400,
                          saving_m_s=(h_dv-b_dv)*1000)
    # 4b. Hyperbolic short-time Lambert, RK4 verified
    hyp = []
    for fac in (0.15, 0.25):
        th = math.radians(100); r1 = [8000, 0]; r2 = [12000*math.cos(th), 12000*math.sin(th)]
        dt = fac*math.pi*math.sqrt(10000**3/MU_E)
        v1, v2, z, it, dth = lambert(r1, r2, dt, MU_E)
        rp, vp = propagate_rk4(r1, v1, dt, MU_E, steps=20000)
        hyp.append(dict(tof_factor=fac, dt_s=dt, z=z, energy=energy(r1, v1, MU_E),
                        pos_err_km=math.hypot(rp[0]-r2[0], rp[1]-r2[1])))
    out["lambert_hyperbolic"] = hyp
    # 5. Porkchop-lite: LEO-GEO Lambert dv vs transfer angle and tof factor
    grid = []
    for deg in (90, 120, 150, 170):
        for fac in (0.7, 1.0, 1.5):
            th = math.radians(deg); r2 = [42164*math.cos(th), 42164*math.sin(th)]
            v1, v2, z, it, dth = lambert([6778, 0], r2, tof*0+hohmann(6778, 42164, MU_E)[2]*fac, MU_E)
            vc2 = [-math.sin(th)*math.sqrt(MU_E/42164), math.cos(th)*math.sqrt(MU_E/42164)]
            grid.append(dict(deg=deg, tof_factor=fac,
                dv_total=math.hypot(v1[0], v1[1]-math.sqrt(MU_E/6778))+math.hypot(v2[0]-vc2[0], v2[1]-vc2[1])))
    out["porkchop_lite"] = grid
    out["porkchop_best"] = min(grid, key=lambda d: d["dv_total"])
    print(json.dumps(out, indent=2))
    json.dump(out, open("results.json", "w"), indent=2)

if __name__ == "__main__":
    main()
