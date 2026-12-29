#!/usr/bin/env python3
"""Merge Wikipedia unsolved registry parts. AI declared, solved 0 claims 0."""
import csv, pathlib, collections, json
base = pathlib.Path(__file__).parent
rows=[]
for name in ["partA.csv","partB.csv","partC.csv","partD.csv"]:
    lines=[l for l in (base/"parts"/name).read_text().splitlines() if not l.startswith("#")]
    rows += list(csv.DictReader(lines))

extra=[
# id,cat,sub,problem,status,prize,check,coverage,notes
("L001","notable_lists","millennium","Hodge conjecture","open","Clay USD 1m","mixed","millennium/hodge","Officially unsolved Dec 2026"),
("L002","notable_lists","millennium","P versus NP","open","Clay USD 1m","formal_proof","millennium/p-vs-np","Officially unsolved"),
("L003","notable_lists","millennium","Yang-Mills existence and mass gap","open","Clay USD 1m","formal_proof","millennium/yang-mills","Officially unsolved"),
("L004","notable_lists","millennium","Navier-Stokes existence and smoothness","active_claim","Clay USD 1m","mixed","millennium/navier-stokes","2026 claims provisional, priority dispute"),
("L005","notable_lists","millennium","Riemann hypothesis","active_claim","Clay USD 1m","formal_proof","millennium/riemann","Alpoge Claude Lean claim Nov 2026 provisional"),
("L006","notable_lists","millennium","Birch and Swinnerton-Dyer conjecture","active_claim","Clay USD 1m","mixed","millennium/birch-swinnerton-dyer","OpenAI Dec 2026 provisional"),
("L007","notable_lists","millennium","Poincare conjecture","solved","Clay USD 1m declined","formal_proof","millennium/poincare","Perelman 2003, prize 2010 declined. Smooth 4d variant separate open/active claim"),
("L008","notable_lists","lists","Hilbert problems 23","partial","none","mixed","problem-lists/hilbert","Page table 7 solved 11 partial 2 unsolved 2 indeterminate as of 2026, lab count differs, reconcile"),
("L009","notable_lists","lists","Landau problems 4","open","none","computation","problem-lists/landau","Goldbach Legendre twin n2+1, duplicates in number theory section"),
("L010","notable_lists","lists","Taniyama problems 36","indeterminate","none","mixed","problem-lists/taniyama","Full list not recovered"),
("L011","notable_lists","lists","Thurston 24 questions","partial","none","mixed","problem-lists/thurston","22 resolved 2 open per page"),
("L012","notable_lists","lists","Smale problems 18","partial","none","mixed","problem-lists/smale","Page 3 solved 6 partial 8 unsolved 1 indeterminate"),
("L013","notable_lists","lists","Simon problems 15","partial","none","mixed","problem-lists/simon","Page 4 solved 11 unsolved, lab audit differs"),
("L014","notable_lists","lists","DARPA math challenges 23","partial","none","mixed","problem-lists/darpa","Mostly directions, 1 precise unsolved"),
("L015","notable_lists","lists","Erdos problems 1221 plus","partial","114 prizes face USD 59733 in lab registry","mixed","problem-lists/erdos","Page 587 solved 46 partial 570 unsolved 18 indeterminate"),
("L016","notable_lists","notebooks","Kourovka Notebook group theory","open","none","mixed","problem-lists/notebooks","Alive 21st edition 2026"),
("L017","notable_lists","notebooks","Sverdlovsk Notebook semigroups","open","none","mixed","problem-lists/notebooks","1969, releases 1979 1989"),
("L018","notable_lists","notebooks","Dniester Notebook rings modules","open","none","mixed","problem-lists/notebooks","Several hundred, frozen"),
("L019","notable_lists","notebooks","Erlagol Notebook algebra model theory","open","none","mixed","problem-lists/notebooks","Dormant"),
("L020","notable_lists","notebooks","Lyapin Notebook semigroups","open","none","mixed","problem-lists/notebooks","Newer analogue, arXiv 2026 in page refs"),
]
solved=[
("S001","solved_since_2020","algebra","Jacobian conjecture dimension above 2 disproof","active_claim_2026","none","formal_proof","problem-lists/smale","Alpoge Claude 2026 provisional, dimension 2 remains open row in geometry"),
("S002","solved_since_2020","algebra","Dixmier conjecture n at least 3 disproof","active_claim_2026","none","formal_proof","none","Stably equivalent Jacobian, provisional. n=1,2 open"),
("S003","solved_since_2020","algebra","Mazur conjecture B","solved_2020","none","formal_proof","none","Dimitrov Gao Habegger 2020"),
("S004","solved_since_2020","algebra","Connes embedding disproof via MIP*=RE","solved_2020","none","formal_proof","none","Ji et al 2020"),
("S005","solved_since_2020","group_theory","Non-sofic discrete countable group existence","active_claim_2026","none","formal_proof","none","OpenAI anonymized 2026 provisional"),
("S006","solved_since_2020","analysis","Invariant subspace problem","active_claim_2026","none","formal_proof","none","Internal Claude 2026 provisional, scope audit needed"),
("S007","solved_since_2020","analysis","Sendov and Phelps-Rodriguez","active_claim_2026","none","formal_proof","none","GPT-5.6 Pro 2026 provisional"),
("S008","solved_since_2020","analysis","Crouzeix conjecture","active_claim_2026","none","formal_proof","none","GPT-5.6 Sol 2026, second proof claimed, provisional"),
("S009","solved_since_2020","analysis","Heil-Ramanathan-Topiwala","active_claim_2026","none","formal_proof","none","GPT-5.6 Pro 2026 provisional"),
("S010","solved_since_2020","analysis","Mizohata-Takeuchi disproof","solved_2025","none","finite_certificate","none","Cairo 2025 counterexample"),
("S011","solved_since_2020","combinatorics","Erdos unit distance conjecture disproof","active_claim_2026","none","finite_certificate","problem-lists/erdos","OpenAI anonymized May 2026 provisional, finite construction audit route"),
("S012","solved_since_2020","combinatorics","Bunkbed conjecture disproof","solved_2025","none","finite_certificate","none","Gladkov Pak Zimin PNAS 2025"),
("S013","solved_since_2020","dynamical","Eremenko conjecture","solved_2025","none","formal_proof","none","Marti-Pete Rempe Waterman JAMS 2025"),
("S014","solved_since_2020","dynamical","Exact overlaps conjecture","active_claim_2026","none","formal_proof","none","Kittle Kogler arXiv Oct 2026 provisional"),
("S015","solved_since_2020","games","Non-terminating beggar-my-neighbour game","solved_2024","none","finite_certificate","none","Casella 2024, finite state certificate lesson"),
("S016","solved_since_2020","geometry","Complex structure on S6 existence","active_claim_2026","none","formal_proof","none","Alpoge Claude 2026 provisional, Hopf problem"),
("S017","solved_since_2020","geometry","Talagrand convexity conjecture","active_claim_2026","none","formal_proof","none","GPT-5.5 Pro 2026 provisional"),
("S018","solved_since_2020","geometry","Caratheodory C4 smoothness case","partial_2025","none","formal_proof","none","Guilfoyle Klingenberg 2025, general case open"),
("S019","solved_since_2020","geometry","Einstein problem aperiodic monotile","solved_2024","none","finite_certificate","none","Smith et al Combinatorial Theory 2024"),
("S020","solved_since_2020","geometry","Egan conjecture","solved_2023","none","formal_proof","none","Drozdov 2023"),
("S021","solved_since_2020","graph_theory","Jaeger Petersen-coloring disproof","active_claim_2026","none","finite_certificate","none","NeuralReformist Jul 2026, Goedgebeur et al Aug 2026 infinite family, audit finite counterexample"),
("S022","solved_since_2020","graph_theory","Dinitz-Garg-Goemans","active_claim_2026","none","formal_proof","none","GPT-5.6 Pro 2026 provisional"),
("S023","solved_since_2020","graph_theory","Kahn-Kalai conjecture","solved_2022","none","formal_proof","none","Park Pham JAMS 2024"),
("S024","solved_since_2020","graph_theory","Blankenship-Oporowski book thickness","solved_2021","none","formal_proof","none","Dujmovic et al 2021"),
("S025","solved_since_2020","graph_theory","Ringel tree decomposition","solved_2020","none","formal_proof","none","Montgomery Sudakov Pokrovskiy 2020"),
("S026","solved_since_2020","model_theory","Vaught conjecture disproof","active_claim_2026","none","formal_proof","none","GPT-6.3 Astra 2026 provisional"),
("S027","solved_since_2020","number_theory","Selberg orthogonality disproof","active_claim_2026","none","formal_proof","none","Rubinstein 22 Dec 2026 provisional, conflicts unsolved listing"),
("S028","solved_since_2020","number_theory","Riemann hypothesis for Selberg class disproof","active_claim_2026","none","formal_proof","none","Degree 4 function zeros off line, provisional"),
("S029","solved_since_2020","number_theory","Selberg class not automorphic L-functions","active_claim_2026","none","formal_proof","none","Same source provisional"),
("S030","solved_since_2020","number_theory","Erdos-Mollin-Walsh conjecture","active_claim_2026","none","formal_proof","problem-lists/erdos","OpenAI internal model 15 Dec 2026 provisional"),
("S031","solved_since_2020","number_theory","Beal conjecture","active_claim_2026","USD 1m prize historically, claim route verify","formal_proof","none","OpenAI 15 Dec 2026 provisional, prize not awarded"),
("S032","solved_since_2020","number_theory","Schanuel conjecture","active_claim_2026","none","formal_proof","none","OpenAI Dec 2026 provisional"),
("S033","solved_since_2020","number_theory","Algebraic independence pi and e","active_claim_2026","none","formal_proof","none","Consequence of Schanuel claim, provisional"),
("S034","solved_since_2020","number_theory","Transcendentality e+pi, e pi, pi^e, pi^pi, e^e","active_claim_2026","none","formal_proof","none","Bundled consequences, provisional"),
("S035","solved_since_2020","number_theory","Vojta conjecture","active_claim_2026","none","formal_proof","none","OpenAI Dec 2026 provisional"),
("S036","solved_since_2020","number_theory","Bombieri-Lang conjecture","active_claim_2026","none","formal_proof","none","Consequence Vojta claim"),
("S037","solved_since_2020","number_theory","abc conjecture","active_claim_2026","none","formal_proof","none","Consequence Vojta claim, provisional"),
("S038","solved_since_2020","number_theory","Pillai conjecture","active_claim_2026","none","formal_proof","none","Follows abc claim"),
("S039","solved_since_2020","number_theory","Modified Szpiro conjecture","active_claim_2026","none","formal_proof","none","Consequence Vojta claim"),
("S040","solved_since_2020","number_theory","Extended Riemann hypothesis Dedekind zeta","active_claim_2026","none","formal_proof","millennium/riemann","OpenAI Dec 2026 provisional"),
("S041","solved_since_2020","number_theory","Generalized Riemann hypothesis","active_claim_2026","none","formal_proof","millennium/riemann","Alpoge Claude 2026 provisional"),
("S042","solved_since_2020","number_theory","Lindelof hypothesis","active_claim_2026","none","formal_proof","millennium/riemann","Consequence GRH claim, RH itself in L005"),
("S043","solved_since_2020","number_theory","Brocard conjecture","active_claim_2026","none","formal_proof","none","Consequence GRH claim"),
("S044","solved_since_2020","number_theory","Non-existence Siegel zeros","active_claim_2026","none","formal_proof","none","OpenAI Oct 2026, Tao and Green sketches, strongest audit trail in wave, still provisional"),
("S045","solved_since_2020","number_theory","Andre-Oort conjecture","solved_2021","none","formal_proof","none","Pila Shankar Tsimerman 2021"),
("S046","solved_since_2020","set_theory","Ultimate-L conjecture disproof","active_claim_2026","none","formal_proof","none","Poveda 21 Dec 2026 provisional"),
("S047","solved_since_2020","set_theory","Berkeley cardinals inconsistency","active_claim_2026","none","formal_proof","none","GitHub source in page, provisional"),
("S048","solved_since_2020","topology","Whitehead conjecture proof, Eilenberg-Ganea disproof","active_claim_2026","none","formal_proof","none","Bartholdi et al GPT-6.3 Astra arXiv Dec 2026 provisional"),
("S049","solved_since_2020","topology","Conway knot not slice","solved_2020","none","formal_proof","none","Piccirillo Annals 2020"),
]
for t in extra+solved:
    rows.append(dict(zip(["id","category","subcategory","problem","status","prize","checkability","lab_coverage","notes"],t)))

# Deduplicate: mark second Goldbach and scissors duplicates, keep rows for audit
seen={}
dups=[]
for r in rows:
    p=r["problem"].lower()
    key=None
    if "goldbach" in p and r["category"] not in ("notable_lists",): key="goldbach"
    if "scissors" in p or "hilbert third" in p: key="scissors"
    if key:
        if key in seen:
            r["status"]="duplicate_of_"+seen[key]
            dups.append((r["id"],seen[key],r["problem"]))
        else:
            seen[key]=r["id"]

fields=["id","category","subcategory","problem","status","prize","checkability","lab_coverage","notes"]
with open(base/"registry.csv","w",newline="") as f:
    f.write("# Great Mysteries Lab Wikipedia unsolved registry, source https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_mathematics crawled 2026-12-29 04:48 UTC, read 29-30 Dec 2026\n")
    f.write("# AI declared: Muse (Meta AI) prepared with Haseem Ajaz directing. Solved 0 claims 0 spent USD 0 earned USD 0. Dec 2026 AI claims provisional.\n")
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

summary={
 "total_rows":len(rows),
 "by_category":dict(collections.Counter(r["category"] for r in rows)),
 "by_status":dict(collections.Counter(r["status"] for r in rows)),
 "by_checkability":dict(collections.Counter(r["checkability"] for r in rows)),
 "lab_coverage_none":sum(1 for r in rows if r["lab_coverage"]=="none"),
 "lab_coverage_some":sum(1 for r in rows if r["lab_coverage"]!="none"),
 "duplicates_marked":dups,
 "bundled_flagged":sum(1 for r in rows if "bundl" in r["notes"].lower()),
 "prize_rows":[r["id"]+" "+r["problem"]+" | "+r["prize"] for r in rows if r["prize"] not in ("none","none_known")],
}
(base/"summary.json").write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
