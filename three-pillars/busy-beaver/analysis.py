#!/usr/bin/env python3
"""Busy Beaver verification. AI declared. Solved 0, claims 0, $0.
Two independent simulators written from scratch:
  A) dict tape (sparse, naive, obviously correct)
  B) bytearray tape with offset (efficient, for BB(5) full run)
Notation: states A.. , per state two transitions (read 0, read 1),
each 3 chars: write(0/1), move(L/R), next state letter or Z=halt.
Halting transition writes, moves, and counts as a step.
"""
import json, time, itertools, os

CHAMPIONS = {
    1: ("1RZ1RZ", 1, 1),
    2: ("1RB1LB_1LA1RZ", 6, 4),
    # BB(3) step champion leaves 5 ones; Sigma(3)=6 is a different machine
    3: ("1RB1RZ_1LB0RC_1LC1LA", 21, 5),
    4: ("1RB1LB_1LA0LC_1RZ1LD_1RD0RA", 107, 13),
    5: ("1RB1LC_1RC1RB_1RD0LE_1LA1LD_1RZ0LA", 47176870, 4098),
}
SIGMA3_MACHINE = ("1RB1RZ_0RC1RB_1LC1LA", 14, 6)  # ones champion for n=3

def parse(code):
    """Return list per state: [(write,move,next_or_-1) for read 0, read 1]"""
    states = []
    for part in code.split("_"):
        assert len(part) == 6, part
        trans = []
        for i in (0, 3):
            w, mv, nxt = part[i], part[i+1], part[i+2]
            assert w in "01" and mv in "LR"
            trans.append((int(w), 1 if mv == "R" else -1,
                          -1 if nxt == "Z" else ord(nxt) - 65))
        states.append(trans)
    return states

def sim_dict(code, cap):
    """Simulator A: sparse dict tape."""
    table = parse(code)
    tape, head, state, steps = {}, 0, 0, 0
    lo = hi = 0
    while steps < cap:
        sym = tape.get(head, 0)
        w, mv, nxt = table[state][sym]
        if w: tape[head] = 1
        elif head in tape: del tape[head]
        head += mv; steps += 1
        lo, hi = min(lo, head), max(hi, head)
        if nxt == -1:
            return dict(halted=True, steps=steps, ones=len(tape),
                        head=head, span=[lo, hi])
        state = nxt
    return dict(halted=False, steps=steps, ones=len(tape), head=head, span=[lo, hi])

def sim_bytearray(code, cap, size=200000, offset=100000):
    """Simulator B: flat bytearray, integer-encoded transitions, tight loop."""
    table = parse(code)
    # encode: write, move, next
    flat = [(t[0], t[1], t[2]) for st in table for t in st]  # index state*2+sym
    tape = bytearray(size)
    head, state, steps = offset, 0, 0
    lo = hi = head
    while steps < cap:
        w, mv, nxt = flat[state * 2 + tape[head]]
        tape[head] = w
        head += mv; steps += 1
        if head < lo: lo = head
        elif head > hi: hi = head
        if nxt == -1:
            return dict(halted=True, steps=steps, ones=sum(tape),
                        head=head - offset, span=[lo - offset, hi - offset])
        state = nxt
    return dict(halted=False, steps=steps, ones=sum(tape),
                head=head - offset, span=[lo - offset, hi - offset])

def exhaustive_small(n, cap=200):
    """All n-state machines (each of 2n entries: 4*(n+1) options).
    Report max steps/ones among those halting within cap.
    This does NOT prove non-halting of the rest; it is a consistency check
    against the known values, labelled as such."""
    opts = [(w, mv, nxt) for w in "01" for mv in "LR"
            for nxt in [chr(65+i) for i in range(n)] + ["Z"]]
    best_steps = best_ones = 0
    halted = total = 0
    for combo in itertools.product(opts, repeat=2*n):
        total += 1
        code = "_".join("".join(combo[2*s]) + "".join(combo[2*s+1]) for s in range(n))
        r = sim_dict(code, cap)
        if r["halted"]:
            halted += 1
            best_steps = max(best_steps, r["steps"])
            best_ones = max(best_ones, r["ones"])
    return dict(n=n, total_machines=total, halted_within_cap=halted, cap=cap,
                max_steps_among_halted_within_cap=best_steps,
                max_ones_among_halted_within_cap=best_ones,
                note="Consistency check only. Machines not halting within cap are not proved non-halting here.")

def main():
    out = {"ai_declared": True, "solved": 0, "claims": 0, "cost_usd": 0,
           "convention": "Z halting transition writes, moves, counts as a step; blank all-0 tape; start state A",
           "champions": {}, "cross_checks": {}}
    for n, (code, exp_steps, exp_ones) in CHAMPIONS.items():
        cap = exp_steps + 10
        t0 = time.time()
        b = sim_bytearray(code, cap)
        dt = time.time() - t0
        entry = {"code": code, "expected_steps": exp_steps, "expected_ones": exp_ones,
                 "simulator_B_bytearray": b, "seconds_B": round(dt, 3),
                 "match_B": b["halted"] and b["steps"] == exp_steps and b["ones"] == exp_ones}
        if n <= 4:
            a = sim_dict(code, cap)
            entry["simulator_A_dict"] = a
            entry["match_A"] = a["halted"] and a["steps"] == exp_steps and a["ones"] == exp_ones
            entry["A_equals_B"] = (a["steps"], a["ones"], a["head"]) == (b["steps"], b["ones"], b["head"])
        out["champions"][str(n)] = entry
        print(n, code, b, f"{dt:.2f}s", "MATCH" if entry["match_B"] else "MISMATCH")
    # Sigma(3) separate machine, both simulators
    code, es, eo = SIGMA3_MACHINE
    a, b = sim_dict(code, 100), sim_bytearray(code, 100)
    out["cross_checks"]["sigma3_machine"] = {"code": code, "expected_steps": es,
        "expected_ones": eo, "A": a, "B": b,
        "match": a["steps"] == b["steps"] == es and a["ones"] == b["ones"] == eo}
    print("sigma3", code, a, b)
    # Exhaustive n=1,2 consistency
    for n in (1, 2):
        e = exhaustive_small(n, cap=200)
        out["cross_checks"][f"exhaustive_n{n}_cap200"] = e
        print("exhaustive", e)
    # Antihydra spot check: run capped, confirm it does not halt early (no claim)
    anti = "1RB1RA_0LC1LE_1LD1LC_1LA0LB_1LF1RE_1RZ0RA"  # --- replaced by 1RZ for this simulator
    r = sim_bytearray(anti, 1000000)
    out["cross_checks"]["antihydra_capped_1e6"] = {
        "code_original": "1RB1RA_0LC1LE_1LD1LC_1LA0LB_1LF1RE_---0RA",
        "code_run": anti, "result": r,
        "note": "Capped run only. No halting or non-halting claim. Z substitution only matters if that transition is reached."}
    print("antihydra capped", r)
    out["all_champions_match"] = all(
        e["match_B"] and e.get("match_A", True) for e in out["champions"].values())
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path, "all_match=", out["all_champions_match"])

if __name__ == "__main__":
    main()
