#!/usr/bin/env python3
"""
Great Mysteries Lab, three-pillars lane: Ramsey numbers.
AI declared. Solved 0, claims 0, $0. No new bound is claimed.

Exact parts:
  1. 5-cycle 2-colouring of K5 with no monochromatic triangle (R(3,3) > 5),
     plus exhaustive check that every 2-colouring of K6 has a mono triangle.
  2. Paley / circulant graph on 17 vertices (quadratic residues mod 17)
     with no monochromatic K4, checked over all C(17,4) = 2380 4-subsets
     (R(4,4) > 17).
Heuristic part (no claim):
  3. Exoo-style incremental simulated annealing with tabu tenure,
     growing n from 30 to 44 and minimising the exact monochromatic
     K5 count at each stage, reporting n = 42, 43, 44. The search core
     is C embedded in this file and compiled at run time, with a small
     pure-Python fallback if gcc is absent. Best graphs are recounted
     by an independent brute-force checker that shares no code path
     with the delta computation.
"""
import itertools
import json
import math
import random
import time
from pathlib import Path

OUT = Path(__file__).with_name("results.json")


# ---------------------------------------------------------------- utilities
def bits(mask):
    while mask:
        lsb = mask & -mask
        yield lsb.bit_length() - 1
        mask ^= lsb


def adj_from_edges(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def edge_list(adj, n):
    return [[u, v] for u in range(n) for v in range(u + 1, n)
            if (adj[u] >> v) & 1]


def count_mono(adj, n, k, collect=False):
    """Count red K_k and blue K_k (independent sets) by subset scan."""
    red = blue = 0
    monos = []
    for s in itertools.combinations(range(n), k):
        smask = 0
        for v in s:
            smask |= 1 << v
        is_red = all(adj[v] & smask == smask ^ (1 << v) for v in s)
        if is_red:
            red += 1
            if collect:
                monos.append(s)
            continue
        is_blue = all(adj[v] & smask == 0 for v in s)
        if is_blue:
            blue += 1
            if collect:
                monos.append(s)
    if collect:
        return red, blue, monos
    return red, blue


def independent_recount(n, red_edges, k):
    """Independent checker: plain edge-set brute force, no bitmasks."""
    red_set = {tuple(e) for e in red_edges}
    red = blue = 0
    checked = 0
    for s in itertools.combinations(range(n), k):
        checked += 1
        colours = [(a, b) in red_set for a, b in itertools.combinations(s, 2)]
        if all(colours):
            red += 1
        elif not any(colours):
            blue += 1
    return {"red": red, "blue": blue, "total": red + blue,
            "subsets_checked": checked}


# ---------------------------------------------------------------- exact part
def exact_small():
    results = {}

    # R(3,3) lower bound: red = 5-cycle edges (distance 1 mod 5),
    # blue = distance 2 mod 5 (also a 5-cycle).
    red33 = [(i, (i + 1) % 5) for i in range(5)]
    red33 = sorted({tuple(sorted(e)) for e in red33})
    adj33 = adj_from_edges(5, red33)
    r, b = count_mono(adj33, 5, 3)
    results["r33_lower_bound_graph"] = {
        "n": 5, "construction": "red 5-cycle, blue complementary 5-cycle",
        "red_edges": [list(e) for e in red33],
        "degrees": [bin(a).count("1") for a in adj33],
        "mono_triangles": {"red": r, "blue": b, "total": r + b},
        "independent_recount": independent_recount(5, red33, 3),
        "proves": "R(3,3) > 5 only; upper bound is separate",
    }

    # Exhaustive K6 check: all 2^15 colourings contain a mono triangle.
    pairs6 = list(itertools.combinations(range(6), 2))
    min_mono = None
    colourings_with_zero = 0
    for code in range(1 << len(pairs6)):
        edges = [pairs6[i] for i in range(len(pairs6)) if (code >> i) & 1]
        adj = adj_from_edges(6, edges)
        r, b = count_mono(adj, 6, 3)
        tot = r + b
        if tot == 0:
            colourings_with_zero += 1
        if min_mono is None or tot < min_mono:
            min_mono = tot
    results["r33_exhaustive_k6"] = {
        "colourings_checked": 1 << len(pairs6),
        "colourings_with_zero_mono_triangles": colourings_with_zero,
        "minimum_mono_triangles_over_all_colourings": min_mono,
        "proves": "R(3,3) <= 6, with the 5-cycle giving R(3,3) = 6",
    }

    # R(4,4) lower bound: Paley graph of order 17. Red edge i-j iff
    # (j - i) mod 17 is a nonzero quadratic residue. 17 = 1 mod 4, so
    # -1 is a residue and the graph is undirected and self-complementary.
    p = 17
    qr = sorted({pow(i, 2, p) for i in range(1, p)})
    red44 = [(i, j) for i in range(p) for j in range(i + 1, p)
             if (j - i) % p in qr]
    adj44 = adj_from_edges(p, red44)
    r, b = count_mono(adj44, p, 4)
    # Self-complementarity spot structure: every degree is (p-1)/2 = 8.
    results["r44_lower_bound_graph"] = {
        "n": 17,
        "construction": "Paley circulant, red differences = quadratic residues mod 17",
        "quadratic_residues_mod_17": qr,
        "red_edge_count": len(red44),
        "degrees": [bin(a).count("1") for a in adj44],
        "mono_k4": {"red": r, "blue": b, "total": r + b},
        "independent_recount": independent_recount(p, red44, 4),
        "proves": "R(4,4) > 17 only; upper bound R(4,4) <= 18 is separate",
    }
    return results


# ---------------------------------------------------------------- heuristic
def colour_neighbours(adj, all_mask, v, red):
    if red:
        return adj[v]
    return all_mask ^ adj[v] ^ (1 << v)


def count_triangles_in(adj, all_mask, s_mask, red):
    """Triangles of the given colour inside vertex set s_mask."""
    total = 0
    for a in bits(s_mask):
        higher_a = ~((1 << (a + 1)) - 1)
        na = colour_neighbours(adj, all_mask, a, red) & s_mask & higher_a
        for b in bits(na):
            higher_b = ~((1 << (b + 1)) - 1)
            total += bin(na & colour_neighbours(adj, all_mask, b, red)
                         & higher_b).count("1")
    return total


def enum_triangles_in(adj, all_mask, s_mask, red):
    out = []
    for a in bits(s_mask):
        higher_a = ~((1 << (a + 1)) - 1)
        na = colour_neighbours(adj, all_mask, a, red) & s_mask & higher_a
        for b in bits(na):
            higher_b = ~((1 << (b + 1)) - 1)
            common = na & colour_neighbours(adj, all_mask, b, red) & higher_b
            for c in bits(common):
                out.append((a, b, c))
    return out


def flip_delta(adj, all_mask, u, v):
    """Exact change in mono-K5 count if edge u-v flips colour.

    A mono K5 through edge u-v is u, v plus a mono triangle of the same
    colour in their common neighbourhood of that colour.
    """
    is_red = (adj[u] >> v) & 1 == 1
    common_red = adj[u] & adj[v]
    common_blue = (all_mask ^ adj[u] ^ (1 << u)) & \
                  (all_mask ^ adj[v] ^ (1 << v))
    if is_red:
        old = count_triangles_in(adj, all_mask, common_red, True)
        new = count_triangles_in(adj, all_mask, common_blue, False)
    else:
        old = count_triangles_in(adj, all_mask, common_blue, False)
        new = count_triangles_in(adj, all_mask, common_red, True)
    return new - old


def new_monos_after_flip(adj, all_mask, u, v):
    """Mono K5s through u-v in the graph after flipping u-v.
    Must be called before the flip is applied; uses pre-flip adjacency,
    which is valid because triangles avoid u and v themselves."""
    is_red = (adj[u] >> v) & 1 == 1
    if is_red:  # becomes blue
        common = (all_mask ^ adj[u] ^ (1 << u)) & \
                 (all_mask ^ adj[v] ^ (1 << v))
        tris = enum_triangles_in(adj, all_mask, common, False)
    else:       # becomes red
        common = adj[u] & adj[v]
        tris = enum_triangles_in(adj, all_mask, common, True)
    return [tuple(sorted((u, v) + t)) for t in tris]


def paley41_seed(n, rng, perturb_flips):
    p = 41  # 41 = 1 mod 4, Paley graph exists, degree 20, self-complementary
    qr = {pow(i, 2, p) for i in range(1, p)}
    adj = [0] * n
    for i in range(min(n, p)):
        for j in range(i + 1, min(n, p)):
            if (j - i) % p in qr:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    # Extra vertices beyond 41 (and all edges incident to them): random.
    for i in range(n):
        for j in range(i + 1, n):
            if i >= p or j >= p:
                if rng.random() < 0.5:
                    adj[i] |= 1 << j
                    adj[j] |= 1 << i
    for _ in range(perturb_flips):
        u, v = rng.sample(range(n), 2)
        adj[u] ^= 1 << v
        adj[v] ^= 1 << u
    return adj


def random_graph(n, rng):
    adj = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.5:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    return adj


def is_mono(adj, s):
    colours = [(adj[a] >> b) & 1 for a, b in itertools.combinations(s, 2)]
    return all(colours) or not any(colours)


def search_one(n, rng, max_iters, init_adj):
    all_mask = (1 << n) - 1
    adj = list(init_adj)
    red, blue, monos = count_mono(adj, n, 5, collect=True)
    total = red + blue
    initial_total = total
    best_total = total
    best_adj = list(adj)
    tabu = {}
    iters_run = 0
    since_improve = 0
    temp = 2.0
    for it in range(max_iters):
        if total == 0:
            break
        # Pick a currently-mono K5 (lazy deletion of stale entries).
        chosen = None
        while monos:
            idx = rng.randrange(len(monos))
            cand = monos[idx]
            monos[idx] = monos[-1]
            monos.pop()
            if is_mono(adj, cand):
                chosen = cand
                break
        if chosen is None:
            _, _, monos = count_mono(adj, n, 5, collect=True)
            if not monos:
                break
            continue
        edges = list(itertools.combinations(chosen, 2))
        scored = [(flip_delta(adj, all_mask, u, v), u, v) for u, v in edges]
        # Cooling with reheating on stagnation.
        temp = max(0.15, temp * 0.9995)
        if since_improve > 6000:
            temp = 1.5
            since_improve = 0
        if rng.random() < 0.02:
            delta, u, v = rng.choice(scored)
        else:
            allowed = [s for s in scored
                       if tabu.get((s[1], s[2]), -1) <= it
                       or total + s[0] < best_total]
            if not allowed:
                allowed = scored
            min_delta = min(s[0] for s in allowed)
            delta, u, v = rng.choice([s for s in allowed if s[0] == min_delta])
        if delta > 0 and rng.random() >= math.exp(-delta / temp):
            monos.append(chosen)  # rejected, keep it available
            iters_run += 1
            since_improve += 1
            continue
        fresh = new_monos_after_flip(adj, all_mask, u, v)
        adj[u] ^= 1 << v
        adj[v] ^= 1 << u
        total += delta
        monos.extend(fresh)
        tabu[(u, v)] = it + rng.randint(7, 20)
        iters_run += 1
        if total < best_total:
            best_total = total
            best_adj = list(adj)
            since_improve = 0
        else:
            since_improve += 1
    # Cross-check incremental total against a fresh subset scan.
    r2, b2 = count_mono(adj, n, 5)
    assert r2 + b2 == total, (n, r2 + b2, total)
    return {
        "initial_mono_k5": initial_total,
        "final_mono_k5": total,
        "best_mono_k5": best_total,
        "iterations_run": iters_run,
        "best_adj": best_adj,
    }


C_SOURCE = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
static int n; static uint64_t adj[64], badj[64], best_adj[64], ALL;
static uint64_t rng_state;
static uint64_t xr(void){uint64_t x=rng_state;x^=x<<13;x^=x>>7;x^=x<<17;rng_state=x;return x;}
static int rnd(int m){return (int)(xr()%(uint64_t)m);}
static void rebuild_blue(void){for(int i=0;i<n;i++)badj[i]=ALL^adj[i]^(1ULL<<i);}
static inline long tri_count(uint64_t S, uint64_t *neigh){
 long total=0;
 while(S){int a=__builtin_ctzll(S);S&=S-1;
   uint64_t na=neigh[a]&S; uint64_t t=na;
   while(t){int b=__builtin_ctzll(t);t&=t-1;
     total+=__builtin_popcountll(na&neigh[b]&(~((1ULL<<(b+1))-1)));}
 }
 return total;
}
static inline long flip_delta(int u,int v){
 int is_red=(adj[u]>>v)&1;
 uint64_t cr=adj[u]&adj[v];
 uint64_t cb=badj[u]&badj[v];
 return is_red ? tri_count(cb,badj)-tri_count(cr,adj)
               : tri_count(cr,adj)-tri_count(cb,badj);
}
static long count_all(void){
 long total=0;
 for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)for(int c=b+1;c<n;c++)
 for(int d=c+1;d<n;d++)for(int e=d+1;e<n;e++){
   int v[5]={a,b,c,d,e}; int first=(adj[a]>>b)&1; int ok=1;
   for(int i=0;i<5&&ok;i++)for(int j=i+1;j<5;j++)
     if((int)((adj[v[i]]>>v[j])&1)!=first){ok=0;break;}
   total+=ok;
 }
 return total;
}
static long stage(long iters,int tabu_tenure,long *iters_used){
 rebuild_blue();
 long total=count_all(); long best=total; memcpy(best_adj,adj,sizeof(adj));
 int eu[2048],ev[2048],ne=0;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){eu[ne]=i;ev[ne]=j;ne++;}
 static long deltas[2048];
 static long tabu_until[64][64]; memset(tabu_until,0,sizeof(tabu_until));
 long it=0;
 for(it=0;it<iters && best>0;it++){
   long hist[257]; memset(hist,0,sizeof(hist));
   for(int e=0;e<ne;e++){
     long d=flip_delta(eu[e],ev[e]);
     if(tabu_until[eu[e]][ev[e]]>it && total+d>=best) d=1000000;
     deltas[e]=d;
     long dc=d; if(dc<-128)dc=-128; if(dc>128)dc=128;
     hist[dc+128]++;
   }
   double frac=(double)it/(double)iters;
   double T=(ne/10.0)*pow(1.0/(ne/10.0),frac);
   long Ti=(long)(T+0.5); if(Ti<1)Ti=1; if(Ti>ne)Ti=ne;
   long cum=0,thresh=128;
   for(int i=0;i<257;i++){cum+=hist[i]; if(cum>=Ti){thresh=i-128;break;}}
   int cand[2048],nc=0;
   for(int e=0;e<ne;e++) if(deltas[e]<=thresh) cand[nc++]=e;
   int e=cand[rnd(nc)]; int u=eu[e],v=ev[e];
   long d=deltas[e];
   adj[u]^=1ULL<<v; adj[v]^=1ULL<<u;
   badj[u]^=1ULL<<v; badj[v]^=1ULL<<u;
   total+=d;
   tabu_until[u][v]=tabu_until[v][u]=it+tabu_tenure+rnd(tabu_tenure+1);
   if(total<best){best=total;memcpy(best_adj,adj,sizeof(adj));}
 }
 *iters_used=it;
 memcpy(adj,best_adj,sizeof(adj)); rebuild_blue();
 return best;
}
int main(int argc,char**argv){
 int n_target=atoi(argv[1]); rng_state=strtoull(argv[2],NULL,10)|1;
 long iters=atol(argv[3]);
 struct timespec ts0,ts1; clock_gettime(CLOCK_MONOTONIC,&ts0);
 n=30; ALL=(1ULL<<n)-1;
 for(int i=0;i<64;i++)adj[i]=0;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)
   if(rnd(2)){adj[i]|=1ULL<<j;adj[j]|=1ULL<<i;}
 uint64_t prev_adj[64]; memcpy(prev_adj,adj,sizeof(adj));
 for(int sn=30;sn<=n_target;sn++){
   if(sn==30){
     n=30;ALL=(1ULL<<n)-1;
   }else{
     memcpy(adj,prev_adj,sizeof(adj));
     n=sn;ALL=(1ULL<<n)-1;int v=n-1;adj[v]=0;
     for(int i=0;i<v;i++){adj[i]&=~(1ULL<<v);
       if(rnd(2)){adj[i]|=1ULL<<v;adj[v]|=1ULL<<i;}}
   }
   long used=0;
   long best=stage(iters,10,&used);
   long verify=count_all();
   clock_gettime(CLOCK_MONOTONIC,&ts1);
   double el=(ts1.tv_sec-ts0.tv_sec)+(ts1.tv_nsec-ts0.tv_nsec)/1e9;
   printf("STAGE n=%d best=%ld verify=%ld iters=%ld seconds=%.2f\n",
          n,best,verify,used,el);
   printf("EDGES %d:",n);
   for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)
     if((adj[i]>>j)&1)printf(" %d-%d",i,j);
   printf("\n"); fflush(stdout);
   memcpy(prev_adj,adj,sizeof(adj));
 }
 return 0;
}
"""


def heuristic_c(seed=777, iters_per_stage=70000, n_target=44):
    """Exoo-style incremental search, C core embedded above.

    Start from a random graph on 30 vertices. At each stage n, run
    simulated-annealing-meets-tabu local search minimising the exact
    monochromatic K5 count: every iteration scores every edge flip by
    its exact delta, then flips a random edge among the T smallest
    deltas, with T cooling geometrically from edges/10 to 1 and a
    short tabu tenure on flipped edges. Then add one vertex with
    random incident edges and repeat, up to n_target. This mirrors
    the incremental schedule Exoo used to build (5,5,42) graphs,
    at a far smaller budget. No claim is made from the residue.
    """
    import re
    import shutil
    import subprocess
    import tempfile

    if not shutil.which("gcc"):
        return None
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "ramsey_search.c"
        exe = Path(tmp) / "ramsey_search"
        src.write_text(C_SOURCE)
        build = subprocess.run(
            ["gcc", "-O3", "-march=native", "-o", str(exe), str(src), "-lm"],
            capture_output=True, text=True)
        if build.returncode != 0:
            build = subprocess.run(
                ["gcc", "-O2", "-o", str(exe), str(src), "-lm"],
                capture_output=True, text=True)
            if build.returncode != 0:
                return None
        run = subprocess.run(
            [str(exe), str(n_target), str(seed), str(iters_per_stage)],
            capture_output=True, text=True, timeout=900)
        if run.returncode != 0:
            raise RuntimeError(run.stderr[-2000:])
    stages = {}
    current = None
    for line in run.stdout.splitlines():
        m = re.match(r"STAGE n=(\d+) best=(\d+) verify=(\d+) "
                     r"iters=(\d+) seconds=([0-9.]+)", line)
        if m:
            current = int(m.group(1))
            stages[current] = {
                "n": current,
                "best_mono_k5": int(m.group(2)),
                "c_recount": int(m.group(3)),
                "iterations_used": int(m.group(4)),
                "cumulative_seconds": float(m.group(5)),
            }
            continue
        m = re.match(r"EDGES (\d+):(.*)", line)
        if m:
            nn = int(m.group(1))
            edges = [[int(a), int(b)] for a, b in
                     re.findall(r"(\d+)-(\d+)", m.group(2))]
            stages[nn]["red_edges"] = edges
    out = {
        "method": "Exoo-style incremental simulated annealing with tabu "
                  "tenure, C core embedded in analysis.py, exact delta "
                  "for every edge each iteration, random choice among "
                  "the T smallest deltas, T cooling from edges/10 to 1, "
                  "tabu tenure 10 to 20, grow n from 30 to 44 one "
                  "vertex at a time",
        "seed": seed,
        "iterations_per_stage_budget": iters_per_stage,
        "stages": [stages[k] for k in sorted(stages)],
        "by_n": {},
        "claim": "none; heuristic residue only, not a bound",
    }
    for nn in (42, 43, 44):
        st = stages[nn]
        recount = independent_recount(nn, st["red_edges"], 5)
        assert recount["total"] == st["best_mono_k5"] == st["c_recount"], \
            (nn, recount, st["best_mono_k5"])
        degrees = [0] * nn
        for a, b in st["red_edges"]:
            degrees[a] += 1
            degrees[b] += 1
        out["by_n"][str(nn)] = {
            "n": nn,
            "best_mono_k5": st["best_mono_k5"],
            "independent_recount_of_best": recount,
            "iterations_used_at_this_stage": st["iterations_used"],
            "best_graph_red_edge_count": len(st["red_edges"]),
            "best_graph_degrees": degrees,
            "best_graph_red_edges": st["red_edges"],
        }
    # Keep stage edge lists only for 42, 43, 44 to bound file size.
    for st in out["stages"]:
        if st["n"] not in (42, 43, 44):
            st.pop("red_edges", None)
    return out


def heuristic_python_fallback(n, seed=20261229):
    """Small pure-Python focused search, used only if gcc is absent."""
    rng = random.Random(seed + n)
    init = paley41_seed(n, rng, 0)
    res = search_one(n, rng, 8000, init)
    red_edges = edge_list(res["best_adj"], n)
    recount = independent_recount(n, red_edges, 5)
    assert recount["total"] == res["best_mono_k5"]
    return {
        "n": n, "best_mono_k5": res["best_mono_k5"],
        "independent_recount_of_best": recount,
        "best_graph_red_edges": red_edges,
    }


def main():
    t0 = time.time()
    results = {
        "lane": "Great Mysteries Lab three-pillars: Ramsey numbers",
        "ai_declared": True, "solved": 0, "claims": 0, "spend_usd": 0,
        "exact": exact_small(),
        "heuristic_r55": None,
    }
    print("running incremental heuristic search n=30..44 ...", flush=True)
    heur = heuristic_c()
    if heur is None:
        print("gcc not available, using python fallback", flush=True)
        heur = {"method": "python fallback focused local search",
                "by_n": {str(n): heuristic_python_fallback(n)
                         for n in (42, 43, 44)},
                "claim": "none; heuristic residue only, not a bound"}
    results["heuristic_r55"] = heur
    for n in (42, 43, 44):
        h = heur["by_n"][str(n)]
        print(f"  n={n} best mono K5 = {h['best_mono_k5']} "
              f"(recount {h['independent_recount_of_best']})", flush=True)
    results["runtime_seconds"] = round(time.time() - t0, 2)
    OUT.write_text(json.dumps(results, indent=2) + "\n")
    print(f"wrote {OUT} in {results['runtime_seconds']}s")


if __name__ == "__main__":
    main()
