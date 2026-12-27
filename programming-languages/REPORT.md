# Programming languages, first attack: a receipt-carrying tiny language

Accounting first: solved 0, claims 0, spent $0, earned $0, nothing posted.
AI assistance declared: Muse (Meta AI) built this prototype under Haseem's
direction. No novelty or trademark claim is made. Working name "Raseed"
(Urdu for receipt) is a candidate only, trademark registers not searched.

## Why this angle

Open problems in language design checked 27 Dec 2026 by web search:
effect systems that say exactly what a function may do to the world
(Koka, Effekt, Haskell IO as the coarse version), ownership and borrowing
(Rust, Carbon, Mojo), proof-carrying and verified code (F*, Verus,
SPARK, Wuffs), and the new AI-era problem: generated code that nobody
fully reads, where the specification, the effects and the cost must be
machine-checkable before anything runs. Sources found in search include
work on checking effects of generated systems code, effect-typed toy
languages, and feature matrices for AI-native languages. Full URLs are
not reproduced here because search result links were not individually
opened and verified in this lane.

Revolutionary claim test: combining declared effects, a declared
worst-case cost budget, mandatory loop bounds and a verifiable
certificate in one tiny language is, to our knowledge, a combination
worth prototyping. Each ingredient exists elsewhere. The combination
and the receipt are the experiment, not a proven first.

## The prototype

`raseed.py`, one file, no dependencies. Int and bool values, functions,
let, assign, if/else, while, emit, return, arithmetic and comparison.

The one checkable feature, three parts that must agree:

1. Declared effects. `fn main() ! {io} cost 20000 { ... }`. A function
   with no effect row is pure. The checker infers effects transitively
   through calls and rejects any undeclared effect before running.
2. Declared cost. Every function declares `cost N`. Every `while`
   must carry `max K`, so termination is declared, not hoped for.
   The checker computes a compositional worst-case cost bottom-up
   (while costs max times body, calls cost the callee worst case)
   and rejects programs over budget. Recursion is rejected, because
   it would break decidable cost in this design.
3. Proof-carrying receipt. `certificate(source)` emits JSON: source
   SHA256, per-function declared and inferred effects, declared and
   worst-case cost. `verify_certificate` trusts nothing in it; it
   recomputes from source and compares every claim. Tampering with a
   cost or the hash is detected in tests. At runtime, fuel equals the
   declared main cost and every `emit` extends a SHA256 hash chain,
   so the output sequence has a tamper-evident receipt.

## Results

14 unit tests, all passing (`test_raseed.py`): fib(20) = 6765 and a
gcd sum = 450 match Python; undeclared effect, transitive undeclared
effect, unbounded while, cost overrun, recursion, unbound variable
all rejected statically; runtime while-max and division by zero fault
cleanly; certificate roundtrip passes and two tamper cases fail;
receipt chain deterministic.

Benchmark vs equivalent Python, median of 200 runs, `benchmark.py`,
numbers in `results.json`:

| task | result | Raseed ms | Python ms | slowdown |
|---|---|---|---|---|
| fib20 | 6765 | 0.509 | 0.00078 | about 652x |
| gcd_sum | 450 | 6.69 | 0.0076 | about 879x |

That slowdown is expected and stated plainly: a tree-walking
interpreter written in Python, re-parsing and re-checking on every
run, against compiled-to-bytecode Python loops. Speed is not the
claim. The claim under test is checkability: six classes of bad
program that Python would happily start running are rejected before
execution here, with the reason named.

Cost bound looseness, measured: fib main worst case 3,225 against
671 fuel actually used (about 5x loose); gcd main worst case 243,410
against 6,333 used (about 38x loose), because `max` bounds are far
above actual iterations. A tighter bound needs data-dependent loop
analysis, which is real research, not a tweak.

## Honest limits

- Toy language: no strings, arrays, records, modules, generics,
  concurrency, file or network effects beyond the single `io` emit.
- Effect system is a flat set, no handlers, no polymorphism, no
  capability values. Koka and Effekt are far ahead here.
- Cost model counts abstract steps, not time, memory or energy.
  It is sound only relative to its own step definition, and the
  checker itself is unverified Python. A bug in the checker breaks
  every guarantee, which is exactly why the certificate is
  recomputed rather than trusted, but recomputation uses the same
  checker, so it catches tampering, not checker bugs.
- No recursion is a serious expressiveness loss, traded for
  decidable cost. Bounded recursion with a declared depth budget is
  the obvious next step.
- Name candidates, none checked against trademark registers and no
  claim made: Raseed, Saboot (proof), Ledger, RaseedLang. Any real
  naming needs a trademark and package-registry search first, and
  Bashnoor stays separate and private; nothing here discloses it.

## Next criterion, fixed in advance

Round two passes only if all three hold: bounded recursion with
declared depth keeps cost decidable and tests pass; a second,
independent checker implementation agrees on accept/reject for a
fixed corpus of at least 50 programs including the rejection cases;
and one effect beyond io (for example a pure `rand` with declared
seed, or `time`) is added without weakening transitive checking.
Failing any one is reported as failing.

## Files

- `raseed.py` lexer, parser, checker, certificate, interpreter
- `test_raseed.py` 14 tests
- `benchmark.py`, `results.json`
- `examples/fib.raseed`, `examples/gcd_sum.raseed`
