#!/usr/bin/env python3
"""
Toy exact proof-tree search for Great Mysteries Lab, ai-provers lane.
AI declared. Solved 0, claims 0. This proves only toy identities in a
small equational rewrite system defined below. It is not Lean, not
Mathlib, and not a research theorem.

Design, mirroring real AI provers in miniature:
  state      = one expression tree (the current goal, here an equation
               side being rewritten toward the other side)
  tactic     = one named rewrite rule applied at one subterm position
  successor  = apply every rule at every position (the tactic menu)
  search     = BFS, brute-force DFS (no visited set, no heuristic),
               and greedy best-first with a heuristic value estimate
  kernel     = independent checker (check_proof) that shares no code
               with the successor generator. It re-derives each step
               from (rule name, position) alone and rejects tampering.
"""
import json
from collections import deque
from heapq import heappush, heappop
from itertools import count

# Expression encoding: tuples. ('var','a'), ('const',2),
# ('add', x, y), ('mul', x, y). Hashable, so states go in sets.
def V(name): return ('var', name)
def C(n): return ('const', n)
def ADD(x, y): return ('add', x, y)
def MUL(x, y): return ('mul', x, y)

A, B = V('a'), V('b')
ZERO, ONE, TWO = C(0), C(1), C(2)

def show(t):
    if t[0] == 'var': return t[1]
    if t[0] == 'const': return str(t[1])
    op = '+' if t[0] == 'add' else '*'
    return f"({show(t[1])} {op} {show(t[2])})"

# ---------- successor generator (the untrusted tactic engine) ----------
def positions(t, prefix=()):
    yield prefix, t
    if t[0] in ('add', 'mul'):
        yield from positions(t[1], prefix + (1,))
        yield from positions(t[2], prefix + (2,))

def replace_at(t, pos, new):
    if not pos: return new
    lst = list(t)
    lst[pos[0]] = replace_at(t[pos[0]], pos[1:], new)
    return tuple(lst)

def rewrites_at(sub):
    """Yield (rule_name, new_subterm) for every rule matching sub."""
    if sub[0] == 'add':
        x, y = sub[1], sub[2]
        yield 'comm_add', ADD(y, x)
        if x[0] == 'add':
            yield 'assoc_add_l', ADD(x[1], ADD(x[2], y))
        if y[0] == 'add':
            yield 'assoc_add_r', ADD(ADD(x, y[1]), y[2])
        if y == ZERO: yield 'add_zero_r', x
        if x == ZERO: yield 'add_zero_l', y
        if x == y: yield 'double', MUL(TWO, x)
        # factor: (u*v) + (u*w) -> u*(v+w), and symmetric variants
        if x[0] == 'mul' and y[0] == 'mul':
            if x[1] == y[1]: yield 'factor_l', MUL(x[1], ADD(x[2], y[2]))
            if x[2] == y[2]: yield 'factor_r', MUL(ADD(x[1], y[1]), x[2])
    if sub[0] == 'mul':
        x, y = sub[1], sub[2]
        yield 'comm_mul', MUL(y, x)
        if x[0] == 'mul':
            yield 'assoc_mul_l', MUL(x[1], MUL(x[2], y))
        if y[0] == 'mul':
            yield 'assoc_mul_r', MUL(MUL(x, y[1]), y[2])
        if y == ONE: yield 'mul_one_r', x
        if x == ONE: yield 'mul_one_l', y
        if y == ZERO or x == ZERO: yield 'mul_zero', ZERO
        if y[0] == 'add':
            yield 'distrib_l', ADD(MUL(x, y[1]), MUL(x, y[2]))
        if x[0] == 'add':
            yield 'distrib_r', ADD(MUL(x[1], y), MUL(x[2], y))
        if x == TWO: yield 'undouble', ADD(y, y)

def successors(state):
    """All (rule, position, new_state), deduplicated by new_state,
    keeping the first tactic that reaches it. No-op rewrites dropped."""
    seen, out = set(), []
    for pos, sub in positions(state):
        for rule, new_sub in rewrites_at(sub):
            new_state = replace_at(state, pos, new_sub)
            if new_state != state and new_state not in seen:
                seen.add(new_state)
                out.append((rule, pos, new_state))
    return out

# ---------- heuristic value estimate (greedy best-first only) ----------
def subterm_multiset(t, acc=None):
    if acc is None: acc = {}
    acc[t] = acc.get(t, 0) + 1
    if t[0] in ('add', 'mul'):
        subterm_multiset(t[1], acc); subterm_multiset(t[2], acc)
    return acc

def heuristic(state, goal):
    """Symmetric difference of subterm multisets. Lower is closer.
    This is the toy analogue of a learned value function: cheap,
    fallible, and never trusted for correctness."""
    s, g = subterm_multiset(state), subterm_multiset(goal)
    return sum(abs(s.get(k, 0) - g.get(k, 0)) for k in set(s) | set(g))

# ---------- searches ----------
def bfs(start, goal, max_depth=12):
    if start == goal:
        return {'found': True, 'path': [], 'expanded': 0, 'generated': 0}
    queue = deque([(start, [])])
    visited = {start}
    expanded = generated = 0
    while queue:
        state, path = queue.popleft()
        if len(path) >= max_depth: continue
        expanded += 1
        for rule, pos, nxt in successors(state):
            generated += 1
            step = {'rule': rule, 'position': list(pos),
                    'from': show(state), 'to': show(nxt)}
            if nxt == goal:
                return {'found': True, 'path': path + [step],
                        'expanded': expanded, 'generated': generated}
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, path + [step]))
    return {'found': False, 'path': [], 'expanded': expanded,
            'generated': generated}

def greedy(start, goal, max_expanded=200000):
    """Greedy best-first: always expand the state the heuristic likes
    most. Visited set kept. Mirrors policy/value guided search."""
    tie = count()
    heap = [(heuristic(start, goal), next(tie), start, [])]
    visited = {start}
    expanded = generated = 0
    while heap and expanded < max_expanded:
        _, _, state, path = heappop(heap)
        if state == goal:
            return {'found': True, 'path': path, 'expanded': expanded,
                    'generated': generated}
        expanded += 1
        for rule, pos, nxt in successors(state):
            generated += 1
            if nxt not in visited:
                visited.add(nxt)
                step = {'rule': rule, 'position': list(pos),
                        'from': show(state), 'to': show(nxt)}
                heappush(heap, (heuristic(nxt, goal), next(tie), nxt,
                                path + [step]))
    return {'found': False, 'path': [], 'expanded': expanded,
            'generated': generated}

def brute_force_dfs(start, goal, max_depth):
    """Baseline: depth-limited DFS in fixed tactic order, no visited
    set, no heuristic, no dedup across branches. This is blind
    enumeration of tactic sequences. Counts every node expanded
    until the first proof or exhaustion. Iterative to avoid recursion
    limits; stack entries carry the path."""
    expanded = generated = 0
    stack = [(start, [])]
    while stack:
        state, path = stack.pop()
        if state == goal and path:
            return {'found': True, 'path': path, 'expanded': expanded,
                    'generated': generated}
        if len(path) >= max_depth: continue
        expanded += 1
        # push reversed so the first tactic is explored first
        for rule, pos, nxt in reversed(successors(state)):
            generated += 1
            step = {'rule': rule, 'position': list(pos),
                    'from': show(state), 'to': show(nxt)}
            stack.append((nxt, path + [step]))
    return {'found': False, 'path': [], 'expanded': expanded,
            'generated': generated}

# ---------- independent checker (the toy kernel) ----------
# Written separately from rewrites_at: it pattern-matches the claimed
# rule against the actual subterm and computes the only legal result.
# It never calls successors() or rewrites_at().
def checker_apply(rule, sub):
    """Return the unique legal result of rule on sub, or None."""
    if rule == 'comm_add' and sub[0] == 'add':
        return ('add', sub[2], sub[1])
    if rule == 'comm_mul' and sub[0] == 'mul':
        return ('mul', sub[2], sub[1])
    if rule == 'assoc_add_l' and sub[0] == 'add' and sub[1][0] == 'add':
        return ('add', sub[1][1], ('add', sub[1][2], sub[2]))
    if rule == 'assoc_add_r' and sub[0] == 'add' and sub[2][0] == 'add':
        return ('add', ('add', sub[1], sub[2][1]), sub[2][2])
    if rule == 'assoc_mul_l' and sub[0] == 'mul' and sub[1][0] == 'mul':
        return ('mul', sub[1][1], ('mul', sub[1][2], sub[2]))
    if rule == 'assoc_mul_r' and sub[0] == 'mul' and sub[2][0] == 'mul':
        return ('mul', ('mul', sub[1], sub[2][1]), sub[2][2])
    if rule == 'add_zero_r' and sub[0] == 'add' and sub[2] == ('const', 0):
        return sub[1]
    if rule == 'add_zero_l' and sub[0] == 'add' and sub[1] == ('const', 0):
        return sub[2]
    if rule == 'mul_one_r' and sub[0] == 'mul' and sub[2] == ('const', 1):
        return sub[1]
    if rule == 'mul_one_l' and sub[0] == 'mul' and sub[1] == ('const', 1):
        return sub[2]
    if rule == 'mul_zero' and sub[0] == 'mul' and (
            sub[1] == ('const', 0) or sub[2] == ('const', 0)):
        return ('const', 0)
    if rule == 'double' and sub[0] == 'add' and sub[1] == sub[2]:
        return ('mul', ('const', 2), sub[1])
    if rule == 'undouble' and sub[0] == 'mul' and sub[1] == ('const', 2):
        return ('add', sub[2], sub[2])
    if rule == 'distrib_l' and sub[0] == 'mul' and sub[2][0] == 'add':
        return ('add', ('mul', sub[1], sub[2][1]),
                ('mul', sub[1], sub[2][2]))
    if rule == 'distrib_r' and sub[0] == 'mul' and sub[1][0] == 'add':
        return ('add', ('mul', sub[1][1], sub[2]),
                ('mul', sub[1][2], sub[2]))
    if rule == 'factor_l' and sub[0] == 'add' and sub[1][0] == 'mul' \
            and sub[2][0] == 'mul' and sub[1][1] == sub[2][1]:
        return ('mul', sub[1][1], ('add', sub[1][2], sub[2][2]))
    if rule == 'factor_r' and sub[0] == 'add' and sub[1][0] == 'mul' \
            and sub[2][0] == 'mul' and sub[1][2] == sub[2][2]:
        return ('mul', ('add', sub[1][1], sub[2][1]), sub[1][2])
    return None

def checker_get(t, pos):
    for p in pos:
        if t[0] not in ('add', 'mul') or p not in (1, 2):
            return None
        t = t[p]
    return t

def checker_replace(t, pos, new):
    if not pos: return new
    if pos[0] == 1: return (t[0], checker_replace(t[1], pos[1:], new), t[2])
    return (t[0], t[1], checker_replace(t[2], pos[1:], new))

def check_proof(start, goal, path):
    """Verify every step from scratch. Returns (ok, reason)."""
    state = start
    for i, step in enumerate(path):
        sub = checker_get(state, step['position'])
        if sub is None:
            return False, f"step {i}: bad position {step['position']}"
        result = checker_apply(step['rule'], sub)
        if result is None:
            return False, f"step {i}: rule {step['rule']} does not apply"
        state = checker_replace(state, step['position'], result)
        if show(state) != step['to']:
            return False, f"step {i}: claimed result does not match"
    if state != goal:
        return False, "final state is not the goal"
    return True, "all steps verified, final state equals goal"

def evaluate(t, env):
    if t[0] == 'var': return env[t[1]]
    if t[0] == 'const': return t[1]
    if t[0] == 'add': return evaluate(t[1], env) + evaluate(t[2], env)
    return evaluate(t[1], env) * evaluate(t[2], env)

def grid_check(start, goal):
    """Sanity only, not a proof: exact integer evaluation on a grid."""
    n = 0
    for a in range(-3, 4):
        for b in range(-3, 4):
            env = {'a': a, 'b': b}
            assert evaluate(start, env) == evaluate(goal, env), env
            n += 1
    return n

# ---------- goals ----------
GOALS = [
    {
        'name': 'warmup_identity',
        'start': ADD(MUL(A, ADD(B, ZERO)), ZERO),
        'goal': MUL(A, B),
        'note': 'a*(b+0)+0 = a*b',
    },
    {
        'name': 'square_of_sum',
        'start': MUL(ADD(A, B), ADD(A, B)),
        'goal': ADD(ADD(MUL(A, A), MUL(MUL(TWO, A), B)), MUL(B, B)),
        'note': '(a+b)*(a+b) = a*a + (2*a)*b + b*b',
    },
    {
        'name': 'distribute_then_collect',
        'start': ADD(MUL(A, B), MUL(A, A)),
        'goal': MUL(A, ADD(B, A)),
        'note': 'a*b + a*a = a*(b+a)',
    },
    {
        'name': 'unreachable_control',
        'start': ADD(A, B),
        'goal': MUL(A, B),
        'note': 'a+b = a*b is false in general; search must fail, '
                'checker must never accept. Depth capped at 5.',
        'max_depth': 5,
    },
]

def main():
    results = {
        'lane': 'great-mysteries-lab hands-on ai-provers',
        'ai_declared': True, 'solved': 0, 'claims': 0, 'cost_usd': 0,
        'system': 'toy equational rewrite system, 16 named rules, '
                  'expressions over variables a, b and constants 0, 1, 2',
        'goals': [],
    }
    for g in GOALS:
        start, goal = g['start'], g['goal']
        max_depth = g.get('max_depth', 12)
        entry = {'name': g['name'], 'note': g['note'],
                 'start': show(start), 'goal': show(goal),
                 'branching_at_start': len(successors(start))}
        b = bfs(start, goal, max_depth=max_depth)
        gr = greedy(start, goal) if 'max_depth' not in g else None
        # brute force: same depth cap as the BFS proof length when
        # found, else the goal cap. Exact node counts either way.
        bf_depth = len(b['path']) if b['found'] else max_depth
        bf = brute_force_dfs(start, goal, max_depth=bf_depth)
        for label, res in [('bfs', b), ('greedy_best_first', gr),
                           ('brute_force_dfs', bf)]:
            if res is None:
                entry[label] = None
                continue
            ok, reason = (check_proof(start, goal, res['path'])
                          if res['found'] else (False, 'no proof found'))
            entry[label] = {
                'found': res['found'],
                'proof_length': len(res['path']) if res['found'] else None,
                'nodes_expanded': res['expanded'],
                'nodes_generated': res['generated'],
                'checker_ok': ok if res['found'] else None,
                'checker_reason': reason,
                'proof': res['path'] if res['found'] else [],
            }
        if b['found']:
            entry['grid_points_agree'] = grid_check(start, goal)
            # tamper test: corrupt one rule name, checker must reject
            if b['path']:
                bad = [dict(s) for s in b['path']]
                bad[0]['rule'] = 'mul_zero' if bad[0]['rule'] != 'mul_zero' \
                    else 'comm_add'
                ok, reason = check_proof(start, goal, bad)
                entry['tamper_test'] = {'checker_ok': ok, 'reason': reason}
            # expansion ratio, exact rational as float for readability
            if bf['expanded']:
                entry['bfs_expanded_over_brute_force'] = round(
                    b['expanded'] / bf['expanded'], 6)
        results['goals'].append(entry)
        print(g['name'], 'bfs', b['found'], len(b['path']),
              'expanded', b['expanded'], '| greedy',
              (gr['found'], len(gr['path']), gr['expanded']) if gr else None,
              '| brute', bf['found'], bf['expanded'])
    with open('results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print('wrote results.json')

if __name__ == '__main__':
    main()
