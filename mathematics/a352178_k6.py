"""Exact k=6 swap local optimality attempt for OEIS A352178 odd 22-set.

S = odds -17..25, score 44. Rounds two to four proved no improving
swap of k = 1 to 5 elements over all integers. This script attempts
k = 6. Definitions as in a352178_k5.py: D2 is the 12 outside integers
with exactly 2 neighbours in S (every outside integer has at most 2),
pool is the 20 further integers from round three, U = D2 plus pool
has 32 elements, and gain of an added set X is its degree sum into S
plus its internal power-sum pairs. Removing 6 elements costs at
least 15 (exhaustive here), and the exact delta of a swap is
gain(X) minus pairs between X and the removed set minus removal
cost, so an improving 6-set X needs gain at least 16.

New steps for k = 6:

1. Six integers span at most 7 power-sum pairs. The power-sum graph
   has no 4-cycle (round four common-neighbour lemma). For a
   C4-free graph on 6 vertices with maximum degree Delta, neighbours
   of a maximum vertex induce a matching (a vertex there has at most
   one neighbour inside the neighbourhood, else that pair with the
   maximum vertex has two common neighbours), each remaining vertex
   has at most one neighbour in the neighbourhood (else a 4-cycle
   through the maximum vertex), so edges are at most
   Delta + floor(Delta/2) + (5-Delta) + C(5-Delta, 2), which is at
   most 7 for every Delta. Hence gain at least 16 forces degree sum
   at least 9, so X contains d >= 3 elements of D2 (degree sum is at
   most 6 + d). Also d <= 5: D2 internal edges form a matching of 3
   disjoint pairs (checked here), so d = 6 gives gain at most
   12 + 3 = 15.

2. Every element x of X satisfies deg_S(x) + internal degree of x
   in X at least 3, because deleting x leaves a 5-set of gain at
   most 13 (round four: gain at least 14 is impossible for 5-sets)
   and gain(X) is that gain plus the two terms. So non-D2 elements
   of X have internal degree at least 2, or at least 3 if their
   degree into S is 0.

3. Pool elements satisfy deg_S + neighbours in D2 at most 4
   (checked here; maximum at -25 and -23). An outside integer y not
   in U satisfies deg_S(y) + neighbours in D2 at most 1: degree 1
   plus a D2 neighbour would put y in the pool, and degree 0 plus
   two D2 neighbours would also put y in the pool, by the pool
   definition. Define pool2 as outside integers not in U that have
   degree at least 1 into S and a neighbour in U, or at least two
   neighbours in U. Pool2 is finite by the power-difference bound:
   y = Q - a with y + u a power of two bounds Q through the fixed
   difference, and two neighbours in U bound y the same way. The
   script enumerates pool2 from powers up to 512, which covers the
   bounds |u - a| <= 102 and |u1 - u2| <= 130 for u in U, a in S.
   Claim: an improving X lies inside U2 = U plus pool2.
   - d = 5: one non-D2 element y, gain = 10 + deg_S(y) + e(D2 part)
     + neighbours of y in the D2 part, with e(D2 part) at most 2,
     so deg_S(y) + D2 neighbours at least 4, impossible outside U
     by the bound 1. So y is in U.
   - d = 4: two non-D2 elements. Gain at least 16 with e(D2 part)
     at most 2 forces the sum over both of deg_S + D2 neighbours,
     plus the possible edge between them, to be at least 6. Two
     elements outside U give at most 1 + 1 + 1 = 3. One outside U
     and one in the pool give at most 1 + 4 + 1 = 6, so equality
     holds and the outside element is adjacent to the pool element,
     which puts it in pool2 (degree 1 adjacent to U, or degree 0
     with a D2 neighbour and a pool neighbour, two neighbours in U).
   - d = 3: three non-D2 elements. An element y outside U has
     internal degree at least 2 with no D2 neighbours if deg_S(y)
     is 1, or at least 3 with at most one D2 neighbour if deg_S(y)
     is 0, so in both cases y is adjacent to both other non-D2
     elements. If all three are outside U, gain is at most
     6 + 3 + 1 + 3 = 13 (D2 degree sum 6, deg_S plus D2 neighbours
     at most 1 per outside element, e(D2 part) at most 1, internal
     edges among the three at most 3), not
     improving. Otherwise y is adjacent to a pool element and lies
     in pool2 as in the d = 4 case.

4. All 6-subsets of U2 are enumerated exactly by a352178_k6.c.
   Every subset with gain at least 16 is then checked in this
   script against all 74,613 removal sets with the exact delta
   formula, and the best swap is recounted by direct scoring. If
   the best delta is at most 0, no improving 6-swap exists over all
   integers. Scope: local optimality at k = 6 only, combined with
   earlier rounds k = 1 to 6. This does not prove a(22) = 44.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-27. No public claim.
"""
import itertools
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = list(range(-17, 26, 2))


def pw(v):
    return v > 0 and (v & (v - 1)) == 0


def score(s):
    return sum(1 for a, b in itertools.combinations(s, 2) if pw(a + b))


def deg_s(x):
    return sum(1 for a in S if a != x and pw(x + a))


def main():
    assert score(S) == 44
    k5 = json.loads((HERE / "a352178_k5.json").read_text())
    deg2 = k5["degree_2_outside_candidates"]
    pool = k5["pool"]
    universe = sorted(set(deg2) | set(pool))
    assert len(deg2) == 12 and len(universe) == 32
    # Recheck the facts the reduction uses.
    assert all(deg_s(x) == 2 for x in deg2)
    d2_edges = [(a, b) for a, b in itertools.combinations(deg2, 2)
                if pw(a + b)]
    assert len(d2_edges) == 3
    assert len({v for e in d2_edges for v in e}) == 6  # matching
    pool_bound = max(
        deg_s(x) + sum(1 for y in deg2 if pw(x + y)) for x in pool)
    assert pool_bound <= 4, pool_bound

    removal = []
    for rem in itertools.combinations(S, 6):
        cost = sum(deg_s(u) for u in rem) - score(rem)
        removal.append((rem, cost))
    min_cost = min(c for _, c in removal)
    assert min_cost == 15, min_cost

    # Enumerate pool2 from powers up to 512 (bounds in docstring).
    s_set, u_set = set(S), set(universe)
    pool2 = set()
    for p in [1 << i for i in range(10)]:
        for a in S:
            y = p - a
            if y not in s_set and y not in u_set and any(
                    pw(y + u) for u in universe):
                pool2.add(y)
        for u in universe:
            y = p - u
            if y not in s_set and y not in u_set and sum(
                    pw(y + uu) for uu in universe) >= 2:
                pool2.add(y)
    pool2 = sorted(pool2)
    universe2 = sorted(u_set | set(pool2))

    uni_path = HERE / "a352178_k6_universe.txt"
    uni_path.write_text(
        f"{len(universe2)}\n" + "".join(
            f"{x} {deg_s(x)}\n" for x in universe2))
    subprocess.run(["gcc", "-O2", "-std=c11", "-Wall", "-Wextra",
                    "-o", "a352178_k6", "a352178_k6.c"],
                   cwd=HERE, check=True)
    out = subprocess.run(["./a352178_k6", uni_path.name], cwd=HERE,
                         capture_output=True, text=True, check=True)
    hits = []
    summary = None
    for line in out.stdout.splitlines():
        parts = line.split()
        if parts[0] == "hit":
            gain = int(parts[1].split("=")[1])
            hits.append((gain, [int(v) for v in parts[2:]]))
        elif parts[0] == "summary":
            summary = line
    print(summary)
    print(f"pool2 size {len(pool2)}, universe2 size {len(universe2)}, "
          f"hits {len(hits)}")

    # Exact delta for every hit against every removal set, with an
    # independent gain recount in plain Python.
    best_delta = None
    best_example = None
    for gain, x_set in hits:
        recount = sum(deg_s(x) for x in x_set) + score(x_set)
        assert recount == gain, (x_set, gain, recount)
        for rem, cost in removal:
            cross = sum(1 for x in x_set for u in rem if pw(x + u))
            delta = gain - cross - cost
            if best_delta is None or delta > best_delta:
                best_delta = delta
                best_example = [list(rem), x_set]
    if best_example is not None:
        rem, x_set = best_example
        new_set = sorted((set(S) - set(rem)) | set(x_set))
        direct = score(new_set) - 44
        assert direct == best_delta, (direct, best_delta)
    else:
        direct = None

    result = {
        "set": S, "score": 44, "k": 6,
        "min_removal_cost": min_cost,
        "degree_2_outside_candidates": deg2,
        "d2_internal_edges": [list(e) for e in d2_edges],
        "pool_deg_plus_d2_neighbours_max": pool_bound,
        "pool2": pool2,
        "universe2_size": len(universe2),
        "c_enumeration_summary": summary,
        "hits_gain_at_least_16": [
            {"gain": g, "x": x} for g, x in hits],
        "removal_sets_checked_per_hit": len(removal),
        "best_delta_over_hits": best_delta,
        "best_example_remove_add": best_example,
        "direct_recount_delta": direct,
        "proved_no_improving_6_swap": (
            best_delta is not None and best_delta <= 0),
        "scope": ("Exact over all integers by the finite reduction in "
                  "the module docstring, if best delta is at most 0. "
                  "Local optimality at k=6 only; a(22)=44 is not "
                  "proved, a better set differing in 7 or more "
                  "elements is not ruled out."),
    }
    (HERE / "a352178_k6.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
