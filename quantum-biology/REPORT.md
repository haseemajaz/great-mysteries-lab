# Quantum biology, first attack: radical-pair singlet yield toy model

Accounting: solved 0, claims 0, spent $0, earned $0. Nothing posted
by this lane. Local simulation only.

Author and director: Muhammad Haseem Ajaz. AI assistance declared:
Muse (Meta AI), used for code, computation and drafting. Haseem
chooses the problems and approves every claim.

Scope limit, stated first: this is a toy model. It makes no claim
about any organism, protein, cryptochrome, or biological compass,
and no parameter here is measured from a biological system.

## Model

Two electron spins S1, S2 and one nuclear spin I = 1/2 coupled only
to S1. Hamiltonian (hbar = 1, all rates in units of A_par):

H = omega_B n.(S1 + S2) + S1 . A . I, with A = diag(A_perp, A_perp,
A_par), field direction n at angle theta from the molecular z axis.
Initial state: electron singlet, nucleus maximally mixed.
Recombination in Haberkorn form with k_S = k_T = k, so decay is
-k rho and Phi_S + Phi_T = 1 exactly. Singlet yield
Phi_S = k integral Tr(P_S rho(t)) dt is computed exactly from the
Liouvillian resolvent, Phi_S = k Tr(P_S (-L)^-1 rho0), with no time
stepping. Toy parameters: A_par = 1, A_perp = 0.2, k = 0.1.
B/A_par = 0.05 is called Earth-like only as a ratio: it would match
a 0.05 mT field if A_par corresponded to a 1 mT hyperfine scale.
That correspondence is illustrative, not measured.

## Exact checks against analytic limits

All asserted in code; all passed.

| check | analytic result | max error |
|---|---|---:|
| No hyperfine, A = 0, any B and theta | Phi_S = 1 (singlet is a Zeeman eigenstate) | 6.7e-16 |
| Zero field, B = 0 | Phi_S independent of theta; value 0.421463 | spread 0.0 |
| Zero field, isotropic A_perp = A_par = A | Phi_S = 5/8 + (3/8) k^2/(k^2 + A^2), six k values | 4.4e-16 |
| Isotropic A, any B | Phi_S independent of theta (rotational symmetry) | 4.4e-16 |
| Strong field, B = 10, 50, 100 | Phi_S -> (1/2)[1 + k^2/(k^2 + \|a\|^2/4)], \|a\|^2 = A_perp^2 sin^2 theta + A_par^2 cos^2 theta | 1.1e-3, 4.5e-5, 1.1e-5 |
| Slow recombination, k -> 0 | Phi_S -> Tr(P_S rho_bar), rho0 dephased in energy eigenbasis, independent code path; limit 0.382353 at B = 0.05, theta = 0 | 5.0e-6 at k = 1e-3, 5.0e-8 at k = 1e-4 |
| Maximally mixed electrons | Phi_S = 1/4, any B and theta | 8.3e-17 |
| Sum rule, symmetry, bounds | Phi_S + Phi_T = 1; Phi_S(theta) = Phi_S(180 - theta); grid within [0.3794, 0.7650] | 4.4e-16, 2.2e-16 |

The isotropic checks carry the main structural lesson: with
isotropic hyperfine coupling there is exactly zero angle signal at
any field strength. Anisotropy is necessary for a compass-like
angle dependence in this toy, before any biology enters.

## Results: yield versus field strength and angle

Phi_S at theta = 0, 15, 30, 45, 60, 75, 90 degrees:

| B/A_par | theta 0 | 15 | 30 | 45 | 60 | 75 | 90 | contrast 0 minus 90 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.4215 | 0.4215 | 0.4215 | 0.4215 | 0.4215 | 0.4215 | 0.4215 | 0.0000 |
| 0.01 | 0.4217 | 0.4216 | 0.4213 | 0.4210 | 0.4207 | 0.4205 | 0.4204 | +0.0013 |
| 0.05 | 0.4263 | 0.4244 | 0.4194 | 0.4128 | 0.4067 | 0.4025 | 0.4011 | +0.0252 |
| 0.1 | 0.4383 | 0.4324 | 0.4177 | 0.4011 | 0.3883 | 0.3814 | 0.3794 | +0.0589 |
| 0.25 | 0.4782 | 0.4559 | 0.4228 | 0.4037 | 0.3932 | 0.3893 | 0.3888 | +0.0895 |
| 0.5 | 0.5107 | 0.4432 | 0.4220 | 0.4438 | 0.5266 | 0.5140 | 0.4843 | +0.0263 |
| 1 | 0.5144 | 0.5091 | 0.5015 | 0.5054 | 0.5440 | 0.6687 | 0.7023 | -0.1879 |
| 2 | 0.5180 | 0.5182 | 0.5202 | 0.5287 | 0.5573 | 0.6513 | 0.7650 | -0.2471 |
| 10 | 0.5192 | 0.5204 | 0.5248 | 0.5354 | 0.5623 | 0.6392 | 0.7511 | -0.2319 |

Reading: at the Earth-like ratio the toy gives a smooth, monotone
angle dependence with contrast +0.0252 (2.5 percentage points).
The contrast grows to +0.0895 at B/A_par = 0.25, then the shape
turns non-monotone and the contrast changes sign by B/A_par = 1,
approaching the strong-field analytic limit (0.5192 at theta = 0,
0.7500 at theta = 90). So even inside the toy, the sign and shape
of the angle signal are regime-dependent, not a universal compass
signature. Full grid including B = 0.025 and 5 is in results.json.

Sensitivity at B/A_par = 0.05, contrast versus lifetime and
anisotropy: k = 0.01 gives +0.1247, k = 0.03 gives +0.0960,
k = 0.1 gives +0.0252, k = 0.3 gives +0.0016, k = 1 gives
-0.0001. A_perp = 0 gives +0.0491, 0.2 gives +0.0252, 0.5 gives
+0.0206, 0.8 gives +0.0026, 1.0 (isotropic) gives exactly 0.
The signal needs a long-lived pair (k well below A_par) and strong
anisotropy; short lifetime kills it faster than weak anisotropy.

## Classical and no-coherence control comparison

Control: identical Hamiltonian, k and initial state, plus Lindblad
dephasing in the singlet/triplet basis at rate gamma, which removes
S-T coherence and nothing else. This is a control for the role of
coherence in the toy, not a classical model of any organism. It
also shifts the mean yield toward 1 (Zeno suppression of mixing),
so contrast is the comparison, not mean yield.

| gamma/A_par | contrast at B = 0.05 | contrast at B = 1 | yield theta 0, B = 0.05 |
|---:|---:|---:|---:|
| 0 (quantum toy) | +0.0252 | -0.1879 | 0.4263 |
| 0.1 | +0.0111 | -0.1477 | 0.4517 |
| 1 | +0.0029 | -0.0082 | 0.6160 |
| 10 | +0.00004 | +0.0038 | 0.8929 |
| 100 | +0.00000007 | +0.00002 | 0.9868 |

Dephasing at gamma = A_par already suppresses the Earth-like
contrast about 9-fold; gamma = 10 A_par erases it. The statistical
baseline also sits in the checks: a maximally mixed pair gives
Phi_S = 1/4 with zero contrast. Within the toy, coherence,
anisotropy and long lifetime are each necessary for the angle
signal; removing any one removes the signal.

## Falsifier

The toy-level statement "anisotropic hyperfine coupling plus S-T
coherence produces an angle-dependent singlet yield at
B/A_par = 0.05" would be falsified by any of: the isotropic
control showing nonzero contrast, the dephased control retaining
the contrast, or failure of the analytic limits. None occurred.
Any future biological extension is falsified, or at minimum
unsupported, if independently measured parameters for a named
system place it at k/A_par of order 0.3 or above, near-isotropic
hyperfine coupling, or dephasing gamma of order A_par or above,
because the toy then predicts contrast below about 0.003, and no
parameter may be tuned after seeing yield data to rescue it.

## Next criterion

Fixed here before any extension: add a second nuclear spin,
nuclear Zeeman term, unequal k_S and k_T, and spin relaxation,
using parameter ranges taken from one named published system with
citation, no tuning. The lane continues only if the predicted
contrast at B/A_par = 0.05 stays above 0.01 with stable sign across
the whole published parameter range; if it falls below 0.01 or the
sign flips inside that range, the lane stops at this toy result
and reports the stop. A preregistered sign and shape prediction
must precede any comparison with measured yields.

Files: radical_pair.py, results.json. Reproduce with
python3 radical_pair.py; assertions must all pass.
