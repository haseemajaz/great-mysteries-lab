# Wigner friend, Frauchiger-Renner and local friendliness scan

Accounting: solved 0, claims 0, spent $0, earned $0, nothing posted.
AI help declared. Public workings only. IDEAS.md item 4, lane 15.
Theorems are known: Frauchiger and Renner 2018, Brukner 2018,
Bong et al, Nature Physics 16, 1199 to 1205 (2020). No novelty
claimed. Dent attempted: exact probabilities plus a noise,
decoherence and record-size threshold map in one stated model class.

## Frauchiger-Renner, exact

Coin sqrt(1/3)|h> + sqrt(2/3)|t>. Friend Fbar prepares spin down on
h, (|down>+|up>)/sqrt(2) on t. Friend F measures spin in z. Unitary
lab state |Psi> = (|H,D> + |T,D> + |T,U>)/sqrt(3), no |H,U> term.
Superobservers measure |ok_bar> = (|H>-|T>)/sqrt(2) and
|ok> = (|D>-|U>)/sqrt(2), plus combinations called fail.

Exact ideal probabilities, verified in code against fractions:
p(ok_bar, ok) = 1/12, p(ok_bar, fail) = 1/12,
p(fail_bar, ok) = 1/12, p(fail_bar, fail) = 3/4. Sum 1.
Marginal p(ok_bar) = 1/6, p(ok given ok_bar) = 1/2.

Dephasing model rho(g) = g|Psi><Psi| + (1-g) diagonal mixture of the
three lab terms, g the surviving lab coherence. Exact result:
p(ok, ok) = 1/4 - g/6, p(fail, fail) = 1/4 + g/2. So decoherence
raises ok-ok from 1/12 toward 1/4. Ok-ok alone does not witness
coherence; the certainty chain, not the single number, carries the
paradox. That sign is easy to get backwards and is checked here.

## Local friendliness style inequality, scan

Two labs, record states |0>, |1> per side, state
(|00>+|11>)/sqrt(2). Alice A1 = Z, ask the friend and read the
record. A2 = X, interference on the whole lab. Bob B1, B2 in the
x-z plane. Inequality in Brukner observer-independent-facts CHSH
form, the form tested by Proietti et al 2019:

S = E(A1,B1) + E(A1,B2) + E(A2,B1) - E(A2,B2) <= 2

under absolute friend outcomes, locality and free choice of
settings. Stated plainly: this is not a genuine Bong et al local
friendliness facet. Genuine LF assumptions are weaker and the LF
polytope strictly contains the Bell polytope, so a genuine facet
is harder to violate. Reproducing one is the next criterion below.

Noise model: rho(v, g) = v times dephased lab state with
off-diagonal |00><11| scaled by g, plus (1-v) I/4 white noise.
Record size: g = eta^n, eta coherence retained per record copy,
n copies that must stay coherent and be superobserver-controlled.
Toy model, stated as such. Marginals zero, no signalling, density
matrix positive semidefinite and trace 1 on the test grid.

Exact results, numeric scan matches formulas to 1e-12:
- Ideal S = 2 sqrt(2) = 2.828427, bound 2. Violated.
- Fixed 45 degree Bob settings: S = v sqrt(2) (1+g).
  Threshold at v = 1: g > sqrt(2)-1 = 0.414214.
- Bob settings optimised at each g, A1 and A2 kept:
  S_max = 2 v sqrt(1+g^2). At v = 1 any g > 0 violates, margin
  2(sqrt(1+g^2)-1), about g^2 for small g.
- White noise at g = 1: v > 1/sqrt(2), so at most 29.2893 percent
  white noise. Combined threshold v_min = 1/sqrt(1+g^2) optimised.

Record size, fixed settings, largest n still violating:
eta 0.9 gives n below 8.4, eta 0.95 below 17.2, eta 0.99 below
87.7, eta 0.999 below 880.9, eta 0.9999 below 8813.3.

The mind-bending part, quantified: with optimised settings the
violation never quite dies at finite record size, but the margin
shrinks like eta^(2n), so the run count for 5 sigma, conservative
bound sigma_S at most 4/sqrt(N), grows like eta^(-4n), exponential
in record size. Examples at n = 100: eta 0.99 margin 0.1298,
about 23,753 runs; eta 0.95 margin 3.505e-05, about 3.26e11 runs;
eta 0.9 margin 7.06e-10, about 8.04e20 runs. In principle any
finite friend can violate; in practice the record size prices the
test out exponentially. Full tables in results.json.

## Falsifier and verdict

Falsifier: inequality never violated in this model class. Not
triggered, ideal S = 2.828 > 2. Past the thresholds above the
violation is lost, which is the quantitative content, not a
refutation of the theorems. Verdict: reproduction plus exact
threshold map. No paradox solved, no claim about photons or people
as observers, solved 0, claims 0, $0.

## Next criterion

Reproduce one genuine Bong et al LF facet from its published
coefficients, with linear programming vertex enumeration of the LF
polytope, then repeat the eta^n record-size scan on that facet.
Pre-fixed pass: facet bound and quantum maximum match published
values to 1e-6 before any threshold is quoted. Failure published
either way.

## Files

- wigner_friend.py, exact circuit, density matrix scan, thresholds
  by bisection checked against closed forms
- results.json, all probabilities, scans and checks
- REPORT.md, this file
