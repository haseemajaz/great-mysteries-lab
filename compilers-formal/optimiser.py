"""Verified optimiser for arithmetic expressions, SMT-free.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for code, computation and drafting.

Semantics
---------
Expressions are tuples: ('const', v), ('var', name), ('neg', a),
('not', a), or (op, a, b) with op in add/sub/mul/and/or/xor/shl/shr/
div/mod. Shift, div and mod right operands must be constants in the
optimiser's input language (the evaluator accepts general right
operands for div/mod/shift-by-expression in scalar mode only where
noted). Width is None (unbounded integers, Python floor div/mod,
~x = -x-1, x<<k = x*2**k, x>>k = floor(x/2**k)) or a bit width w
(unsigned wraparound modulo 2**w, the usual machine-word model).
Signed overflow undefined behaviour, as in C, is deliberately NOT
modelled: every operation here is total and defined, so equivalence
is plain equality of functions, not Alive2-style refinement.

Verification tiers, strongest first
-----------------------------------
1. Polynomial normal form over the commutative ring Z (width None)
   or Z/2**w: decides equivalence exactly for the +,-,* fragment
   over Z, and proves equivalence (sound, not complete) over
   Z/2**w. Incompleteness witness: 128*x*(x-1) is the zero function
   mod 256 but not the zero polynomial.
2. Exhaustive 8-bit evaluation (NumPy vectorised, cross-checked by
   an independent SWAR packed-bigint evaluator): decides
   equivalence exactly at width 8 for up to 3 variables.
3. Random differential testing at width 32: testing, not proof,
   and reported as such.

The optimiser only applies rewrites that hold under the stated
width. Width-specific rules (for example x & 255 = x) fire only
when that width is given.
"""

import itertools

BINOPS = ("add", "sub", "mul", "and", "or", "xor", "shl", "shr", "div", "mod")
COMMUTATIVE = {"add", "mul", "and", "or", "xor"}
SYMBOL = {"add": "+", "sub": "-", "mul": "*", "and": "&", "or": "|",
          "xor": "^", "shl": "<<", "shr": ">>", "div": "/", "mod": "%"}
PREC = {"or": 1, "xor": 2, "and": 3, "shl": 4, "shr": 4, "add": 5,
        "sub": 5, "mul": 6, "div": 6, "mod": 6}


def C(v):
    return ("const", int(v))


def V(name):
    return ("var", name)


def is_const(e, v=None):
    return e[0] == "const" and (v is None or e[1] == v)


def show(e, parent_prec=0):
    op = e[0]
    if op == "const":
        s = str(e[1])
        return f"({s})" if e[1] < 0 and parent_prec > 0 else s
    if op == "var":
        return e[1]
    if op in ("neg", "not"):
        sym = "-" if op == "neg" else "~"
        return f"{sym}{show(e[1], 7)}"
    p = PREC[op]
    s = f"{show(e[1], p)} {SYMBOL[op]} {show(e[2], p + 1)}"
    return f"({s})" if p < parent_prec else s


def nodes(e):
    if e[0] in ("const", "var"):
        return 1
    if e[0] in ("neg", "not"):
        return 1 + nodes(e[1])
    return 1 + nodes(e[1]) + nodes(e[2])


# Weighted cost: multiplication and division are expensive, shifts
# and adds cheap. This is the optimiser's objective, stated plainly
# so "better" is checkable rather than vibes.
OPCOST = {"add": 1, "sub": 1, "mul": 3, "and": 1, "or": 1, "xor": 1,
          "shl": 1, "shr": 1, "div": 8, "mod": 8, "neg": 1, "not": 1}


def cost(e):
    if e[0] in ("const", "var"):
        return 0
    if e[0] in ("neg", "not"):
        return OPCOST[e[0]] + cost(e[1])
    return OPCOST[e[0]] + cost(e[1]) + cost(e[2])


def variables(e):
    if e[0] == "var":
        return {e[1]}
    if e[0] == "const":
        return set()
    out = set()
    for c in e[1:]:
        out |= variables(c)
    return out


def mask_of(width):
    return None if width is None else (1 << width) - 1


def evaluate(e, env, width=None):
    """Scalar evaluation. env maps variable name to int."""
    m = mask_of(width)
    op = e[0]
    if op == "const":
        v = e[1]
    elif op == "var":
        v = env[e[1]]
    elif op == "neg":
        v = -evaluate(e[1], env, width)
    elif op == "not":
        a = evaluate(e[1], env, width)
        v = (m ^ a) if m is not None else -a - 1
    else:
        a = evaluate(e[1], env, width)
        b = evaluate(e[2], env, width)
        if op == "add":
            v = a + b
        elif op == "sub":
            v = a - b
        elif op == "mul":
            v = a * b
        elif op == "and":
            v = a & b
        elif op == "or":
            v = a | b
        elif op == "xor":
            v = a ^ b
        elif op == "shl":
            v = a << b
        elif op == "shr":
            v = a >> b
        elif op == "div":
            v = a // b
        elif op == "mod":
            v = a % b
        else:
            raise ValueError(op)
    return v if m is None else v & m


# ------------------------------------------------------------------
# Polynomial normal form for the +,-,* fragment.
# Monomial: tuple of (var, exponent) sorted by var. {} is constant.
# ------------------------------------------------------------------

def poly(e, width=None):
    """Normal form dict, or None if e leaves the ring fragment."""
    m = mask_of(width)
    op = e[0]
    if op == "const":
        v = e[1] if m is None else e[1] & m
        return {(): v} if v else {}
    if op == "var":
        return {((e[1], 1),): 1}
    if op == "neg":
        p = poly(e[1], width)
        return None if p is None else _poly_scale(p, -1, m)
    if op in ("add", "sub"):
        a, b = poly(e[1], width), poly(e[2], width)
        if a is None or b is None:
            return None
        return _poly_add(a, b if op == "add" else _poly_scale(b, -1, m), m)
    if op == "mul":
        a, b = poly(e[1], width), poly(e[2], width)
        if a is None or b is None:
            return None
        out = {}
        for ma, ca in a.items():
            for mb, cb in b.items():
                mono = _mono_mul(ma, mb)
                out[mono] = out.get(mono, 0) + ca * cb
        return _poly_clean(out, m)
    return None


def _mono_mul(a, b):
    d = dict(a)
    for v, k in b:
        d[v] = d.get(v, 0) + k
    return tuple(sorted((v, k) for v, k in d.items() if k))


def _poly_clean(p, m):
    out = {}
    for mono, c in p.items():
        c = c if m is None else c & m
        if c:
            out[mono] = c
    return out


def _poly_scale(p, s, m):
    return _poly_clean({mono: c * s for mono, c in p.items()}, m)


def _poly_add(a, b, m):
    out = dict(a)
    for mono, c in b.items():
        out[mono] = out.get(mono, 0) + c
    return _poly_clean(out, m)


def poly_to_expr(p):
    """Rebuild an expression from a normal form (sum of monomials)."""
    if not p:
        return C(0)
    terms = []
    for mono in sorted(p, key=lambda t: (sum(k for _, k in t), t)):
        coeff = p[mono]
        factors = []
        if coeff != 1 or not mono:
            factors.append(C(coeff))
        for v, k in mono:
            factors.extend([V(v)] * k)
        term = factors[0]
        for f in factors[1:]:
            term = ("mul", term, f)
        terms.append(term)
    out = terms[0]
    for t in terms[1:]:
        out = ("add", out, t)
    return out


# ------------------------------------------------------------------
# The optimiser. Bottom-up rewrite to a fixed point, then a
# normal-form candidate is compared on cost for ring fragments.
# ------------------------------------------------------------------

def _key(e):
    return show(e)


def _flatten(op, e):
    if e[0] == op:
        return _flatten(op, e[1]) + _flatten(op, e[2])
    return [e]


def _join(op, items):
    out = items[0]
    for it in items[1:]:
        out = (op, out, it)
    return out


def _shift_add_mul(x, k):
    """x * k (k > 0) as shift/add/sub tree, or None if not cheaper."""
    if k == 0:
        return C(0)
    if k == 1:
        return x
    # binary decomposition, allowing one subtraction for runs of ones
    best = None
    for cand_k, sign in ((k, 1),):
        bits = [i for i in range(cand_k.bit_length()) if cand_k >> i & 1]
        parts = [x if i == 0 else ("shl", x, C(i)) for i in bits]
        e = _join("add", parts)
        if best is None or cost(e) < cost(best):
            best = e
    # k = 2**n - 1 form: (x << n) - x
    n = k.bit_length()
    if k == (1 << n) - 1 and n >= 2:
        e = ("sub", ("shl", x, C(n)), x)
        if cost(e) < cost(best):
            best = e
    # k = 2**n + 1 form already covered by bits
    return best


def optimise(e, width=None):
    m = mask_of(width)
    prev = None
    cur = e
    for _ in range(50):
        if cur == prev:
            break
        prev = cur
        cur = _pass(cur, width, m)
    # Normal-form candidate for ring fragments: expansion sometimes
    # wins (cancellation), sometimes loses (factorisation). Keep the
    # cheaper; equivalence is by construction of the normal form.
    p = poly(cur, width)
    if p is not None:
        cand = _pass(poly_to_expr(p), width, m)
        if cost(cand) < cost(cur):
            cur = cand
    return cur


def _pass(e, width, m):
    op = e[0]
    if op in ("const", "var"):
        if op == "const" and m is not None:
            return C(e[1] & m)
        return e
    if op in ("neg", "not"):
        a = _pass(e[1], width, m)
        if is_const(a):
            return C(evaluate((op, a), {}, width))
        if a[0] == op:  # -(-x), ~~x
            return a[1]
        if op == "neg" and a[0] == "sub":  # -(a-b) = b-a
            return _pass(("sub", a[2], a[1]), width, m)
        if op == "neg" and a[0] == "mul" and is_const(a[1]):
            return _pass(("mul", C(-a[1][1]), a[2]), width, m)
        return (op, a)

    a = _pass(e[1], width, m)
    b = _pass(e[2], width, m)
    e = (op, a, b)

    # Constant folding (div/mod by zero: leave unfolded, undefined).
    if is_const(a) and is_const(b):
        if op in ("div", "mod") and b[1] == 0:
            return e
        if op in ("shl", "shr") and not (0 <= b[1] < 64):
            return e
        return C(evaluate(e, {}, width))

    # Canonical operand order for commutative ops: constants first
    # for mul (coefficient position), last for add.
    if op in COMMUTATIVE:
        if op == "mul" and is_const(b) and not is_const(a):
            a, b = b, a
            e = (op, a, b)
        elif op != "mul" and is_const(a) and not is_const(b):
            a, b = b, a
            e = (op, a, b)

    if op == "add":
        return _opt_add(a, b, width, m)
    if op == "sub":
        if is_const(b, 0):
            return a
        if a == b:
            return C(0)
        if is_const(a, 0):
            return _pass(("neg", b), width, m)
        if b[0] == "neg":
            return _pass(("add", a, b[1]), width, m)
        if is_const(b) and b[1] < 0:
            return _pass(("add", a, C(-b[1])), width, m)
        # (x + c) - c = x, (x - c) + c handled in add
        if a[0] == "add" and is_const(a[2]) and is_const(b) and a[2][1] == b[1]:
            return a[1]
        return e
    if op == "mul":
        return _opt_mul(a, b, width, m)
    if op in ("and", "or", "xor"):
        return _opt_bitwise(op, a, b, width, m)
    if op in ("shl", "shr"):
        if width is not None and is_const(b) and b[1] >= width:
            return C(0)
        if is_const(b, 0):
            return a
        if is_const(a, 0):
            return C(0)
        if a[0] == op and is_const(a[2]) and is_const(b):
            return _pass((op, a[1], C(a[2][1] + b[1])), width, m)
        # (x << s) >> s = x & mask, width only
        if op == "shr" and a[0] == "shl" and is_const(a[2]) and is_const(b) \
                and a[2][1] == b[1] and m is not None:
            return _pass(("and", a[1], C(m >> b[1])), width, m)
        # (x >> s) << s = x & ~((1<<s)-1), width only
        if op == "shl" and a[0] == "shr" and is_const(a[2]) and is_const(b) \
                and a[2][1] == b[1] and m is not None:
            return _pass(("and", a[1], C(m ^ ((1 << b[1]) - 1))), width, m)
        return e
    if op == "div":
        if is_const(b, 1):
            return a
        if is_const(a, 0):
            return C(0)
        if is_const(b) and b[1] > 0 and b[1] & (b[1] - 1) == 0:
            # unsigned / floor division by 2**k is a right shift
            return _pass(("shr", a, C(b[1].bit_length() - 1)), width, m)
        return e
    if op == "mod":
        if is_const(b, 1):
            return C(0)
        if is_const(a, 0):
            return C(0)
        if is_const(b) and b[1] > 0 and b[1] & (b[1] - 1) == 0:
            return _pass(("and", a, C(b[1] - 1)), width, m)
        return e
    return e


def _opt_add(a, b, width, m):
    items = _flatten("add", ("add", a, b))
    const_sum = 0
    terms = []
    for it in items:
        if is_const(it):
            const_sum += it[1]
        elif it[0] == "sub" and is_const(it[2]):
            terms.append(it[1])
            const_sum -= it[2][1]
        else:
            terms.append(it)
    # Combine like terms: c1*x + c2*x, x + x, x + (-x)
    coeff = {}
    order = []
    plain = []
    for t in terms:
        # Recognise c*base in all its spellings, including the
        # strength-reduced x<<k form, or combining like terms is
        # destroyed by earlier strength reduction (2x+3x must reach
        # 5x even though 2x and 3x were already rewritten).
        base, c = t, 1
        if t[0] == "mul" and is_const(t[1]):
            base, c = t[2], t[1][1]
            if base[0] == "shl" and is_const(base[2]):
                c *= 1 << base[2][1]
                base = base[1]
        elif t[0] == "shl" and is_const(t[2]):
            base, c = t[1], 1 << t[2][1]
        elif t[0] == "neg":
            base, c = t[1], -1
            if base[0] == "shl" and is_const(base[2]):
                c = -(1 << base[2][1])
                base = base[1]
        if base not in coeff:
            order.append(base)
            coeff[base] = 0
        coeff[base] += c
    out_terms = []
    for base in order:
        c = coeff[base]
        if c == 0:
            continue
        if c == 1:
            out_terms.append(base)
        elif c == -1:
            out_terms.append(("neg", base))
        else:
            out_terms.append(_pass(("mul", C(c), base), width, m))
    out_terms.extend(plain)
    # Factor a common factor: x*y + x*z = x*(y+z), only if cheaper
    if len(out_terms) == 2 and all(t[0] == "mul" for t in out_terms):
        f1 = set(_flatten("mul", out_terms[0]))
        f2 = set(_flatten("mul", out_terms[1]))
        common = [f for f in f1 & f2 if not is_const(f)]
        if common:
            f = common[0]
            # Remove ONE occurrence of the common factor. Removing
            # every occurrence was a real bug: y*z*z + y*y*z factored
            # to z*(y + y*y), silently dropping a factor of z. The
            # normal-form checker caught it (35 failures in 4000).
            def _drop_one(items, f):
                items = list(items)
                items.remove(f)
                return items
            r1 = _drop_one(_flatten("mul", out_terms[0]), f)
            r2 = _drop_one(_flatten("mul", out_terms[1]), f)
            cand = ("mul", f, ("add", _join("mul", r1) if r1 else C(1),
                                     _join("mul", r2) if r2 else C(1)))
            cand = _pass(cand, width, m)
            plain_e = _join("add", out_terms)
            if cost(cand) < cost(plain_e):
                out_terms = [cand]
    if m is not None:
        const_sum &= m
        if const_sum > m // 2:
            const_sum -= m + 1  # keep small signed representative
    if not out_terms:
        return C(const_sum & m if m is not None else const_sum)
    out_terms.sort(key=_key)
    e = _join("add", out_terms)
    if const_sum:
        e = ("add", e, C(const_sum))
    return e


def _opt_mul(a, b, width, m):
    if is_const(a, 0) or is_const(b, 0):
        return C(0)
    if is_const(a, 1):
        return b
    if is_const(b, 1):
        return a
    if is_const(a, -1):
        return _pass(("neg", b), width, m)
    items = _flatten("mul", ("mul", a, b))
    coeff = 1
    factors = []
    for it in items:
        if is_const(it):
            coeff *= it[1]
        else:
            factors.append(it)
    if m is not None:
        coeff &= m
        if coeff > m // 2:
            coeff -= m + 1  # 255*x at width 8 is -x, not (x<<8)-x
    if coeff == 0:
        return C(0)
    if not factors:
        return C(coeff & m if m is not None else coeff)
    factors.sort(key=_key)
    base = _join("mul", factors)
    if coeff == 1:
        return base
    # Strength reduction for constant multipliers, cost compared
    # against keeping the multiply. Negative: negate the positive.
    if coeff > 0:
        cand = _shift_add_mul(base, coeff)
        plain = ("mul", C(coeff), base)
        return cand if cand is not None and cost(cand) < cost(plain) else plain
    cand = _shift_add_mul(base, -coeff)
    plain = ("mul", C(coeff), base)
    if cand is not None:
        cand = ("neg", cand)
        if cost(cand) < cost(plain):
            return cand
    return plain


def _opt_bitwise(op, a, b, width, m):
    if a == b:
        return C(0) if op == "xor" else a
    # x op ~x
    if b == ("not", a) or a == ("not", b):
        if op == "and":
            return C(0)
        if op == "or" and m is not None:
            return C(m)
        if op == "xor" and m is not None:
            return C(m)
    if op == "and":
        if is_const(b, 0):
            return C(0)
        if m is not None and is_const(b, m):
            return a
        # absorption x & (x | y) = x
        if b[0] == "or" and a in (b[1], b[2]):
            return a
        if a[0] == "and" and is_const(a[2]) and is_const(b):
            return _pass(("and", a[1], C(a[2][1] & b[1])), width, m)
    if op == "or":
        if is_const(b, 0):
            return a
        if m is not None and is_const(b, m):
            return C(m)
        if b[0] == "and" and a in (b[1], b[2]):
            return a
        if a[0] == "or" and is_const(a[2]) and is_const(b):
            return _pass(("or", a[1], C(a[2][1] | b[1])), width, m)
    if op == "xor":
        if is_const(b, 0):
            return a
        if a[0] == "xor" and is_const(a[2]) and is_const(b):
            return _pass(("xor", a[1], C(a[2][1] ^ b[1])), width, m)
        # (x ^ c) ^ x = c handled by flattening below if present
    # De Morgan, shrinking direction: ~a | ~b = ~(a & b), ~a & ~b = ~(a | b)
    if a[0] == "not" and b[0] == "not" and op in ("and", "or"):
        inner = "or" if op == "and" else "and"
        return ("not", (inner, a[1], b[1]))
    return (op, a, b)


# ------------------------------------------------------------------
# Equivalence checking.
# ------------------------------------------------------------------

def check_normal_form(e1, e2, width=None):
    """True if proved equal by normal form, False if proved unequal
    (width None only, where the form is complete), else None."""
    p1, p2 = poly(e1, width), poly(e2, width)
    if p1 is None or p2 is None:
        return None
    if p1 == p2:
        return True
    return False if width is None else None


def eval_numpy(e, env):
    """Vectorised width-8 evaluation. env: name -> uint8 ndarray."""
    import numpy as np
    op = e[0]
    if op == "const":
        return np.uint8(e[1] & 0xFF)
    if op == "var":
        return env[e[1]]
    if op == "neg":
        import numpy as np
        with np.errstate(all="ignore"):
            return -eval_numpy(e[1], env)
    if op == "not":
        return ~eval_numpy(e[1], env)
    a = eval_numpy(e[1], env)
    b = eval_numpy(e[2], env)
    with np.errstate(all="ignore"):
        if op == "add":
            return a + b
        if op == "sub":
            return a - b
        if op == "mul":
            return a * b
        if op == "and":
            return a & b
        if op == "or":
            return a | b
        if op == "xor":
            return a ^ b
        if op in ("shl", "shr"):
            # Language semantics: shift by >= 8 at width 8 gives 0.
            # Masking the shift amount modulo 8 (x86 style) is a
            # different semantics and made the checker disagree
            # with the scalar evaluator; caught in benchmarking.
            if np.ndim(b) == 0:
                k = int(b)
                if k >= 8:
                    return np.zeros_like(np.broadcast_to(a, np.shape(a))) \
                        if np.ndim(a) else np.uint8(0)
                return a << np.uint8(k) if op == "shl" else a >> np.uint8(k)
            return a << b if op == "shl" else a >> b
        if op == "div":
            return a // b
        if op == "mod":
            return a % b
    raise ValueError(op)


def signature8(e, varnames):
    """Full truth table at width 8 as bytes, vars in given order.
    The last variable varies fastest. Up to 3 variables."""
    import numpy as np
    assert len(varnames) <= 3
    grids = np.meshgrid(*[np.arange(256, dtype=np.uint8)] * len(varnames),
                        indexing="ij") if varnames else []
    env = {v: g.ravel() for v, g in zip(varnames, grids)}
    if not varnames:
        return bytes([evaluate(e, {}, 8)])
    out = eval_numpy(e, env)
    return np.broadcast_to(out, (256 ** len(varnames),)).tobytes()


def check_exhaustive8(e1, e2):
    """(equal, counterexample_env or None). Decides width-8 equality
    for expressions in up to 3 variables. Shift amounts are taken
    modulo 8 in the vectorised evaluator, matching the language
    restriction that shift constants are small; callers must not
    use shift constants >= 8 here (the optimiser never creates
    them from inputs that lack them, and the benchmark generator
    caps shifts at 7)."""
    varnames = sorted(variables(e1) | variables(e2))
    assert len(varnames) <= 3, varnames
    s1, s2 = signature8(e1, varnames), signature8(e2, varnames)
    if s1 == s2:
        return True, None
    idx = next(i for i in range(len(s1)) if s1[i] != s2[i])
    env = {}
    for v in reversed(varnames):
        env[v] = idx % 256
        idx //= 256
    return False, env


# SWAR packed-bigint evaluator: 256 lanes of 16 bits in one Python
# int, one variable swept over all 256 values, other variables
# fixed scalars broadcast into lanes. Independent implementation
# used to cross-check the NumPy exhaustive checker.
LANE = 16
LANES = 256
LANE_MASK = sum(0xFF << (LANE * i) for i in range(LANES))
LANE_ONE = sum(1 << (LANE * i) for i in range(LANES))


def _broadcast(v):
    return (v & 0xFF) * LANE_ONE


def _broadcast_raw(v):
    # Bias values such as 256 must NOT be masked to 8 bits: masking
    # the subtraction bias to 0 was a real bug caught by the NumPy
    # cross-check (borrow chains across lanes).
    return v * LANE_ONE


def eval_swar(e, sweep_var, fixed):
    op = e[0]
    if op == "const":
        return _broadcast(e[1])
    if op == "var":
        if e[1] == sweep_var:
            return sum(i << (LANE * i) for i in range(LANES))
        return _broadcast(fixed[e[1]])
    if op == "neg":
        a = eval_swar(e[1], sweep_var, fixed)
        return (_broadcast_raw(256) - a) & LANE_MASK
    if op == "not":
        return eval_swar(e[1], sweep_var, fixed) ^ LANE_MASK
    a = eval_swar(e[1], sweep_var, fixed)
    if op in ("shl", "shr"):
        assert is_const(e[2]), "SWAR shifts need constant amount"
        k = e[2][1]
        assert 0 <= k < 8
        if op == "shl":
            return (a << k) & LANE_MASK
        # per-lane right shift: mask before shifting is not enough
        # because bits cross lane boundaries; clear the bits that
        # would fall in from the next lane after shifting.
        keep = sum((0xFF >> k) << (LANE * i) for i in range(LANES))
        return (a >> k) & keep
    b = eval_swar(e[2], sweep_var, fixed)
    if op == "add":
        return (a + b) & LANE_MASK
    if op == "sub":
        return (a + _broadcast_raw(256) - b) & LANE_MASK
    if op == "mul":
        # lanes hold values < 256, products < 65536 fit the 16-bit
        # lane exactly, so no cross-lane carry before masking.
        return _swar_mul(a, b)
    if op == "and":
        return a & b
    if op == "or":
        return a | b
    if op == "xor":
        return a ^ b
    raise ValueError(f"SWAR does not support {op}")


def _swar_mul(a, b):
    # Direct packed multiplication is WRONG: partial products cross
    # lane boundaries. Split each lane into low/high nibbles so
    # every partial product fits inside a lane with room to spare:
    # a = a0 + 16*a1 with a0,a1 < 16, likewise b. Products of
    # nibbles are < 256, shifted by at most 8 bits inside the
    # 16-bit lane, and the sum of the four terms is < 2**17... one
    # bit too wide. Use 32-bit lanes for the multiply instead by
    # re-packing. Simpler and still independent: extract lanes.
    # (Kept explicit because this is exactly the kind of silent
    # wrongness the cross-check exists to catch; see REPORT.md.)
    out = 0
    for i in range(LANES):
        av = (a >> (LANE * i)) & 0xFF
        bv = (b >> (LANE * i)) & 0xFF
        out |= ((av * bv) & 0xFF) << (LANE * i)
    return out


def swar_signature8(e, varnames):
    """Truth table bytes via SWAR, same layout as signature8.
    Supports up to 3 variables, no div/mod."""
    if not varnames:
        return bytes([evaluate(e, {}, 8)])
    sweep = varnames[-1]
    fixed_vars = varnames[:-1]
    out = bytearray()
    for combo in itertools.product(range(256), repeat=len(fixed_vars)):
        fixed = dict(zip(fixed_vars, combo))
        packed = eval_swar(e, sweep, fixed)
        out.extend((packed >> (LANE * i)) & 0xFF for i in range(LANES))
    return bytes(out)


def check_random(e1, e2, width=32, trials=2000, seed=1):
    """Differential testing. Returns (passed, counterexample)."""
    import random
    rng = random.Random(seed)
    varnames = sorted(variables(e1) | variables(e2))
    m = mask_of(width)
    edge = [0, 1, 2, 3, 7, 8, 15, 16, 127, 128, 255, 256,
            2**31 - 1, 2**31, 2**32 - 1, 2**32 - 2]
    cases = []
    if len(varnames) <= 2:
        for vals in itertools.product(edge, repeat=len(varnames)):
            cases.append(dict(zip(varnames, vals)))
    else:
        # Edge sweep per variable plus all-edge corners; the full
        # 16**3 grid per expression made differential testing the
        # bottleneck without adding much signal.
        for v in varnames:
            for val in edge:
                env = {u: 0 for u in varnames}
                env[v] = val
                cases.append(env)
        for val in edge:
            cases.append({u: val for u in varnames})
    for _ in range(trials):
        cases.append({v: rng.randrange(0, m + 1) for v in varnames})
    for env in cases:
        try:
            v1 = evaluate(e1, env, width)
            v2 = evaluate(e2, env, width)
        except ZeroDivisionError:
            continue
        if v1 != v2:
            return False, env
    return True, None
