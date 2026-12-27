"""State-based CRDTs plus single-decree Paxos, simulation only.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI) wrote this code under his direction. No network,
no persistence, no Byzantine faults. Crash and partition behaviour
is modelled by message delay, loss, duplication and reordering in
the test harness, not by real processes.
"""

import copy
import json


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


class GCounter:
    def __init__(self, counts=None):
        self.counts = dict(counts or {})

    def inc(self, replica, by=1):
        assert by > 0
        self.counts[replica] = self.counts.get(replica, 0) + by

    def merge(self, other):
        for r, v in other.counts.items():
            if v > self.counts.get(r, 0):
                self.counts[r] = v
        return self

    def value(self):
        return sum(self.counts.values())

    def state(self):
        return {"counts": dict(sorted(self.counts.items()))}

    @classmethod
    def from_state(cls, s):
        return cls(s["counts"])


class PNCounter:
    def __init__(self, p=None, n=None):
        self.p = p or GCounter()
        self.n = n or GCounter()

    def inc(self, replica, by=1):
        self.p.inc(replica, by)

    def dec(self, replica, by=1):
        self.n.inc(replica, by)

    def merge(self, other):
        self.p.merge(other.p)
        self.n.merge(other.n)
        return self

    def value(self):
        return self.p.value() - self.n.value()

    def state(self):
        return {"p": self.p.state(), "n": self.n.state()}

    @classmethod
    def from_state(cls, s):
        return cls(GCounter.from_state(s["p"]), GCounter.from_state(s["n"]))


class LWWRegister:
    """Last writer wins by (timestamp, replica, value). Concurrent
    writes at the same timestamp are resolved by replica id, so all
    but one concurrent write are lost. That loss is measured in the
    harness, it is the semantics, not a bug."""

    def __init__(self, ts=-1, replica="", value=None):
        self.ts = ts
        self.replica = replica
        self.value = value

    def write(self, ts, replica, value):
        if (ts, replica, str(value)) > (self.ts, self.replica, str(self.value)):
            self.ts, self.replica, self.value = ts, replica, value

    def merge(self, other):
        if (other.ts, other.replica, str(other.value)) > (
            self.ts, self.replica, str(self.value)
        ):
            self.ts, self.replica, self.value = other.ts, other.replica, other.value
        return self

    def state(self):
        return {"ts": self.ts, "replica": self.replica, "value": self.value}

    @classmethod
    def from_state(cls, s):
        return cls(s["ts"], s["replica"], s["value"])


class ORSet:
    """Observed-remove set, add-wins. Each add carries a unique tag.
    A remove tombstones only the tags the remover had observed, so a
    concurrent add survives a concurrent remove."""

    def __init__(self, adds=None, removes=None):
        self.adds = {e: set(t) for e, t in (adds or {}).items()}
        self.removes = set(removes or [])

    def add(self, elem, tag):
        self.adds.setdefault(elem, set()).add(tag)

    def remove(self, elem):
        for tag in self.adds.get(elem, set()):
            self.removes.add(tag)

    def merge(self, other):
        for e, tags in other.adds.items():
            self.adds.setdefault(e, set()).update(tags)
        self.removes.update(other.removes)
        return self

    def value(self):
        return sorted(
            e for e, tags in self.adds.items() if tags - self.removes
        )

    def state(self):
        return {
            "adds": {e: sorted(t) for e, t in sorted(self.adds.items())},
            "removes": sorted(self.removes),
        }

    @classmethod
    def from_state(cls, s):
        return cls(s["adds"], s["removes"])


class RGA:
    """Replicated growable array for text. Each character node has a
    unique id (counter, replica) and a parent id it was inserted
    after. Deletes are tombstones. Materialisation is a depth-first
    walk, children of a node ordered by descending id, which is
    deterministic on every replica holding the same node set."""

    ROOT = (0, "")

    def __init__(self, nodes=None, tombstones=None):
        # id tuple -> (parent tuple, char)
        self.nodes = dict(nodes or {})
        self.tombstones = set(tombstones or [])

    def insert(self, node_id, parent_id, char):
        assert len(char) == 1
        if node_id in self.nodes:
            assert self.nodes[node_id] == (parent_id, char)
        self.nodes[node_id] = (parent_id, char)

    def delete(self, node_id):
        self.tombstones.add(node_id)

    def merge(self, other):
        for nid, payload in other.nodes.items():
            if nid in self.nodes:
                assert self.nodes[nid] == payload
            else:
                self.nodes[nid] = payload
        self.tombstones.update(other.tombstones)
        return self

    def sequence(self):
        children = {}
        for nid, (parent, _ch) in self.nodes.items():
            children.setdefault(parent, []).append(nid)
        for lst in children.values():
            lst.sort(reverse=True)
        out = []
        stack = list(reversed(children.get(self.ROOT, [])))
        # Iterative DFS that visits a node then its children in order.
        order = []
        stack = [(nid, False) for nid in reversed(children.get(self.ROOT, []))]
        while stack:
            nid, expanded = stack.pop()
            if not expanded:
                order.append(nid)
                for child in reversed(children.get(nid, [])):
                    stack.append((child, False))
        for nid in order:
            if nid not in self.tombstones:
                out.append(self.nodes[nid][1])
        return "".join(out), order

    def value(self):
        return self.sequence()[0]

    def state(self):
        return {
            "nodes": sorted(
                [list(nid), list(parent), ch]
                for nid, (parent, ch) in self.nodes.items()
            ),
            "tombstones": sorted(list(t) for t in self.tombstones),
        }

    @classmethod
    def from_state(cls, s):
        nodes = {
            (nid[0], nid[1]): ((parent[0], parent[1]), ch)
            for nid, parent, ch in s["nodes"]
        }
        tombs = {(t[0], t[1]) for t in s["tombstones"]}
        return cls(nodes, tombs)


class Document:
    """One replica state: PN-counter, LWW register, OR-set, RGA."""

    def __init__(self):
        self.counter = PNCounter()
        self.register = LWWRegister()
        self.orset = ORSet()
        self.rga = RGA()

    def merge(self, other):
        self.counter.merge(other.counter)
        self.register.merge(other.register)
        self.orset.merge(other.orset)
        self.rga.merge(other.rga)
        return self

    def state(self):
        return {
            "counter": self.counter.state(),
            "register": self.register.state(),
            "orset": self.orset.state(),
            "rga": self.rga.state(),
        }

    def canonical(self):
        return canon(self.state())

    def clone(self):
        return copy.deepcopy(self)


class PaxosAcceptor:
    def __init__(self):
        self.promised = None      # highest ballot promised
        self.accepted_ballot = None
        self.accepted_value = None

    def prepare(self, ballot):
        if self.promised is None or ballot > self.promised:
            self.promised = ballot
            return True, self.accepted_ballot, self.accepted_value
        return False, self.accepted_ballot, self.accepted_value

    def accept(self, ballot, value):
        if self.promised is None or ballot >= self.promised:
            self.promised = ballot
            self.accepted_ballot = ballot
            self.accepted_value = value
            return True
        return False


class PaxosProposer:
    """Ballots are (round, proposer_id), globally unique and ordered."""

    def __init__(self, pid, own_value):
        self.pid = pid
        self.own_value = own_value
        self.round = 0
        self.ballot = None
        self.promises = {}        # acceptor id -> (accepted_ballot, value)
        self.accepts = set()      # acceptor ids, duplicates ignored
        self.chosen_value = None  # value this proposer got accepted
        self.phase = "idle"

    def start_round(self):
        self.round += 1
        self.ballot = (self.round, self.pid)
        self.promises = {}
        self.accepts = set()
        self.phase = "prepare"
        return self.ballot

    def on_promise(self, majority, acceptor, acc_ballot, acc_value):
        if self.phase != "prepare":
            return None
        # Duplicate delivery must not count twice toward a majority.
        # The first version of this code counted duplicates and the
        # safety assertion caught two chosen values. See REPORT.md.
        self.promises[acceptor] = (acc_ballot, acc_value)
        if len(self.promises) >= majority:
            seen = [(b, v) for b, v in self.promises.values() if b is not None]
            if seen:
                value = max(seen)[1]
            else:
                value = self.own_value
            self.phase = "accept"
            self.chosen_value = value
            return value
        return None

    def on_accepted(self, majority, acceptor):
        if self.phase != "accept":
            return False
        self.accepts.add(acceptor)
        if len(self.accepts) >= majority:
            self.phase = "chosen"
            return True
        return False
