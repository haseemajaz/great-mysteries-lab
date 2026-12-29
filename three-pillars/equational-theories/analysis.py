#!/usr/bin/env python3
"""
Great Mysteries Lab, three-pillars lane: Equational Theories Project.
AI declared. Solved 0, claims 0, $0. Public, local, sample only.

Exact finite check: enumerate ALL magmas on n=2 (2^4=16 tables) and
n=3 (3^9=19683 tables), evaluate a 12-law sample set on every table,
and build the exact implication matrix RESTRICTED to magmas of size
2 or 3. A "refuted" entry comes with a recorded countermodel table
and a failing variable assignment, so it refutes the implication for
all magmas too. A "not refuted up to size 3" entry proves nothing in
general: a larger or infinite countermodel may exist, and a proof
may exist. No claim is made about the full 4694-law graph.

Independent recount: a second implementation (itertools.product
tables, laws as direct Python lambdas) recomputes every count and
every matrix entry; the script asserts exact agreement.
"""
import itertools
import json
import os

# ---- Law sample: terms as nested tuples. ('v', i) variable, ('op', a, b) a diamond b.
def V(i): return ('v', i)
def OP(a, b): return ('op', a, b)

x, y, z, w = V(0), V(1), V(2), V(3)

LAWS = [
    # id, name, display, (lhs, rhs), nvars
    ("S1",  "trivial",            "x = x",                              (x, x), 1),
    ("S2",  "singleton",          "x = y",                              (x, y), 2),
    ("S3",  "constant",           "x diamond y = z diamond w",          (OP(x, y), OP(z, w)), 4),
    ("S4",  "commutativity",      "x diamond y = y diamond x",          (OP(x, y), OP(y, x)), 2),
    ("S5",  "associativity",      "(x diamond y) diamond z = x diamond (y diamond z)",
     (OP(OP(x, y), z), OP(x, OP(y, z))), 3),
    ("S6",  "idempotence",        "x diamond x = x",                    (OP(x, x), x), 1),
    ("S7",  "left projection",    "x diamond y = x",                    (OP(x, y), x), 2),
    ("S8",  "right projection",   "x diamond y = y",                    (OP(x, y), y), 2),
    ("S9",  "absorption style",   "x = y diamond (y diamond x)",        (x, OP(y, OP(y, x))), 2),
    ("S10", "absorption dual",    "x = (x diamond y) diamond y",        (x, OP(OP(x, y), y)), 2),
    ("S11", "E255",               "x = ((x diamond x) diamond x) diamond x",
     (x, OP(OP(OP(x, x), x), x)), 1),
    ("S12", "E677",               "x = y diamond (x diamond ((y diamond x) diamond y))",
     (x, OP(y, OP(x, OP(OP(y, x), y)))), 2),
]

def eval_term(term, table, n, assign):
    if term[0] == 'v':
        return assign[term[1]]
    a = eval_term(term[1], table, n, assign)
    b = eval_term(term[2], table, n, assign)
    return table[a * n + b]

def law_holds(law, table, n):
    """Return (True, None) or (False, first failing assignment)."""
    _, _, _, (lhs, rhs), nvars = law
    for assign in itertools.product(range(n), repeat=nvars):
        if eval_term(lhs, table, n, assign) != eval_term(rhs, table, n, assign):
            return False, list(assign)
    return True, None

def decode_table(code, n):
    """Table number code in base n, row-major: entry (a,b) at index a*n+b."""
    table = []
    c = code
    for _ in range(n * n):
        table.append(c % n)
        c //= n
    return table

def main_pass():
    per_n = {}
    # combined over n=2 and n=3
    model_counts = {law[0]: 0 for law in LAWS}
    counter_count = {(a[0], b[0]): 0 for a in LAWS for b in LAWS if a[0] != b[0]}
    first_counter = {}
    total = 0
    for n in (2, 3):
        n_tables = n ** (n * n)
        counts_n = {law[0]: 0 for law in LAWS}
        for code in range(n_tables):
            table = decode_table(code, n)
            holds = []
            for law in LAWS:
                ok, fail_assign = law_holds(law, table, n)
                holds.append(ok)
                if ok:
                    counts_n[law[0]] += 1
                    model_counts[law[0]] += 1
            for i, a in enumerate(LAWS):
                if not holds[i]:
                    continue
                for j, b in enumerate(LAWS):
                    if i == j or holds[j]:
                        continue
                    key = (a[0], b[0])
                    counter_count[key] += 1
                    if key not in first_counter:
                        _, fail_assign = law_holds(b, table, n)
                        first_counter[key] = {
                            "n": n,
                            "table_code": code,
                            "table_rows": [table[r * n:(r + 1) * n] for r in range(n)],
                            "failing_assignment_for_consequent": fail_assign,
                        }
        per_n[str(n)] = {"tables": n_tables, "model_counts": counts_n}
        total += n_tables
    return per_n, model_counts, counter_count, first_counter, total

# ---- Independent recount: different table generation, laws as lambdas.
def recount():
    def laws_lambda(op, n):
        R = range(n)
        return [
            all(a == a for a in R),
            all(a == b for a in R for b in R),
            all(op(a, b) == op(c, d) for a in R for b in R for c in R for d in R),
            all(op(a, b) == op(b, a) for a in R for b in R),
            all(op(op(a, b), c) == op(a, op(b, c)) for a in R for b in R for c in R),
            all(op(a, a) == a for a in R),
            all(op(a, b) == a for a in R for b in R),
            all(op(a, b) == b for a in R for b in R),
            all(a == op(b, op(b, a)) for a in R for b in R),
            all(a == op(op(a, b), b) for a in R for b in R),
            all(a == op(op(op(a, a), a), a) for a in R),
            all(a == op(b, op(a, op(op(b, a), b))) for a in R for b in R),
        ]
    model_counts = [0] * len(LAWS)
    counter = [[0] * len(LAWS) for _ in LAWS]
    total = 0
    for n in (2, 3):
        for table in itertools.product(range(n), repeat=n * n):
            total += 1
            def op(a, b, table=table, n=n):
                return table[a * n + b]
            holds = laws_lambda(op, n)
            for i in range(len(LAWS)):
                if holds[i]:
                    model_counts[i] += 1
                    for j in range(len(LAWS)):
                        if i != j and not holds[j]:
                            counter[i][j] += 1
    return total, model_counts, counter

def main():
    per_n, model_counts, counter_count, first_counter, total = main_pass()
    r_total, r_models, r_counter = recount()

    # Assertions: exact agreement between the two implementations.
    assert total == 16 + 19683 == 19699, total
    assert r_total == total
    for i, law in enumerate(LAWS):
        assert r_models[i] == model_counts[law[0]], (law[0], r_models[i], model_counts[law[0]])
        for j, law2 in enumerate(LAWS):
            if i != j:
                assert r_counter[i][j] == counter_count[(law[0], law2[0])], (law[0], law2[0])

    # Verify every recorded countermodel really satisfies antecedent, fails consequent.
    law_by_id = {law[0]: law for law in LAWS}
    for (a, b), cm in first_counter.items():
        n = cm["n"]
        table = [v for row in cm["table_rows"] for v in row]
        assert decode_table(cm["table_code"], n) == table
        assert law_holds(law_by_id[a], table, n)[0] is True, (a, b)
        ok, fail = law_holds(law_by_id[b], table, n)
        assert ok is False and fail == cm["failing_assignment_for_consequent"], (a, b)

    ids = [law[0] for law in LAWS]
    matrix = {}
    refuted = 0
    not_refuted = []
    for a in ids:
        row = {}
        for b in ids:
            if a == b:
                row[b] = "self"
            elif counter_count[(a, b)] > 0:
                row[b] = "refuted"
                refuted += 1
            else:
                row[b] = "not_refuted_up_to_size_3"
                not_refuted.append([a, b])
        matrix[a] = row

    results = {
        "lane": "Great Mysteries Lab three-pillars: Equational Theories Project (sample only)",
        "ai_declared": True,
        "solved": 0,
        "claims": 0,
        "money_usd": 0,
        "scope": ("Exact implication matrix restricted to magmas of size 2 and 3, "
                  "for a 12-law sample. Refuted entries refute the implication in general "
                  "(countermodel recorded). Not-refuted entries prove nothing in general. "
                  "No claim on the full 4694-law graph."),
        "magmas_enumerated": {"n=2": 16, "n=3": 19683, "total": total},
        "laws": [{"id": law[0], "name": law[1], "statement": law[2]} for law in LAWS],
        "model_counts_by_n": per_n,
        "model_counts_combined_n2_n3": model_counts,
        "ordered_pairs_distinct": len(ids) * (len(ids) - 1),
        "refuted_by_countermodel_size_at_most_3": refuted,
        "not_refuted_up_to_size_3": not_refuted,
        "matrix_rows_antecedent_cols_consequent": matrix,
        "countermodel_counts": {f"{a}->{b}": counter_count[(a, b)]
                                for a in ids for b in ids if a != b},
        "first_countermodels": {f"{a}->{b}": first_counter[(a, b)]
                                for (a, b) in sorted(first_counter)},
        "independent_recount": {
            "method": "itertools.product tables, laws as direct Python lambdas",
            "total_tables": r_total,
            "agrees_exactly": True,
        },
        "countermodels_verified": len(first_counter),
    }
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"total tables {total} (16 + 19683)")
    print("model counts combined:", model_counts)
    print(f"ordered pairs {len(ids)*(len(ids)-1)}, refuted {refuted}, "
          f"not refuted up to size 3: {len(not_refuted)}")
    print("not refuted pairs:", not_refuted)
    print("independent recount agrees exactly; countermodels verified:", len(first_counter))
    print("wrote", out)

if __name__ == "__main__":
    main()
