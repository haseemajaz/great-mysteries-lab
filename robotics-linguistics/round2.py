import heapq, json, math, os, random, re, statistics, time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(20261227)

# ---------- 3D voxel planning ----------
N = 24
DIRS = [(x,y,z) for x in (-1,0,1) for y in (-1,0,1) for z in (-1,0,1) if (x,y,z)!=(0,0,0)]

def make_map(density, rng):
    obs = set()
    for x in range(N):
        for y in range(N):
            for z in range(N):
                if rng.random() < density:
                    obs.add((x,y,z))
    start, goal = (0,0,0), (N-1,N-1,N-1)
    obs.discard(start); obs.discard(goal)
    return obs, start, goal

def search(obs, start, goal, astar=True):
    def h(p): return math.dist(p, goal)
    openh = [(h(start) if astar else 0.0, 0.0, start)]
    g = {start: 0.0}; seen = set(); expanded = 0
    while openh:
        f, gc, p = heapq.heappop(openh)
        if p in seen: continue
        seen.add(p); expanded += 1
        if p == goal: return gc, expanded
        for d in DIRS:
            q = (p[0]+d[0], p[1]+d[1], p[2]+d[2])
            if not all(0 <= q[i] < N for i in range(3)) or q in obs: continue
            # no corner cutting: axis neighbours along each nonzero axis must be free
            ok = True
            for i in range(3):
                if d[i]:
                    r = list(p); r[i] += d[i]
                    if tuple(r) in obs: ok = False; break
            if not ok: continue
            ng = gc + math.dist(p, q)
            if ng < g.get(q, 1e18):
                g[q] = ng
                heapq.heappush(openh, (ng + (h(q) if astar else 0.0), ng, q))
    return None, expanded

def seg_free(a, b, obs):
    steps = max(2, int(math.dist(a,b)*4))
    for i in range(steps+1):
        t = i/steps
        p = tuple(int(round(a[j]+t*(b[j]-a[j]))) for j in range(3))
        if p in obs: return False
    return True

def rrt(obs, start, goal, rng, star=False, iters=4000, step=2.5):
    nodes = [tuple(float(v) for v in start)]; parent = [-1]; cost = [0.0]
    goalf = tuple(float(v) for v in goal)
    for _ in range(iters):
        target = goalf if rng.random() < 0.1 else tuple(rng.uniform(0, N-1) for _ in range(3))
        ni = min(range(len(nodes)), key=lambda i: math.dist(nodes[i], target))
        d = math.dist(nodes[ni], target)
        if d < 1e-9: continue
        new = tuple(nodes[ni][j] + step/d*(target[j]-nodes[ni][j]) for j in range(3)) if d > step else target
        if not seg_free(nodes[ni], new, obs): continue
        best, bestc = ni, cost[ni] + math.dist(nodes[ni], new)
        if star:
            for i, nd in enumerate(nodes):
                if math.dist(nd, new) <= 4.0 and seg_free(nd, new, obs):
                    c = cost[i] + math.dist(nd, new)
                    if c < bestc: best, bestc = i, c
        nodes.append(new); parent.append(best); cost.append(bestc)
        idx = len(nodes)-1
        if star:
            for i, nd in enumerate(nodes[:-1]):
                if math.dist(nd, new) <= 4.0 and bestc + math.dist(new, nd) < cost[i] and seg_free(new, nd, obs):
                    parent[i] = idx; cost[i] = bestc + math.dist(new, nd)
        if math.dist(new, goalf) <= step and seg_free(new, goalf, obs):
            return bestc + math.dist(new, goalf), len(nodes)
    return None, len(nodes)

robotics = []
for density in (0.0, 0.1, 0.2, 0.3):
    rows = []
    for m in range(8):
        rng = random.Random(7919*m + 104729*int(density*10) + 13)
        obs, start, goal = make_map(density, rng)
        t0=time.time(); opt, exp_a = search(obs, start, goal, True); ta=(time.time()-t0)*1000
        if m < 3:
            t0=time.time(); opt_d, exp_d = search(obs, start, goal, False); td=(time.time()-t0)*1000
        else:
            opt_d, exp_d, td = opt, None, None
        row = {"map": m, "solvable": opt is not None, "astar_eq_dijkstra": (opt==opt_d) or (opt is not None and opt_d is not None and abs(opt-opt_d)<1e-9),
               "opt": opt, "astar_expanded": exp_a, "dijkstra_expanded": exp_d, "astar_ms": round(ta,2), "dijkstra_ms": (round(td,2) if td is not None else None)}
        if opt is not None:
            for name, star in (("rrt", False), ("rrtstar", True)):
                t0=time.time(); c, nn = rrt(obs, start, goal, random.Random(77+m), star=star); tt=(time.time()-t0)*1000
                row[name+"_success"] = c is not None
                row[name+"_ratio"] = round(c/opt,4) if c else None
                row[name+"_ms"] = round(tt,2); row[name+"_nodes"] = nn
        rows.append(row); print(density, row, flush=True)
    solv = [r for r in rows if r["solvable"]]
    def med(key, src=solv):
        v=[r[key] for r in src if r.get(key) is not None]
        return round(statistics.median(v),4) if v else None
    robotics.append({"density": density, "maps": 8, "solvable": len(solv),
        "astar_eq_dijkstra": sum(r["astar_eq_dijkstra"] for r in rows),
        "astar_expanded_med": med("astar_expanded"), "dijkstra_expanded_med": med("dijkstra_expanded"),
        "astar_ms_med": med("astar_ms"),
        "rrt_success": [sum(r.get("rrt_success",False) for r in solv), len(solv)], "rrt_ratio_med": med("rrt_ratio"), "rrt_ms_med": med("rrt_ms"),
        "rrtstar_success": [sum(r.get("rrtstar_success",False) for r in solv), len(solv)], "rrtstar_ratio_med": med("rrtstar_ratio"), "rrtstar_ms_med": med("rrtstar_ms"),
        "rows": rows})

# ---------- linguistics MLE ----------
def strip_gutenberg(text):
    a = text.find("*** START OF")
    if a >= 0: text = text[text.find("\n", a)+1:]
    b = text.find("*** END OF")
    if b >= 0: text = text[:b]
    return text

def tokens_of(path):
    text = strip_gutenberg(open(path, encoding="utf-8", errors="ignore").read())
    return re.findall(r"[^\W\d_]+", text.lower(), flags=re.UNICODE)

def ols_s(freqs, lo=10, hi=1000):
    pts = [(math.log(r+1), math.log(f)) for r, f in enumerate(freqs) if lo <= r+1 <= hi]
    n=len(pts); mx=sum(p[0] for p in pts)/n; my=sum(p[1] for p in pts)/n
    slope = sum((p[0]-mx)*(p[1]-my) for p in pts)/sum((p[0]-mx)**2 for p in pts)
    return round(-slope,4)

def mle_alpha(freqs):
    # Clauset discrete power law on frequencies f >= xmin, xmin by KS distance
    best = None
    vals = sorted(set(freqs))
    for xmin in [v for v in vals if v <= 50]:
        tail = [f for f in freqs if f >= xmin]
        if len(tail) < 50: continue
        alpha = 1 + len(tail)/sum(math.log(f/(xmin-0.5)) for f in tail)
        # KS against fitted CDF (continuous approx)
        tail_s = sorted(tail); ks = 0.0
        for i, f in enumerate(tail_s):
            cdf_emp = (i+1)/len(tail_s)
            cdf_fit = 1 - ((f+0.5)/(xmin-0.5))**(1-alpha) if f+0.5 > xmin-0.5 else 0.0
            ks = max(ks, abs(cdf_emp-cdf_fit))
        if best is None or ks < best[2]: best = (round(alpha,4), xmin, round(ks,4), len(tail))
    return {"alpha": best[0], "xmin": best[1], "ks": best[2], "tail_types": best[3],
            "implied_zipf_s": round(1/(best[0]-1),4) if best[0] > 1 else None}

def heaps(toks):
    seen=set(); pts=[]
    for i,t in enumerate(toks):
        seen.add(t)
        if (i+1) in (100,300,1000,3000,10000,30000,100000) or i+1==len(toks):
            pts.append((math.log(i+1), math.log(len(seen))))
    n=len(pts); mx=sum(p[0] for p in pts)/n; my=sum(p[1] for p in pts)/n
    beta=sum((p[0]-mx)*(p[1]-my) for p in pts)/sum((p[0]-mx)**2 for p in pts)
    return round(beta,4)

ling = {}
for name, fn in [("pride_en","pride_and_prejudice.txt"),("alice_en","alice.txt"),
                 ("candide_fr","candide_fr.txt"),("prozess_de","der_prozess_de.txt")]:
    toks = tokens_of(os.path.join(HERE, fn))
    freqs = sorted(Counter(toks).values(), reverse=True)
    ling[name] = {"tokens": len(toks), "types": len(freqs),
        "hapax_frac": round(sum(1 for f in freqs if f==1)/len(freqs),4),
        "ols_s_10_1000": ols_s(freqs), "mle": mle_alpha(freqs), "heaps_beta": heaps(toks)}
    print(name, ling[name], flush=True)

urdu = json.load(open(os.path.join(HERE, "urdu_makhzan_token_ids.json")))
freqs = sorted(urdu["counts_by_id"], reverse=True)
ling["urdu_makhzan_sample"] = {"tokens": len(urdu["token_ids"]), "types": len(freqs),
    "files": len(urdu["files"]), "hapax_frac": round(sum(1 for f in freqs if f==1)/len(freqs),4),
    "ols_s_10_1000": ols_s(freqs), "mle": mle_alpha(freqs), "heaps_beta": heaps(urdu["token_ids"])}
print("urdu", ling["urdu_makhzan_sample"])

json.dump({"robotics_3d": robotics, "linguistics": ling},
          open(os.path.join(HERE, "results_round2.json"), "w"), indent=1)
print("done")
