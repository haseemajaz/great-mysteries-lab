"""Causal emergence lane: exact Hoel effective information, micro vs macro.

AI help declared. Solved 0, claims 0, spent $0, earned $0. Local only.

Definitions (Hoel, Albantakis, Tononi 2013):
  EI of a transition probability matrix T (rows = current state,
  columns = next state) under a uniform intervention on the current
  state is the mutual information I(X_t ; X_{t+1}) in bits:
      EI = H(mean row) - mean_i H(row i).
  A macro model is a partition of the micro states into blocks.
  Intervening uniformly on a macro state means choosing a micro state
  uniformly inside that block, then recording which block the next
  micro state lands in. So macro TPM M = D^-1 S^T T S, where S is the
  state-to-block indicator and D holds the block sizes.
  Effectiveness = EI / log2(number of states), the normalised form.

Controls built in:
  1. Equal-size partitions only. Then uniform-over-blocks plus
     uniform-inside-block is exactly uniform over micro states, and
     the macro variables are functions of the micro variables, so by
     the data processing inequality raw macro EI can never exceed
     micro EI. Exhaustive search must confirm this.
  2. Size-weighted intervention: choose a macro block with probability
     proportional to its size. This also reproduces the micro-uniform
     intervention for every partition, so macro EI must never beat
     micro EI under this control either.
  3. Random TPM ensembles, to see how often a best-of-many-partitions
     search finds a beat by selection alone.
  4. Finite-sample plug-in noise for a fixed natural partition.

All TPMs below are exact, so headline numbers carry no sampling error.
"""
import itertools
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOL = 1e-9


def entropy_rows(T):
    T = np.asarray(T, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(T > 0, T * np.log2(np.where(T > 0, T, 1.0)), 0.0)
    return -terms.sum(axis=-1)


def ei(T, weights=None):
    """Mutual information I(X;Y) for TPM T under source weights."""
    T = np.asarray(T, dtype=float)
    n = len(T)
    w = np.full(n, 1.0 / n) if weights is None else np.asarray(weights, float)
    effect = w @ T
    return float(entropy_rows(effect[None, :])[0] - w @ entropy_rows(T))


def partitions(n):
    """All set partitions of range(n) as restricted growth strings."""
    a = [0] * n

    def rec(i, m):
        if i == n:
            yield tuple(a)
            return
        for v in range(m + 1):
            a[i] = v
            yield from rec(i + 1, max(m, v + 1))

    yield from rec(1, 1)


class PartitionSet:
    """Precomputed indicator matrices for every nontrivial partition."""

    def __init__(self, n):
        self.n = n
        self.items = []
        for part in partitions(n):
            m = max(part) + 1
            if m < 2 or m >= n:  # skip 1 block and the micro partition itself
                continue
            S = np.zeros((n, m))
            S[np.arange(n), part] = 1.0
            sizes = S.sum(axis=0)
            self.items.append(
                {
                    "part": part,
                    "m": m,
                    "S": S,
                    "sizes": sizes,
                    "equal_size": bool(np.all(sizes == sizes[0])),
                }
            )

    def macro_tpm(self, T, item):
        return (item["S"].T @ T @ item["S"]) / item["sizes"][:, None]

    def scan(self, T):
        """Exhaustive macro scan of one micro TPM."""
        micro = ei(T)
        rows = []
        for item in self.items:
            M = self.macro_tpm(T, item)
            e = ei(M)
            weighted = ei(M, weights=item["sizes"] / self.n)
            rows.append(
                {
                    "partition": list(item["part"]),
                    "blocks": item["m"],
                    "sizes": [int(s) for s in item["sizes"]],
                    "equal_size": item["equal_size"],
                    "ei_macro": e,
                    "delta": e - micro,
                    "effectiveness_macro": e / math.log2(item["m"]),
                    "ei_macro_size_weighted": weighted,
                    "delta_size_weighted": weighted - micro,
                }
            )
        best = max(rows, key=lambda r: r["ei_macro"])
        equal = [r for r in rows if r["equal_size"]]
        best_equal = max(equal, key=lambda r: r["ei_macro"]) if equal else None
        best_eff = max(rows, key=lambda r: r["effectiveness_macro"])
        return {
            "ei_micro": micro,
            "effectiveness_micro": micro / math.log2(self.n),
            "partitions_searched": len(rows),
            "fraction_partitions_beating_micro_raw": float(
                np.mean([r["delta"] > TOL for r in rows])
            ),
            "best_macro": best,
            "best_equal_size_macro": best_equal,
            "best_effectiveness_macro": best_eff,
            "max_delta_size_weighted_control": max(
                r["delta_size_weighted"] for r in rows
            ),
        }


def noisy_deterministic(f, n, p):
    """Deterministic map f on log2(n)-bit states, each output bit
    flipped independently with probability p."""
    k = int(round(math.log2(n)))
    assert 2**k == n
    T = np.zeros((n, n))
    for i in range(n):
        y = f(i)
        for j in range(n):
            d = bin(y ^ j).count("1")
            T[i, j] = (p**d) * ((1.0 - p) ** (k - d))
    return T


def cluster_tpm(eps):
    """4 states, 2 clusters. Stay in cluster w.p. 1-eps, else switch;
    uniform over the 2 states of the target cluster."""
    T = np.zeros((4, 4))
    for i in range(4):
        for j in range(4):
            T[i, j] = ((1.0 - eps) if j // 2 == i // 2 else eps) / 2.0
    return T


def natural_partition_ei(T, part):
    n = len(T)
    m = max(part) + 1
    S = np.zeros((n, m))
    S[np.arange(n), part] = 1.0
    sizes = S.sum(axis=0)
    M = (S.T @ T @ S) / sizes[:, None]
    return ei(M), M


def finite_sample_control(T, part, n_per_state, reps, rng):
    """Plug-in EI estimates from sampled transitions, fixed partition.
    Macro TPM is derived from the estimated micro TPM exactly as in
    the exact analysis, so this isolates estimation noise."""
    n = len(T)
    deltas = np.empty(reps)
    for r in range(reps):
        counts = np.stack(
            [rng.multinomial(n_per_state, T[i]) for i in range(n)]
        ).astype(float)
        That = counts / n_per_state
        macro_ei, _ = natural_partition_ei(That, part)
        deltas[r] = macro_ei - ei(That)
    return {
        "n_per_state": n_per_state,
        "reps": reps,
        "mean_delta_plugin": float(deltas.mean()),
        "sd_delta_plugin": float(deltas.std(ddof=1)),
        "fraction_delta_positive": float(np.mean(deltas > 0)),
    }


def main():
    rng = np.random.default_rng(20261229)
    ps4 = PartitionSet(4)
    ps8 = PartitionSet(8)
    ps6 = PartitionSet(6)

    systems = {}

    def add(name, T, pset, note):
        out = pset.scan(T)
        out["note"] = note
        systems[name] = out
        return out

    # Headline exact systems, swept over output noise p.
    majority = lambda i: 7 if bin(i).count("1") >= 2 else 0
    and3 = lambda i: 7 if i == 7 else 0
    copy2 = lambda i: 3 if i >= 2 else 0
    xor2 = lambda i: 3 if bin(i).count("1") % 2 else 0
    for p in [0.0, 0.05, 0.1, 0.2, 0.3, 0.5]:
        add(f"majority3_p{p}", noisy_deterministic(majority, 8, p), ps8,
            "3-bit voter: next state is all-majority bits, bit flips p")
        add(f"and3_p{p}", noisy_deterministic(and3, 8, p), ps8,
            "3-bit AND-copy: next state 111 only from 111, else 000, bit flips p")
    for p in [0.0, 0.05, 0.1, 0.2, 0.3]:
        add(f"copy2_p{p}", noisy_deterministic(copy2, 4, p), ps4,
            "2-bit copy of first bit to both bits, bit flips p")
        add(f"xor2_p{p}", noisy_deterministic(xor2, 4, p), ps4,
            "2-bit XOR-copy to both bits, bit flips p")
    for eps in [0.0, 0.1, 0.3, 0.5]:
        add(f"cluster4_eps{eps}", cluster_tpm(eps), ps4,
            "2-cluster Markov chain, switch prob eps, uniform within cluster")
    add("identity4", np.eye(4), ps4, "perfect memory, 4 states")
    add("identity8", np.eye(8), ps8, "perfect memory, 8 states")
    add("constant4", np.tile([1.0, 0, 0, 0], (4, 1)), ps4,
        "every state goes to state 0")

    # Analytic spot checks.
    h = lambda q: -(q * math.log2(q) + (1 - q) * math.log2(1 - q)) if 0 < q < 1 else 0.0
    checks = {
        "and3_p0_ei_micro_equals_h_1_over_8": abs(
            systems["and3_p0.0"]["ei_micro"] - h(1 / 8)
        ),
        "majority3_p0_ei_micro_equals_1": abs(systems["majority3_p0.0"]["ei_micro"] - 1.0),
        "copy2_p0_ei_micro_equals_1": abs(systems["copy2_p0.0"]["ei_micro"] - 1.0),
        "identity8_ei_micro_equals_3": abs(systems["identity8"]["ei_micro"] - 3.0),
        "constant4_ei_micro_equals_0": abs(systems["constant4"]["ei_micro"]),
    }
    assert max(checks.values()) < 1e-12, checks

    # Theorem checks across every structured system above.
    max_equal_delta = max(
        s["best_equal_size_macro"]["delta"]
        for s in systems.values()
        if s["best_equal_size_macro"] is not None
    )
    max_weighted_delta = max(
        s["max_delta_size_weighted_control"] for s in systems.values()
    )
    assert max_equal_delta <= 1e-9, max_equal_delta
    assert max_weighted_delta <= 1e-9, max_weighted_delta

    # Random TPM ensembles, n=6, exhaustive partitions (202 each).
    ensembles = {}
    for alpha in [0.3, 1.0, 3.0]:
        best_deltas, frac_beat, equal_deltas = [], [], []
        for _ in range(100):
            T = rng.dirichlet(np.full(6, alpha), size=6)
            out = ps6.scan(T)
            best_deltas.append(out["best_macro"]["delta"])
            frac_beat.append(out["fraction_partitions_beating_micro_raw"])
            if out["best_equal_size_macro"] is not None:
                equal_deltas.append(out["best_equal_size_macro"]["delta"])
        ensembles[f"dirichlet_alpha{alpha}_n6"] = {
            "systems": 100,
            "partitions_per_system": ps6.items.__len__(),
            "mean_best_delta": float(np.mean(best_deltas)),
            "median_best_delta": float(np.median(best_deltas)),
            "max_best_delta": float(np.max(best_deltas)),
            "fraction_systems_any_partition_beats_micro": float(
                np.mean(np.array(best_deltas) > TOL)
            ),
            "mean_fraction_partitions_beating_micro": float(np.mean(frac_beat)),
            "max_best_equal_size_delta": float(np.max(equal_deltas)),
        }
        assert ensembles[f"dirichlet_alpha{alpha}_n6"]["max_best_equal_size_delta"] <= 1e-9

    # Finite-sample noise control on fixed natural partitions.
    and_part = [0, 0, 0, 0, 0, 0, 0, 1]
    maj_part = [0 if bin(i).count("1") < 2 else 1 for i in range(8)]
    finite = {}
    for label, T, part in [
        ("and3_p0.1_natural", noisy_deterministic(and3, 8, 0.1), and_part),
        ("majority3_p0.1_natural", noisy_deterministic(majority, 8, 0.1), maj_part),
    ]:
        exact_macro, _ = natural_partition_ei(T, part)
        finite[label] = {
            "exact_ei_micro": ei(T),
            "exact_ei_macro_natural": exact_macro,
            "exact_delta": exact_macro - ei(T),
            "plugin": [
                finite_sample_control(T, part, n, 2000, rng)
                for n in [50, 200, 1000]
            ],
        }

    results = {
        "accounting": "solved 0, claims 0, spent $0, earned $0, AI help declared",
        "definition": (
            "EI = I(X_t; X_{t+1}) in bits under uniform intervention; "
            "macro TPM M = D^-1 S^T T S for a partition of micro states"
        ),
        "analytic_checks_abs_error": checks,
        "theorem_checks": {
            "max_best_equal_size_delta_structured": max_equal_delta,
            "max_size_weighted_delta_structured": max_weighted_delta,
            "statement": (
                "Equal-size partitions and the size-weighted intervention "
                "both reproduce the micro-uniform intervention, so raw "
                "macro EI cannot exceed micro EI (data processing). "
                "Exhaustive search confirms delta <= 0 up to 1e-9."
            ),
        },
        "systems": systems,
        "random_ensembles": ensembles,
        "finite_sample_control": finite,
    }
    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(results, fh, indent=2)

    # Compact console summary.
    for name, s in systems.items():
        b = s["best_macro"]
        print(
            f"{name:22s} EI_micro={s['ei_micro']:.6f} eff={s['effectiveness_micro']:.4f} "
            f"best_macro={b['ei_macro']:.6f} delta={b['delta']:+.6f} "
            f"sizes={b['sizes']} frac_beat={s['fraction_partitions_beating_micro_raw']:.3f} "
            f"best_equal_delta={s['best_equal_size_macro']['delta']:+.6f} "
            f"weighted_ctrl_max={s['max_delta_size_weighted_control']:+.2e}"
        )
    for name, e in ensembles.items():
        print(name, {k: (round(v, 6) if isinstance(v, float) else v)
                     for k, v in e.items()})
    for name, f in finite.items():
        print(name, "exact_delta", round(f["exact_delta"], 6),
              [(x["n_per_state"], round(x["sd_delta_plugin"], 6),
                round(x["fraction_delta_positive"], 3)) for x in f["plugin"]])
    print("theorem max equal-size delta", max_equal_delta)
    print("theorem max size-weighted delta", max_weighted_delta)


if __name__ == "__main__":
    main()
