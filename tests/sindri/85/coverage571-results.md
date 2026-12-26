# 571–572, 574–575 — guarded codeword ambiguity and known-pilot feasibility

**Decision (December 26, 2026):** A structural information deficit, not
just the choice of inverse likelihood, explains the unresolved
two-frame-omission condition in the exact 6400S guarded operator.
Gaussian partial-observability marginal evidence is useful in exact
rank-loss full/one-omission controls, but fails all two-omission controls.
Finite-alphabet exact trellis inference does not close that gap.
A native-code nullspace witness proves the missing information.
Exact known adjacent pilot subtraction is a synthetic positive control
only; a fixed phase mismatch and wrong pilot sign demonstrate its
integrity hazard. No native acceptance, decoder/guard change, or
breakthrough issue. All six #85 residuals remain open.

## 571 and 572: disjoint native-codeword fixtures

Each test uses three new seeds (5710001–3 and 5720001–3), native
variant-0 6400S rate-3/4 tail-biting TX mapper/interleaver/FEC, 6,912
random information bits, nine frames of 256 symbols, 499 guarded raw
samples per frame. Three 13-tap exact FIR families with fresh tap
phase/amplitude draws (well, near-null, exact rank-loss; ranks
252, 251, 250). Each word is paired across geometry and 0/1/2 whole
last-frame omissions, hence 27 conditions but only three independent
payload draws per experiment. No acquired waveform or new native
receiver decode. Fixed complex thermal variance .0004 for paired noisy
arms; noiseless arms use the same nominal variance floor. No data
dependent operator fit, no A/B codeword input.

571 computes the Gaussian nuisance marginal with energy from native
constellation mean square, `C = E(I-P) + V diag(E*n/(n+E*s^2)) V^H`
with thermal variance n, and extrinsic mean and variance using
gain `1-C_ii/E`. Zero evidence becomes explicit erasure; no
unobservable direction is claimed known. Direct conditional covariance
cross-check on a dependent/zero-column complex operator and zero-H
control passed. 572 independently tests finite-alphabet per-point
profile (max-sum) and log-sum-exp posterior marginal with uniform
symbol prior, exact short-memory chain (two prior positions). All
row factors accounted once; no candidate path pruning. Exhaustive
four-symbol small-chain and zero-H controls passed. Native FEC consumes
clipped max-log bit metrics for both numerical arms, not exact
bit-posterior log-sums and not a joint coded trellis.

| Experiment/condition | Ideal | Ridge | Hard LS | Gaussian marginal | Finite max-sum | Finite point log-sum |
|---|---:|---:|---:|---:|---:|---:|
| 571 noiseless | 27/27 | 6/27 | 12/27 | 18/27 | — | — |
| 571 noisy | 27/27 | 6/27 | 12/27 | 18/27 | — | — |
| 572 noiseless | 27/27 | 7/27 | 12/27 | 18/27 | 18/27 | 18/27 |
| 572 noisy | 27/27 | 7/27 | 12/27 | 18/27 | 18/27 | 18/27 |

In both tests, each partial-observability marginal recovers all six
rank-loss full/one-omission words (hard LS 0/6; ridge 0/6). In 571,
+6 exact / 0 losses versus LS and +12 / 0 versus ridge in each noise
arm. In 572, +6 / 0 versus LS, +11 / 0 versus ridge; finite-alphabet
both arms give identical exact counts and total hard-bit errors to
noiseless marginal (3,961) and no gain/loss versus marginal in either
noise arm. No two-omission word is exact in any inverse, even in well
geometry; all nine ideal-symbol two-omission controls exact each time.
Strict predeclared model-matched positive-control gate fails. Do not
interpret marginal gains as delivered payload, or generalize to the
real #85 geometry. No individual recovered/presented payload data
included in Git.

## 574: independent exact information-rank diagnostic

Compute native encoder impulse basis for all 6,912 input positions;
compare **every** coded-bit equation against separately derived
tail-biting polynomial taps, puncture and modulo-9,216 interleaver
(increment 1,393). Verified all rows, native random-word reconstruction,
small exhaustive nullspace control and native re-encoding of nonzero
null witnesses. No new signal panel. A visible symbol supplies four
coded-bit constraints (known XOR scrambler, one-to-one QAM mapping).
For each support, GF(2) rank measures uniqueness of an arbitrary
information word given even *perfect* visible-symbol values.

| Geometry | No omissions: rank | One omission: rank | Two omissions: visible bits | Two omissions: rank | Nullity |
|---|---:|---:|---:|---:|---:|
| Ideal | 6912 | 6912 | 7168 | 6912 | 0 |
| Well | 6912 | 6912 | 7056 | 6902 | 10 |
| Near-null | 6912 | 6912 | 7028 | 6897 | 15 |
| Rank-loss | 6912 | 6912 | 7028 | 6897 | 15 |

For all four fixed two-omission positions (last two, first two, middle
adjacent pair, first/last), ranks are identical within each geometry.
The nullity implies at least 2^10 or 2^15 indistinguishable arbitrary
information words given visible bits. Native encodings of a fresh word
and its nonzero null mate agree on **every** visible coded bit; the
last-two witness differs by 14 information bits and 10 coded bits
(all in invisible positions). Because the omitted frames and edge
columns contribute no guarded observations, this is genuine noiseless
ambiguity of this particular measurement fixture, not an estimate
from decoder failures. Exact-rank-loss has additional coupled-symbol
ambiguity not quantified by this visible-column rank; do NOT assert
rank 6912 of the full waveform when the visible-bit upper bound is
full. No assumption about actual EOM/zero-fill side constraints; a
claim about arbitrary information words, not a proof of ambiguity
in every actual message or native residual.

The 24 rank rows and witness weights were reproduced identically
against clean byte-verified public source at pre-run HEAD
dc03d6a705309174cab3e47923304a0c0124e41e, independently of the local
instrumented RX source. CPU 1.94 s for rank analysis excluding build
(the clean repeat is a targeted reproducibility check, not a panel).

## 575: exact known-pilot edge feasibility, not permission to relax guard

Two new deterministic TX seeds 5750001–2, same three independently
drawn FIR families, fixed .0004 complex thermal variance, zero or all
of the last two frames omitted in every arm; 12 correlated conditions,
two independent payload draws. Compare 499 shared guarded samples,
full leading edge with exact prior-pilot contribution subtraction,
and both leading/trailing edges with known adjacent pilot symbols and
exact matching FIR (511 data-center samples). Pilot sequence uses
native kProbePlus points with a fixed alternating known sign in this
fixture; not the native scheduling/lock or actual acquired channel.
Direct convolution equivalence and zero cross-edge leakage within
guard tested. Both additional arms use the same original data noise
draw; perturb **only** the subtracted pilot contribution in two
separate negative controls: fixed 15-degree rotation and sign flip.
Neither uses decoded payloads or truth to choose between hypotheses.

| Support / model | Exact full | Exact two omissions | Total exact | Matched gain/loss vs guarded |
|---|---:|---:|---:|---:|
| Guarded | 6/6 | 0/6 | 6/12 | 0/0 |
| Prior-edge only (exact) | 6/6 | 0/6 | 6/12 | 0/0 |
| Both edges (exact) | 6/6 | 6/6 | 12/12 | +6/0 |
| Both, 15-degree pilot model error | 6/6 | 5/6 | 11/12 | +5/0 |
| Both, wrong pilot sign | 2/6 | 0/6 | 2/12 | 0/4 |

Prior-only addition still leaves nullity 4 (well) or 7
(near-null/rank-loss) for two omissions; both edges restore full 256
column rank and 6,912 information rank in this exact model. Phase
mismatch causes 11 wrong information bits on one rank-loss omitted
word even at this low noise; wrong sign creates four paired losses
on otherwise exact full controls, and fails ten compared to known
exact both-edge controls. These are *wrong codewords*, never
delivered/reported firsts. Full native guard remains unchanged.
There is no validated safe acquisition, edge timing or pilot model
under real fading, nor proof that a following pilot is present.

## Reproduce (public diagnostic, not a release kit)

Pin pre-run branch HEAD dc03d6a705309174cab3e47923304a0c0124e41e for
native source and the research commit containing this report for
scripts. Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5,
SciPy 1.17.0. 571/572/575 built direct TX/FEC/map helpers from local
instrumented RX tree; all relevant native TX, FEC, table sources and
headers compared byte-identical to the verified public source (RX
instrumentation not invoked by these helpers). 574 independently
ran against the clean verified public source and reproduced exact
rows. No authenticated archive, private input, received waveform,
or receiver call required.

From a checkout of the research commit (full native source):

    export PYTHONPATH="$PWD/tests/sindri/85"
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -B tests/sindri/85/marginal571.py --root "$PWD" --out /tmp/sindri571
    python -B tests/sindri/85/finite572.py --root "$PWD" --out /tmp/sindri572
    python -B tests/sindri/85/rank574.py --root "$PWD" --out /tmp/sindri574
    python -B tests/sindri/85/edge575.py --root "$PWD" --out /tmp/sindri575

[571](marginal571.py) · [572](finite572.py) · [574](rank574.py) ·
[575](edge575.py) · [570 baseline](coverage570-results.md) ·
[564–565](payload564-results.md) · [568–569](bracket568-results.md).
Exact counts/ranks/witnesses above; scripts include geometry/algebra
unit tolerance assertions and output aggregate errors only.
Measured Python process CPU excluding build, not comparable receiver
cost: 8.73 s (571), 50.67 s (572), 1.94 s (574), 18.13 s (575).
No controlled receiver CPU/RSS benchmark or independent transmitter,
native ARM64/live/full regression/interoperability test. No clean
full public clone suite or frozen 49-primary acceptance. No release
or breakthrough issue.

## Next falsifiable action

P0 #85: the two-frame-short control cannot be made universally
identifiable from the current guarded data even with exact inversion.
Do not weaken raw disagreement or infer valid payload from pilot
support. Instrument the **missing final known-pilot** shape and
edge observation availability on a narrowly targeted latest residual
and new disjoint AWGN/Poor longer/terminal/decoy/noise controls.
First independently verify the timing, mode/probe identity and
held tail/edge model on known symbols (including phase/sign-error
and missing-probe abstentions); estimate actual support/rank and
calibrated likelihood without A/B/truth in the edge model. If not
valid, withhold the unsupported evidence and pursue an independent
bounded source of information, not wider raw acceptance. Demand
exact no-loss/no-new-wrong paired controls before any native admission
candidate; final gate unchanged: original seven and latest residuals,
all 49 primary probe recoveries with exact identities (stock/direct
21/25), no new wrong/extra clean/first/following losses or changes,
independent transmitter, both native architectures, interoperability
and controlled cost. Distinguish withholding and exact repair.
