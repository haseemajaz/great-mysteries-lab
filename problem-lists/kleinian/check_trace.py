#!/usr/bin/env python3
"""Exact Fricke trace identity check over Gaussian rationals. AI declared.
For A,B in SL(2,C): tr([A,B]) = x^2+y^2+z^2 - x*y*z - 2,
x=tr A, y=tr B, z=tr AB. Commutator [A,B]=A B A^-1 B^-1.
All arithmetic exact with fractions.Fraction pairs (re,im). No floats.
Deterministic pseudo-random SL2 matrices: product of elementary
[[1,t],[0,1]] and [[1,0],[s,1]] with Gaussian rational t,s, det=1 exactly.
"""
import json, random
from fractions import Fraction as F

def g(a,b=0): return (F(a),F(b))
def add(u,v): return (u[0]+v[0],u[1]+v[1])
def mul(u,v): return (u[0]*v[0]-u[1]*v[1],u[0]*v[1]+u[1]*v[0])
def neg(u): return (-u[0],-u[1])
def sub(u,v): return add(u,neg(v))
ONE, ZERO = g(1), g(0)
def matmul(A,B):
    return [[add(mul(A[i][0],B[0][j]),mul(A[i][1],B[1][j])) for j in range(2)] for i in range(2)]
def det(A): return sub(mul(A[0][0],A[1][1]),mul(A[0][1],A[1][0]))
def inv(A):  # det=1
    return [[A[1][1],neg(A[0][1])],[neg(A[1][0]),A[0][0]]]
def tr(A): return add(A[0][0],A[1][1])
def fmt(u):
    return f"{u[0]}" if u[1]==0 else f"{u[0]}+{u[1]}i"

rng=random.Random(20261229)
def rand_g():
    return (F(rng.randint(-5,5),rng.choice([1,1,2,3])), F(rng.randint(-5,5),rng.choice([1,1,2,3])))
def rand_sl2():
    M=[[ONE,ZERO],[ZERO,ONE]]
    for _ in range(4):
        t=rand_g()
        E=[[ONE,t],[ZERO,ONE]] if rng.random()<0.5 else [[ONE,ZERO],[t,ONE]]
        M=matmul(E,M)
    return M

cases=[]; failures=0
for k in range(200):
    A,B=rand_sl2(),rand_sl2()
    assert det(A)==ONE and det(B)==ONE
    comm=matmul(matmul(A,B),matmul(inv(A),inv(B)))
    x,y,z=tr(A),tr(B),tr(matmul(A,B))
    rhs=sub(add(add(mul(x,x),mul(y,y)),mul(z,z)), add(mul(mul(x,y),z), g(2)))
    lhs=tr(comm)
    ok=(lhs==rhs)
    failures+= (not ok)
    if k<5:
        cases.append({"case":k,"trA":fmt(x),"trB":fmt(y),"trAB":fmt(z),
                      "tr_commutator":fmt(lhs),"fricke_rhs":fmt(rhs),"equal":ok})
# Punctured-torus sanity: tr commutator = -2 is parabolic commutator condition.
# Example A=[[1,1],[0,1]]? That gives? Use classic: A=[[1,2],[0,1]], B=[[1,0],[-2,1]]
A=[[ONE,g(1)],[ZERO,ONE]]; B=[[ONE,ZERO],[g(0,2),ONE]]
comm=matmul(matmul(A,B),matmul(inv(A),inv(B)))
sanity={"A":"[[1,1],[0,1]]","B":"[[1,0],[2i,1]]","trA":fmt(tr(A)),"trB":fmt(tr(B)),
        "trAB":fmt(tr(matmul(A,B))),"tr_commutator":fmt(tr(comm))}

out={"ai_declared":True,"solved":0,"claims":0,"cost_usd":0,
 "identity":"tr([A,B]) = x^2+y^2+z^2-xyz-2, x=trA y=trB z=trAB, A,B in SL(2,C)",
 "arithmetic":"exact Gaussian rationals (fractions.Fraction), no floats",
 "seed":20261229,"trials":200,"failures":failures,"all_equal":failures==0,
 "first_cases":cases,"punctured_torus_sanity":sanity,
 "falsifier":"Any exact case with det=1 and lhs != rhs would falsify the identity as coded, or reveal a coding error. None found in 200 trials; this verifies coding and identity on samples, it proves nothing new.",
 "note":"Known classical identity (Fricke). This is a checkable dent only: a verified exact test harness for later Kleinian trace work, not a solution to any listed problem."}
with open(__file__.rsplit('/',1)[0]+"/results.json","w") as f: json.dump(out,f,indent=2)
print(json.dumps(out,indent=2))
