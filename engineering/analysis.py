"""Engineering first attack: truss topology LP + AC power flow Newton.
Public, $0, no safety signoff. All structures and grids are toy models.
AI assistance declared (Muse, Meta AI) under Haseem Ajaz direction.
"""
import json, itertools, time
import numpy as np
from scipy.optimize import linprog

def truss_lp(nx, ny, max_dist=2.01, load=1.0, sigma=1.0):
    nodes = [(x, y) for x in range(nx) for y in range(ny)]
    idx = {n: i for i, n in enumerate(nodes)}
    # free DOFs: nodes with x>0, both components
    dof = {}
    for n in nodes:
        if n[0] > 0:
            dof[(n, 0)] = len(dof); dof[(n, 1)] = len(dof)
    members = []
    for a, b in itertools.combinations(nodes, 2):
        if a[0] == 0 and b[0] == 0:
            continue
        L = float(np.hypot(a[0]-b[0], a[1]-b[1]))
        if L <= max_dist:
            members.append((a, b, L))
    m = len(members); nd = len(dof)
    B = np.zeros((nd, m))
    for j, (a, b, L) in enumerate(members):
        u = np.array([(b[0]-a[0])/L, (b[1]-a[1])/L])  # a -> b
        # tensile force q pulls a toward b (+u at a), b toward a (-u at b)
        for node, s in ((a, 1.0), (b, -1.0)):
            for c in range(2):
                if (node, c) in dof:
                    B[dof[(node, c)], j] += s * u[c]
    f = np.zeros(nd)
    tip = (nx-1, ny//2)
    f[dof[(tip, 1)]] = -load
    lengths = np.array([L for _, _, L in members])
    c = np.concatenate([lengths, lengths]) / sigma
    Aeq = np.hstack([B, -B])
    t0 = time.time()
    res = linprog(c, A_eq=Aeq, b_eq=f, bounds=(0, None), method="highs")
    dt = time.time() - t0
    assert res.success, res.message
    q = res.x[:m] - res.x[m:]
    resid = float(np.max(np.abs(B @ q - f)))
    active = int(np.sum(np.abs(q) > 1e-7))
    # dual LP solved independently: max f.y s.t. |B^T y| <= L/sigma
    Aub = np.vstack([B.T, -B.T]); bub = np.concatenate([lengths, lengths]) / sigma
    dres = linprog(-f, A_ub=Aub, b_ub=bub, bounds=(None, None), method="highs")
    assert dres.success, dres.message
    dual = float(-dres.fun)
    return {
        "grid": f"{nx}x{ny}", "nodes": len(nodes), "free_dof": nd,
        "candidate_members": m, "active_members": active,
        "volume": float(res.fun), "equilibrium_residual_max": resid,
        "dual_objective": dual, "primal_dual_gap": float(abs(res.fun - dual)),
        "max_abs_force": float(np.max(np.abs(q))),
        "solve_seconds": dt,
        "active_detail": [
            {"a": list(members[j][0]), "b": list(members[j][1]),
             "length": members[j][2], "force": float(q[j])}
            for j in range(m) if abs(q[j]) > 1e-7
        ],
    }

def power_flow():
    # 3-bus toy grid. Bus0 slack 1.0 pu. Buses 1,2 PQ loads.
    # Lines (from,to,r,x) pu.
    lines = [(0, 1, 0.02, 0.06), (0, 2, 0.03, 0.09), (1, 2, 0.025, 0.07)]
    P_load = {1: 0.8, 2: 0.6}; Q_load = {1: 0.35, 2: 0.25}
    Y = np.zeros((3, 3), dtype=complex)
    for a, b, r, x in lines:
        y = 1.0 / complex(r, x)
        Y[a, a] += y; Y[b, b] += y; Y[a, b] -= y; Y[b, a] -= y
    # state: theta1, theta2, V1, V2 ; Newton with numeric Jacobian, analytic mismatch
    def mismatch(s):
        th = np.array([0.0, s[0], s[1]]); V = np.array([1.0, s[2], s[3]])
        Vc = V * np.exp(1j * th)
        S = Vc * np.conj(Y @ Vc)
        return np.array([S[1].real + P_load[1], S[2].real + P_load[2],
                         S[1].imag + Q_load[1], S[2].imag + Q_load[2]]), S, Vc
    s = np.array([0.0, 0.0, 1.0, 1.0])
    for it in range(50):
        F, S, Vc = mismatch(s)
        if np.max(np.abs(F)) < 1e-13:
            break
        J = np.zeros((4, 4)); eps = 1e-7
        for k in range(4):
            sp = s.copy(); sp[k] += eps
            J[:, k] = (mismatch(sp)[0] - F) / eps
        s = s - np.linalg.solve(J, F)
    F, S, Vc = mismatch(s)
    # DC approximation: theta from B' theta = P, V=1, lossless
    Bp = np.zeros((2, 2))
    for a, b, r, x in lines:
        if a == 0:
            Bp[b-1, b-1] += 1/x
        else:
            Bp[a-1, a-1] += 1/x; Bp[b-1, b-1] += 1/x
            Bp[a-1, b-1] -= 1/x; Bp[b-1, a-1] -= 1/x
    th_dc = np.linalg.solve(Bp, np.array([-P_load[1], -P_load[2]]))
    losses = float(np.sum(S.real))
    return {
        "iterations": it + 1,
        "max_mismatch_pu": float(np.max(np.abs(F))),
        "theta_rad": [0.0, float(s[0]), float(s[1])],
        "voltage_pu": [1.0, float(s[2]), float(s[3])],
        "slack_P_pu": float(S[0].real), "slack_Q_pu": float(S[0].imag),
        "total_load_P_pu": P_load[1] + P_load[2],
        "losses_P_pu": losses,
        "power_balance_residual": float(S[0].real - (P_load[1]+P_load[2]) - losses),
        "dc_theta_rad": [0.0, float(th_dc[0]), float(th_dc[1])],
        "dc_theta_max_error_rad": float(np.max(np.abs(th_dc - s[:2]))),
        "dc_voltage_error_pu": float(np.max(np.abs(1.0 - s[2:]))),
    }

def main():
    # same span/height = 2 aspect, refining ground structure
    truss = [truss_lp(nx, ny) for nx, ny in [(3, 2), (5, 3), (9, 5), (13, 7), (17, 9)]]
    for t, (nx, ny) in zip(truss, [(3,2),(5,3),(9,5),(13,7),(17,9)]):
        t["volume_per_load_span"] = t["volume"] / (nx - 1)
    # refinement check: volume should not increase much with richer ground structure
    pf = power_flow()
    out = {"truss_topology_lp": truss, "ac_power_flow_3bus": pf,
           "note": "Toy models only. No safety signoff, no design claim."}
    with open("results.json", "w") as fh:
        json.dump(out, fh, indent=2)
    for t in truss:
        print(t["grid"], "members", t["candidate_members"], "active", t["active_members"],
              "volume", round(t["volume"], 6), "resid", f"{t['equilibrium_residual_max']:.2e}",
              "gap", f"{t['primal_dual_gap']:.2e}")
    print("power flow mismatch", pf["max_mismatch_pu"], "V", pf["voltage_pu"],
          "losses", pf["losses_P_pu"], "dc theta err", pf["dc_theta_max_error_rad"])

if __name__ == "__main__":
    main()
