import copy, unittest
from raseed import run, certificate, verify_certificate, LangError, parse, check

FIB = open("examples/fib.raseed").read()
GCD = open("examples/gcd_sum.raseed").read()

class TestRaseed(unittest.TestCase):
    def test_fib(self):
        r = run(FIB); self.assertEqual(r["result"], 6765); self.assertEqual(r["events"], [6765])
    def test_gcd_sum(self):
        import math
        r = run(GCD); self.assertEqual(r["result"], sum(math.gcd(i, 36) for i in range(1, 101)))
    def test_undeclared_effect_rejected(self):
        src = "fn main() cost 100 { emit 1; return 0; }"
        with self.assertRaisesRegex(LangError, "undeclared effect"): run(src)
    def test_transitive_effect_rejected(self):
        src = ("fn helper() ! {io} cost 100 { emit 1; return 0; }"
               "fn main() cost 1000 { return helper(); }")
        with self.assertRaisesRegex(LangError, "undeclared effect"): run(src)
    def test_unbounded_while_rejected(self):
        src = "fn main() cost 100 { let i = 0; while i < 3 { i = i + 1; } return i; }"
        with self.assertRaisesRegex(LangError, "max bound"): run(src)
    def test_cost_overrun_rejected(self):
        src = "fn main() cost 10 { let s = 0; let i = 0; while i < 100 max 100 { s = s + i; i = i + 1; } return s; }"
        with self.assertRaisesRegex(LangError, "exceeds declared cost"): run(src)
    def test_recursion_rejected(self):
        src = "fn f(n) cost 100 { return f(n); } fn main() cost 1000 { return f(1); }"
        with self.assertRaisesRegex(LangError, "recursion"): run(src)
    def test_unbound_rejected(self):
        with self.assertRaisesRegex(LangError, "unbound"): run("fn main() cost 100 { return x; }")
    def test_while_max_enforced_at_runtime(self):
        # Checker accepts (cost fits), runtime bound is smaller than iterations needed.
        src = ("fn main() ! {io} cost 100000 { let i = 0;"
               " while i < 50 max 10 { i = i + 1; } return i; }")
        with self.assertRaisesRegex(LangError, "exceeded declared max"): run(src)
    def test_certificate_roundtrip_and_tamper(self):
        cert = certificate(FIB)
        ok, _ = verify_certificate(FIB, cert); self.assertTrue(ok)
        bad = copy.deepcopy(cert); bad["functions"]["fib"]["worst_case_cost"] = 1
        ok, why = verify_certificate(FIB, bad); self.assertFalse(ok)
        bad2 = copy.deepcopy(cert); bad2["source_sha256"] = "0" * 64
        ok, why = verify_certificate(FIB, bad2); self.assertFalse(ok)
    def test_receipt_chain_deterministic(self):
        self.assertEqual(run(FIB)["event_chain_sha256"], run(FIB)["event_chain_sha256"])
    def test_fuel_never_negative_on_examples(self):
        for src in (FIB, GCD):
            r = run(src); self.assertGreaterEqual(r["fuel_remaining"], 0)
    def test_div_zero_faults(self):
        with self.assertRaisesRegex(LangError, "division by zero"):
            run("fn main() cost 100 { return 1 / 0; }")
    def test_if_else(self):
        r = run("fn main() cost 100 { if 3 > 2 { return 7; } else { return 8; } }")
        self.assertEqual(r["result"], 7)

if __name__ == "__main__":
    unittest.main(verbosity=2)
