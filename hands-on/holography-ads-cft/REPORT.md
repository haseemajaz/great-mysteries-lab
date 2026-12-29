# Holography, AdS/CFT and the Page curve: hands-on lane

Great Mysteries Lab. Public workings, local only, $0.
AI declared. Solved 0. Claims 0. No posting, signup or spend.
No claim that the black hole information paradox is solved.

## Headline numbers, toy computation

Model stated in full in analysis.py. Normalised time x = t/tau in [0,1].
Initial entropy S0 = ln(4096) = 8.317766 nats, chosen to match the total
dimension of the mind-bending Haar demo. Mass loss M(t) = M0(1-x)^(1/3)
gives the falling island branch S_island(x) = S0(1-x)^(2/3), leading
order area term only. The rising naive Hawking branch is
S_Hawking(x) = alpha(S0 - S_island(x)), where alpha is radiation entropy
carried per unit black hole entropy lost. S(x) = min of the two branches.

| alpha | Page time x | Peak S, nats | Peak/S0 | dS/dx left | dS/dx right | Naive final |
|---|---:|---:|---:|---:|---:|---:|
| 4/3 primary | 0.568041 | 4.753009 | 0.571429 = 4/7 | +9.780774 | -7.335580 | 11.090355 |
| 1 sensitivity | 0.646447 | 4.158883 | 0.500000 | +7.842065 | -7.842065 | 8.317766 |

Endpoints S(0) = S(1) = 0 exactly in both cases. Exact checks, all pass:
analytic Page time matches 200-step bisection to under 1e-12; branch gap
at the Page time is 0 to under 1e-12, so the curve is continuous there;
left and right limits at epsilon 1e-7 differ by under 1e-5; the min
switches branch exactly at the Page time on a 10,001 point grid; the
curve rises monotonically before and falls monotonically after; the
derivative changes sign, positive Hawking slope to negative island slope,
so the peak is a sharp kink, not a smooth maximum. Full curve in
curve.csv, 101 rows at x steps of 0.01, both alphas.

Reading: alpha = 4/3, the idealised blackbody entropy flux factor, moves
the Page time earlier, 0.568 of the lifetime instead of 0.646, and raises
the peak to 4/7 of S0 instead of 1/2, because each unit of black hole
entropy lost carries more than one unit of radiation entropy. The naive
Hawking branch alone would end at 11.090 nats, above S0 itself. That
overshoot is the paradox in miniature: a pure initial state cannot end as
radiation with fine-grained entropy above what the vanished hole could
purify, which at the end is zero.

## Comparison with the Haar Page demo

mind-bending/page_curve_demo.py: Haar random pure states, total dimension
4096, 40 trials per split. Entropy rises 0 to a mean peak of 3.658848
nats at the equal split 64 by 64, then falls to 0. Page 1993 formula peak
3.659025. Leading order island min at that split is ln(64) = 4.158883.

Three qualitative differences matter. First, scale match by construction:
the alpha = 1 toy peak is exactly ln(64) = 4.158883, the Haar island-min
value, while the actual Haar mean sits 0.500035 nats below it. That half
nat is the finite-dimension Page correction, and the three-pillars
black-hole lane showed the deficit approaching 0.5 from below as the
split grows: 0.463899 at d = 4, 0.499858 at d = 64, 0.499999 at d = 1024.
The min-of-two-branches toy has no such correction. Second, shape: the
Haar curve is smooth and rounded near the peak, the toy has a kink with
a derivative jump from +9.781 to -7.336 per tau at alpha = 4/3. Real
semiclassical calculations smooth the kink by order-one amounts, the toy
does not. Third, status: the Haar demo assumes unitary evaporation and
shows the entropy must turn over. The toy assumes both branches and the
min rule. Neither derives the turnover from gravity. That derivation is
what the 2019 papers below supplied, in controlled models.

## AdS/CFT in brief

Proposed by Maldacena in late 1997, submitted 27 November 1997 as
hep-th/9711200, with the dictionary made precise by Gubser, Klebanov and
Polyakov and by Witten in 1998. Claim: quantum gravity in (d+1)
dimensional anti-de Sitter space is exactly equivalent to a conformal
field theory in d dimensions on its boundary. Canonical example: type IIB
string theory on AdS5 x S5 dual to N = 4 supersymmetric Yang-Mills with
gauge group SU(N). Bulk fields map to boundary operators, the bulk
partition function equals the CFT generating functional, a bulk black
hole is a thermal state of the boundary theory. Ryu and Takayanagi, 2006:
boundary entanglement entropy of a region equals the area of a minimal
bulk surface over 4G. Status: a conjecture with extensive quantitative
tests passed and no general proof. Its force for the information problem
is that the boundary theory is ordinary unitary quantum mechanics, so if
the duality holds, bulk evaporation in AdS cannot lose information. The
open part was showing how the bulk gravitational calculation itself
produces the Page curve, instead of the Hawking saddle alone.

## Islands and replica wormholes, 2019

Two papers in May 2019. Penington, arXiv:1905.08255, 20 May 2019:
evaporating AdS black hole with absorbing boundary conditions, the quantum
Ryu-Takayanagi surface jumps at the Page time to a surface slightly inside
the horizon, so part of the interior, the island, is encoded in the early
radiation, with no firewall. Almheiri, Engelhardt, Marolf and Maxfield,
arXiv:1905.08762, 21 May 2019, JHEP 12 (2019) 063: explicit Page curve in
Jackiw-Teitelboim gravity, 2D dilaton gravity, coupled to a CFT bath.
Almheiri, Mahajan, Maldacena and Zhao, arXiv:1908.10996, 29 August 2019,
stated the island rule: S(radiation) = min over islands of
Area(boundary of island)/4G + S_fields(radiation union island), extremised
then minimised. Replica wormholes supplied a path integral derivation:
Almheiri, Hartman, Maldacena, Shaghoulian and Tajdini, arXiv:1911.12333,
and Penington, Shenker, Stanford and Yang, arXiv:1911.11977, both November
2019. Computing Tr(rho_R^n) in gravity, new saddle points connect the
replica copies; the n to 1 limit gives the island rule. Hawking's rising
entropy is the saddle without wormholes. The falling branch is not added
by hand in those calculations; it dominates after the Page time.

Our toy S(x) = min(Hawking rising, island falling) is the cartoon of that
saddle competition, with the island bulk field term dropped and the
branches imposed. It reproduces the shape and the switch, nothing more.

## Hurdles, stated plainly

1. De Sitter translation. AdS has negative cosmological constant and a
timelike boundary where the dual theory lives. Our universe has positive
Lambda, accelerating expansion, spacelike future infinity and an observer
dependent cosmological horizon. There is no established nonperturbative
de Sitter dual comparable to AdS/CFT. The 2019 results are controlled in
2D JT gravity and AdS setups with a bath. Carrying them unchanged to an
astrophysical black hole in de Sitter space is an extrapolation, widely
believed, not a derivation.

2. Decoding mechanism. The island rule gives the entropy and says the
interior is encoded in the radiation after the Page time. It does not
give a practical decoder. Hayden and Preskill, 2007: a diary thrown into
an old black hole is recoverable from early radiation plus a few new
quanta after about a scrambling time, if the hole scrambles fast and
evaporation is unitary. Harlow and Hayden argued the required decoding
computation is exponential in the black hole entropy for generic
dynamics, longer than the evaporation time. Entropy bookkeeping is
settled in the models; an efficient recovery algorithm is not.

3. Firewall and complementarity. AMPS, Almheiri, Marolf, Polchinski and
Sully, 2012: unitarity with a Page curve, low energy effective field
theory near the horizon, and no drama for an infalling observer cannot
all hold in a naive tensor factor picture, because a late Hawking mode
cannot be fully entangled with both the early radiation and an interior
partner. Black hole complementarity, Susskind, Thorlacius and Uglum,
1993, answers that interior and exterior descriptions are complementary,
not two copies one observer can compare. Islands support the encoding
picture behind complementarity. Whether the horizon stays smooth for a
real infaller, and in exactly what sense the interior is reconstructed,
remains debated. The entropy curve alone does not settle it.

## Closing options unpacked, as asked

Cosmological constant, three-pillars/cosmological-constant/REPORT.md.
Observed vacuum density is about (2.24 meV)^4 from Planck 2018 parameters,
rounded reference (2.3 meV)^4 in that lane. Naive zero point estimates
overshoot by 122.900 dex at the Planck mass cutoff, 120.099 dex at the
reduced Planck mass, 58.553 dex at 1 TeV, 43.757 dex at the QCD scale and
33.387 dex at the electron mass alone, 31.188 dex with the one-boson
prefactor 1/(16 pi^2). So the tuning problem does not need Planck scale
extrapolation: known thresholds already force cancellation to about 1
part in 10^33. No accepted mechanism derives the meV scale without a
comparably tuned input. DESI dynamical dark energy evidence was recorded
in that report at 3.2 sigma for the strongest recalibrated combination,
provisional, and even if confirmed it would restate, not remove, the
magnitude problem. Link to this lane: positive Lambda is exactly why
AdS/CFT does not directly describe our universe, hurdle 1 above.

Measurement and Wigner friend, three-pillars/measurement-wigner. That
folder holds analysis.py only at the time of this lane, no REPORT.md or
results.json yet, so this summary is from the code and its docstring, not
a rerun. It extends the mind-bending Wigner demo: Frauchiger-Renner ok-ok
probability exactly 1/12, Brukner CHSH form S = 2.828 with fixed-settings
coherence threshold g above sqrt(2) minus 1 = 0.414214. Extensions: exact
rational checks, a second pure Python implementation, and the genuine
local friendliness facet 1 of Bong et al, Nature Physics 16, 1199, 2020.
The local friendliness bound 0 is verified exactly by enumerating 96
extreme points in rationals. Published quantum maximum 1.345, Schmidt
coefficients about 0.776 and 0.631, white noise tolerance 18.3 percent,
equivalently visibility above 6/7.345 = 0.8169 at that maximum. Noise,
dephasing and record-size scans map where the violation survives. Verdict
in the code: reproduction and threshold map only, no measurement problem
solved, no claim about photons or people as observers. Link to this lane:
both ask whose description of a quantum system is complete, boundary
versus bulk here, friend versus Wigner there, and both answers so far are
consistency results in models, not final settlements.

## Files

- analysis.py, exact toy computation and checks, rerunnable
- results.json, parameters, both alpha cases, checks, Haar comparison
- curve.csv, 101 row curve table, both alphas
- REPORT.md, this file

## Sources, live search 29 Dec 2026

- AdS/CFT proposal date, canonical example, Ryu-Takayanagi:
  https://www.edgepedia.org/ads-cft-correspondence
- AdS/CFT overview and status as conjecture:
  https://en.wikipedia.org/wiki/Maldacena_conjecture
- Islands 2019 papers, dates and arXiv numbers:
  https://math.observer/breakthroughs/page-curve-islands-2019/
- Island formula history, QES 2014, replica wormholes November 2019:
  https://physics.romainsimon.com/island-formula
- Page curve definition and min formula:
  https://adscft.org/black-hole-information/foundations/page-curve-and-fine-grained-entropy/
- De Sitter holography difficulty:
  https://adscft.org/advanced/beyond-the-canonical-duality/flat-space-de-sitter-and-open-problems/
- Complementarity, AMPS firewall, Hayden-Preskill:
  https://adscft.org/black-hole-information/foundations/complementarity-amps-and-firewalls/
- Harlow-Hayden decoding complexity:
  https://ar5iv.labs.arxiv.org/html/1301.4504

Local sources read: mind-bending/page_curve_demo.py and REPORT.md,
three-pillars/black-hole-information/analysis.py and results.json,
three-pillars/cosmological-constant/REPORT.md and results.json,
three-pillars/measurement-wigner/analysis.py.
