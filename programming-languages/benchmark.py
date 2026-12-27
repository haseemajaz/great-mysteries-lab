"""Benchmark Raseed prototype vs equivalent Python. Honest: tree-walking
interpreter in Python will be far slower; the comparison that matters is
what is checked before running, plus lines of code."""
import json, math, statistics, time
from raseed import run, certificate

TASKS = {}
TASKS["fib20"] = (open("examples/fib.raseed").read(),
    lambda: [6765])
def py_fib():
    a, b = 0, 1
    for _ in range(20): a, b = b, a + b
    return a
def py_gcd_sum():
    return sum(math.gcd(i, 36) for i in range(1, 101))
TASKS["gcd_sum"] = (open("examples/gcd_sum.raseed").read(), None)
PY = {"fib20": py_fib, "gcd_sum": py_gcd_sum}
REPS = 200

def bench(fn):
    ts = []
    for _ in range(REPS):
        t0 = time.perf_counter(); fn(); ts.append(time.perf_counter() - t0)
    return statistics.median(ts) * 1000

out = {}
for name, (src, _) in TASKS.items():
    r = run(src)
    out[name] = {
        "result": r["result"],
        "raseed_median_ms": bench(lambda s=src: run(s)),
        "python_median_ms": bench(PY[name]),
        "raseed_lines": len([l for l in src.splitlines() if l.strip() and not l.strip().startswith("//")]),
        "certificate": certificate(src)["functions"],
        "fuel_declared": r["fuel_declared"], "fuel_remaining": r["fuel_remaining"],
    }
    out[name]["slowdown_x"] = out[name]["raseed_median_ms"] / out[name]["python_median_ms"]
print(json.dumps(out, indent=2))
json.dump(out, open("results.json", "w"), indent=2)
