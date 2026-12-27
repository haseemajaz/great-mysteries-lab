"""CDCL SAT solver, Great Mysteries Lab computer science lane.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI) wrote this code under his direction.

Two configurations share one engine so the comparison is honest:
- baseline: static variable order by occurrence, fixed majority phase,
  no restarts.
- improved: VSIDS-style activity branching, phase saving, Luby
  restarts. This bundle is the heuristic improvement under test.

Both use two watched literals, unit propagation, 1UIP conflict
analysis, clause learning, backjumping and learnt-clause reduction.
No claim about P versus NP is made or implied.
"""

import time


class SolverTimeout(Exception):
    pass


def classify_instance(clauses, n_vars):
    """Structure detector for the round three hybrid.

    Round one finding: VSIDS alone won on random 3-SAT and lost badly
    on pigeonhole, static order the reverse. The encodings differ in a
    measurable way. Random 3-SAT clauses mix signs, so the fraction of
    pure-sign clauses (all positive or all negative) is 2/8 = 0.25 in
    expectation. Pigeonhole and graph colouring encodings are built
    from pure-sign clauses only, fraction 1.0. Threshold 0.6 sits
    between the two regimes and was fixed from that theory before the
    round three benchmark, not fitted to its instances.

    Returns feature dict plus chosen strategy: "static" for structured
    encodings, "vsids" otherwise.
    """
    total = len(clauses)
    pure = 0
    binary = 0
    length_sum = 0
    occ = [0] * (n_vars + 1)
    for clause in clauses:
        length_sum += len(clause)
        if len(clause) == 2:
            binary += 1
        if clause and (all(lit > 0 for lit in clause)
                       or all(lit < 0 for lit in clause)):
            pure += 1
        for lit in clause:
            occ[abs(lit)] += 1
    pure_fraction = pure / total if total else 0.0
    binary_fraction = binary / total if total else 0.0
    mean_occ = sum(occ[1:]) / n_vars if n_vars else 0.0
    if mean_occ > 0:
        var_occ = sum((o - mean_occ) ** 2 for o in occ[1:]) / n_vars
        occ_cv = var_occ ** 0.5 / mean_occ
    else:
        occ_cv = 0.0
    structured = pure_fraction >= 0.6
    return {
        "pure_sign_fraction": pure_fraction,
        "binary_fraction": binary_fraction,
        "mean_clause_length": length_sum / total if total else 0.0,
        "occurrence_cv": occ_cv,
        "strategy": "static" if structured else "vsids",
    }


def luby(i):
    """Luby restart sequence: 1,1,2,1,1,2,4,..."""
    k = 1
    while (1 << k) - 1 < i:
        k += 1
    if i == (1 << k) - 1:
        return 1 << (k - 1)
    return luby(i - (1 << (k - 1)) + 1)


class CDCL:
    def __init__(self, clauses, n_vars, improved=True, timeout=30.0,
                 use_vsids=None, use_phase=None, use_restarts=None,
                 hybrid=False, max_conflicts=None,
                 switch_at_conflicts=None, signal_switch=None):
        self.n = n_vars
        self.improved = improved
        self.hybrid_info = None
        self.max_conflicts = max_conflicts
        # Round four mid-search switching: start with the routed
        # strategy, switch branching once after this many conflicts,
        # keeping learnt clauses. Budget fixed before the benchmark.
        self.switch_at_conflicts = switch_at_conflicts
        # Round five failure-signal switching: switch branching
        # once when learnt-clause quality stays poor, measured by
        # mean LBD over a trailing window, instead of at a fixed
        # conflict count. Parameters fixed before the benchmark.
        self.signal_switch = signal_switch
        self.switched = False
        self.switch_at = None
        if hybrid:
            # Round three hybrid: detector picks between the two round
            # one parents exactly as ablated, static order or VSIDS
            # alone. Phase saving and restarts stay off, they added
            # nothing in round one.
            self.hybrid_info = classify_instance(clauses, n_vars)
            self.use_vsids = self.hybrid_info["strategy"] == "vsids"
            self.use_phase = False
            self.use_restarts = False
        else:
            self.use_vsids = improved if use_vsids is None else use_vsids
            self.use_phase = improved if use_phase is None else use_phase
            self.use_restarts = (improved if use_restarts is None
                                 else use_restarts)
        self.timeout = timeout
        self.start = time.time()

        self.clauses = []          # list of list of int
        self.learnt = []           # parallel bool
        self.deleted = []          # parallel bool
        self.lbd = []              # literal block distance, learnt only
        self.watches = {}          # literal -> list of clause indices

        self.assign = [0] * (n_vars + 1)     # 0 unassigned, 1 true, -1 false
        self.level = [0] * (n_vars + 1)
        self.reason = [-1] * (n_vars + 1)
        self.phase = [1] * (n_vars + 1)      # saved phase
        self.trail = []
        self.trail_lim = []
        self.qhead = 0

        self.activity = [0.0] * (n_vars + 1)
        self.var_inc = 1.0
        occ_pos = [0] * (n_vars + 1)
        occ_neg = [0] * (n_vars + 1)

        self.ok = True
        self.unit_lits = []
        for clause in clauses:
            clause = list(dict.fromkeys(clause))
            if any(-lit in clause for lit in clause):
                continue  # tautology
            for lit in clause:
                self.activity[abs(lit)] += 1.0
                if lit > 0:
                    occ_pos[lit] += 1
                else:
                    occ_neg[-lit] += 1
            if len(clause) == 0:
                self.ok = False
            elif len(clause) == 1:
                self.unit_lits.append(clause[0])
            else:
                self._add_clause(clause, learnt=False)

        # fixed majority phase for baseline, initial phase for improved
        for v in range(1, n_vars + 1):
            self.phase[v] = 1 if occ_pos[v] >= occ_neg[v] else -1
        self.static_order = sorted(
            range(1, n_vars + 1), key=lambda v: -self.activity[v])

        self.decisions = 0
        self.propagations = 0
        self.conflicts = 0
        self.learnt_count = 0
        self.restarts = 0
        self.lbd_history = []
        self.learnt_len_history = []

    # ----- basics -----------------------------------------------------
    def _add_clause(self, clause, learnt, lbd=0):
        idx = len(self.clauses)
        self.clauses.append(clause)
        self.learnt.append(learnt)
        self.deleted.append(False)
        self.lbd.append(lbd)
        self.watches.setdefault(clause[0], []).append(idx)
        self.watches.setdefault(clause[1], []).append(idx)
        return idx

    def _value_lit(self, lit):
        a = self.assign[abs(lit)]
        if a == 0:
            return 0
        return a if lit > 0 else -a

    def _enqueue(self, lit, reason=-1):
        v = abs(lit)
        val = self._value_lit(lit)
        if val != 0:
            return val > 0
        self.assign[v] = 1 if lit > 0 else -1
        self.level[v] = len(self.trail_lim)
        self.reason[v] = reason
        self.trail.append(lit)
        return True

    def _cancel_until(self, level):
        if len(self.trail_lim) <= level:
            return
        target = self.trail_lim[level]
        for lit in self.trail[target:]:
            v = abs(lit)
            if self.use_phase:
                self.phase[v] = self.assign[v]
            self.assign[v] = 0
            self.reason[v] = -1
            self.level[v] = 0
        del self.trail[target:]
        del self.trail_lim[level:]
        self.qhead = min(self.qhead, len(self.trail))

    # ----- propagation ------------------------------------------------
    def _propagate(self):
        """Return conflicting clause index, or -1."""
        while self.qhead < len(self.trail):
            p = self.trail[self.qhead]
            self.qhead += 1
            self.propagations += 1
            false_lit = -p
            watch_list = self.watches.get(false_lit, [])
            kept = []
            conflict = -1
            i = 0
            while i < len(watch_list):
                idx = watch_list[i]
                i += 1
                if self.deleted[idx]:
                    continue
                clause = self.clauses[idx]
                # make clause[1] the watched literal that became false
                if clause[0] == false_lit:
                    clause[0], clause[1] = clause[1], clause[0]
                if clause[1] != false_lit:
                    kept.append(idx)
                    continue
                a0 = self.assign[abs(clause[0])]
                first_val = a0 if clause[0] > 0 else -a0
                if first_val > 0:
                    kept.append(idx)
                    continue
                # look for a new literal to watch
                moved = False
                for k in range(2, len(clause)):
                    ak = self.assign[abs(clause[k])]
                    if ak == 0 or (ak > 0) == (clause[k] > 0):
                        clause[1], clause[k] = clause[k], clause[1]
                        self.watches.setdefault(clause[1], []).append(idx)
                        moved = True
                        break
                if moved:
                    continue
                kept.append(idx)
                if first_val < 0:
                    conflict = idx
                    # keep the rest of the watch list untouched
                    kept.extend(watch_list[i:])
                    break
                if not self._enqueue(clause[0], reason=idx):
                    conflict = idx
                    kept.extend(watch_list[i:])
                    break
            self.watches[false_lit] = kept
            if conflict != -1:
                return conflict
        return -1

    # ----- conflict analysis ------------------------------------------
    def _bump(self, v):
        self.activity[v] += self.var_inc
        if self.activity[v] > 1e100:
            for u in range(1, self.n + 1):
                self.activity[u] *= 1e-100
            self.var_inc *= 1e-100

    def _analyse(self, conflict_idx):
        learnt = [0]
        seen = bytearray(self.n + 1)
        path_c = 0
        p = None
        idx = len(self.trail) - 1
        clause_idx = conflict_idx
        bt_level = 0
        levels_seen = set()
        while True:
            clause = self.clauses[clause_idx]
            start = 0 if p is None else 1
            for lit in clause[start:]:
                v = abs(lit)
                if not seen[v] and self.level[v] > 0:
                    if self.use_vsids:
                        self._bump(v)
                    seen[v] = 1
                    levels_seen.add(self.level[v])
                    if self.level[v] >= len(self.trail_lim):
                        path_c += 1
                    else:
                        learnt.append(lit)
                        if self.level[v] > bt_level:
                            bt_level = self.level[v]
            while not seen[abs(self.trail[idx])]:
                idx -= 1
            p = self.trail[idx]
            idx -= 1
            seen[abs(p)] = 0
            path_c -= 1
            if path_c <= 0:
                break
            clause_idx = self.reason[abs(p)]
        learnt[0] = -p
        if self.use_vsids:
            self.var_inc *= 1.0 / 0.95
        return learnt, bt_level, len(levels_seen)

    def _reduce_db(self):
        """Delete half the learnt clauses, keeping glue and locked ones."""
        candidates = []
        for idx in range(len(self.clauses)):
            if not self.learnt[idx] or self.deleted[idx]:
                continue
            clause = self.clauses[idx]
            if len(clause) <= 2 or self.lbd[idx] <= 3:
                continue
            v0 = abs(clause[0])
            if self.assign[v0] != 0 and self.reason[v0] == idx:
                continue  # locked as a reason
            candidates.append(idx)
        candidates.sort(key=lambda i: (self.lbd[i], len(self.clauses[i])),
                        reverse=True)
        for idx in candidates[:len(candidates) // 2]:
            self.deleted[idx] = True

    def _switch_due(self):
        if (self.switch_at_conflicts is not None
                and self.conflicts >= self.switch_at_conflicts):
            return True
        sig = self.signal_switch
        if sig is None:
            return False
        window = sig["window"]
        if (self.conflicts < sig["min_conflicts"]
                or len(self.lbd_history) < window):
            return False
        recent = self.lbd_history[-window:]
        return sum(recent) / window >= sig["lbd_threshold"]

    # ----- branching ----------------------------------------------------
    def _pick_branch(self):
        if self.use_vsids:
            best, best_act = 0, -1.0
            for v in range(1, self.n + 1):
                if self.assign[v] == 0 and self.activity[v] > best_act:
                    best, best_act = v, self.activity[v]
            if best == 0:
                return 0
            return best * self.phase[best]
        for v in self.static_order:
            if self.assign[v] == 0:
                return v * self.phase[v]
        return 0

    # ----- main loop ----------------------------------------------------
    def solve(self):
        if not self.ok:
            return self._result("UNSAT", None)
        for lit in self.unit_lits:
            if not self._enqueue(lit):
                return self._result("UNSAT", None)
        if self._propagate() != -1:
            return self._result("UNSAT", None)

        restart_index = 1
        conflicts_until_restart = 100 * luby(restart_index)
        conflicts_since_restart = 0
        next_reduce = 2000

        while True:
            conflict = self._propagate()
            if conflict != -1:
                self.conflicts += 1
                conflicts_since_restart += 1
                if (self.max_conflicts is not None
                        and self.conflicts > self.max_conflicts):
                    raise SolverTimeout()
                if len(self.trail_lim) == 0:
                    return self._result("UNSAT", None)
                learnt, bt_level, lbd = self._analyse(conflict)
                self.lbd_history.append(lbd)
                self.learnt_len_history.append(len(learnt))
                self._cancel_until(bt_level)
                if len(learnt) == 1:
                    if not self._enqueue(learnt[0]):
                        return self._result("UNSAT", None)
                else:
                    # watch the literal with the highest level second
                    max_i = max(range(1, len(learnt)),
                                key=lambda i: self.level[abs(learnt[i])])
                    learnt[1], learnt[max_i] = learnt[max_i], learnt[1]
                    idx = self._add_clause(learnt, learnt=True, lbd=lbd)
                    self.learnt_count += 1
                    self._enqueue(learnt[0], reason=idx)
                if not self.switched and self._switch_due():
                    # Switch branching after conflict analysis, keep
                    # learnt clauses, restart search from level 0.
                    self.switched = True
                    self.switch_at = self.conflicts
                    self.use_vsids = not self.use_vsids
                    self._cancel_until(0)
                if self.conflicts >= next_reduce:
                    self._reduce_db()
                    next_reduce += 2000
                if self.conflicts % 512 == 0:
                    if time.time() - self.start > self.timeout:
                        raise SolverTimeout()
                if (self.use_restarts
                        and conflicts_since_restart >= conflicts_until_restart):
                    self._cancel_until(0)
                    self.restarts += 1
                    restart_index += 1
                    conflicts_until_restart = 100 * luby(restart_index)
                    conflicts_since_restart = 0
            else:
                lit = self._pick_branch()
                if lit == 0:
                    model = {v: self.assign[v] > 0
                             for v in range(1, self.n + 1)}
                    return self._result("SAT", model)
                self.trail_lim.append(len(self.trail))
                self.decisions += 1
                self._enqueue(lit)

    def _result(self, status, model):
        return {
            "status": status,
            "model": model,
            "decisions": self.decisions,
            "propagations": self.propagations,
            "conflicts": self.conflicts,
            "learnt": self.learnt_count,
            "restarts": self.restarts,
            "switched": self.switched,
            "switch_at": self.switch_at,
            "lbd_history": self.lbd_history,
            "learnt_len_history": self.learnt_len_history,
            "hybrid": self.hybrid_info,
            "time_s": time.time() - self.start,
        }


def check_model(clauses, model):
    """Independent check: every clause has a true literal."""
    for clause in clauses:
        if not any(model[abs(lit)] == (lit > 0) for lit in clause):
            return False
    return True


def solve(clauses, n_vars, improved=True, timeout=30.0, **flags):
    return CDCL(clauses, n_vars, improved=improved,
                timeout=timeout, **flags).solve()
