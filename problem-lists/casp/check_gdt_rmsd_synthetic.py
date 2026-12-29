#!/usr/bin/env python3
"""Synthetic labelled GDT-TS style and RMSD check. NOT a CASP prediction.
Public data prediction only: no target sequence, no experimental structure.
Reference is an invented 50 point helix. Model variants are invented.
Metric: Kabsch optimal rigid superposition (proper rotation, det +1),
then RMSD in angstrom and percent of points within 1,2,4,8 angstrom.
GDT-TS here is the mean of those four percentages, the textbook formula
applied after one global Kabsch fit. Official CASP uses LGA superposition
search, so numbers are illustrative, not comparable to leaderboard scores.
"""
import json, math, random
import numpy as np

def helix(n=50):
    return np.array([[2.3*math.cos(math.radians(100*i)),
                      2.3*math.sin(math.radians(100*i)), 1.5*i] for i in range(n)], float)

def kabsch(P, Q):
    Pc, Qc = P - P.mean(0), Q - Q.mean(0)
    U, _, Vt = np.linalg.svd(Pc.T @ Qc)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1, 1, d])
    R = Vt.T @ D @ U.T
    return Pc @ R.T + Q.mean(0)  # P fitted onto Q

def metrics(model, ref):
    fit = kabsch(model, ref)
    dist = np.linalg.norm(fit - ref, axis=1)
    pct = {f"p{int(t)}": round(100*float((dist < t).mean()), 4) for t in (1,2,4,8)}
    return {"rmsd_angstrom": round(float(np.sqrt((dist**2).mean())), 6),
            **pct, "gdt_ts_style": round(sum(pct.values())/4, 4),
            "max_dev_angstrom": round(float(dist.max()), 6)}

ref = helix()
rng = random.Random(20261229)
# rigid transform: rotation 37 deg about z, translation
th = math.radians(37)
Rz = np.array([[math.cos(th),-math.sin(th),0],[math.sin(th),math.cos(th),0],[0,0,1]])
cases = {}
cases["identical"] = ref.copy()
cases["rigid_rotation_translation"] = ref @ Rz.T + np.array([10.,-5.,3.])
cases["gaussian_noise_sigma_0.5A_seed20261229"] = ref + np.array(
    [[rng.gauss(0,0.5) for _ in range(3)] for _ in range(len(ref))])
cases["gaussian_noise_sigma_2A_seed20261229"] = ref + np.array(
    [[rng.gauss(0,2.0) for _ in range(3)] for _ in range(len(ref))])
half = ref.copy(); half[25:,0] += 6.0
cases["second_half_shifted_6A_in_x"] = half
mirror = ref.copy(); mirror[:,0] *= -1
cases["mirror_x_reflection_improper"] = mirror
stretched = ref.copy(); stretched[:,2] *= 1.10
cases["z_stretched_10_percent"] = stretched

out = {"label": "SYNTHETIC ONLY, invented helix, no CASP target, no prediction",
       "n_points": len(ref), "units": "angstrom",
       "definition": "Kabsch fit then mean percent within 1,2,4,8 A",
       "cases": {k: metrics(v, ref) for k, v in cases.items()}}
# exact sanity assertions
assert out["cases"]["identical"]["rmsd_angstrom"] == 0.0
assert out["cases"]["identical"]["gdt_ts_style"] == 100.0
assert out["cases"]["rigid_rotation_translation"]["rmsd_angstrom"] < 1e-9
assert out["cases"]["rigid_rotation_translation"]["gdt_ts_style"] == 100.0
assert out["cases"]["mirror_x_reflection_improper"]["gdt_ts_style"] < 100.0
print(json.dumps(out, indent=2))
with open(__file__.rsplit("/",1)[0] + "/results.json", "w") as f:
    json.dump(out, f, indent=2); f.write("\n")
