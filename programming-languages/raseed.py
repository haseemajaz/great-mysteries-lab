#!/usr/bin/env python3
"""Raseed prototype: declared effects, bounded cost, proof-carrying receipts.

Working name only, no trademark claim. AI assistance declared in REPORT.md.
Grammar:
  program := fn+
  fn      := 'fn' NAME '(' params? ')' ('!' '{' effects? '}')? 'cost' INT block
  stmt    := 'let' NAME '=' expr ';' | NAME '=' expr ';'
           | 'emit' expr ';'                  (requires io effect)
           | 'return' expr ';'
           | 'if' expr block ('else' block)?
           | 'while' expr 'max' INT block     (bound is mandatory)
  expr    := or ; or/and/not, comparisons, + - * / %, unary -, calls, literals, names
Values: int and bool only. Division is integer division, division by zero faults.
Static check: effect inference subset of declared; compositional worst-case
cost (while = max*(body+1), call = callee declared cost) at most declared.
Recursion is rejected (call graph must be acyclic) so cost stays decidable.
Certificate: JSON with source sha256, per-function effects and cost proof.
verify_certificate re-runs parse+check from source and compares, trusting
nothing in the certificate except as a claim to be checked.
Runtime: fuel = main declared cost, hash-chained receipt of emit events.
"""
import hashlib, json, re, sys
from dataclasses import dataclass, field

TOKEN = re.compile(r"\s*(?:(\d+)|([A-Za-z_][A-Za-z0-9_]*)|(==|!=|<=|>=|[(){};,=<>+\-*/%!]))")
KEYS = {"fn","let","emit","return","if","else","while","max","cost","true","false","and","or","not"}

class LangError(Exception): pass

def lex(src):
    toks, i = [], 0
    while i < len(src):
        if src[i].isspace(): i += 1; continue
        if src.startswith("//", i):
            j = src.find("\n", i); i = len(src) if j < 0 else j; continue
        m = TOKEN.match(src, i)
        if not m: raise LangError(f"bad character {src[i]!r} at {i}")
        i = m.end()
        num, name, sym = m.groups()
        if num is not None: toks.append(("INT", int(num)))
        elif name is not None: toks.append((name if name in KEYS else "NAME", name))
        else: toks.append((sym, sym))
    toks.append(("EOF", None)); return toks

@dataclass
class Fn:
    name: str; params: list; effects: set; cost: int; body: list

class Parser:
    def __init__(self, toks): self.toks, self.i = toks, 0
    def peek(self): return self.toks[self.i][0]
    def next(self, kind=None):
        t = self.toks[self.i]
        if kind and t[0] != kind: raise LangError(f"expected {kind}, got {t[0]} {t[1]!r}")
        self.i += 1; return t[1]
    def accept(self, kind):
        if self.peek() == kind: self.i += 1; return True
        return False
    def program(self):
        fns = []
        while self.peek() != "EOF": fns.append(self.fn())
        if not fns: raise LangError("empty program")
        return fns
    def fn(self):
        self.next("fn"); name = self.next("NAME"); self.next("(")
        params = []
        if self.peek() != ")":
            params.append(self.next("NAME"))
            while self.accept(","): params.append(self.next("NAME"))
        self.next(")"); effects = set()
        if self.accept("!"):
            self.next("{")
            if self.peek() != "}":
                effects.add(self.next("NAME"))
                while self.accept(","): effects.add(self.next("NAME"))
            self.next("}")
        self.next("cost"); cost = self.next("INT")
        return Fn(name, params, effects, cost, self.block())
    def block(self):
        self.next("{"); stmts = []
        while self.peek() != "}": stmts.append(self.stmt())
        self.next("}"); return stmts
    def stmt(self):
        k = self.peek()
        if k == "let":
            self.next(); n = self.next("NAME"); self.next("="); e = self.expr(); self.next(";")
            return ("let", n, e)
        if k == "emit":
            self.next(); e = self.expr(); self.next(";"); return ("emit", e)
        if k == "return":
            self.next(); e = self.expr(); self.next(";"); return ("return", e)
        if k == "if":
            self.next(); c = self.expr(); a = self.block()
            b = self.block() if self.accept("else") else []
            return ("if", c, a, b)
        if k == "while":
            self.next(); c = self.expr()
            if not self.accept("max"):
                raise LangError("while requires a max bound: termination must be declared")
            bound = self.next("INT"); body = self.block()
            return ("while", c, bound, body)
        if k == "NAME":
            n = self.next(); self.next("="); e = self.expr(); self.next(";")
            return ("assign", n, e)
        raise LangError(f"unexpected {k}")
    def expr(self): return self.p_or()
    def p_or(self):
        e = self.p_and()
        while self.accept("or"): e = ("or", e, self.p_and())
        return e
    def p_and(self):
        e = self.p_cmp()
        while self.accept("and"): e = ("and", e, self.p_cmp())
        return e
    def p_cmp(self):
        e = self.p_add()
        while self.peek() in ("==","!=","<","<=",">",">="):
            op = self.next(); e = ("bin", op, e, self.p_add())
        return e
    def p_add(self):
        e = self.p_mul()
        while self.peek() in ("+","-"):
            op = self.next(); e = ("bin", op, e, self.p_mul())
        return e
    def p_mul(self):
        e = self.p_un()
        while self.peek() in ("*","/","%"):
            op = self.next(); e = ("bin", op, e, self.p_un())
        return e
    def p_un(self):
        if self.accept("-"): return ("neg", self.p_un())
        if self.accept("not"): return ("not", self.p_un())
        return self.atom()
    def atom(self):
        k = self.peek()
        if k == "INT": return ("int", self.next())
        if k == "true": self.next(); return ("bool", True)
        if k == "false": self.next(); return ("bool", False)
        if k == "(":
            self.next(); e = self.expr(); self.next(")"); return e
        if k == "NAME":
            n = self.next()
            if self.accept("("):
                args = []
                if self.peek() != ")":
                    args.append(self.expr())
                    while self.accept(","): args.append(self.expr())
                self.next(")"); return ("call", n, args)
            return ("var", n)
        raise LangError(f"unexpected {k} in expression")

def parse(src): return Parser(lex(src)).program()

# ---- static checker: effects + worst-case cost + scope ----
def check(fns):
    table = {}
    for f in fns:
        if f.name in table: raise LangError(f"duplicate fn {f.name}")
        if len(set(f.params)) != len(f.params): raise LangError(f"{f.name}: duplicate param")
        table[f.name] = f
    if "main" not in table: raise LangError("no main fn")
    # acyclic call graph (recursion would break decidable cost)
    def calls_expr(e, acc):
        if e[0] == "call":
            acc.add(e[1])
            for a in e[2]: calls_expr(a, acc)
        for x in e[1:]:
            if isinstance(x, tuple): calls_expr(x, acc)
    def calls_block(b, acc):
        for s in b:
            for x in s[1:]:
                if isinstance(x, tuple): calls_expr(x, acc)
                elif isinstance(x, list): calls_block(x, acc)
    graph = {}
    for f in fns:
        acc = set(); calls_block(f.body, acc); graph[f.name] = acc
        for c in acc:
            if c not in table: raise LangError(f"{f.name}: unknown fn {c}")
    state = {}
    def visit(n, path):
        if state.get(n) == 2: return
        if state.get(n) == 1: raise LangError(f"recursion cycle: {' -> '.join(path+[n])}")
        state[n] = 1
        for c in graph[n]: visit(c, path+[n])
        state[n] = 2
    for n in graph: visit(n, [])

    proof = {}
    order = []
    seen = set()
    def topo(n):
        if n in seen: return
        seen.add(n)
        for c in graph[n]: topo(c)
        order.append(table[n])
    for n in graph: topo(n)
    for f in order:
        scope = set(f.params); eff = set()
        cost = block_cost(f.body, table, scope, eff, f.name, proof)
        undeclared = eff - f.effects
        if undeclared:
            raise LangError(f"{f.name}: undeclared effect(s) {sorted(undeclared)}, declared {sorted(f.effects)}")
        if cost > f.cost:
            raise LangError(f"{f.name}: worst-case cost {cost} exceeds declared cost {f.cost}")
        proof[f.name] = {"declared_effects": sorted(f.effects), "inferred_effects": sorted(eff),
                         "declared_cost": f.cost, "worst_case_cost": cost}
    return table, proof

def expr_cost(e, table, scope, eff, where, proof=None):
    k = e[0]
    if k in ("int","bool"): return 1
    if k == "var":
        if e[1] not in scope: raise LangError(f"{where}: unbound variable {e[1]}")
        return 1
    if k in ("neg","not"): return 1 + expr_cost(e[1], table, scope, eff, where, proof)
    if k in ("and","or","bin"):
        return 1 + expr_cost(e[2], table, scope, eff, where, proof) + expr_cost(e[3], table, scope, eff, where, proof) if k=="bin" else \
               1 + expr_cost(e[1], table, scope, eff, where, proof) + expr_cost(e[2], table, scope, eff, where, proof)
    if k == "call":
        callee = table[e[1]]
        if len(e[2]) != len(callee.params):
            raise LangError(f"{where}: {e[1]} takes {len(callee.params)} args, got {len(e[2])}")
        eff |= callee.effects
        return 1 + sum(expr_cost(a, table, scope, eff, where, proof) for a in e[2]) + (proof[e[1]]["worst_case_cost"] if proof and e[1] in proof else callee.cost)
    raise LangError(f"bad expr {k}")

def block_cost(stmts, table, scope, eff, where, proof=None):
    total = 0; scope = set(scope)
    for s in stmts:
        k = s[0]
        if k == "let":
            total += 1 + expr_cost(s[2], table, scope, eff, where, proof); scope.add(s[1])
        elif k == "assign":
            if s[1] not in scope: raise LangError(f"{where}: assign to unbound {s[1]}")
            total += 1 + expr_cost(s[2], table, scope, eff, where, proof)
        elif k == "emit":
            eff.add("io"); total += 2 + expr_cost(s[1], table, scope, eff, where, proof)
        elif k == "return":
            total += 1 + expr_cost(s[1], table, scope, eff, where, proof)
        elif k == "if":
            total += 1 + expr_cost(s[1], table, scope, eff, where, proof) + max(
                block_cost(s[2], table, scope, eff, where, proof),
                block_cost(s[3], table, scope, eff, where, proof))
        elif k == "while":
            total += 1 + s[2] * (1 + expr_cost(s[1], table, scope, eff, where, proof)
                                   + block_cost(s[3], table, scope, eff, where, proof))
        else: raise LangError(f"bad stmt {k}")
    return total

def certificate(src):
    fns = parse(src); table, proof = check(fns)
    return {"language": "raseed-prototype-0", "source_sha256": hashlib.sha256(src.encode()).hexdigest(),
            "functions": proof,
            "claim": "effects inferred subset of declared; worst-case cost at most declared; no recursion; every while bounded"}

def verify_certificate(src, cert):
    """Independent re-check: recompute from source, compare every claim."""
    fresh = certificate(src)
    if cert.get("source_sha256") != fresh["source_sha256"]: return False, "source hash mismatch"
    if cert.get("functions") != fresh["functions"]: return False, "function claims mismatch"
    return True, "certificate verified by recomputation"

# ---- interpreter with fuel and hash-chained receipt ----
class Return(Exception):
    def __init__(self, v): self.v = v

@dataclass
class Runtime:
    table: dict; fuel: int; events: list = field(default_factory=list); chain: str = "0"*64
    def burn(self, n=1):
        self.fuel -= n
        if self.fuel < 0: raise LangError("fuel exhausted: declared cost was wrong or checker unsound")
    def emit(self, v):
        self.events.append(v)
        self.chain = hashlib.sha256(f"{self.chain}:{v!r}".encode()).hexdigest()
    def call(self, name, args):
        f = self.table[name]; env = dict(zip(f.params, args))
        try: self.block(f.body, env)
        except Return as r: return r.v
        return 0
    def block(self, stmts, env):
        for s in stmts:
            self.burn(); k = s[0]
            if k in ("let","assign"): env[s[1]] = self.expr(s[2], env)
            elif k == "emit": self.burn(); self.emit(self.expr(s[1], env))
            elif k == "return": raise Return(self.expr(s[1], env))
            elif k == "if": self.block(s[2] if self.expr(s[1], env) else s[3], env)
            elif k == "while":
                n = 0
                while self.expr(s[1], env):
                    n += 1
                    if n > s[2]: raise LangError(f"while exceeded declared max {s[2]}")
                    self.block(s[3], env); self.burn()
    def expr(self, e, env):
        self.burn(); k = e[0]
        if k in ("int","bool"): return e[1]
        if k == "var": return env[e[1]]
        if k == "neg": return -self.expr(e[1], env)
        if k == "not": return not self.expr(e[1], env)
        if k == "and": return bool(self.expr(e[1], env)) and bool(self.expr(e[2], env))
        if k == "or": return bool(self.expr(e[1], env)) or bool(self.expr(e[2], env))
        if k == "call": return self.call(e[1], [self.expr(a, env) for a in e[2]])
        if k == "bin":
            op, a, b = e[1], self.expr(e[2], env), self.expr(e[3], env)
            if op == "+": return a + b
            if op == "-": return a - b
            if op == "*": return a * b
            if op == "/":
                if b == 0: raise LangError("division by zero")
                return a // b
            if op == "%":
                if b == 0: raise LangError("modulo by zero")
                return a % b
            return {"==": a==b, "!=": a!=b, "<": a<b, "<=": a<=b, ">": a>b, ">=": a>=b}[op]
        raise LangError(f"bad expr {k}")

def run(src):
    fns = parse(src); table, proof = check(fns)
    rt = Runtime(table, fuel=table["main"].cost)
    result = rt.call("main", [])
    receipt = {"result": result, "events": rt.events, "event_chain_sha256": rt.chain,
               "fuel_declared": table["main"].cost, "fuel_remaining": rt.fuel,
               "certificate": certificate(src)}
    return receipt

if __name__ == "__main__":
    src = open(sys.argv[1]).read()
    if len(sys.argv) > 2 and sys.argv[2] == "--cert":
        print(json.dumps(certificate(src), indent=2))
    else:
        r = run(src)
        for v in r["events"]: print(v)
        print(f"result={r['result']} fuel_remaining={r['fuel_remaining']}/{r['fuel_declared']} chain={r['event_chain_sha256'][:16]}")
