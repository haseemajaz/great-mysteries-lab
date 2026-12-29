#!/usr/bin/env python3
"""Busy Beaver hands-on. AI declared. Solved 0, claims 0, cost $0.
Builds on ../../three-pillars/busy-beaver/ (dual simulators, exhaustive n=1,2,
BB(5) full run in 30.4s, Antihydra capped at 1e6 steps). New here: BB(2) trace,
random search n=3,4, machine-count explosion table, Antihydra accelerated
Collatz-like map iteration, and a faster BB(5) rerun.

Convention (bbchallenge): n states A.., 2 symbols, blank all-0 bi-infinite tape,
start state A at head 0. Code per state: transition on read 0 then read 1, each
3 chars write/move/next, Z = halt. The halting transition writes, moves, and
counts as a step. S(n) = max steps, Sigma(n) = max ones; champions may differ.
"""
import json, os, random, time, itertools
from collections import Counter

CHAMPIONS = {
    2: ("1RB1LB_1LA1RZ", 6, 4),          # attains both S(2) and Sigma(2)
    3: ("1RB1RZ_1LB0RC_1LC1LA", 21, 5),  # S(3) champion, only 5 ones
    4: ("1RB1LB_1LA0LC_1RZ1LD_1RD0RA", 107, 13),  # both S(4) and Sigma(4)
    5: ("1RB1LC_1RC1RB_1RD0LE_1LA1LD_1RZ0LA", 47176870, 4098),
}
SIGMA3 = ("1RB1RZ_0RC1RB_1LC1LA", 14, 6)  # Sigma(3)=6, different machine

def parse(code):
    """Flat list, index state*2+symbol -> (write, move, next or -1)."""
    flat = []
    for part in code.split("_"):
        for i in (0, 3):
            flat.append((int(part[i]), 1 if part[i+1] == "R" else -1,
                         -1 if part[i+2] == "Z" else ord(part[i+2]) - 65))
    return flat

def simulate(code, cap, trace=False):
    """Sparse dict tape. Returns dict; trace rows if requested."""
    flat, tape, head, state, steps, rows = parse(code), {}, 0, 0, 0, []
    while steps < cap:
        sym = tape.get(head, 0)
        w, mv, nxt = flat[state * 2 + sym]
        if trace:
            rows.append(dict(step=steps + 1, state=chr(65 + state), head=head,
                             read=sym, write=w, move="R" if mv > 0 else "L",
                             next="Z" if nxt == -1 else chr(65 + nxt)))
        if w: tape[head] = 1
        elif head in tape: del tape[head]
        head += mv; steps += 1
        if nxt == -1:
            out = dict(halted=True, steps=steps, ones=len(tape), head=head,
                       tape_ones_at=sorted(tape))
            if trace: out["trace"] = rows
            return out
        state = nxt
    return dict(halted=False, steps=steps, ones=len(tape), head=head)

def simulate_fast(code, cap, size=40000, offset=20000):
    """Bytearray tape, locals bound tight. For the 47M-step BB(5) run."""
    flat, tape = parse(code), bytearray(size)
    head, state, steps = offset, 0, 0
    while steps < cap:
        w, mv, nxt = flat[state * 2 + tape[head]]
        tape[head] = w; head += mv; steps += 1
        if nxt == -1:
            return dict(halted=True, steps=steps, ones=sum(tape), head=head - offset)
        state = nxt
    return dict(halted=False, steps=steps, ones=sum(tape), head=head - offset)

def encode(flat):
    return "_".join("".join(f"{w}{'R' if mv>0 else 'L'}"
                            f"{'Z' if nxt==-1 else chr(65+nxt)}"
                            for w, mv, nxt in flat[2*s:2*s+2])
                    for s in range(len(flat)//2))

def run_flat(flat, cap):
    tape, head, state, steps = {}, 0, 0, 0
    while steps < cap:
        w, mv, nxt = flat[state * 2 + tape.get(head, 0)]
        if w: tape[head] = 1
        elif head in tape: del tape[head]
        head += mv; steps += 1
        if nxt == -1:
            return True, steps, len(tape)
        state = nxt
    return False, steps, len(tape)

def exhaustive_n2(cap=200):
    opts = [(w, mv, nxt) for w in (0, 1) for mv in (-1, 1) for nxt in (-1, 0, 1)]
    halted = best_s = best_o = 0; best_code = None; dist = Counter()
    for combo in itertools.product(opts, repeat=4):
        h, s, o = run_flat(list(combo), cap)
        if h:
            halted += 1; dist[s] += 1
            if s > best_s: best_s, best_code = s, encode(list(combo))
            best_o = max(best_o, o)
    return dict(total=12**4, halted_within_cap=halted, cap=cap,
                max_steps=best_s, max_ones=best_o, a_max_steps_code=best_code,
                halted_step_distribution=dict(sorted(dist.items())),
                note="Machines not halting within cap are not proved non-halting here; "
                     "known S(2)=6 makes cap 200 decisive only via literature.")

def random_search(n, trials, cap, seed=42):
    rng = random.Random(seed)
    halted = best_s = best_o = 0; best_code = None
    for _ in range(trials):
        flat = [(rng.randint(0, 1), rng.choice((-1, 1)), rng.randint(-1, n - 1))
                for _ in range(2 * n)]
        h, s, o = run_flat(flat, cap)
        if h:
            halted += 1
            if s > best_s: best_s, best_code = s, encode(flat)
            best_o = max(best_o, o)
    return dict(n=n, trials=trials, cap=cap, seed=seed, halted_within_cap=halted,
                halted_fraction=round(halted / trials, 4),
                max_steps_found=best_s, max_ones_found=best_o,
                best_steps_code=best_code)

def antihydra_map(iterations=10000):
    """Accelerated rule (bbchallenge wiki / Ligocki): from A(0,4), each rule step
    b -> floor(3b/2)+2; counter a gains 2 if b even, loses 1 if b odd; halt iff
    a=0 reached with b odd (equivalently odd terms ever exceed twice even terms).
    Iterating the map is not simulating the machine step by step, and finding no
    halt in finitely many iterations proves nothing. No claim made."""
    a, b, evens, odds, min_a = 0, 4, 0, 0, 10**9
    for _ in range(iterations):
        if b % 2 == 0:
            evens += 1; a += 2
        else:
            odds += 1
            if a == 0:
                return dict(halted_in_map=True, evens=evens, odds=odds)
            a -= 1
        min_a = min(min_a, a)
        b = (3 * b) // 2 + 2
    return dict(halted_in_map=False, iterations=iterations, evens=evens, odds=odds,
                final_counter_a=a, min_counter_a_after_start=min_a,
                final_b_digits=len(str(b)),
                note="Finite check only. Halting of Antihydra is open; no claim.")

def main():
    out = {"ai_declared": True, "solved": 0, "claims": 0, "cost_usd": 0,
           "convention": "Z halting transition writes, moves, counts as step; "
                         "blank tape; start A; S(n)=max steps, Sigma(n)=max ones"}
    out["machine_counts"] = {str(n): (4 * (n + 1)) ** (2 * n) for n in range(1, 7)}
    out["champions"] = {}
    for n, (code, es, eo) in CHAMPIONS.items():
        t0 = time.time()
        r = simulate_fast(code, es + 10) if n == 5 else simulate(code, es + 10)
        dt = round(time.time() - t0, 3)
        e = dict(code=code, expected_steps=es, expected_ones=eo, result=r,
                 seconds=dt, match=r["halted"] and r["steps"] == es and r["ones"] == eo)
        if n == 2:
            e["trace"] = simulate(code, 10, trace=True)["trace"]
        out["champions"][str(n)] = e
        print(n, code, r, dt, "MATCH" if e["match"] else "MISMATCH")
    code, es, eo = SIGMA3
    r = simulate(code, 100)
    out["sigma3_machine"] = dict(code=code, expected_steps=es, expected_ones=eo,
                                 result=r, match=r["steps"] == es and r["ones"] == eo)
    print("sigma3", r)
    out["exhaustive_n2"] = exhaustive_n2()
    print("exhaustive_n2", out["exhaustive_n2"])
    out["random_n3"] = random_search(3, 100000, cap=120)
    print("random_n3", out["random_n3"])
    out["random_n4"] = random_search(4, 50000, cap=300)
    print("random_n4", out["random_n4"])
    out["antihydra_map"] = antihydra_map()
    print("antihydra_map", out["antihydra_map"])
    out["all_champions_match"] = all(e["match"] for e in out["champions"].values())
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", path, "all_match=", out["all_champions_match"])

if __name__ == "__main__":
    main()
