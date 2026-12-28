"""Arrow of time from a low-entropy middle: exact enumeration.

Model: HPP lattice gas on a 4 by 4 torus. Each site has four velocity
channels (east, west, north, south), one bit each, so a microstate is
four 16-bit planes. One step is collide, then stream:
  collide: east+west pair with no north/south becomes north+south,
           and north+south pair with no east/west becomes east+west.
  stream:  each channel plane shifts one site in its direction.
Collide is an involution and streaming is a permutation, so the step
is a permutation of microstates with an exact inverse. Particle
number P is conserved.

Macrostate: nL = number of particles in the left half (columns 0,1).
Boltzmann macro entropy S(nL) = ln Omega(nL) with
Omega(nL) = C(32, nL) * C(32, P - nL), since each half has
8 sites times 4 channels = 32 slots. Fine-grained entropy is
constant under a permutation; only this macro entropy can rise.

Conditioning: the low-entropy middle state nL = P = 6 (all particles
in the left half) at time 0, uniform over all C(32, 6) = 906,192
microstates in that macrostate. Every conditioned history is evolved
exactly forward and backward, and the fractions with S(t) > S(0) in
each direction, and in both directions jointly, are counted exactly.
No sampling anywhere.

Accounting: solved 0, claims 0, spent $0, earned $0. AI help declared.
"""
import json
import math
import os
from itertools import combinations

import numpy as np

ROWS = COLS = 4
P = 6
T_MAX = 8
HERE = os.path.dirname(os.path.abspath(__file__))


def perm_table(fn):
    """Lookup table permuting the 16 site bits of one plane."""
    v = np.arange(65536, dtype=np.uint32)
    tab = np.zeros(65536, dtype=np.uint32)
    for r in range(ROWS):
        for c in range(COLS):
            r2, c2 = fn(r, c)
            tab |= ((v >> (r * COLS + c)) & 1) << (r2 * COLS + c2)
    return tab


# Channels 0..3 = east, west, north, south.
STREAM = [
    perm_table(lambda r, c: (r, (c + 1) % COLS)),
    perm_table(lambda r, c: (r, (c - 1) % COLS)),
    perm_table(lambda r, c: ((r - 1) % ROWS, c)),
    perm_table(lambda r, c: ((r + 1) % ROWS, c)),
]
STREAM_INV = [STREAM[1], STREAM[0], STREAM[3], STREAM[2]]
LEFT_MASK = np.uint32(
    sum(1 << (r * COLS + c) for r in range(ROWS) for c in range(COLS // 2))
)
BYTE_POP = np.array([bin(i).count("1") for i in range(256)], dtype=np.int64)


def collide(p):
    e, w, n, s = p[0], p[1], p[2], p[3]
    ew = e & w & ~n & ~s
    ns = n & s & ~e & ~w
    return np.array(
        [(e & ~ew) | ns, (w & ~ew) | ns, (n & ~ns) | ew, (s & ~ns) | ew],
        dtype=np.uint32,
    )


def stream(p, tables):
    return np.array([tables[ch][p[ch]] for ch in range(4)], dtype=np.uint32)


def step(p):
    return stream(collide(p), STREAM)


def step_inv(p):
    # Inverse of stream-after-collide: collide is its own inverse.
    return collide(stream(p, STREAM_INV))


def popcount(v):
    return BYTE_POP[v.view(np.uint8).reshape(-1, 4)].sum(axis=1)


def n_left(p):
    return sum(popcount(p[ch] & LEFT_MASK) for ch in range(4))


def n_total(p):
    return sum(popcount(p[ch]) for ch in range(4))


def encode(p):
    """Pack four 16-bit planes into one uint64 per microstate."""
    out = np.zeros(p.shape[1], dtype=np.uint64)
    for ch in range(4):
        out |= p[ch].astype(np.uint64) << np.uint64(16 * ch)
    return out


def conditioned_states():
    """All microstates with all P particles in the left half."""
    slots = [
        (ch, r * COLS + c)
        for r in range(ROWS)
        for c in range(COLS // 2)
        for ch in range(4)
    ]
    assert len(slots) == 32
    cols = [[], [], [], []]
    for comb in combinations(range(32), P):
        planes = [0, 0, 0, 0]
        for s in comb:
            ch, pos = slots[s]
            planes[ch] |= 1 << pos
        for ch in range(4):
            cols[ch].append(planes[ch])
    return np.array(cols, dtype=np.uint32)


def main():
    omega = [math.comb(32, n) * math.comb(32, P - n) for n in range(P + 1)]
    s_vals = np.array([math.log(o) for o in omega])
    total_micro = math.comb(64, P)
    assert sum(omega) == total_micro

    x0 = conditioned_states()
    n_cond = x0.shape[1]
    assert n_cond == math.comb(32, P) == omega[P]
    s0 = float(s_vals[P])

    checks = {
        "conditioned_count_equals_C32_6": bool(n_cond == math.comb(32, P)),
        "all_conditioned_nL_equals_P": bool(np.all(n_left(x0) == P)),
        "all_conditioned_total_equals_P": bool(np.all(n_total(x0) == P)),
        "inverse_of_step_is_identity": bool(
            np.array_equal(step_inv(step(x0)), x0)
        ),
        "step_of_inverse_is_identity": bool(
            np.array_equal(step(step_inv(x0)), x0)
        ),
        "collide_is_involution": bool(
            np.array_equal(collide(collide(x0)), x0)
        ),
        "step_image_all_distinct": bool(
            len(np.unique(encode(step(x0)))) == n_cond
        ),
    }

    rows = []
    fwd, bwd = x0.copy(), x0.copy()
    rise_fwd_by_t, rise_bwd_by_t = {}, {}
    for t in range(1, T_MAX + 1):
        fwd = step(fwd)
        bwd = step_inv(bwd)
        assert np.all(n_total(fwd) == P) and np.all(n_total(bwd) == P)
        nf, nb = n_left(fwd), n_left(bwd)
        sf, sb = s_vals[nf], s_vals[nb]
        rf, rb = sf > s0, sb > s0
        rise_fwd_by_t[t], rise_bwd_by_t[t] = rf, rb
        rows.append(
            {
                "t": t,
                "forward_rise_count": int(rf.sum()),
                "forward_rise_fraction": float(rf.mean()),
                "backward_rise_count": int(rb.sum()),
                "backward_rise_fraction": float(rb.mean()),
                "both_rise_count": int((rf & rb).sum()),
                "both_rise_fraction": float((rf & rb).mean()),
                "exactly_one_rise_count": int((rf ^ rb).sum()),
                "neither_rise_count": int((~rf & ~rb).sum()),
                "forward_mean_S": float(sf.mean()),
                "backward_mean_S": float(sb.mean()),
                "forward_mean_nL": float(nf.mean()),
                "backward_mean_nL": float(nb.mean()),
                "forward_nL_distribution": [
                    int((nf == n).sum()) for n in range(P + 1)
                ],
                "backward_nL_distribution": [
                    int((nb == n).sum()) for n in range(P + 1)
                ],
            }
        )

    both_arms_t1_t2 = (
        rise_fwd_by_t[1] & rise_fwd_by_t[2]
        & rise_bwd_by_t[1] & rise_bwd_by_t[2]
    )
    equilibrium = {
        "total_microstates_P6": total_micro,
        "conditioned_fraction_of_all": n_cond / total_micro,
        "uniform_fraction_S_above_S0": 1.0 - 2 * omega[P] / total_micro,
        "uniform_mean_S": float(
            sum(omega[n] * s_vals[n] for n in range(P + 1)) / total_micro
        ),
    }
    criterion = {
        "statement": (
            "At t=2, forward and backward rise fractions each above 0.90, "
            "joint both-directions fraction above 0.90, and mean macro "
            "entropy gain above 2 nats in each direction."
        ),
        "passed": bool(
            rows[1]["forward_rise_fraction"] > 0.90
            and rows[1]["backward_rise_fraction"] > 0.90
            and rows[1]["both_rise_fraction"] > 0.90
            and rows[1]["forward_mean_S"] - s0 > 2.0
            and rows[1]["backward_mean_S"] - s0 > 2.0
        ),
        "note": "Criterion stated for this run after model choice; "
                "next run criterion is fixed in REPORT.md before running.",
    }
    results = {
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                       "earned_usd": 0, "ai_declared": True,
                       "posted": False},
        "model": {
            "name": "HPP lattice gas, 4x4 torus, 4 velocity channels",
            "particles_P": P,
            "slots_per_half": 32,
            "macrostate": "nL = particles in left half",
            "entropy": "S(nL) = ln[C(32,nL) C(32,P-nL)] nats",
            "conditioning": "nL = 6 at t=0, uniform over macrostate",
            "conditioned_histories": n_cond,
            "S0_nats": s0,
            "S_max_nats": float(s_vals[P // 2]),
            "omega_by_nL": omega,
            "S_by_nL": [float(v) for v in s_vals],
        },
        "checks": checks,
        "equilibrium_counting": equilibrium,
        "by_t": rows,
        "rise_both_arms_at_t1_and_t2_count": int(both_arms_t1_t2.sum()),
        "rise_both_arms_at_t1_and_t2_fraction": float(both_arms_t1_t2.mean()),
        "criterion": criterion,
        "falsifier": (
            "Typical conditioned histories fail to rise away from the "
            "low-entropy boundary in one or both directions."
        ),
    }
    assert all(checks.values())
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps({
        "conditioned": n_cond, "S0": s0, "checks": checks,
        "t1": rows[0], "t2": rows[1], "t8_both": rows[7]["both_rise_fraction"],
        "criterion_passed": criterion["passed"],
    }, indent=2))


if __name__ == "__main__":
    main()
