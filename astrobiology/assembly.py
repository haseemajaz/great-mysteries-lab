"""Assembly-index style computation for short strings. Candidate only.

AI declared: Muse (Meta AI) wrote this code under Haseem direction.
Accounting: solved 0, claims 0, spent $0, earned $0.
No life-detection claim is made or implied.

Model (string analogue, NOT molecular assembly index):
  Blocks start as the single symbols present in the target string.
  One step joins two existing blocks (reuse is free, blocks are kept)
  if the concatenation occurs as a substring of the target.
  Assembly steps = minimum joins to first build the whole target.
Exact by BFS over block sets (bitmask) for short strings. For longer
strings only a greedy valid pathway (upper bound) and simple lower
bounds are reported, labelled as bounds. This differs from molecular
assembly index (molecular graphs, Marshall et al.); values here must
not be quoted as molecular assembly indices.
"""
import json, math, random, statistics
from collections import Counter, deque
from pathlib import Path

def assembly_steps_exact(s):
    n = len(s)
    if n <= 1:
        return 0
    subs = sorted({s[i:j] for i in range(n) for j in range(i + 1, n + 1)})
    idx = {t: k for k, t in enumerate(subs)}
    joins = []
    for t in subs:
        for m in range(1, len(t)):
            joins.append(((1 << idx[t[:m]]) | (1 << idx[t[m:]]), 1 << idx[t]))
    start = 0
    for ch in set(s):
        start |= 1 << idx[ch]
    goal = 1 << idx[s]
    seen = {start}
    q = deque([(start, 0)])
    while q:
        state, d = q.popleft()
        for need, res in joins:
            if state & res or state & need != need:
                continue
            if res == goal:
                return d + 1
            ns = state | res
            if ns not in seen:
                seen.add(ns)
                q.append((ns, d + 1))
    raise RuntimeError("unreachable")

def greedy_upper_bound(s):
    """Valid pathway count: repeatedly build the buildable substring with
    the highest occurrence count times length, until target is buildable."""
    n = len(s)
    built = set(s)
    steps = 0
    occ = Counter(s[i:j] for i in range(n) for j in range(i + 2, n + 1))
    while s not in built:
        def buildable(t):
            return any(t[:m] in built and t[m:] in built for m in range(1, len(t)))
        if buildable(s):
            built.add(s); steps += 1; break
        cands = [t for t in occ if t not in built and buildable(t)]
        assert cands
        best = max(cands, key=lambda t: (occ[t] * len(t), len(t)))
        built.add(best); steps += 1
    # A left to right pathway always gives n-1, so cap the bound there.
    return min(steps, n - 1)

def summarise(vals):
    vals = sorted(vals)
    return {"n": len(vals), "mean": round(statistics.mean(vals), 4),
            "sd": round(statistics.pstdev(vals), 4), "min": vals[0],
            "median": statistics.median(vals), "max": vals[-1],
            "histogram": {str(k): v for k, v in sorted(Counter(vals).items())}}

def main():
    known = {"a": 0, "aa": 1, "aaa": 2, "aaaa": 2, "aaaaaaaa": 3,
             "ab": 1, "abab": 2, "abababab": 3, "abcd": 3,
             "abcdefgh": 7, "abcabc": 3, "ab" * 6: 4, "abc" * 4: 4}
    checks = {s: {"expected": e, "got": assembly_steps_exact(s)}
              for s, e in known.items()}
    assert all(v["expected"] == v["got"] for v in checks.values()), checks
    # Greedy bound must never beat exact on the known cases.
    for s, e in known.items():
        assert greedy_upper_bound(s) >= e, s

    rng = random.Random(20261229)
    ensembles = {}
    plan = [("ab", "alphabet2", 8), ("ab", "alphabet2", 9),
            ("acgt", "alphabet4", 8),
            ("acdefghiklmnpqrstvwy", "alphabet20", 8)]
    for alphabet, label, length in plan:
        vals, shuffled = [], []
        for _ in range(50):
            s = "".join(rng.choice(alphabet) for _ in range(length))
            v = assembly_steps_exact(s)
            assert math.ceil(math.log2(length)) <= v <= length - 1
            vals.append(v)
            t = list(s); rng.shuffle(t)
            shuffled.append(assembly_steps_exact("".join(t)))
        ensembles[f"random_{label}_len{length}"] = summarise(vals)
        ensembles[f"shuffled_same_composition_{label}_len{length}"] = summarise(shuffled)

    templates = {}
    for name, s in [("periodic_ab_len12", "ab" * 6),
                    ("periodic_abc_len12", "abc" * 4),
                    ("periodic_abcd_len12", "abcd" * 3),
                    ("one_mutation_ab_len12", "ab" * 5 + "aa"),
                    ("tandem_repeat_len12", "acgtac" * 2)]:
        templates[name] = {"string": s, "exact_steps": assembly_steps_exact(s)}

    longer = {}
    for alphabet, label in [("acgt", "alphabet4"),
                            ("acdefghiklmnpqrstvwy", "alphabet20")]:
        for length in (16, 24, 32):
            ub = [greedy_upper_bound("".join(rng.choice(alphabet)
                                             for _ in range(length)))
                  for _ in range(30)]
            longer[f"random_{label}_len{length}"] = {
                "greedy_upper_bound": summarise(ub),
                "lower_bound_ceil_log2_n": math.ceil(math.log2(length)),
                "trivial_upper_bound_n_minus_1": length - 1,
                "exact": False}
    # Structured longer strings: greedy bound only, labelled as bound.
    for name, s in [("periodic_abcd_len32", "abcd" * 8),
                    ("tandem_repeat_len32", "acgtacgt" * 4)]:
        longer[name] = {"string": s, "greedy_upper_bound": greedy_upper_bound(s),
                        "lower_bound_ceil_log2_n": 5, "exact": False}

    out = {"accounting": {"solved": 0, "claims": 0, "spent_usd": 0, "earned_usd": 0},
           "ai_declared": "Muse (Meta AI), code and drafting; Haseem directs and approves claims",
           "model": "string analogue of assembly index; exact BFS for short strings, bounds only for longer; not molecular assembly index",
           "life_detection_claim": None,
           "exact_checks": checks, "seed": 20261229,
           "ensembles": ensembles, "templates": templates, "longer_bounds": longer}
    Path(__file__).with_name("results.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"exact_checks_pass": len(checks), "templates": templates,
                      "ensemble_means": {k: v["mean"] for k, v in ensembles.items()},
                      "longer": longer}, indent=2))

if __name__ == "__main__":
    main()
