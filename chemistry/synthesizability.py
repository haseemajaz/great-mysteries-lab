"""Synthesizability filter scorecard for predicted materials.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Screening only. This code ranks
candidates for expert review. It gives no synthesis instructions.

Criteria encoded from the literature checked 2026-12-26:

Hard gates, from Di Gianluca et al. 2026, Experimental Evaluation of
High-Throughput Structure Predictions: of 34 predicted ternary compounds
tried by arc melting, only 8 formed. Eleven targets met all three of
predicted site-disorder probability below 0.2, energy below the OQMD
hull, and dynamical stability. Eight of those eleven formed, and none
of the other 23 did. The criteria were found after the results were in
and have not yet been tested prospectively, so they are treated here
as a strong filter, not as a law.

Soft criteria: energy above hull at or below 100 meV per atom, lowest
phonon frequency at or above -0.1 THz, agreement between databases on
below-hull status, and route suitability for the intended method.
Metastable and phonon-unstable materials can still sometimes be made,
so soft failures lower the score instead of deleting the candidate.

Missing fields are allowed. The score is renormalised over known
criteria and a confidence flag reports how much was actually known.
Exact numeric values are never invented for literature examples: where
only a qualitative fact is known, the boolean field is used instead.
"""
import argparse
import csv
import json


def as_bool(v):
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in ("1", "true", "yes", "y")


def as_float(v):
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def score_candidate(c):
    """Return score 0 to 100, verdict, reasons, and confidence."""
    reasons = []
    earned = 0.0
    possible = 0.0
    hard_pass = []
    hard_known = 0

    # Hard gate 1: site disorder probability below 0.2 (30 points).
    p = as_float(c.get("p_disorder"))
    low_disorder = as_bool(c.get("low_disorder"))
    if p is not None:
        low_disorder = p < 0.2
    if low_disorder is not None:
        hard_known += 1
        hard_pass.append(low_disorder)
        possible += 30
        if low_disorder:
            earned += 30
            reasons.append("pass: low predicted site disorder")
        else:
            reasons.append("fail: predicted site disorder not below 0.2")

    # Hard gate 2: below the OQMD hull (30 points).
    delta = as_float(c.get("delta_h_minus_c_mev_per_atom"))
    below = as_bool(c.get("below_oqmd_hull"))
    if delta is not None:
        below = delta < 0
    if below is not None:
        hard_known += 1
        hard_pass.append(below)
        possible += 30
        if below:
            earned += 30
            reasons.append("pass: below OQMD hull")
        else:
            reasons.append("fail: not below OQMD hull")

    # Hard gate 3: dynamical stability, no imaginary phonon modes (25).
    dyn = as_bool(c.get("dynamically_stable"))
    min_phonon = as_float(c.get("min_phonon_thz"))
    if dyn is None and min_phonon is not None:
        dyn = min_phonon >= -0.1
    if dyn is not None:
        hard_known += 1
        hard_pass.append(dyn)
        possible += 25
        if dyn:
            earned += 25
            reasons.append("pass: dynamically stable")
        else:
            reasons.append("fail: imaginary phonon modes predicted")

    # Soft: energy above hull at or below 100 meV per atom (5 points).
    ehull = as_float(c.get("e_above_hull_mev_per_atom"))
    if ehull is not None:
        possible += 5
        if ehull <= 100:
            earned += 5
            reasons.append("soft pass: energy above hull at most 100 meV per atom")
        else:
            reasons.append("soft fail: energy above hull over 100 meV per atom")

    # Soft: databases agree it is below hull (5 points).
    agree = as_float(c.get("databases_below_hull"))
    total_db = as_float(c.get("databases_total"))
    if agree is not None and total_db:
        possible += 5
        if agree == total_db:
            earned += 5
            reasons.append("soft pass: all databases place it below hull")
        elif agree > 0:
            earned += 2.5
            reasons.append("soft partial: databases disagree on hull status")
        else:
            reasons.append("soft fail: no database places it below hull")

    # Soft: suitable for the intended synthesis route (5 points).
    route = as_bool(c.get("route_suitable"))
    if route is not None:
        possible += 5
        if route:
            earned += 5
            reasons.append("soft pass: suitable for intended route")
        else:
            reasons.append("soft fail: not suitable for intended route")

    score = round(100.0 * earned / possible, 1) if possible else None
    confidence = "high" if hard_known == 3 else \
        "medium" if hard_known == 2 else "low"

    if hard_known == 3 and all(hard_pass):
        verdict = "priority: passes all three 2026 filter criteria"
    elif hard_known == 3 and sum(hard_pass) == 2:
        verdict = "borderline: fails one filter criterion, expert review"
    elif hard_known == 3:
        verdict = "reject for now: fails two or more filter criteria"
    else:
        verdict = "insufficient data: score is provisional"
    return {
        "name": c.get("name", "unnamed"),
        "score_out_of_100": score,
        "verdict": verdict,
        "confidence": confidence,
        "hard_gates_passed": f"{sum(hard_pass)} of {hard_known} known",
        "reasons": reasons,
        "note": c.get("note", ""),
    }


# Worked examples from the literature. Only facts stated in the sources
# checked on 2026-12-26 are encoded. No exact values are invented.
LITERATURE_EXAMPLES = [
    {
        "name": "Di Gianluca 2026, aggregate: passes all three criteria",
        "low_disorder": True, "below_oqmd_hull": True,
        "dynamically_stable": True,
        "note": "11 of 34 targets. 8 formed, 3 did not. Filter raises the "
                "hit rate, it does not guarantee formation.",
    },
    {
        "name": "Di Gianluca 2026, aggregate: fails at least one criterion",
        "low_disorder": False, "below_oqmd_hull": True,
        "dynamically_stable": True,
        "note": "Representative of the 23 targets outside the filter. "
                "None of the 23 formed by arc melting in that study.",
    },
    {
        "name": "LaNiSi3 and GdFeGe3 pattern",
        "low_disorder": True, "below_oqmd_hull": True,
        "dynamically_stable": False,
        "note": "Low disorder probability and well below hull, but every "
                "below-hull structure dynamically unstable. Separated "
                "into other phases. Dynamical stability is not optional.",
    },
    {
        "name": "YCoSi3 predicted structure",
        "dynamically_stable": False,
        "note": "Predicted I4mm structure has imaginary phonon modes. A "
                "Cmmm polymorph about 8 meV per atom higher in OQMD has "
                "none, and that polymorph formed. Polymorph rescue is "
                "real: score the polymorph, not only the ground state.",
    },
    {
        "name": "YCoSi",
        "dynamically_stable": True,
        "note": "Both the predicted P4/nmm structure and the known Pnma "
                "structure that formed are dynamically stable, so phonon "
                "calculations alone do not predict which structure forms.",
    },
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", help="candidate CSV to score")
    ap.add_argument("--examples", action="store_true",
                    help="score the literature worked examples")
    ap.add_argument("--out", default="synthesizability_results.json")
    args = ap.parse_args()

    candidates = []
    if args.examples:
        candidates.extend(LITERATURE_EXAMPLES)
    if args.csv:
        with open(args.csv, newline="", encoding="utf-8") as f:
            candidates.extend(list(csv.DictReader(f)))
    if not candidates:
        ap.error("give --csv and/or --examples")

    results = [score_candidate(c) for c in candidates]
    payload = {
        "criteria": {
            "hard_gates": [
                "predicted site disorder probability below 0.2",
                "energy below the OQMD hull",
                "dynamically stable, no imaginary phonon modes",
            ],
            "soft": [
                "energy above hull at most 100 meV per atom",
                "databases agree on below-hull status",
                "suitable for the intended synthesis route",
            ],
            "evidence": "Di Gianluca et al. 2026: 8 of 11 passing all "
                        "three hard gates formed; 0 of 23 failing at "
                        "least one formed. Criteria found post hoc, "
                        "not yet prospectively tested.",
        },
        "results": results,
        "ai_declaration": "Directed by Muhammad Haseem Ajaz. AI assistance "
                          "from Muse (Meta AI) was used for literature "
                          "search, code and computation. Errors are ours.",
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
