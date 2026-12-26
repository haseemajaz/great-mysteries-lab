"""Round three: QAOA on 3-regular and girth-conditioned cubic MaxCut.

Directed by Muhammad Haseem Ajaz, AI assistance from Muse (Meta AI)
declared. Exact statevector, brute optimum, greedy, annealing and
Goemans-Williamson style SDP (Burer-Monteiro) baselines, plus shot and
depolarising noise at depth 2.
"""
from __future__ import annotations
import itertools, json, time
from pathlib import Path
import numpy as np
from qaoa_maxcut import (cut_values, cut_values_direct, expected_cut,
                         optimise_qaoa, classical_baseline, qaoa_state,
                         apply_mixer, self_checks)

SEED = 20261227
SIZES = [10, 12, 14, 16]
PER = 3
DEPTHS = [1, 2, 3]

def random_cubic(rng, n, min_girth=0, tries=20000):
    # Configuration model with rejection of loops, multi-edges, disconnect.
    for _ in range(tries):
        stubs = np.repeat(np.arange(n), 3)
        rng.shuffle(stubs)
        edges = set(); ok = True
        for a, b in stubs.reshape(-1, 2):
            if a == b: ok = False; break
            e = (int(min(a,b)), int(max(a,b)))
            if e in edges: ok = False; break
            edges.add(e)
        if not ok or len(edges) != 3*n//2: continue
        edges = sorted(edges)
        if not connected(n, edges): continue
        if min_girth and girth(n, edges) < min_girth: continue
        return edges
    raise RuntimeError(f"no cubic n={n} girth>={min_girth}")

def adjacency(n, edges):
    adj=[[] for _ in range(n)]
    for i,j in edges: adj[i].append(j); adj[j].append(i)
    return adj

def connected(n, edges):
    adj=adjacency(n,edges); seen={0}; stack=[0]
    while stack:
        v=stack.pop()
        for u in adj[v]:
            if u not in seen: seen.add(u); stack.append(u)
    return len(seen)==n

def girth(n, edges):
    adj=adjacency(n,edges); best=10**9
    for s in range(n):
        dist={s:0}; parent={s:-1}; q=[s]
        for v in q:
            for u in adj[v]:
                if u not in dist:
                    dist[u]=dist[v]+1; parent[u]=v; q.append(u)
                elif parent[v]!=u and parent[u]!=v:
                    best=min(best, dist[v]+dist[u]+1)
    return best

def annealing(n, edges, rng, steps=20000):
    adj=adjacency(n,edges)
    x=rng.integers(0,2,size=n)
    def cut(x): return sum(x[i]!=x[j] for i,j in edges)
    cur=cut(x); best=cur
    for t in range(steps):
        temp=1.5*(1-t/steps)+0.02
        v=int(rng.integers(n))
        delta=sum(int(1-x[v]!=x[u])-int(x[v]!=x[u]) for u in adj[v])
        if delta>=0 or rng.random()<np.exp(delta/temp):
            x[v]^=1; cur+=delta; best=max(best,cur)
    return int(best)

def gw_style(n, edges, rng, rank=None, starts=8, iters=600, roundings=2000):
    """Burer-Monteiro factorisation of the GW SDP plus hyperplane rounding.
    Objective sum_e (1-v_i.v_j)/2, unit rows. Local method, so the value
    is an SDP estimate, not a certified upper bound."""
    rank = rank or min(n, 8)
    best_obj=-1; best_V=None
    # Gradient ascent on sphere product with momentum-free normalised steps.
    for s in range(starts):
        V=rng.normal(size=(n,rank)); V/=np.linalg.norm(V,axis=1,keepdims=True)
        for it in range(iters):
            G=np.zeros_like(V)
            for i,j in edges:
                G[i]-=0.5*V[j]; G[j]-=0.5*V[i]
            # Riemannian gradient: project out radial component
            G-=np.sum(G*V,axis=1,keepdims=True)*V
            step=0.15/(1+it/200)
            V=V+step*G; V/=np.linalg.norm(V,axis=1,keepdims=True)
        obj=sum((1-V[i]@V[j])/2 for i,j in edges)
        if obj>best_obj: best_obj, best_V = obj, V.copy()
    cuts=[]
    for _ in range(roundings):
        r=rng.normal(size=rank); x=(best_V@r>=0).astype(int)
        cuts.append(sum(x[i]!=x[j] for i,j in edges))
    return {"sdp_estimate": float(best_obj), "rounded_best": int(max(cuts)),
            "rounded_mean": float(np.mean(cuts))}

def shot_noise(cuts, probs, rng, shots=1024, trials=20):
    means=[]; bests=[]; opt_hits=[]
    opt=cuts.max()
    for _ in range(trials):
        idx=rng.choice(len(cuts), size=shots, p=probs)
        vals=cuts[idx]; means.append(vals.mean()); bests.append(vals.max())
        opt_hits.append(np.any(vals==opt))
    return {"shots":shots,"trials":trials,
            "mean_cut":float(np.mean(means)),"mean_best":float(np.mean(bests)),
            "optimum_hit_rate":float(np.mean(opt_hits))}

def depolarising(cuts, n, angles, rng, p, trajectories=128):
    """Pauli-trajectory simulation, depth 2, angles fixed from noiseless.
    After each layer each qubit gets X, Y or Z with prob p/3 each."""
    dim=1<<n
    states=np.full((trajectories,dim),1/np.sqrt(dim),dtype=np.complex128)
    phase=np.exp(-1j*angles[0]*cuts); phase2=np.exp(-1j*angles[1]*cuts)
    bits=((np.arange(dim)[:,None]>>np.arange(n)[None,:])&1)
    for layer,(ph,beta) in enumerate([(phase,angles[2]),(phase2,angles[3])]):
        states=states*ph[None,:]
        # mixer per trajectory via butterfly on axis 1
        c,s=np.cos(beta),-1j*np.sin(beta)
        for q in range(n):
            stride=1<<q
            blocks=states.reshape(trajectories,-1,2,stride)
            zero=blocks[:,:,0,:].copy(); one=blocks[:,:,1,:].copy()
            blocks[:,:,0,:]=c*zero+s*one
            blocks[:,:,1,:]=s*zero+c*one
            states=blocks.reshape(trajectories,dim)
        if p>0:
            for q in range(n):
                draw=rng.random(trajectories)
                flip=np.arange(dim)^ (1<<q)
                sign=np.where(bits[:,q]==1,-1.0,1.0)
                for t in range(trajectories):
                    d=draw[t]
                    if d<p/3: states[t]=states[t][flip]            # X
                    elif d<2*p/3: states[t]=states[t]*sign          # Z
                    elif d<p: states[t]=1j*sign*states[t][flip]     # Y up to phase
    probs=np.abs(states)**2
    exp_cuts=probs@cuts
    return {"p":p,"trajectories":trajectories,
            "mean_expected_cut":float(exp_cuts.mean()),
            "se":float(exp_cuts.std(ddof=1)/np.sqrt(trajectories))}

def main():
    checks=self_checks(); rng=np.random.default_rng(SEED)
    instances=[]; started=time.time()
    families=[("random_cubic",0),("girth_ge_5_cubic",5)]
    for family,min_g in families:
        for n in SIZES:
            for index in range(PER):
                edges=random_cubic(rng,n,min_g)
                assert all(sum(1 for e in edges if v in e)==3 for v in range(n))
                cuts=cut_values(n,edges); optimum=float(cuts.max())
                if index==0 and n==10:
                    assert np.array_equal(np.sort(cuts),
                                          np.sort(cut_values_direct(n,edges)))
                greedy,_=classical_baseline(n,edges,rng)
                anneal=max(annealing(n,edges,rng) for _ in range(3))
                gw=gw_style(n,edges,rng)
                rec={"family":family,"n":n,"index":index,
                     "edges":[list(e) for e in edges],"edge_count":len(edges),
                     "girth":girth(n,edges),"optimum":optimum,
                     "greedy_cut":int(greedy),"annealing_cut":int(anneal),
                     "gw":gw,"qaoa":{}}
                for depth in DEPTHS:
                    res=optimise_qaoa(cuts,n,depth,rng)
                    probs=res.pop("probs")
                    res["ratio"]=res["expected_cut"]/optimum
                    res["probability_optimum"]=float(probs[cuts==optimum].sum())
                    if depth==2:
                        res["shot_noise"]=shot_noise(cuts,probs,rng)
                        if n<=14:
                            res["depolarising"]=[
                                depolarising(cuts,n,np.array(res["angles"]),rng,p)
                                for p in (0.0,0.001,0.01,0.05)]
                    rec["qaoa"][str(depth)]=res
                instances.append(rec)
                print(family,n,index,"g",rec["girth"],"opt",optimum,
                      "greedy",greedy,"anneal",anneal,"gw",gw["rounded_best"],
                      " ".join(f"p{d}={rec['qaoa'][str(d)]['ratio']:.4f}"
                               for d in DEPTHS),flush=True)
    summary={}
    for family,_ in families:
        sub=[r for r in instances if r["family"]==family]
        row={"instances":len(sub),
             "mean_girth":float(np.mean([r["girth"] for r in sub]))}
        for name,key in [("greedy","greedy_cut"),("annealing","annealing_cut")]:
            row[f"{name}_mean_ratio"]=float(np.mean([r[key]/r["optimum"] for r in sub]))
            row[f"{name}_optimum_hits"]=int(sum(r[key]==r["optimum"] for r in sub))
        row["gw_rounded_mean_ratio"]=float(np.mean(
            [r["gw"]["rounded_best"]/r["optimum"] for r in sub]))
        row["gw_optimum_hits"]=int(sum(r["gw"]["rounded_best"]==r["optimum"] for r in sub))
        row["gw_sdp_estimate_over_optimum"]=float(np.mean(
            [r["gw"]["sdp_estimate"]/r["optimum"] for r in sub]))
        for d in DEPTHS:
            ratios=[r["qaoa"][str(d)]["ratio"] for r in sub]
            row[f"qaoa_p{d}_mean_ratio"]=float(np.mean(ratios))
            row[f"qaoa_p{d}_min_ratio"]=float(np.min(ratios))
            row[f"qaoa_p{d}_max_ratio"]=float(np.max(ratios))
            row[f"qaoa_p{d}_mean_prob_optimum"]=float(np.mean(
                [r["qaoa"][str(d)]["probability_optimum"] for r in sub]))
            row[f"qaoa_p{d}_expected_beats_best_classical"]=int(sum(
                r["qaoa"][str(d)]["expected_cut"]>
                max(r["greedy_cut"],r["annealing_cut"],r["gw"]["rounded_best"])
                for r in sub))
        # noise aggregates
        shot=[r["qaoa"]["2"]["shot_noise"] for r in sub]
        row["shot1024_mean_best_ratio"]=float(np.mean(
            [s["mean_best"]/r["optimum"] for s,r in zip(shot,sub)]))
        row["shot1024_optimum_hit_rate"]=float(np.mean(
            [s["optimum_hit_rate"] for s in shot]))
        for pi,p in enumerate((0.0,0.001,0.01,0.05)):
            vals=[r["qaoa"]["2"]["depolarising"][pi]["mean_expected_cut"]/r["optimum"]
                  for r in sub if "depolarising" in r["qaoa"]["2"]]
            row[f"depol_p{p}_mean_ratio_n_le_14"]=float(np.mean(vals))
        summary[family]=row
    out={"experiment":"QAOA structured cubic MaxCut round three",
         "date":"2026-12-26","seed":SEED,"sizes":SIZES,"per_size_family":PER,
         "self_checks":checks,"total_seconds":time.time()-started,
         "summary":summary,"instances":instances}
    path=Path(__file__).with_name("results_round3.json")
    path.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(summary,indent=2)); print("wrote",path)

if __name__=="__main__":
    main()
