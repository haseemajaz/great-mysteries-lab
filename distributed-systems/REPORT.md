# Distributed systems and databases, first attack

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane. Simulation only, in one Python process. No real
network, no persistence, no Byzantine faults, no production claim.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for literature search, code, computation and
drafting. Haseem chooses the problems and approves every claim.

## Open problems checked, 27 Dec 2026

- Consensus: Fischer, Lynch and Paterson (1985) proved no
  deterministic protocol guarantees termination in a fully
  asynchronous system with even one crash fault. Paxos (Lamport,
  written 1989, published 1998) and Raft (Ongaro and Ousterhout,
  2014) keep safety unconditionally and get liveness only under
  partial synchrony, when timing eventually behaves. Safety versus
  liveness is the organising split of the whole field.
- CAP: Gilbert and Lynch (2002) proved a partitioned system must
  choose between linearisable consistency and availability.
  Consensus systems choose consistency and refuse writes on the
  minority side. CRDT systems choose availability and converge
  later. Neither choice is free, the cost just moves.
- CRDTs: Shapiro, Preguica, Baquero and Zawirski (2011) defined
  strong eventual consistency. State-based CRDTs whose states form
  a join semilattice converge because merge is commutative,
  associative and idempotent, so messages may be duplicated,
  reordered or retried. The open edges are semantics, not
  convergence: concurrent add versus remove needs a chosen answer,
  global invariants across objects are not preserved, tombstone
  garbage collection stalls while any replica is unreachable, and
  Byzantine-tolerant CRDTs remain research prototypes, not
  mainstream libraries, per search results checked today.

## What was implemented

In crdt_consensus.py, from scratch, standard library only:

- G-Counter and PN-Counter, per-replica counts merged by maximum.
- Last-writer-wins register, ordered by timestamp then replica id.
- Observed-remove set, add-wins: each add carries a unique tag, a
  remove tombstones only tags the remover had observed.
- RGA text sequence: each character node has a unique id and a
  parent it was inserted after, deletes are tombstones,
  materialisation is a deterministic depth-first walk.
- A composite document holding all four, merged componentwise.
- Single-decree Paxos: acceptors with promise and accepted state,
  proposers with unique ordered ballots, majority quorums.

In analysis.py, the harness: random operation generation, an
independent oracle computed from the global operation log, merge
law property tests, a partition and gossip convergence simulation
with duplicated delivery, naive baseline failures, a Paxos message
simulation with loss, duplication, reordering, crashes and a
scripted dueling-proposer livelock, and scaling benchmarks.
Deterministic seeds throughout. Every check is an exact assertion,
any failure raises and no results file is written.

## Merge laws, exact

150 random divergent document triples, 1,200 exact checks, 0
failures. For the whole document and for each component separately:
merge is commutative, associative, idempotent, and merging the
empty document is an identity. Equality is canonical serialised
state, byte for byte, not just equal query values. This is the
semilattice condition Shapiro et al. require, checked on random
states rather than proved. Random testing is not a proof, stated
plainly.

## Convergence under partition, exact

100 runs, 5 replicas, 60 random operations per replica across all
four types. Replicas write and gossip only inside two partition
groups, write more while partitioned, then the partition heals and
random pairwise push-pull gossip runs with every state delivered
twice. All 100 runs converged to byte-identical canonical state,
median 3 heal rounds, maximum 5, median 52 messages, median about
52,837 bytes sent. Every converged state matched the independent
oracle exactly: counter total, register winner, OR-set contents,
RGA node set, tombstone set, visible character multiset, and every
parent preceding its child in the materialised order.

Scaling, 15 runs per size, 30 operations per replica. Heal rounds
grow slowly, bytes grow fast, because full state is shipped every
exchange:

| replicas | median heal rounds | median messages | median bytes sent | median final state bytes |
|---:|---:|---:|---:|---:|
| 3 | 2 | 16 | 8,118 | 817 |
| 5 | 3 | 52 | 32,213 | 1,168 |
| 9 | 4 | 118 | 118,721 | 1,805 |
| 17 | 5 | 270 | 551,037 | 3,607 |
| 33 | 6 | 542 | 2,020,957 | 6,659 |

At 33 replicas about 300 times the final state size crosses the
wire to converge. That is the measured cost of naive state-based
gossip and the reason delta-state CRDTs exist. Not implemented
here, it is the obvious next dent.

## Naive baselines fail, measured

- Naive counter, one integer merged by maximum: median 78
  increments lost out of 5 replicas each counting to at most 50.
  Per-replica counts are not an optimisation, they are the fix.
- Naive set, union merge: a remove on one replica resurrects after
  merging with a replica that still holds the element. The OR-set
  under the same schedule honours the observed remove, and a
  concurrent add correctly survives a concurrent remove.
- LWW register: 5 concurrent writes at the same timestamp, exactly
  1 survives. Convergence is guaranteed, the other 4 writes are
  silently gone. That is the semantics a user of LWW is buying.

## Paxos safety and liveness, simulated

Message simulation, 5 acceptors, 3 competing proposers, 10 percent
message loss, 10 percent duplication, random delay and reordering,
proposers retry with randomised backoff. Safety checked two ways
every tick: proposer bookkeeping, and independently from acceptor
state, a majority accepting one ballot and value.

- 150 of 150 runs chose a value, median tick 14.
- 2 of 5 acceptors down: 50 of 50 runs still chose. Majority
  quorum tolerates 2 crash faults, as theory says.
- 3 of 5 acceptors down: 0 of 25 runs chose, safety intact. No
  majority, no decision, exactly the CAP choice made visible.
- Scripted dueling proposers: each prepares a higher ballot before
  the other finishes accepting, 50 cycles, no value chosen, safety
  intact throughout. When one proposer stops, the other chooses
  immediately. This is the FLP liveness failure in miniature, a
  schedule, not a proof.
- Safety violations after the fix below: 0.

## Failure caught by the harness, recorded

The first Paxos version counted promise and accepted messages,
including duplicates, toward the majority. Under duplicated
delivery a proposer could reach a fake majority from fewer than 3
acceptors, and the safety assertion caught two different chosen
values in one run. Fixed by deduplicating per acceptor id, which
is what real implementations do with connection identity. A second
bug in the dueling script made ballots grow exponentially and the
finale ballot was no longer the highest; fixed with a plain
increasing counter. Both failures are why the assertions exist.
An early full run was also killed under shared CPU contention from
parallel lanes, no results were taken from it.

## Benchmarks, local and indicative

Median of repeats, shared CPU, treat as order of magnitude only.
Full numbers in results.json.

- OR-set merge: about 0.13 ms at 100 elements, 1.8 ms at 1,000,
  61 ms at 10,000 in this Python implementation. State size about
  188 KB at 10,000 elements.
- OR-set churn: 1,000 add and remove cycles on one element leave
  0 live elements but 1,000 retained tags and 1,000 tombstones,
  about 15.8 KB of state for an empty set. Metadata growth is
  real and garbage collection needs causal stability.
- RGA materialisation: about 0.08 ms at 100 nodes, 0.71 ms at
  1,000, 4.4 ms at 5,000, with one third of nodes tombstoned.
- G-Counter merge: about 3 microseconds at 10 replicas, 0.25 ms
  at 1,000 replicas. Merge cost is linear in replica count.

## Honest verdict

Nothing here is new. The implementations reproduce textbook CRDT
and Paxos behaviour and the harness verifies the textbook
properties exactly on random schedules: merge laws, convergence
to an independent oracle after partition, quorum tolerance,
minority refusal, dueling livelock. The measured costs are the
useful part: full-state gossip bytes, tombstone retention, LWW
write loss, naive merge data loss. No claim, no novelty, no
production readiness. Crash recovery, persistence, membership
change, Byzantine faults and real networking are all absent.

## Next criterion, fixed in advance

Delta-state gossip for the composite document must converge to the
same canonical state on the same 100 seeds while sending under
20 percent of the full-state bytes at 33 replicas, or the delta
design is not helping. Separately, a Raft-style replicated log
must keep log matching exact under leader crash and partition
across 100 seeded runs, with committed entries never lost, or the
implementation is wrong and gets reported as such.

## Files

- crdt_consensus.py: CRDTs, composite document, Paxos roles.
- analysis.py: property tests, simulations, benchmarks.
- results.json: all numbers above, written only if every exact
  assertion passes.
