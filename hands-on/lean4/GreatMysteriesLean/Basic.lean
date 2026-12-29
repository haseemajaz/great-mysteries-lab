/-
Great Mysteries Lab, Lean 4 hands-on lane.
Elementary theorems only. No Mathlib import, so this file compiles
with a plain Lean 4 toolchain and no extra download.
AI assistance declared: drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-29. Solved 0, claims 0.
-/

namespace GreatMysteriesLean

/-- The first hands-on theorem: adding zero on the right changes nothing.
Proved by induction, so every step is visible in the Infoview. -/
theorem add_zero_example (n : Nat) : n + 0 = n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [Nat.succ_add, ih]

/-- Adding zero on the left. -/
theorem zero_add_example (n : Nat) : 0 + n = n := by
  exact Nat.zero_add n

/-- Addition commutes, for all natural numbers. -/
theorem add_comm_example (a b : Nat) : a + b = b + a := by
  exact Nat.add_comm a b

/-- A small concrete case of commutativity, checked by computation. -/
example : 2 + 3 = 3 + 2 := by
  decide

/-- Addition is associative. -/
theorem add_assoc_example (a b c : Nat) : (a + b) + c = a + (b + c) := by
  exact Nat.add_assoc a b c

/-- Multiplying by zero on the right gives zero. -/
theorem mul_zero_example (n : Nat) : n * 0 = 0 := by
  exact Nat.mul_zero n

/-- Multiplying by zero on the left gives zero. -/
theorem zero_mul_example (n : Nat) : 0 * n = 0 := by
  exact Nat.zero_mul n

/-- Multiplying by one on the right changes nothing. -/
theorem mul_one_example (n : Nat) : n * 1 = n := by
  exact Nat.mul_one n

/-- Doubling a number is adding it to itself. The omega tactic closes
linear arithmetic goals over Nat and Int. -/
theorem double_eq_add_self (n : Nat) : 2 * n = n + n := by
  omega

/-- The length of an appended list is the sum of the lengths.
Proved by induction on the first list. -/
theorem list_length_append_example {α : Type} (xs ys : List α) :
    (xs ++ ys).length = xs.length + ys.length := by
  induction xs with
  | nil => simp
  | cons x xs ih => simp [ih]; omega

/-- A concrete list length check. -/
example : ([1, 2, 3] ++ [4, 5]).length = 5 := by
  decide

/-- Reversing a list keeps its length. Uses a core library lemma. -/
theorem list_length_reverse_example {α : Type} (xs : List α) :
    xs.reverse.length = xs.length := by
  exact List.length_reverse

end GreatMysteriesLean
