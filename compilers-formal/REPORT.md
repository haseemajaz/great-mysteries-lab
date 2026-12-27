# Compilers and formal verification, first attack

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting. Haseem chooses the problems and approves every claim.

## Open problems checked, 27 Dec 2026

Compiler correctness has three established strengths of answer.
Prove the whole compiler once, as CompCert does with a machine
checked proof, at the cost of adopting a separate toolchain.
Check each optimisation run, translation validation, as Alive2
does for LLVM with an SMT solver, which has found dozens of real
LLVM bugs. Or search for optimal code and verify the result,
superoptimisation: STOKE by stochastic search, Souper by
enumerative synthesis plus SMT, both finding optimisations that
shipped in production compilers. Equality saturation with
e-graphs (egg) explores many equivalent forms at once and
extracts the cheapest, avoiding rewrite-order commitment.
Sources read this round:
https://university2u.com/programming/compilers/papers/compilers-2/
and
https://github.com/aziky-lang/aziky/blob/HEAD/research/superoptimization.md

No SMT solver is available in this workspace, so this lane is
SMT-free by construction, which is itself the design constraint:
what can be proved with normal forms and exhaustive checking
alone, and where exactly does that run out?

## What was built

`optimiser.py`: an optimiser for arithmetic expressions over
variables and constants with + - * & | ^ << >> / % and unary
negation and bitwise not. Semantics is total and defined:
unbounded integers, or unsigned wraparound modulo 2**w.
Signed-overflow undefined behaviour, the thing that makes C
optimisation subtle and Alive2 a refinement checker rather than
an equality checker, is deliberately not modelled. That is a
real limitation, stated plainly: nothing here transfers to C
signed arithmetic without redoing the semantics.

Rewrites: constant folding, identities, reassociation with
constant collection, like-term combining (including recognising
x<<k as a coefficient), common-factor extraction, strength
reduction of constant multiplication to shift/add/subtract when
the weighted cost model (mul 3, div/mod 8, everything else 1)
says it wins, division and modulo by powers of two to shift and
mask, absorption, De Morgan in the shrinking direction, and a
polynomial normal-form candidate compared on cost for the
+,-,* fragment. Width-specific rules fire only at that width:
x & 255 = x at width 8, never at width 32 or unbounded, and
255*x at width 8 becomes -x, not (x<<8)-x.

Verification, three tiers, strongest first:

1. Polynomial normal form over Z, or Z/2**w. Decides equivalence
   exactly for the +,-,* fragment over Z. Over Z/2**w it is
   sound but not complete: 128*x*(x-1) is the zero function mod
   256 but not the zero polynomial, so normal form says
   "unknown" and exhaustive checking says "equal". Both verdicts
   are in results.json.
2. Exhaustive width-8 evaluation, NumPy vectorised, deciding
   equivalence exactly at width 8 for up to 3 variables
   (16.7M-point truth table). A second, independent SWAR
   packed-bigint evaluator cross-checks it.
3. Random differential testing at width 32 with edge values.
   Testing, not proof, reported as such.

`benchmark.py` runs everything and writes `results.json`.
`benchmark_output.txt` is the full run log.

## Results

Corpus: 2,000 random expressions per family, depth 4, plus a
bloated copy of each wrapped in semantics-preserving redundancy
(+0, *1, double negation, x-x, (e+c)-c, |0). Planted bloat
inflates reduction, so raw and bloated are both reported.
Weighted cost reduction, raw / bloated:

| family | width 8 | width 32 |
|---|---|---|
| ring (+,-,*) 3 var | 34.5% / 53.4% | 33.3% / 52.5% |
| full language 2 var | 49.5% / 63.8% | 48.5% / 63.1% |
| full language 3 var | 48.6% / 62.9% | 47.5% / 62.1% |

No expression in 12,000 optimisations got more expensive under
the cost model. Optimising 2,000 expressions takes 0.2 to 1.4
seconds depending on family and shared CPU. Compiled-lambda
scalar evaluation of 50 bloated expressions over 20,000 inputs
each: 1.76 s original, 1.23 s optimised, checksums identical.
Python interpreter overhead dominates that number; it shows
direction, not machine-code speed.

Verification of the optimiser itself:

- Exhaustive width-8 proof, optimiser output versus input:
  300 full-language 2-variable expressions, 0 mismatches;
  20 ring 3-variable expressions, 0 mismatches.
- Normal-form proof, ring fragment at width 32 and unbounded:
  1,755 proved equal, 2,245 left the ring fragment because
  strength reduction introduced shifts (so normal form cannot
  judge them; exhaustive and random tiers cover those), 0 failed.
- Random differential testing at width 32: 2,000 expressions,
  200 random inputs plus edge values each, 0 mismatches.
- The two exhaustive evaluators agree on 134 of 134 random
  expressions where both apply.

Trap suite: 8 plausible but wrong rewrites, all disproved with
counterexamples, for example (x<<1)>>1 = x fails at x=128,
x*2/2 = x fails at x=128 at width 8, (x+y)>>1 =
(x>>1)+(y>>1) fails at x=y=1. Six tricky true rewrites all
proved exhaustively, including (x^y) + 2*(x&y) = x+y and
(x|y) + (x&y) = x+y.

Checker timing, one expression: NumPy exhaustive 2-variable
truth table 0.0001 s, 3-variable 0.43 s. Scalar Python 2-variable
0.29 s. SWAR packed-bigint 2-variable 0.29 s, no faster than
scalar here because multiplication needs lane extraction;
packed multiplication is a convolution across lanes, not a
per-lane product, which is recorded in the code where it bites.

## Superoptimiser

Breadth-first enumeration by node count for one variable at
width 8, deduplicated by full 256-point signature. Grammar:
terminals x and constants {0,1,2,3,7,8,15,16,255}, unary neg
and not, shifts by 1 to 4, binary + - * & | ^. No div/mod.
Distinct functions found by size: 10, 11, 92, 211, 2,043,
7,157, 65,117, 285,644. Total 360,285 distinct functions with
an expression of at most 8 nodes, enumerated in about 26
seconds. First expression found for a signature is size-optimal
within this grammar, and only within this grammar.

Findings against the hand-written optimiser: 255*x optimal is
-x, which the optimiser also finds. x & (x-1), clear lowest set
bit, has the equal-size alternative x & ~-x. Nibble swap
(x & 15) | (x << 4) has the equal-size but higher-cost
alternative -(~16 * (15 & x)), since 17*(x&15) puts the low
nibble in both halves. Several targets are already optimal in
the grammar: x ^ (x>>4), x - (x>>1), x + (x<<2), x*x. Where
the target uses a constant outside the grammar, such as 10*x
or 100*x, the grammar optimum is larger than the target; that
is a grammar limitation, not an optimiser win, and the table in
results.json keeps both numbers visible.

## Bugs the verification caught, recorded plainly

This is the most useful output of the round. Every one was
found by a checker disagreeing, not by reading code.

1. Common-factor extraction removed every occurrence of the
   factor instead of one: y*z*z + y*y*z factored wrongly,
   dropping a factor of z. Normal-form checking failed 35 of
   4,000 ring cases before the fix, 0 after.
2. SWAR subtraction bias 256 was masked to 8 bits, becoming 0,
   so borrows chained across lanes. The NumPy cross-check
   caught it; scalar evaluation at the reported counterexample
   agreed with NumPy, not with SWAR.
3. Shift semantics disagreed between evaluators: the vectorised
   checker masked shift amounts modulo 8, x86 style, while the
   scalar evaluator shifted by the full amount. The optimiser
   was also creating shifts of 8 or more at width 8, legal
   under the stated semantics, wrong on real hardware that
   masks. Both fixed: one semantics, stated in the code, and
   the optimiser now uses the signed representative for
   coefficients and folds shifts at or beyond the width to 0.
4. Strength reduction destroyed like-term combining: 2x+3x
   became x + (x<<1) + (x<<1) because 2x and 3x were rewritten
   before the addition saw them. Fixed by recognising x<<k as
   a coefficient during combining; 2x+3x now reaches x + (x<<2).
5. The evaluation-speed benchmark masked only the final result,
   so intermediate overflow leaked into shifts and divisions
   and the checksums disagreed. Fixed by masking after every
   operation in the generated code. The benchmark was wrong,
   not the optimiser, and the checksum comparison is what
   exposed it.

## Honest limits

Solved 0, claims 0. This is a small expression optimiser with
strong checking for its size, not a verified compiler. No
control flow, no memory, no floating point, no signed-overflow
undefined behaviour, no poison. Exhaustive checking decides
width 8 only; width 32 rests on normal-form proof for the ring
fragment plus differential testing elsewhere. The cost model is
a stated guess, not measured hardware cost. Corpus is random
expressions, not real program code, and planted bloat inflates
the headline reduction, which is why raw numbers lead.

## Next criterion, fixed in advance

Round two must do one of these or report failure: an e-graph
equality-saturation extractor over the same rewrite rules,
beating the greedy optimiser's weighted cost on the same raw
corpus with exhaustive width-8 verification of every extraction;
or a two-variable superoptimiser to size 7 with signature
compression, reporting functions found and time against the
one-variable counts above; or Alive-style refinement semantics
with poison, where the trap suite is re-run and at least the
signed-overflow cases change verdict. No claim beyond the
measured criterion.
