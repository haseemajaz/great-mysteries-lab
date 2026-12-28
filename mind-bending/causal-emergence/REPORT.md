# Causal emergence lane 13: can macro beat micro causally?

Accounting: solved 0, claims 0, spent $0, earned $0. AI help declared.
Local only, nothing posted. Code: `analysis.py`. Data: `results.json`.
Source idea: `../IDEAS.md` item 2, Hoel effective information (EI).
Framework: Hoel, Albantakis and Tononi, "Quantifying causal emergence
shows that macro can beat micro", PNAS 2013. This lane is a calibration
and audit table, not a novelty claim.

## Question and method

EI of a transition probability matrix T under a uniform intervention on
the current state is I(X_t ; X_{t+1}) in bits, that is
H(mean row) minus mean row entropy. A macro model is a partition of the
micro states into blocks. Intervening uniformly on a macro state means
choosing a micro state uniformly inside the block, then recording which
block the next state lands in: macro TPM M = D^-1 S^T T S.
Effectiveness is the normalised form, EI / log2(number of states).

Every partition was searched exhaustively: 13 nontrivial partitions for
4-state systems, 4,138 for 8-state systems, 201 per 6-state random
system. All TPMs are exact, so headline numbers have no sampling error.
Systems: 3-bit majority voter, 3-bit AND-copy, 2-bit copy, 2-bit
XOR-copy, each with independent output bit-flip noise p; a 2-cluster
4-state Markov chain with switch probability eps; identity and constant
controls; 300 random Dirichlet TPMs.

## Headline exact numbers

| System | EI micro | Best EI macro | Delta | Best block sizes | Partitions beating micro |
|---|---|---|---|---|---|
| AND-copy 3-bit, p=0 | 0.543564 | 1.000000 | +0.456436 (+84.0%) | 7+1 | 21.2% of 4,138 |
| AND-copy 3-bit, p=0.1 | 0.456241 | 0.773282 | +0.317041 (+69.5%) | 4+3+1 (popcount blocks) | 20.3% |
| AND-copy 3-bit, p=0.3 | 0.145198 | 0.253912 | +0.108713 | 4+3+1 | 14.2% |
| Majority voter 3-bit, p=0 | 1.000000 | 1.000000 | 0.000000 | 4+4 | 0% |
| Majority voter 3-bit, p=0.1 | 0.862418 | 0.862418 | 0.000000 | 1+1+2+2+1+1 (symmetry merge) | 0% |
| Copy 2-bit, p=0 | 1.000000 | 1.000000 | 0.000000 | 2+2 | 0% |
| Copy 2-bit, p=0.1 | 0.742086 | 0.555545 | -0.186541 | 2+1+1 | 0% |
| Cluster chain, eps=0.1 | 0.531004 | 0.531004 | 0.000000 | 2+2 | 0% |
| Identity 8-state | 3.000000 | 2.807355 | -0.192645 | 2+1+1+1+1+1+1 | 0% |

Analytic checks pass to below 1e-12: AND-copy at p=0 has
EI micro = h(1/8) = 0.543564, majority and copy at p=0 have EI micro
exactly 1, identity 8-state has EI micro exactly 3.

So yes, macro beats micro in raw EI, by up to 0.456 bits here, and the
beat survives output noise (still +0.109 bits at p=0.3, gone only at
p=0.5 where everything is 0). The natural 7+1 AND partition alone gives
0.519604 at p=0.1, delta +0.063363; the exhaustive best is the
popcount grouping. In normalised effectiveness, macro wins far more
often: majority at p=0 goes 0.333 to 1.000, copy at p=0 goes 0.500 to
1.000. But effectiveness alone is weak evidence, since even the identity
system reaches effectiveness 1.000 with a trivial 7+1 partition.

## The control that decides the interpretation

Every raw beat above uses unequal block sizes. That is forced, not a
coincidence of these examples:

1. Equal-size partitions only: best macro delta was at most 2e-16
   across all structured systems, and negative in all 300 random
   systems. Reason: uniform over equal blocks plus uniform inside a
   block is exactly uniform over micro states, and the macro variables
   are functions of the micro variables, so the data processing
   inequality caps macro EI at micro EI.
2. Size-weighted intervention control: choose a macro block with
   probability proportional to its size, which also reproduces the
   micro-uniform intervention for any partition. Max macro delta over
   all partitions of all structured systems was 1.3e-15, that is zero.
   Concretely, the AND-copy p=0 winner drops from 1.000000 to exactly
   0.543564, equal to micro; the p=0.1 popcount winner drops from
   0.773282 to 0.450245, below micro 0.456241.

Interpretation: the macro beat is real under Hoel's metric, but it is
entirely a change of intervention repertoire. Coarse-graining with
unequal blocks upweights rare micro states (state 111 goes from weight
1/8 to weight 1/2 in the 7+1 AND macro), and that reweighting is where
the extra bits come from. Whether that counts as extra causal power
depends on whether uniform-over-macro-states is the physically right
intervention set at that scale. The numbers cannot settle that choice;
they do pin down exactly what the choice costs and buys.

## Noise and selection controls

Random TPMs rarely show emergence: for 6-state Dirichlet systems
(alpha 0.3, 1, 3; 100 each), only 9 to 11% had any of 201 partitions
beat micro, mean best delta was -0.070, -0.032 and -0.011 bits, max
best delta +0.089, and on average only about 0.07% of partitions beat
micro. Best-of-many-partitions selection alone does not manufacture
large beats; the AND-copy beat is structural (degeneracy plus a rare
informative state), not search luck.

Finite-sample control, fixed natural partition, plug-in EI from sampled
transitions, 2,000 reps: AND-copy p=0.1 exact delta +0.063363, but
plug-in delta at 50 samples per state averaged -0.013318 (sd 0.063316,
positive in 40.8% of reps), at 200 per state +0.042569 (sd 0.031440,
91.4% positive), at 1,000 per state +0.058498 (sd 0.013764, 100%
positive). Plug-in bias hits the larger micro model harder, so small
samples hide real macro beats. Majority p=0.1 exact delta -0.046678
was never positive in any rep at any sample size, so sampling noise
did not invent a beat there either.

## Falsifier verdict

Stated falsifier: no coarse-graining beats micro beyond noise. That is
falsified under Hoel's raw EI: exact beats up to +0.456436 bits with
zero sampling error. The stronger claim, that macro carries causal
power beyond the micro description under the same intervention
distribution, is falsified in the other direction: the size-weighted
control shows delta at most zero for every partition, as the data
processing inequality requires. Solved 0, claims 0: this is the known
Hoel effect plus an exact decomposition of where the bits come from,
not a new result.

## Next criterion

Pre-register one partition and one intervention repertoire on a lab
system with naturally unequal blocks (SAT routing or a CRDT, per
IDEAS.md) before computing anything. Require raw delta above 3 times
the finite-sample sd at the planned sample size and above the
best-of-partitions null from row-shuffled TPMs, and always report the
size-weighted delta beside the raw delta. Label any win
repertoire-dependent emergence unless the macro dynamics is not a pure
one-step partition, for example temporal coarse-graining or element
grouping with its own update rule, since only there can a beat survive
the size-weighted control. That surviving case is where a real dent
could live.
