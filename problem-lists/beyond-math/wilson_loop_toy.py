#!/usr/bin/env python3
"""
Toy only: exact enumeration of 2D Z2 lattice gauge theory on a 4x4-site
open lattice (12 horizontal + 12 vertical links = 24 links, 2^24 configs).

Weight exp(beta * sum of plaquette products). Wilson loop W(R,T) is the
product of link variables around an R by T rectangle anchored at (0,0).

This is NOT QCD: gauge group is Z2 not SU(3), dimension is 2 not 4,
there are no quarks, no continuum limit, no infinite-volume limit.
In 2D the exact result <W> = tanh(beta)^(R*T) is expected (gauge fixing
makes plaquette variables independent), so this checks enumeration and
illustrates area law versus perimeter law, nothing more.
AI-assisted, Great Mysteries Lab, no claim.
"""
import itertools, json, math
import numpy as np
from pathlib import Path

L = 4  # sites per side
# link index maps
h = {}  # (x,y) x in 0..L-2, y in 0..L-1 : (x,y)->(x+1,y)
v = {}  # (x,y) x in 0..L-1, y in 0..L-2 : (x,y)->(x,y+1)
idx = 0
for y in range(L):
    for x in range(L - 1):
        h[(x, y)] = idx; idx += 1
for y in range(L - 1):
    for x in range(L):
        v[(x, y)] = idx; idx += 1
N = idx
assert N == 24

plaquettes = []
for y in range(L - 1):
    for x in range(L - 1):
        plaquettes.append([h[(x, y)], v[(x + 1, y)], h[(x, y + 1)], v[(x, y)]])

def loop_links(R, T):
    links = []
    for x in range(R): links.append(h[(x, 0)])          # bottom
    for y in range(T): links.append(v[(R, y)])          # right
    for x in range(R): links.append(h[(x, T)])          # top
    for y in range(T): links.append(v[(0, y)])          # left
    return links

loops = {(R, T): loop_links(R, T) for R in (1, 2, 3) for T in (1, 2, 3)}
betas = [0.3, 0.5, 0.8, 1.0]

# Enumerate in chunks; spins as +-1. Plaquette sum S and loop values per config.
chunk = 1 << 20
total = 1 << N
# accumulate per beta: Z and sum w*W
acc = {b: {"Z": 0.0, "W": {k: 0.0 for k in loops}} for b in betas}
for start in range(0, total, chunk):
    n = min(chunk, total - start)
    ints = np.arange(start, start + n, dtype=np.uint32)
    bits = ((ints[:, None] >> np.arange(N, dtype=np.uint32)[None, :]) & 1)
    s = 1.0 - 2.0 * bits.astype(np.float64)  # +-1
    S = np.zeros(n)
    for p in plaquettes:
        S += s[:, p[0]] * s[:, p[1]] * s[:, p[2]] * s[:, p[3]]
    Wvals = {}
    for k, links in loops.items():
        w = np.ones(n)
        for li in links:
            w *= s[:, li]
        Wvals[k] = w
    for b in betas:
        # shift for stability: S max = 9
        wt = np.exp(b * (S - 9.0))
        acc[b]["Z"] += float(wt.sum())
        for k in loops:
            acc[b]["W"][k] += float((wt * Wvals[k]).sum())

results = {
    "toy_label": "2D Z2 gauge theory, 4x4 sites open, exact enumeration 2^24 configs. Not QCD, not SU(3), no continuum or infinite-volume limit, no claim.",
    "lattice_sites": "4x4 open",
    "links": N,
    "configurations": total,
    "betas": {},
}
for b in betas:
    Z = acc[b]["Z"]
    entry = {"loops": {}, "creutz_ratios": {}, "max_abs_error_vs_tanh_area": 0.0}
    W = {}
    for (R, T) in sorted(loops):
        val = acc[b]["W"][(R, T)] / Z
        W[(R, T)] = val
        pred = math.tanh(b) ** (R * T)
        entry["max_abs_error_vs_tanh_area"] = max(
            entry["max_abs_error_vs_tanh_area"], abs(val - pred))
        entry["loops"][f"{R}x{T}"] = {
            "area": R * T, "perimeter": 2 * (R + T),
            "W_exact_enumeration": val,
            "tanh_beta_to_area": pred,
            "minus_log_W_over_area": -math.log(val) / (R * T) if val > 0 else None,
        }
    for R in (2, 3):
        for T in (2, 3):
            chi = -math.log(W[(R, T)] * W[(R - 1, T - 1)] /
                            (W[(R, T - 1)] * W[(R - 1, T)]))
            entry["creutz_ratios"][f"chi({R},{T})"] = chi
    entry["minus_log_tanh_beta"] = -math.log(math.tanh(b))
    # perimeter-law falsifier pair: 1x3 and 2x2 both perimeter 8, areas 3 vs 4
    entry["same_perimeter_pair"] = {
        "perimeter": 8,
        "W_1x3_area3": W[(1, 3)], "W_2x2_area4": W[(2, 2)],
        "ratio_W2x2_over_W1x3": W[(2, 2)] / W[(1, 3)],
        "tanh_beta": math.tanh(b),
        "note": "Perimeter law alone would predict ratio 1; area law predicts tanh(beta).",
    }
    results["betas"][str(b)] = entry

out = Path(__file__).with_name("results.json")
out.write_text(json.dumps(results, indent=2) + "\n")
for b in betas:
    e = results["betas"][str(b)]
    print(f"beta={b} max|W-tanh^A|={e['max_abs_error_vs_tanh_area']:.3e} "
          f"chi(2,2)={e['creutz_ratios']['chi(2,2)']:.6f} "
          f"-ln tanh={e['minus_log_tanh_beta']:.6f} "
          f"W1x3={e['same_perimeter_pair']['W_1x3_area3']:.6f} "
          f"W2x2={e['same_perimeter_pair']['W_2x2_area4']:.6f}")
print("wrote", out)
