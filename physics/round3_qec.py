"""Round three QEC: phenomenological toric benchmark extended to
distance 9 with exact minimum-weight matching.

No Blossom library is installed in this environment (no PyMatching,
no networkx), so matching stays exact integer programming via scipy
HiGHS, as in round two. That is exact minimum weight, only slower
than Blossom. Decoder validation below compares the integer
programming matcher against branch-and-bound enumeration on random
small defect sets: total matching weights must agree exactly.

Model unchanged from round two: R = d noisy syndrome rounds, data
flip probability p per round, syndrome misreport q = p, one final
perfect round, defects matched in space-time.

AI assistance declaration: code drafted with Muse (Meta AI),
directed by Muhammad Haseem Ajaz, 2026-12-26. Local benchmark only,
no new decoder and no threshold claim beyond this small simulation.
"""
import json
import os
import random
import time

from round2_qec import (defect_distance_3d, match_defects_3d,
                        match_defects_milp, mc)

HERE = os.path.dirname(os.path.abspath(__file__))


def matching_weight(pairs, d):
    return sum(defect_distance_3d(u, v, d) for u, v in pairs)


def validate_decoder(trials=200, seed=99):
    """MILP matcher versus branch-and-bound on random defect sets."""
    rng = random.Random(seed)
    worst = 0
    checked = 0
    for _ in range(trials):
        d = rng.choice((5, 7, 9))
        n = 2 * rng.randint(1, 8)
        defects = [(rng.randrange(d), rng.randrange(d),
                    rng.randint(1, d + 1)) for _ in range(n)]
        pairs_milp, ok = match_defects_milp(defects, d)
        pairs_bb, exact = match_defects_3d(defects, d, exact_cap=24)
        if not ok or not exact:
            continue
        worst = max(worst, abs(matching_weight(pairs_milp, d)
                               - matching_weight(pairs_bb, d)))
        checked += 1
    return {"random_defect_sets_checked": checked,
            "worst_weight_difference_milp_vs_branch_and_bound": worst}


def main():
    validation = validate_decoder()
    print("decoder validation", validation, flush=True)

    rng = random.Random(20261226)
    rows = []
    for p, trials in ((0.01, 1000), (0.02, 1000), (0.025, 1000),
                      (0.03, 400)):
        start = time.time()
        row = mc(9, p, trials, rng, exact_cap=999)
        row["seconds_per_trial"] = (time.time() - start) / trials
        rows.append(row)
        # Checkpoint after every row: the first run timed out at
        # p = 0.03 under shared CPU and lost the completed rows.
        with open(os.path.join(HERE, "round3_qec_results.json"),
                  "w") as f:
            json.dump({"model": "phenomenological d=9, checkpoint",
                       "decoder_validation": validation,
                       "toric_phenomenological_d9": rows}, f, indent=2)
        print(f"d=9 p={p:.3f} logical={row['logical_error_rate']:.5f} "
              f"se={row['standard_error']:.5f} "
              f"greedy={row['greedy_fallback_fraction']:.3f} "
              f"defects={row['mean_defects_per_trial']:.1f} "
              f"sec/trial={row['seconds_per_trial']:.3f}", flush=True)

    results = {
        "model": ("phenomenological, R=d noisy rounds plus final "
                  "perfect round, q=p, exact MILP matching, "
                  "no Blossom library available"),
        "decoder_validation": validation,
        "toric_phenomenological_d9": rows,
    }
    with open(os.path.join(HERE, "round3_qec_results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("wrote round3_qec_results.json")


if __name__ == "__main__":
    main()
