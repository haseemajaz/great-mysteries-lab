#!/usr/bin/env python3
"""Exact finite checks for Birkhoff lattice lane. AI declared. $0 local.
Enumerates all labeled posets on n<=5 via 3^(n choose 2) pair states,
filters lattices, canonicalises under all permutations for unlabeled counts.
Also checks named lattices, Birkhoff representation, and congruence lattices.
No claim about any open problem is made from finite checks.
"""
import itertools, json, math
from collections import Counter

def posets_lattices(n):
    pairs=[(i,j) for i in range(n) for j in range(i+1,n)]
    labeled=[]
    for code in range(3**len(pairs)):
        le=[[i==j for j in range(n)] for i in range(n)]
        c=code
        for (i,j) in pairs:
            s=c%3; c//=3
            if s==1: le[i][j]=True
            elif s==2: le[j][i]=True
        # transitivity
        ok=True
        for i in range(n):
            for j in range(n):
                if le[i][j]:
                    for k in range(n):
                        if le[j][k] and not le[i][k]:
                            ok=False; break
                if not ok: break
            if not ok: break
        if not ok: continue
        # lattice: unique meet and join for every pair
        meet=[[None]*n for _ in range(n)]; join=[[None]*n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                lowers=[k for k in range(n) if le[k][i] and le[k][j]]
                uppers=[k for k in range(n) if le[i][k] and le[j][k]]
                glb=[k for k in lowers if all(le[t][k] for t in lowers)]
                lub=[k for k in uppers if all(le[k][t] for t in uppers)]
                if len(glb)!=1 or len(lub)!=1:
                    ok=False; break
                meet[i][j]=glb[0]; join[i][j]=lub[0]
            if not ok: break
        if ok:
            labeled.append((tuple(tuple(r) for r in le),meet,join))
    return labeled

def canonical(le):
    n=len(le); best=None
    for p in itertools.permutations(range(n)):
        enc=tuple(le[p[i]][p[j]] for i in range(n) for j in range(n))
        if best is None or enc<best: best=enc
    return best

def meet_join_from_le(le):
    n=len(le); meet=[[None]*n for _ in range(n)]; join=[[None]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            lowers=[k for k in range(n) if le[k][i] and le[k][j]]
            uppers=[k for k in range(n) if le[i][k] and le[j][k]]
            meet[i][j]=[k for k in lowers if all(le[t][k] for t in lowers)][0]
            join[i][j]=[k for k in uppers if all(le[k][t] for t in uppers)][0]
    return meet,join

def classify(le,meet,join):
    n=len(le)
    dist_viol=sum(1 for x,y,z in itertools.product(range(n),repeat=3)
        if meet[x][join[y][z]]!=join[meet[x][y]][meet[x][z]])
    # modular law: x<=z implies x join (y meet z) = (x join y) meet z
    mod_viol=sum(1 for x,y,z in itertools.product(range(n),repeat=3)
        if le[x][z] and join[x][meet[y][z]]!=meet[join[x][y]][z])
    bottom=[i for i in range(n) if all(le[i][j] for j in range(n))]
    top=[i for i in range(n) if all(le[j][i] for j in range(n))]
    complemented=False
    if bottom and top:
        b,t=bottom[0],top[0]
        complemented=all(any(meet[x][y]==b and join[x][y]==t for y in range(n)) for x in range(n))
    chain=all(le[i][j] or le[j][i] for i in range(n) for j in range(n))
    return {"distributive":dist_viol==0,"distributive_violations_ordered_triples":dist_viol,
            "modular":mod_viol==0,"modular_violations_ordered_triples":mod_viol,
            "complemented":complemented,"chain":chain,
            "bottom":bottom[0] if bottom else None,"top":top[0] if top else None}

def partitions(n):
    # set partitions as restricted growth strings
    if n==0:
        yield (); return
    def rec(i,cur,mx):
        if i==n:
            yield tuple(cur); return
        for v in range(mx+2):
            if v<=mx+1:
                cur.append(v); yield from rec(i+1,cur,max(mx,v)); cur.pop()
    yield from rec(0,[],-1)

def congruences(meet,join):
    n=len(meet); cons=[]
    for part in partitions(n):
        ok=True
        for a,b,c,d in itertools.product(range(n),repeat=4):
            if part[a]==part[b] and part[c]==part[d]:
                if part[meet[a][c]]!=part[meet[b][d]] or part[join[a][c]]!=part[join[b][d]]:
                    ok=False; break
            if not ok: break
        if ok: cons.append(part)
    return cons

def con_distributive(cons,n):
    # meet of congruences = intersection; join = transitive closure of union.
    # Check distributivity directly on the resulting partition lattice.
    def meet_p(p,q):
        # canonical relabel
        mp={}; out=[]
        for i in range(n):
            key=(p[i],q[i])
            if key not in mp: mp[key]=len(mp)
            out.append(mp[key])
        return tuple(out)
    def join_p(p,q):
        parent=list(range(n))
        def find(x):
            while parent[x]!=x:
                parent[x]=parent[parent[x]]; x=parent[x]
            return x
        for i in range(n):
            for j in range(n):
                if p[i]==p[j] or q[i]==q[j]:
                    ri,rj=find(i),find(j)
                    if ri!=rj: parent[ri]=rj
        mp={}; out=[]
        for i in range(n):
            r=find(i)
            if r not in mp: mp[r]=len(mp)
            out.append(mp[r])
        return tuple(out)
    viol=0
    for x,y,z in itertools.product(cons,repeat=3):
        if meet_p(x,join_p(y,z))!=join_p(meet_p(x,y),meet_p(x,z)): viol+=1
    return viol

results={"ai_declared":True,"solved":0,"claims":0,"cost_usd":0,
         "date_checked":"2026-12-29","enumeration":{},"named":{},"birkhoff_representation":{},"congruences":{}}

for n in range(1,6):
    labeled=posets_lattices(n)
    reps={}
    for le,meet,join in labeled:
        reps.setdefault(canonical(le),(le,meet,join))
    classes=[classify(le,m,j) for le,m,j in reps.values()]
    results["enumeration"][str(n)]={
        "pair_states_checked":3**(n*(n-1)//2),
        "labeled_lattices":len(labeled),
        "unlabeled_lattices":len(reps),
        "unlabeled_distributive":sum(c["distributive"] for c in classes),
        "unlabeled_modular":sum(c["modular"] for c in classes),
        "unlabeled_modular_not_distributive":sum(c["modular"] and not c["distributive"] for c in classes),
        "unlabeled_nonmodular":sum(not c["modular"] for c in classes),
        "unlabeled_complemented":sum(c["complemented"] for c in classes),
        "unlabeled_chains":sum(c["chain"] for c in classes),
    }
    # Birkhoff representation on every labeled distributive lattice, n<=5
    checked=0; failures=0
    for le,meet,join in labeled:
        cl=classify(le,meet,join)
        if not cl["distributive"]: continue
        checked+=1
        b=cl["bottom"]
        # join-irreducible: covers exactly one element (finite lattice)
        def covers(a,x): # a covers x
            return le[x][a] and x!=a and not any(le[x][y] and le[y][a] and y not in (x,a) for y in range(n))
        J=[x for x in range(n) if x!=b and sum(1 for y in range(n) if covers(x,y))==1]
        images=[frozenset(j for j in J if le[j][x]) for x in range(n)]
        downsets=[]
        for mask in range(1<<len(J)):
            S={J[i] for i in range(len(J)) if mask>>i & 1}
            if all(not (le[j2][j] and j2 not in S) for j in S for j2 in J):
                downsets.append(frozenset(S))
        if len(set(images))!=n or set(images)!=set(downsets): failures+=1
    results["birkhoff_representation"][str(n)]={"labeled_distributive_checked":checked,"failures":failures}
    # congruence lattices of unlabeled reps
    con_sizes=[]
    max_viol=0
    for le,meet,join in reps.values():
        cons=congruences(meet,join)
        con_sizes.append(len(cons))
        max_viol=max(max_viol,con_distributive(cons,n))
    results["congruences"][str(n)]={
        "unlabeled_reps_checked":len(reps),
        "congruence_count_multiset":dict(sorted(Counter(con_sizes).items())),
        "max_distributive_violations_in_Con":max_viol,
        "note":"Finite check consistent with Funayama-Nakayama 1942: Con of a lattice is distributive. Not a proof."
    }

# Named lattices defined by order relations
def from_covers(n,covers):
    le=[[i==j for j in range(n)] for i in range(n)]
    for a,b in covers: le[a][b]=True  # a below b
    for _ in range(n):
        for i in range(n):
            for j in range(n):
                if le[i][j]:
                    for k in range(n):
                        if le[j][k]: le[i][k]=True
    le_t=tuple(tuple(r) for r in le)
    m,j=meet_join_from_le(le_t)
    return le_t,m,j

named_defs={
 "chain5":(5,[(i,i+1) for i in range(4)]),
 "boolean_B2":(4,[(0,1),(0,2),(1,3),(2,3)]),
 "M3_diamond":(5,[(0,1),(0,2),(0,3),(1,4),(2,4),(3,4)]),
 "N5_pentagon":(5,[(0,1),(1,2),(0,3),(3,4),(2,4)]),
}
# Boolean B3 as subsets of a 3-set
subsets=[frozenset(i for i in range(3) if m>>i & 1) for m in range(8)]
le_b3=tuple(tuple(subsets[i]<=subsets[j] for j in range(8)) for i in range(8))
m,j=meet_join_from_le(le_b3); named_defs["boolean_B3"]="special"
# divisor lattice of 60
divs=[d for d in range(1,61) if 60%d==0]
le_d=tuple(tuple(divs[j]%divs[i]==0 for j in range(len(divs))) for i in range(len(divs)))
# partition lattice Pi4: partitions of a 4-set, refinement order
parts=list(partitions(4))
def refines(p,q): return all(not (p[i]==p[j]) or q[i]==q[j] for i in range(4) for j in range(4))
le_pi=tuple(tuple(refines(parts[i],parts[j]) for j in range(len(parts))) for i in range(len(parts)))

for name in list(named_defs):
    if name=="boolean_B3":
        le,m,j=le_b3,*meet_join_from_le(le_b3)
    else:
        n,cov=named_defs[name]; le,m,j=from_covers(n,cov)
    cl=classify(le,m,j); cons=congruences(m,j)
    results["named"][name]={"elements":len(le),**cl,"congruences":len(cons),
                            "con_distributive_violations":con_distributive(cons,len(le))}
for name,le in [("divisor_lattice_60",le_d),("partition_lattice_Pi4",le_pi)]:
    m,j=meet_join_from_le(le); cl=classify(le,m,j)
    results["named"][name]={"elements":len(le),**cl,
        "congruences":"not computed, size guard" if len(le)>8 else len(congruences(m,j))}

# Forbidden sublattice sanity: among n=5 unlabeled, exactly M3 and N5 are the
# nondistributive ones, and N5 is the only nonmodular one (Dedekind/Birkhoff criteria).
results["sanity"]={
 "n5_nondistributive_unlabeled":results["enumeration"]["5"]["unlabeled_lattices"]-results["enumeration"]["5"]["unlabeled_distributive"],
 "n5_nonmodular_unlabeled":results["enumeration"]["5"]["unlabeled_nonmodular"],
 "expected_unlabeled_n1_to_n5":[1,1,1,2,5],
 "expected_distributive_n1_to_n5":[1,1,1,2,3],
 "expected_modular_n1_to_n5":[1,1,1,2,4],
}
assert [results["enumeration"][str(n)]["unlabeled_lattices"] for n in range(1,6)]==[1,1,1,2,5]
assert results["named"]["M3_diamond"]["modular"] and not results["named"]["M3_diamond"]["distributive"]
assert not results["named"]["N5_pentagon"]["modular"]
assert all(v["failures"]==0 for v in results["birkhoff_representation"].values())
assert all(v["max_distributive_violations_in_Con"]==0 for v in results["congruences"].values())

with open("results.json","w") as f: json.dump(results,f,indent=2,sort_keys=True)
print(json.dumps(results,indent=2,sort_keys=True))
