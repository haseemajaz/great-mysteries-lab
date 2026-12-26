"""Synthesizability filter, round 2 campaign test.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Screening only, no synthesis
instructions.

Prospective-style test, honestly labelled: the three hard gates were
found post hoc in Di Gianluca et al. 2026, so applying them to other
published campaigns is a consistency check, not prospective validation.
Only aggregate facts stated in the sources checked 2026-12-26 are
encoded. Missing fields stay missing and lower confidence.
"""
import json
import os

from synthesizability import score_candidate

CAMPAIGNS = [
    {
        "name": "Di Gianluca 2026, passes all three gates",
        "low_disorder": True, "below_oqmd_hull": True,
        "dynamically_stable": True,
        "attempted": 11, "formed": 8,
        "note": "Source campaign for the gates, post hoc. 8 of 11 formed.",
    },
    {
        "name": "Di Gianluca 2026, fails at least one gate",
        "low_disorder": False, "below_oqmd_hull": True,
        "dynamically_stable": True,
        "attempted": 23, "formed": 0,
        "note": "Representative encoding only. None of the 23 formed.",
    },
    {
        "name": "Gautier et al. ABX 18-electron campaign, aggregate",
        "low_disorder": True, "below_oqmd_hull": True,
        "attempted": 16, "formed": 15,
        "note": "Pre-filtered by family, 18 valence electrons, large "
                "margin below hull, mostly low disorder probability. "
                "Dynamical stability not stated in source checked, so "
                "confidence is medium. 15 of 16 formed in predicted "
                "ordered structure at unreported compositions.",
    },
    {
        "name": "Narayan et al. sulfide and selenide campaign, aggregate",
        "attempted": 15, "formed": 0,
        "note": "No gate fields stated in source checked. Score is "
                "provisional by design. None of 15 candidates formed.",
    },
    {
        "name": "Montoya et al. oxide campaign, aggregate",
        "attempted": 6, "formed": 0,
        "note": "New compounds in 1 of 6 predicted ternary systems, and "
                "not the predicted ones, so formed counts predicted "
                "structures only. No gate fields stated in source.",
    },
    {
        "name": "A-Lab corrected campaign, aggregate",
        "below_oqmd_hull": True,
        "attempted": 57, "formed": 36,
        "note": "Targets from Materials Project and GNoME phase "
                "stability data. Corrected 2026 headline 36 of 57, "
                "new to platform not necessarily new to science. "
                "Critique: many products likely compositionally "
                "disordered versions of predicted ordered compounds, "
                "exactly the disorder risk gate 1 exists to flag. "
                "Disorder and phonon fields not stated per target in "
                "sources checked.",
    },
]

SOURCES = [
    "https://hub.valency.io/works/W_stppb9ts_v1",
    "https://molastria.com/read/chem-ml/frontier.en.html",
    "https://cy2ai.com/lab-in-the-loop/",
]


def main():
    results = []
    for c in CAMPAIGNS:
        scored = score_candidate(c)
        scored["attempted"] = c["attempted"]
        scored["formed_predicted_structure"] = c["formed"]
        scored["formed_rate"] = round(c["formed"] / c["attempted"], 4)
        results.append(scored)
    payload = {
        "test_type": "consistency check on published campaigns, not "
                     "prospective validation. Gates were found post hoc "
                     "in Di Gianluca 2026.",
        "sources_checked_2026_12_26": SOURCES,
        "results": results,
        "reading": "Campaigns pre-filtered for large hull margin and low "
                   "disorder formed at high rate, 15 of 16. Unfiltered "
                   "or weakly filtered campaigns formed at low rate, "
                   "0 of 15 and 0 of 6 predicted structures. A-Lab "
                   "shows the failure mode the disorder gate targets: "
                   "disordered variants counted as ordered successes. "
                   "Pass rate of the full three-gate filter on a fresh "
                   "candidate list is still unmeasured.",
        "ai_declaration": "Directed by Muhammad Haseem Ajaz. AI assistance "
                          "from Muse (Meta AI) was used for literature "
                          "search, code and computation. Errors are ours.",
    }
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "synthesizability_round2_results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    for r in results:
        print(f"{r['name']}: score {r['score_out_of_100']} "
              f"confidence {r['confidence']} gates {r['hard_gates_passed']} "
              f"formed {r['formed_predicted_structure']}/{r['attempted']} "
              f"({r['formed_rate']:.1%})")
    print("written", out)


if __name__ == "__main__":
    main()
