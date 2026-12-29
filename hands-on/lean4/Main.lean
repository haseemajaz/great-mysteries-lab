/-
Great Mysteries Lab, Lean 4 hands-on lane, executable entry point.
AI assistance declared: drafted with Muse (Meta AI), 2026-12-29.
Solved 0, claims 0.
-/
import GreatMysteriesLean.Basic

open GreatMysteriesLean

def main : IO Unit := do
  IO.println "Great Mysteries Lab, Lean 4 hands-on"
  IO.println s!"add_zero_example is a theorem about every Nat, for example 41 + 0 = {41 + 0}"
  IO.println "Elementary theorems live in GreatMysteriesLean/Basic.lean"
  IO.println "Skeleton files with sorry live in skeletons/ and are not verified"
