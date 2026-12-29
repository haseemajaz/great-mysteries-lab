/-
Great Mysteries Lab, Lean 4 hands-on lane, Lake build file.
No dependencies on purpose: the elementary file needs only core Lean.
Mathlib is an optional later step, see WINDOWS_VSCODE.md.
AI assistance declared: drafted with Muse (Meta AI), 2026-12-29.
Solved 0, claims 0.
-/
import Lake
open Lake DSL

package «great-mysteries-lean» where
  version := v!"0.1.0"

lean_lib GreatMysteriesLean where
  -- Library root is GreatMysteriesLean.lean, which imports Basic.
  -- The skeletons/ folder is deliberately outside the library, so
  -- lake build never builds the sorry files as if they were proved.

@[default_target]
lean_exe «great-mysteries-lean» where
  root := `Main
