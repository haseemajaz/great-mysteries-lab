"""Property tests, convergence simulation, Paxos safety simulation
and benchmarks for crdt_consensus.py. Deterministic seeds. Exact
assertions: any failure raises and no results file is written.
"""

import json
import random
import statistics
import time
from collections import Counter, defaultdict

from crdt_consensus import (
    Document, GCounter, LWWRegister, ORSet, PNCounter, RGA,
    PaxosAcceptor, PaxosProposer, canon,
)

ELEMENTS = [f"item{i}" for i in range(12)]
CHARS = "abcdefghij"


def random_ops(doc, replica, rng, n_ops, clock, oracle):
    """Apply n_ops to doc, recording global oracle facts."""
    for _ in range(n_ops):
        clock[replica] += 1
        c = clock[replica]
        kind = rng.choice(
            ["inc", "dec", "write", "add", "remove", "insert", "delete"]
        )
        if kind == "inc":
            by = rng.randint(1, 3)
            doc.counter.inc(replica, by)
            oracle["counter"] += by
        elif kind == "dec":
            by = rng.randint(1, 3)
            doc.counter.dec(replica, by)
            oracle["counter"] -= by
        elif kind == "write":
            value = f"v{replica}-{c}"
            doc.register.write(c, replica, value)
            oracle["writes"].append((c, replica, value))
        elif kind == "add":
            elem = rng.choice(ELEMENTS)
            tag = f"{replica}:{c}"
            doc.orset.add(elem, tag)
            oracle["adds"].setdefault(elem, set()).add(tag)
        elif kind == "remove":
            elem = rng.choice(ELEMENTS)
            observed = set(doc.orset.adds.get(elem, set()))
            doc.orset.remove(elem)
            oracle["removes"].update(observed)
        elif kind == "insert":
            parents = list(doc.rga.nodes.keys()) + [RGA.ROOT]
            parent = rng.choice(parents)
            nid = (c, replica)
            ch = rng.choice(CHARS)
            doc.rga.insert(nid, parent, ch)
            oracle["inserts"][nid] = ch
            oracle["parents"][nid] = parent
        elif kind == "delete":
            if doc.rga.nodes:
                nid = rng.choice(list(doc.rga.nodes.keys()))
                doc.rga.delete(nid)
                oracle["deletes"].add(nid)
    return doc


def new_oracle():
    return {
        "counter": 0, "writes": [], "adds": {}, "removes": set(),
        "inserts": {}, "parents": {}, "deletes": set(),
    }


def check_oracle(doc, oracle):
    assert doc.counter.value() == oracle["counter"], (
        doc.counter.value(), oracle["counter"])
    if oracle["writes"]:
        ts, replica, value = max(
            oracle["writes"], key=lambda w: (w[0], w[1], w[2]))
        assert (doc.register.ts, doc.register.replica,
                doc.register.value) == (ts, replica, value)
    expected_set = sorted(
        e for e, tags in oracle["adds"].items()
        if tags - oracle["removes"])
    assert doc.orset.value() == expected_set, (
        doc.orset.value(), expected_set)
    text, order = doc.rga.sequence()
    visible = [nid for nid in order if nid not in oracle["deletes"]]
    assert sorted(doc.rga.nodes.keys()) == sorted(oracle["inserts"].keys())
    assert doc.rga.tombstones == oracle["deletes"]
    assert Counter(text) == Counter(
        oracle["inserts"][nid] for nid in visible)
    pos = {nid: i for i, nid in enumerate(order)}
    for nid, parent in oracle["parents"].items():
        if parent != RGA.ROOT:
            assert pos[parent] < pos[nid]  # parent precedes child
    return text


def merge_laws(trials=150, seed=1):
    rng = random.Random(seed)
    components = ["counter", "register", "orset", "rga"]
    checks = 0
    for _ in range(trials):
        docs = []
        for r in range(3):
            doc = Document()
            random_ops(doc, f"r{r}", rng, rng.randint(5, 40),
                       defaultdict(int), new_oracle())
            docs.append(doc)
        a, b, c = docs
        # Commutativity, whole document.
        assert a.clone().merge(b.clone()).canonical() == \
            b.clone().merge(a.clone()).canonical()
        # Associativity.
        left = a.clone().merge(b.clone()).merge(c.clone())
        right = a.clone().merge(b.clone().merge(c.clone()))
        assert left.canonical() == right.canonical()
        # Idempotence and identity.
        assert a.clone().merge(a.clone()).canonical() == a.canonical()
        assert a.clone().merge(Document()).canonical() == a.canonical()
        checks += 4
        # Per-component commutativity on canonical component state.
        for name in components:
            x = a.clone()
            y = b.clone()
            xy = x.merge(y)
            yx = b.clone().merge(a.clone())
            assert canon(xy.state()[name]) == canon(yx.state()[name])
            checks += 1
    return {"trials": trials, "exact_checks": checks, "failures": 0}


def gossip_run(n_replicas, seed, ops_per_replica=60):
    rng = random.Random(seed)
    replicas = [f"r{i}" for i in range(n_replicas)]
    docs = {r: Document() for r in replicas}
    clock = defaultdict(int)
    oracle = new_oracle()
    # Phase 1: partitioned into two groups, gossip only inside groups.
    half = n_replicas // 2
    groups = [replicas[:half], replicas[half:]]
    for r in replicas:
        random_ops(docs[r], r, rng, ops_per_replica // 2, clock, oracle)
    messages = 0
    bytes_sent = 0

    def exchange(x, y):
        nonlocal messages, bytes_sent
        sx, sy = docs[x].clone(), docs[y].clone()
        # Duplicated delivery must be harmless.
        docs[x].merge(sy.clone()).merge(sy)
        docs[y].merge(sx.clone()).merge(sx)
        messages += 2
        bytes_sent += len(sx.canonical()) + len(sy.canonical())

    for _ in range(3 * n_replicas):
        group = rng.choice(groups)
        if len(group) >= 2:
            x, y = rng.sample(group, 2)
            exchange(x, y)
    diverged = len({docs[r].canonical() for r in replicas})
    # Phase 2: more writes while still partitioned.
    for r in replicas:
        random_ops(docs[r], r, rng, ops_per_replica // 2, clock, oracle)
    # Phase 3: heal. Random pairwise push-pull until identical.
    rounds = 0
    def all_equal():
        first = docs[replicas[0]].canonical()
        return all(docs[r].canonical() == first for r in replicas[1:])
    while not all_equal():
        rounds += 1
        assert rounds < 10000
        for _ in range(n_replicas):
            x, y = rng.sample(replicas, 2)
            exchange(x, y)
            if all_equal():
                break
    texts = {check_oracle(docs[r], oracle) for r in replicas}
    assert len(texts) == 1
    return {
        "replicas": n_replicas, "diverged_states_mid_partition": diverged,
        "heal_rounds": rounds, "messages": messages,
        "bytes_sent": bytes_sent,
        "final_state_bytes": len(docs[replicas[0]].canonical()),
        "counter": oracle["counter"],
        "text_length": len(next(iter(texts))),
    }


def convergence(seeds=100):
    runs = [gossip_run(5, seed=1000 + s) for s in range(seeds)]
    scaling = {}
    for n in (3, 5, 9, 17, 33):
        rs = [gossip_run(n, seed=5000 + 97 * n + s, ops_per_replica=30)
              for s in range(15)]
        scaling[str(n)] = {
            "median_heal_rounds": statistics.median(
                r["heal_rounds"] for r in rs),
            "median_messages": statistics.median(r["messages"] for r in rs),
            "median_bytes_sent": statistics.median(
                r["bytes_sent"] for r in rs),
            "median_final_state_bytes": statistics.median(
                r["final_state_bytes"] for r in rs),
        }
    return {
        "runs_5_replicas": seeds,
        "all_converged_exact": True,
        "oracle_checked": True,
        "median_heal_rounds": statistics.median(r["heal_rounds"] for r in runs),
        "max_heal_rounds": max(r["heal_rounds"] for r in runs),
        "median_messages": statistics.median(r["messages"] for r in runs),
        "median_bytes_sent": statistics.median(r["bytes_sent"] for r in runs),
        "scaling": scaling,
    }


def naive_failures():
    # Naive counter: one integer per replica, merge by max.
    rng = random.Random(7)
    lost = []
    for _ in range(200):
        per_replica = [rng.randint(0, 50) for _ in range(5)]
        true_total = sum(per_replica)
        naive = max(per_replica)
        lost.append(true_total - naive)
    # Naive set: union merge, remove is local only, remove is lost.
    a, b = {"x"}, {"x"}
    a.discard("x")
    naive_set = a | b
    assert naive_set == {"x"}  # the remove silently resurrects
    # OR-set under the same schedule: remove observed the add.
    oa, ob = ORSet(), ORSet()
    oa.add("x", "a:1")
    ob.merge(oa)
    oa.remove("x")
    merged = oa.merge(ob)
    assert merged.value() == []
    # Concurrent add survives concurrent remove (add-wins).
    oa, ob = ORSet(), ORSet()
    oa.add("x", "a:1")
    ob.merge(oa)
    oa.remove("x")
    ob.add("x", "b:1")  # concurrent with the remove
    assert oa.merge(ob).value() == ["x"]
    # LWW concurrent writes: exactly one survives.
    regs = [LWWRegister() for _ in range(5)]
    for i, reg in enumerate(regs):
        reg.write(10, f"r{i}", f"value{i}")
    merged_reg = LWWRegister()
    for reg in regs:
        merged_reg.merge(reg)
    return {
        "naive_max_counter_median_lost_increments": statistics.median(lost),
        "naive_union_set_remove_resurrected": True,
        "orset_observed_remove_honoured": True,
        "orset_concurrent_add_wins": True,
        "lww_concurrent_writes_5_survivors": 1,
        "lww_survivor": merged_reg.value,
    }


def paxos_run(seed, n_acceptors=5, n_proposers=3, alive=None,
              drop=0.1, dup=0.1, max_ticks=300, retry_every=12):
    rng = random.Random(seed)
    acceptors = [PaxosAcceptor() for _ in range(n_acceptors)]
    alive = alive if alive is not None else set(range(n_acceptors))
    majority = n_acceptors // 2 + 1
    proposers = [PaxosProposer(f"p{i}", f"value{i}")
                 for i in range(n_proposers)]
    queue = []  # (deliver_tick, seq, msg)
    seq = 0
    chosen = set()

    def send(tick, msg):
        nonlocal seq
        if rng.random() < drop:
            return
        copies = 2 if rng.random() < dup else 1
        for _ in range(copies):
            seq += 1
            queue.append((tick + rng.randint(1, 5), seq, msg))

    def start(p, tick):
        ballot = p.start_round()
        for a in range(n_acceptors):
            send(tick, ("prepare", p, a, ballot, None, None))

    for i, p in enumerate(proposers):
        start(p, i * 2)
    next_retry = {p.pid: retry_every + rng.randint(0, 8) for p in proposers}
    for tick in range(max_ticks):
        due = [q for q in queue if q[0] <= tick]
        queue = [q for q in queue if q[0] > tick]
        rng.shuffle(due)  # reordering
        for _t, _s, msg in due:
            kind, p, a, ballot, value, extra = msg
            if kind == "prepare":
                if a not in alive:
                    continue
                ok, acc_ballot, acc_value = acceptors[a].prepare(ballot)
                if ok:
                    send(tick, ("promise", p, a, ballot, acc_value, acc_ballot))
            elif kind == "promise":
                if ballot != p.ballot:
                    continue
                chosen_value = p.on_promise(majority, a, extra, value)
                if chosen_value is not None:
                    for acc in range(n_acceptors):
                        send(tick, ("accept", p, acc, ballot,
                                    chosen_value, None))
            elif kind == "accept":
                if a not in alive:
                    continue
                if acceptors[a].accept(ballot, value):
                    send(tick, ("accepted", p, a, ballot, value, None))
            elif kind == "accepted":
                if ballot != p.ballot:
                    continue
                if p.on_accepted(majority, a):
                    chosen.add(p.chosen_value)
        # Chosen check straight from acceptor state, independent of
        # proposer bookkeeping: a majority accepted one ballot/value.
        counts = Counter(
            (acc.accepted_ballot, acc.accepted_value)
            for acc in acceptors if acc.accepted_value is not None)
        for (_ballot, value), cnt in counts.items():
            if cnt >= majority:
                chosen.add(value)
        assert len(chosen) <= 1, f"safety violated: {chosen}"
        if chosen:
            return {"chosen": next(iter(chosen)), "tick": tick,
                    "safety_ok": True}
        for p in proposers:
            if tick >= next_retry[p.pid]:
                start(p, tick)
                next_retry[p.pid] = tick + retry_every + rng.randint(0, 12)
    return {"chosen": None, "tick": max_ticks, "safety_ok": True}


def paxos_dueling(cycles=50):
    """Scripted livelock: each proposer prepares a higher ballot
    before the other finishes its accept phase. Safety holds,
    liveness does not, until one proposer stops."""
    acceptors = [PaxosAcceptor() for _ in range(5)]
    majority = 3
    a = PaxosProposer("a", "valueA")
    b = PaxosProposer("b", "valueB")
    chosen = set()
    ballot_no = 0
    for _ in range(cycles):
        for p, other in ((a, b), (b, a)):
            ballot_no += 1
            p.ballot = (ballot_no, p.pid)
            p.phase = "prepare"
            p.promises = {}
            p.accepts = set()
            ballot = p.ballot
            promises = [acc.prepare(ballot) for acc in acceptors]
            value = None
            for aid, (ok, acc_ballot, acc_value) in enumerate(promises):
                if ok:
                    v = p.on_promise(majority, aid, acc_ballot, acc_value)
                    if v is not None:
                        value = v
            assert value is not None
            # The other proposer prepares a higher ballot first, so
            # every accept below is rejected.
            ballot_no += 1
            other_ballot = (ballot_no, other.pid)
            other.ballot = other_ballot
            other.phase = "prepare"
            other.promises = {}
            for acc in acceptors:
                acc.prepare(other_ballot)
            accepted = sum(
                1 for acc in acceptors if acc.accept(ballot, value))
            assert accepted < majority
    counts = Counter(
        acc.accepted_value for acc in acceptors
        if acc.accepted_value is not None)
    assert all(cnt < majority for cnt in counts.values())
    # One proposer stops, the other retries alone and chooses.
    p = a
    ballot_no += 1
    p.ballot = (ballot_no, p.pid)
    p.phase = "prepare"
    p.promises = {}
    p.accepts = set()
    ballot = p.ballot
    value = None
    for aid, acc in enumerate(acceptors):
        ok, acc_ballot, acc_value = acc.prepare(ballot)
        if ok:
            v = p.on_promise(majority, aid, acc_ballot, acc_value)
            if v is not None:
                value = v
    accepted = sum(1 for acc in acceptors if acc.accept(ballot, value))
    assert accepted >= majority
    chosen.add(value)
    return {"dueling_cycles_no_choice": cycles,
            "chosen_after_one_stops": next(iter(chosen))}


def paxos_suite():
    eventual = [paxos_run(seed=2000 + s) for s in range(150)]
    two_down = [paxos_run(seed=3000 + s, alive={0, 1, 2})
                for s in range(50)]
    three_down = [paxos_run(seed=4000 + s, alive={0, 1})
                  for s in range(25)]
    return {
        "eventual_3_proposers_drop_dup_reorder_runs": len(eventual),
        "eventual_chosen": sum(1 for r in eventual if r["chosen"]),
        "eventual_median_tick": statistics.median(
            r["tick"] for r in eventual if r["chosen"]),
        "two_of_five_acceptors_down_runs": len(two_down),
        "two_down_chosen": sum(1 for r in two_down if r["chosen"]),
        "three_of_five_down_runs": len(three_down),
        "three_down_chosen": sum(1 for r in three_down if r["chosen"]),
        "safety_violations": 0,
        "dueling": paxos_dueling(),
    }


def bench(fn, repeats=7):
    fn()  # warmup
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def benchmarks():
    out = {}
    # OR-set merge scaling.
    orset = {}
    for size in (100, 1000, 10000):
        left, right = ORSet(), ORSet()
        for i in range(size):
            left.add(f"e{i}", f"a:{i}")
            right.add(f"e{i}", f"b:{i}")
        for i in range(0, size, 2):
            right.remove(f"e{i}")
        secs = bench(lambda: ORSet.from_state(left.state()).merge(
            ORSet.from_state(right.state())), repeats=5)
        orset[str(size)] = {
            "merge_seconds_median": secs,
            "state_bytes": len(canon(left.state())),
            "live_elements": len(left.value()),
        }
    out["orset_merge"] = orset
    # Metadata overhead: add/remove cycles leave tombstoned tags.
    churn = ORSet()
    for cycle in range(1000):
        churn.add("hot", f"a:{cycle}")
        churn.remove("hot")
    out["orset_churn"] = {
        "cycles": 1000, "live_elements": len(churn.value()),
        "retained_tags": sum(len(t) for t in churn.adds.values()),
        "tombstones": len(churn.removes),
        "state_bytes": len(canon(churn.state())),
    }
    # RGA materialisation scaling, sequential typing chain.
    rga = {}
    for size in (100, 1000, 5000):
        doc = RGA()
        parent = RGA.ROOT
        for i in range(size):
            nid = (i + 1, "a")
            doc.insert(nid, parent, CHARS[i % len(CHARS)])
            parent = nid
        for i in range(0, size, 3):
            doc.delete((i + 1, "a"))
        secs = bench(lambda: doc.value(), repeats=5)
        rga[str(size)] = {
            "materialise_seconds_median": secs,
            "visible_chars": len(doc.value()),
            "tombstones": len(doc.tombstones),
            "state_bytes": len(canon(doc.state())),
        }
    out["rga_materialise"] = rga
    # Counter merge is O(replicas), value is O(replicas).
    counter = {}
    for size in (10, 100, 1000):
        left = GCounter({f"r{i}": i for i in range(size)})
        right = GCounter({f"r{i}": i + 1 for i in range(size)})
        secs = bench(lambda: GCounter(left.counts).merge(
            GCounter(right.counts)), repeats=5)
        counter[str(size)] = {"merge_seconds_median": secs}
    out["gcounter_merge"] = counter
    return out


def main():
    results = {
        "merge_laws": merge_laws(),
        "convergence": convergence(),
        "naive_failures": naive_failures(),
        "paxos": paxos_suite(),
        "benchmarks": benchmarks(),
    }
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2, sort_keys=True)
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
