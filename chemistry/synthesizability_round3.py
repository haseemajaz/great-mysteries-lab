"""Synthesizability filter, round 3 fresh-list application.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Screening only, no synthesis
instructions.

Fresh public list: List C candidate files from the synthesizability
source repository jhamlin-ufl/synthesizability at commit
1f4d2627772a8a9272423c5770f74d2b0011f4ef, fetched 2026-12-26 through
the GitHub connector listing plus browser.open of the raw files:
tables/lists/list_C_high_tc.csv (56 entries) and
tables/lists/list_C_arcmelt.csv (15 entries), with targets.csv naming
the 8 that were made. Rows below are transcribed from those files;
only mat_id, formula, e_above_hull, disorder_probability and Tc are
kept. The 63 entries not made are the prospective set: scoring them
now, before outcomes, is the prospective-style test round 2 asked for.

Honest limits, stated in the output: this list was pre-filtered by its
authors for P_disorder below 0.2 and on the Alexandria PBEsol hull, so
gate 1 passes by construction and gate 2 is Alexandria hull, not the
OQMD hull of the original filter. Dynamical stability is not a column;
a computed Allen-Dynes Tc from phonon data is used only as a weak
proxy and flagged. The pass rate therefore measures consistency of
the filter with a pre-filtered list, not discrimination on a raw list.
A raw unfiltered candidate pool with all three fields was not found
publicly accessible this round.
"""
import hashlib
import json
import os

from synthesizability import score_candidate

# mat_id, formula, tc_010, e_above_hull, disorder_probability, source
HIGH_TC = [
    ("agm002254632", "B2NbNi2", 39.826, 0.0, 0.030738397661091),
    ("agm002290554", "CaN2Nb", 19.305, 0.0, 0.0074865144120037),
    ("agm002859914", "Mn2N4Na2", 18.565, 0.0, 0.0446256231563696),
    ("agm002858190", "Cs2Mn2N4", 14.558, 0.0, 0.0122746670932164),
    ("agm002290555", "CaN2Ta", 13.273, 0.0, 0.0074272452149943),
    ("agm002164726", "NNi3Zn", 11.279, 0.0, 0.1892665555160233),
    ("agm003636380", "C2ScW", 11.076, 0.0, 0.0219806320539681),
    ("agm002140304", "CCdNi3", 9.496, 0.0, 0.1119022125837421),
    ("agm003187132", "C2LaRu", 9.167, 0.0, 0.0028901589761889),
    ("agm003468466", "Ba2O5Ru", 8.714, 0.0, 0.0063295568177085),
    ("agm002162762", "MnTe2Zr6", 8.432, 0.0, 0.1209430323932194),
    ("agm002166238", "NaS2Zr", 7.452, 0.0, 0.0265996851164931),
    ("agm002259378", "CInNi3", 7.373, 0.0, 0.1106296159052491),
    ("agm003206389", "O2Pd2Ti6", 6.464, 0.0, 0.0498833022391672),
    ("agm001276690", "GeOsTa", 6.434, 0.0, 0.0220503746964319),
    ("agm002178989", "Ir4P4Sc4", 6.243, 0.0, 0.0122401517576939),
    ("agm002158905", "LiS2Zr", 5.527, 0.0, 0.1202786340562292),
    ("agm002346649", "AuNNi3", 4.952, 0.0, 0.1823051249441198),
    ("agm002305607", "HfNiP", 4.593, 0.0, 0.0129623311409875),
    ("agm002194296", "RuSb2Zr6", 4.586, 0.0, 0.1650320032029464),
    ("agm002225524", "NaTe2Zr", 4.529, 0.0, 0.0059163800194722),
    ("agm002232833", "Co2Lu2P2", 4.271, 0.0, 0.0096071380780765),
    ("agm002202008", "C4Cr2Sc2", 4.15, 0.0, 0.0490192056790404),
    ("agm002178834", "La2P2Rh2", 3.868, 0.0, 0.0173456828360775),
    ("agm002164715", "Mo2N2Nb2", 3.692, 0.0, 0.0521378305449196),
    ("agm002258145", "C4Lu2Nb2", 3.544, 0.0, 0.0184025638541199),
    ("agm002322176", "Bi2TiZr6", 3.435, 0.0, 0.1629151458271353),
    ("agm002139855", "C2As2Zr4", 3.382, 0.0, 0.0115237705748865),
    ("agm002300315", "La3OPb", 3.17, 0.0, 0.021914190223238),
    ("agm002240836", "CaRhSi3", 3.164, 0.0, 0.0453888381796133),
    ("agm002304892", "La3OSn", 3.156, 0.0, 0.020677769596838),
    ("agm002239979", "CaNi3Si2", 3.125, 0.0, 0.1558460435408659),
    ("agm002535265", "La3MgN", 3.089, 0.0, 0.0140751752797174),
    ("agm003232004", "Al8N4Nb12", 3.011, 0.0, 0.047921056386548),
    ("agm002364007", "Cs2O6Rh2", 2.988, 0.0, 0.0094929328006635),
    ("agm002302756", "Cs2Ir2O6", 2.951, 0.0, 0.0134736730570471),
    ("agm003274506", "O6Ru2Sr", 2.94, 0.0, 0.0060069221046541),
    ("agm003186965", "Li2PPt", 2.79, 0.0, 0.0532629521458098),
    ("agm001413464", "CBeY", 2.727, 0.0, 0.0029465457313683),
    ("agm002139851", "C2As2Hf4", 2.716, 0.0, 0.0057176136510565),
    ("agm003108527", "La6N2Sb2", 2.652, 0.0, 0.0161390469521399),
    ("agm002164937", "N2Sn2Ti4", 2.618, 0.0, 0.0346567237941115),
    ("agm002911994", "Be2KP2", 2.565, 0.0, 0.0224785630346936),
    ("agm002158086", "LiMgPb2", 2.493, 0.0, 0.0322046624414853),
    ("agm003106828", "Bi2La6N2", 2.489, 0.0, 0.0086555429068078),
    ("agm003559561", "La4N3O", 2.461, 0.0, 0.0092072097938633),
    ("agm002911997", "Be2P2Rb", 2.436, 0.0, 0.0046896315888684),
    ("agm002136744", "C4B4Y2", 2.309, 0.0, 0.0075542476708531),
    ("agm003186694", "Rh2SbSc", 2.26, 0.0, 0.0280067658005346),
    ("agm002140438", "C2P2Ti4", 2.214, 0.0, 0.0160588947153798),
    ("agm002241057", "RhSi3Sr", 2.145, 0.0, 0.0354840837522783),
    ("agm002692968", "LiPd2Sb", 2.112, 0.0, 0.1695376274852772),
    ("agm002140619", "C2As2Ti4", 2.077, 0.0, 0.0168853713254818),
    ("agm002224396", "Ge2N2Ti4", 2.07, 0.0, 0.0142670956939688),
    ("agm002161208", "IrMgSb", 2.052, 0.0, 0.156087560217411),
    ("agm002316517", "RhSi3Y", 2.001, 0.0, 0.0111340403137246),
]
ARCMELT = [
    ("agm002316517", "RhSi3Y", 2.001, 0.0, 0.0111340403137246),
    ("agm002186783", "LaPtSi3", 0.751, 0.0, 0.089446912441899),
    ("agm002134131", "Al3Pd2Y", 0.656, 0.0, 0.037522059958479),
    ("agm003186429", "CoLaSi2", 0.314, 0.0, 0.0188928929084421),
    ("agm002316396", "CoSi3Y", 0.261, 0.0, 0.0116521593735845),
    ("agm002355711", "Fe2La2Si2", 0.228, 0.0, 0.1704170640190351),
    ("agm002186826", "LaNiSi3", 0.084, 0.0, 0.0723603444032395),
    ("agm001276654", "BeGeY", 0.08, 0.0, 0.0099553918064322),
    ("agm002241581", "Co2Si2Y2", 0.067, 0.0, 0.1349415098168754),
    ("agm002195698", "Al3Cu2Y", 0.04, 0.0, 0.1809468821172703),
    ("agm002138793", "Be2Si2Y2", 0.037, 0.0, 0.0421317679016567),
    ("agm003283069", "Au2Sc2Si2", 0.02, 0.0, 0.0061443744842153),
    ("agm003091839", "GaLiSn", 0.0, 0.0, 0.1399509215970524),
    ("agm002185993", "Co2LuSi2", 0.0, 0.0, 0.0308111632250035),
    ("agm003062255", "Cu2Sn2Y2", 0.0, 0.0, 0.1501583145941864),
]
# Alexandria ids made as List C targets, from targets.csv.
MADE = {"agm002186826", "agm003187132", "agm002254632", "agm002202008",
        "agm002195698", "agm002241581", "agm002316396", "agm003062255"}


def main():
    entries = {}
    for source, rows in (("list_C_high_tc.csv", HIGH_TC),
                         ("list_C_arcmelt.csv", ARCMELT)):
        for mat_id, formula, tc, e_hull, p_dis in rows:
            entries.setdefault(mat_id, {
                "mat_id": mat_id, "formula": formula, "tc_010": tc,
                "e_above_hull_ev_per_atom": e_hull,
                "p_disorder": p_dis, "sources": []})
            entries[mat_id]["sources"].append(source)
    scored = []
    for e in entries.values():
        candidate = {
            "name": f"{e['formula']} ({e['mat_id']})",
            "p_disorder": e["p_disorder"],
            # Alexandria hull, not OQMD. e_above_hull 0 means on hull.
            "below_oqmd_hull": e["e_above_hull_ev_per_atom"] <= 0,
            "e_above_hull_mev_per_atom":
                e["e_above_hull_ev_per_atom"] * 1000.0,
            # Weak proxy only: a Tc was computed from phonon data.
            "dynamically_stable": True,
            "note": "Gate 2 is Alexandria PBEsol hull, not OQMD. "
                    "Dynamical stability proxied by existence of "
                    "phonon-derived Tc, not verified per candidate.",
        }
        s = score_candidate(candidate)
        s.update({"mat_id": e["mat_id"], "formula": e["formula"],
                  "tc_010": e["tc_010"], "p_disorder": e["p_disorder"],
                  "made_as_target": e["mat_id"] in MADE,
                  "sources": e["sources"]})
        scored.append(s)
    scored.sort(key=lambda s: (s["p_disorder"], -s["tc_010"]))
    prospective = [s for s in scored if not s["made_as_target"]]
    ranked_text = "\n".join(
        f"{s['mat_id']} {s['formula']} p_disorder={s['p_disorder']:.4f} "
        f"tc={s['tc_010']} score={s['score_out_of_100']}"
        for s in prospective)
    payload = {
        "test_type": "prospective-style application to a fresh public "
                     "candidate list, entries not yet made. List was "
                     "pre-filtered by its authors, see limits.",
        "source_repo": "jhamlin-ufl/synthesizability",
        "source_commit": "1f4d2627772a8a9272423c5770f74d2b0011f4ef",
        "source_files": ["tables/lists/list_C_high_tc.csv",
                         "tables/lists/list_C_arcmelt.csv",
                         "tables/lists/targets.csv"],
        "fetched": "2026-12-26 via GitHub connector listing and "
                   "browser.open of raw files, rows transcribed",
        "n_unique_entries": len(scored),
        "n_made_as_targets": sum(1 for s in scored
                                 if s["made_as_target"]),
        "n_prospective_not_made": len(prospective),
        "pass_all_three_gates_prospective":
            sum(1 for s in prospective
                if s["hard_gates_passed"] == "3 of 3 known"),
        "pass_rate_prospective": round(
            sum(1 for s in prospective
                if s["hard_gates_passed"] == "3 of 3 known")
            / len(prospective), 4),
        "p_disorder_range_prospective": [
            round(min(s["p_disorder"] for s in prospective), 4),
            round(max(s["p_disorder"] for s in prospective), 4)],
        "ranked_prospective_sha256":
            hashlib.sha256(ranked_text.encode()).hexdigest(),
        "limits": [
            "Pre-filtered list: authors required P_disorder below 0.2 "
            "and on the Alexandria hull, so gates 1 and 2 pass by "
            "construction. Pass rate is consistency, not "
            "discrimination.",
            "Gate 2 here is Alexandria PBEsol hull, not the OQMD hull "
            "of the original Di Gianluca filter.",
            "Dynamical stability proxied by phonon-derived Tc "
            "existing, not verified per candidate.",
            "No raw unfiltered public candidate pool with disorder, "
            "hull and phonon fields was found accessible this round. "
            "GNoME summary has hull energies but no disorder or "
            "phonon fields.",
        ],
        "ranked_prospective": prospective,
        "ai_declaration": "Directed by Muhammad Haseem Ajaz. AI "
                          "assistance from Muse (Meta AI) was used for "
                          "literature search, code and computation. "
                          "Errors are ours.",
    }
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "synthesizability_round3_results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"unique {len(scored)} made {payload['n_made_as_targets']} "
          f"prospective {len(prospective)} pass "
          f"{payload['pass_all_three_gates_prospective']} "
          f"rate {payload['pass_rate_prospective']}")
    print("sha256", payload["ranked_prospective_sha256"])
    print("top 5 by lowest p_disorder:")
    for s in prospective[:5]:
        print(" ", s["formula"], s["mat_id"],
              round(s["p_disorder"], 4), "Tc", s["tc_010"])
    print("written", out)


if __name__ == "__main__":
    main()
