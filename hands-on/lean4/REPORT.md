# Great Mysteries Lab, Lean 4 hands-on lane, report

Date: 2026-12-29 (PKT). Location: hands-on/lean4/ in the local lab
workspace. Public, $0, no posting, no spend, no signup.
AI assistance declared: this lane was drafted and run with Muse
(Meta AI), directed by Muhammad Haseem Ajaz.
Solved: 0. Claims: 0. Nothing in this lane solves or claims any
open problem. The Ramsey and OEIS files are statement skeletons
with sorry placeholders and are not verified.

## Headline result

Lean 4 was installed for real, inside this folder only, and the
elementary theorem file compiled cleanly with exit code 0 and no
output, which is Lean saying every proof checks and no goals
remain. Lake built the project and the executable ran.

## Install, exact evidence

Lean was not installed at the start: which lean, lake and elan all
came back empty. Disk before install: 37G available of 150G.

Install route used, no sudo, workspace only:

```sh
export ELAN_HOME="$PWD/.elan"
curl -sSfL -o /tmp/elan-init.sh \
  https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh
timeout 420 sh /tmp/elan-init.sh -y --no-modify-path \
  --default-toolchain leanprover/lean4:stable
export PATH="$ELAN_HOME/bin:$PATH"
timeout 420 lean --version
```

Numbers:

- elan installer step: 7.789 seconds, exit 0, .elan was 14M at
  that point because the toolchain downloads on first use.
- First lean --version downloaded the toolchain from
  releases.lean-lang.org, file lean-4.37.1-linux.tar.zst, and took
  3 minutes 37.498 seconds, exit 0. That is the slow step. It is
  a one time cost per toolchain version.
- Final .elan size on disk: 3.4G. That is large. It lives in this
  folder, is listed in .gitignore, and can be deleted to reclaim
  the space. Deleting it only means the next lean run downloads
  the toolchain again.
- .lake build folder: 6.2M. Disk after install: 36G available.
- No blocker. The install was slow and large, but it finished
  inside the 420 second timeout guard on both steps.

Exact version output, also saved in logs/versions.log:

```text
Lean (version 4.37.1, x86_64-unknown-linux-gnu, commit 6be762c4573d467cf3159beda61a8e74cc269a36, Release)
Lake version 5.0.0-src+6be762c (Lean version 4.37.1)
elan 4.5.0 (36ddaff58 2026-11-30)
```

lean-toolchain pins leanprover/lean4:v4.37.1, matching the
installed toolchain, so opening the folder does not trigger a
second download.

## Project files

- lakefile.lean: Lake package great-mysteries-lean, one library
  and one executable, zero dependencies. No Mathlib, on purpose,
  so the build needs core Lean only.
- lean-toolchain: leanprover/lean4:v4.37.1
- GreatMysteriesLean/Basic.lean: elementary theorems, verified.
- GreatMysteriesLean.lean: library root importing Basic.
- Main.lean: executable entry point.
- skeletons/RamseySkeleton.lean: R(3,3) = 6 statement skeleton,
  not verified, 3 sorry warnings.
- skeletons/OeisA352178Skeleton.lean: A352178 k-swap local
  optimality statement skeleton for k = 1 to 6, not verified,
  2 sorry warnings.
- WINDOWS_VSCODE.md: exact Windows setup steps for Haseem, VS Code,
  the leanprover.lean4 extension, elan, project creation, Mathlib,
  and seeing No goals in the Infoview.
- logs/: exact compile, build, run and warning output.
- results.json: the same numbers in machine readable form.
- .gitignore: keeps .elan/ and .lake/ out of any commit.

The skeletons folder is deliberately outside the Lake library, so
lake build never builds the sorry files as if they were proved.

## Elementary theorems, verified

GreatMysteriesLean/Basic.lean holds 10 theorems and 2 examples:

1. add_zero_example (n : Nat) : n + 0 = n, by induction.
2. zero_add_example (n : Nat) : 0 + n = n.
3. add_comm_example (a b : Nat) : a + b = b + a.
4. Example: 2 + 3 = 3 + 2, by decide.
5. add_assoc_example (a b c : Nat) : (a + b) + c = a + (b + c).
6. mul_zero_example (n : Nat) : n * 0 = 0.
7. zero_mul_example (n : Nat) : 0 * n = 0.
8. mul_one_example (n : Nat) : n * 1 = n.
9. double_eq_add_self (n : Nat) : 2 * n = n + n, by omega.
10. list_length_append_example: (xs ++ ys).length =
    xs.length + ys.length, by induction.
11. Example: ([1, 2, 3] ++ [4, 5]).length = 5, by decide.
12. list_length_reverse_example: xs.reverse.length = xs.length.

Exact verification:

```text
$ lean GreatMysteriesLean/Basic.lean
(no output at all)
exit code 0, 2.916 seconds
```

No output and exit 0 means no errors, no warnings, no sorry, and
no remaining goals in any proof. The file contains no sorry.

Axiom check, exact output in logs/axioms.log:

```text
'GreatMysteriesLean.add_zero_example' depends on axioms: [propext]
'GreatMysteriesLean.list_length_append_example' depends on axioms: [propext, Classical.choice, Quot.sound]
```

No sorryAx appears, so these proofs do not secretly rest on a
placeholder. propext, Classical.choice and Quot.sound are the
standard Lean axioms.

Lake build, exact output in logs/lake-build.log, exit 0:

```text
Build completed successfully (10 jobs).
```

Executable run, exact output in logs/exe-run.log, exit 0:

```text
Great Mysteries Lab, Lean 4 hands-on
add_zero_example is a theorem about every Nat, for example 41 + 0 = 41
Elementary theorems live in GreatMysteriesLean/Basic.lean
Skeleton files with sorry live in skeletons/ and are not verified
```

One honest detail: the first compile attempt failed with 3 errors
because rfl does not prove 0 + n = n or 0 * n = 0 in Lean 4.37.1,
and List.length_reverse takes its list argument implicitly. All
three were fixed with Nat.zero_add, Nat.zero_mul and the implicit
argument form, then the file compiled clean. The failed attempt is
not hidden: the fixes are in the file, and the final log is empty.

## Ramsey R(3,3) = 6 skeleton, not verified

skeletons/RamseySkeleton.lean defines EdgeColor with red and blue,
Coloring n as Fin n to Fin n to EdgeColor, IsSymmetric, and
HasMonoTriangle for three distinct vertices whose three edges share
one colour. It then states:

- ramsey_upper_skeleton: every symmetric colouring on 6 vertices
  has a monochromatic triangle. Proof: sorry. Unproved.
- ramsey_lower_skeleton: some symmetric colouring on 5 vertices
  has no monochromatic triangle. Proof: sorry. Unproved.
- Ramsey33Equals6: the combined proposition.
- ramsey33_equals_6_skeleton: that proposition. Proof: sorry.
  Unproved. Do not cite this as a Lean proof of R(3,3) = 6.

The file was run through Lean only to check the statements parse
and typecheck. Exact output, exit 0, logs/ramsey-skeleton.log:

```text
skeletons/RamseySkeleton.lean:40:8: warning: declaration uses `sorry`
skeletons/RamseySkeleton.lean:48:8: warning: declaration uses `sorry`
skeletons/RamseySkeleton.lean:59:8: warning: declaration uses `sorry`
```

Exit 0 with sorry warnings means the statements are well formed.
It does not mean the theorems are proved. They are not.

## OEIS A352178 skeleton, not verified

skeletons/OeisA352178Skeleton.lean defines IsPowerOfTwo for
integers, a noncomputable score counting pairs x before y with
x + y a power of two, odd22 as the list of odds from -17 to 25,
IsKSwap, and LocallyOptimalAt. It then states:

- odd22_score_skeleton: score odd22 = 44. Proof: sorry. Unproved
  in Lean. The lab verified 44 by Python recount in earlier
  rounds, and a fresh Python recount in this lane also gave
  22 elements and score 44, but that is not a Lean proof.
- odd22_locally_optimal_k1_to_6_skeleton: for every k with
  1 <= k <= 6, odd22 is locally optimal at swap size k. Proof:
  sorry. Unproved in Lean. This restates what the lab Python and
  C rounds checked computationally for k = 1 to 6. It does not
  prove a(22) = 44, since a better set could differ in 7 or more
  elements, and no such claim is made anywhere in this lane.

Exact Lean output, exit 0, logs/oeis-skeleton.log:

```text
skeletons/OeisA352178Skeleton.lean:58:8: warning: declaration uses `sorry`
skeletons/OeisA352178Skeleton.lean:66:8: warning: declaration uses `sorry`
```

Again, well formed statements only. Not proved, not verified.

## Windows steps for Haseem

Full exact steps are in WINDOWS_VSCODE.md. Short version: install
VS Code, install the Lean 4 extension by leanprover
(leanprover.lean4), run the command Lean 4: Setup: Install Elan
from the Command Palette, reopen VS Code, open this folder, run
lake build, open GreatMysteriesLean/Basic.lean, toggle the
Infoview, and put the cursor at the end of a proof to see
No goals. Mathlib is optional: lake new my-mathlib-project math,
then lake exe cache get, a roughly 1 to 2 GB prebuilt download.

## Next finishable steps

1. Prove the Ramsey lower bound for real: give the 5-cycle
   colouring explicitly and close the finite check by decide.
2. Make the A352178 score computable with a real power-of-two
   test, then prove score odd22 = 44 by decide. That removes
   one sorry honestly.
3. Only after those, look at the Ramsey upper bound proof by
   pigeonhole, and at k = 1 local optimality in Lean.

Solved: 0. Claims: 0. Money spent: $0. Posts made: 0.
Signups: 0. AI assistance declared above and in every file.
