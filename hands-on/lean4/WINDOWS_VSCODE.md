# Lean 4 on Windows with VS Code, exact steps for Haseem

AI assistance declared: drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-29. Solved 0, claims 0. Public, $0.
No signup is needed for any step below. VS Code, the Lean 4
extension, elan and Lean are all free downloads.

## 1. Install VS Code

1. Go to https://code.visualstudio.com/download and download the
   Windows x64 User Installer.
2. Run it. On the extra tasks screen, tick "Add to PATH" if offered.
3. Open VS Code once so it finishes first-run setup.

## 2. Install the Lean 4 extension

1. In VS Code, press Ctrl+Shift+X to open Extensions.
2. Search for: Lean 4
3. Install the extension named "Lean 4" published by leanprover
   (extension id: leanprover.lean4). Do not install lookalike
   extensions with similar names.
4. If VS Code asks to reload, reload.

## 3. Install elan, the Lean toolchain manager

Option A, through the extension, recommended:

1. Press Ctrl+Shift+P, type: Lean 4: Setup: Install Elan
2. Press Enter and follow the prompts. It downloads elan and a
   Lean toolchain into C:\Users\<your-user>\.elan and adds
   C:\Users\<your-user>\.elan\bin to your PATH.
3. Close and reopen VS Code so the new PATH is picked up.

Option B, manual download:

1. Go to https://github.com/leanprover/elan/releases and download
   the Windows x86_64 zip for the latest release.
2. Unzip it, then run elan-init.exe from the unzipped folder.
3. Accept the default toolchain. Close and reopen VS Code and any
   terminal, so PATH refreshes.

Check it worked. In VS Code press Ctrl+` to open a terminal, then run:

```powershell
elan --version
lean --version
lake --version
```

Each command should print a version. The first lean command may
download the toolchain, which can take a few minutes on a slow
connection. That download is one time per toolchain version.

## 4. Create a fresh project, or open this one

To open this lab project, copy the whole lean4 folder to your PC,
then in VS Code use File, Open Folder, and pick the lean4 folder.
Then in the VS Code terminal run:

```powershell
lake build
lake exe great-mysteries-lean
```

To create a brand new project instead:

```powershell
cd $HOME\Documents
lake new my-lean-project
cd my-lean-project
code .
lake build
```

For a project with Mathlib included from the start:

```powershell
lake new my-mathlib-project math
cd my-mathlib-project
code .
lake exe cache get
lake build
```

The math template adds Mathlib as a dependency. The
"lake exe cache get" step downloads prebuilt Mathlib files, which
is a large download, roughly 1 to 2 GB, but it saves hours of
compiling Mathlib yourself. This lab project deliberately has no
Mathlib dependency, so it builds with core Lean only.

To add Mathlib to an existing project later, add this line to
lakefile.lean, then run lake update, lake exe cache get, lake build:

```lean
require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git"
```

Then a file can start with: import Mathlib

## 5. See "No goals" in the Infoview

1. Open GreatMysteriesLean\Basic.lean in VS Code.
2. Click inside the proof of add_zero_example, for example on the
   word induction.
3. Press Ctrl+Shift+P, type: Lean 4: Toggle Infoview
4. The Infoview panel shows the current goal. Move the cursor line
   by line through the proof and watch the goal change.
5. Put the cursor at the very end of the proof, after the last
   line. The Infoview should say: No goals
   That means the proof is complete and Lean accepts it.
6. A yellow squiggle or a "declaration uses sorry" warning means
   the proof is not complete. The two files in skeletons\ show
   exactly that warning on purpose. They are statement skeletons,
   not proved theorems.

Useful checks from the terminal, inside the project folder:

```powershell
lean GreatMysteriesLean\Basic.lean
echo $LASTEXITCODE
```

Exit code 0 with no output means the elementary file compiled
cleanly. For the skeleton files:

```powershell
lean skeletons\RamseySkeleton.lean
lean skeletons\OeisA352178Skeleton.lean
```

These print "declaration uses sorry" warnings. That is expected.
A sorry is a placeholder, never a proof.

## 6. First things to try yourself

1. Change add_zero_example to prove n + 1 = Nat.succ n, then undo.
2. Add theorem mul_comm_example (a b : Nat) : a * b = b * a and
   close it with exact Nat.mul_comm a b, or try omega and see
   where omega stops working. Multiplication of two variables is
   nonlinear, so omega cannot do that one.
3. In RamseySkeleton.lean, try to prove the lower bound by giving
   the 5-cycle colouring explicitly and using decide on the finite
   cases. That is a real, finishable first formalisation task.
4. In OeisA352178Skeleton.lean, replace the noncomputable score
   with a computable power-of-two check, then prove
   score odd22 = 44 by decide. That closes one sorry for real.
