# 577 and 579 — known-only pilot-edge transfer is not sufficient for raw admission

**Decision, December 26, 2026.** Reject both diagnostics as admission
rules, keep the existing guard. Previous [exact-code rank/witness and
pilot subtraction controls](coverage571-results.md) show both correctly
modeled adjacent pilot edges can restore rank in synthetic exact-operator
conditions. These tests ask whether the necessary actual mini-probe
identity, timing and model are supported in native acquisition conditions.
No decoded word enters these fits. No new admission, endpoint, production
default or delivery decision; all six #85 residuals remain open.

## 577: causal previous-pilot shape, separate held known edges

Instrument the existing private scratch-build copies of the public
556/557/560/561 receiver diagnostics. Tested byte-identical public native
and harness sources at 43524f414214b29c038a5d56d89a5f832c010c21.
The generated fixtures are public, not private recordings.

For each first-start scoped 6400S F9–F18 (or one next hypothetical probe
if frame missing), fit 13 native T/2 taps on preceding 31 known mini-probe
symbols (561's bounded +/-12 coarse lag). Predict next grid by +287
symbols. Choose +/-4 sample displacement and a complex scalar on only
the 15 central half-rate observations n=23..37. Hold n=6..13 and 47..54
as strictly known-only, disjoint across every training timing candidate:
raw training extent 19..41; held union at most through 17 or from 43.
These are *not* the mixed data/probe edge rows from 575. Compute held
normalized signed energy explained by earlier shape (fixed gain) and
by current adapted scalar. Earlier-to-previous transfer is separately
checked using the same criteria on earlier history. Require .4 or
better for historical fixed and adapted scores, current training,
previous fit, both fixed and adapted current held sides. Qualified
also needs actual raw data span, native same grid/no intra-frame slip
and base difference <=4, after fit. The receiver-mode probe sign is
conditional on its native lock and earlier phase reference, not
independent mode truth. A free complex gain can absorb sign. Wrong-sign
and +15° arms perturb held predictions only, no timing/fit change;
wrong-sign also negates the fixed reference. They do not test identity
with an independently re-estimated gain.

Offline association picks first original observed start preceding
the synthetic known later join (truth used **only** to bound the scorer
association, not the fit), then the same-start replay if present; no
truth-based codeword/rank choice. Report missing frame/lock as unknown,
not sufficient physical support. F10 = first B2 frame's trailing
probe, F18 = final B2 trailing probe. Both need independent evidence;
a later observed native frame can exist even on true one-block controls.

Targeted residuals 5561202 (ordinary and earlier-block generator rows,
both actually two blocks) and 5571202 (one ordinary/one longer twin):
the existing 564 harness non-CPU receiver outcomes match all 4/4.
The withheld 5561202 has qualified F10 and F18 on both rows, despite
its payload uncertainty; 5571202's later B2 F18 qualifies but the
F10 signed reference fails even with a current adapted match. Its
ordinary one-block case fails both despite spurious native frame
metadata. Neither is a payload repair.

Fresh eight strictly disjoint seeds (5770001/101/201/301, 5771001/
1101/1201/1301) each generate one/two-block twins, AWGN/Poor,
mixed/same-rate, modulated decoy and noise tail at 36 dB. 16 waveforms,
eight correlated twin groups, not 16 independent channel draws.

| Target | Truth | Observed / eligible | Scalar adapted | Signed | Qualified | +15° held perturbation passes signed screen |
|---|---|---:|---:|---:|---:|---:|
| F10 | Two-block | 8/8 | 8 | 6 | 6 | 6 |
| F18 | Two-block | 7/8 | 7 | 7 | 6 | 7 |
| F10 | One-block | 8/8 (hypothetical allowed) | 0 | 0 | 0 | 0 |
| F18 | One-block | 1/8 | 0 | 0 | 0 | 0 |

All four AWGN true longer cases qualify at both F10/F18; only one
of four Poor qualifies at both. One Poor longer lacks B2 native F10
and has no F18; its hypothetical F10 has an adapted match but no
native support. Another Poor longer qualifies F10 but not F18
geometry. Across observed true-long B2 F10..18 rows, 46/64 qualify,
52/64 signed and all 52 signed rows still pass the +15° perturbation;
0/64 pass wrong-sign arm. Four fully observed AWGN B2s, only
two of the four Poor have >=2 qualified edges; only AWGN supports
all nine. Rows are correlated within waveform; eight twin groups
are the independent seeds, not 64 trials. A signed-energy threshold
that tolerates a known damaging 15° control does not validate
mixed pilot subtraction. Prior reference transfer alone cannot
certify phase at the required precision. No rank assertion from
these qualified counts (actual mixed rows not admitted or scored).

## 579: current-pilot ridge shape versus same-support scalar

Test whether 577's failure is just the fixed previous 13-tap shape.
On one latest residual (5571202 twin) and eight **new** fresh
twin groups (5790001/101/201/301 and 5791001/1101/1201/1301),
same channel/control strata, no threshold refit. Use 577's same
timing training only; refit scalar on n=18..42, compare to native
HPD solver full 13-tap complex ridge fit on those 25 samples, centered
on scalar-adapted shape with lambda=0.1×mean Gram diagonal. Both
arms' narrower held sets n=6..9 and 51..54 remain outside all
possible training raw positions 14..46. This is only four complex
observations per side, correlated, not a calibrated residual variance.
Separate earlier fixed signed reference and history still required;
never infer phase identity from new shape fit. Same observation
support, geometry and .4 criterion. Check exact sign symmetry by
negating target chips and scalar-adapted anchor, re-solving the
normal equations at same timing. Max |g+g_negative| is exactly zero
over recorded fits; predictions identical. Fitting either sign
with free complex taps cannot establish identity. No mixed-edge
scores or candidate truth.

| Fresh true-long target | Eligible | Scalar adapted / ridge adapted | Qualified scalar / ridge | Paired qualified gain / loss |
|---|---:|---:|---:|---:|
| F10 | 8 | 8 / 8 | 6 / 6 | 0 / 0 |
| F18 | 6 of 8 | 6 / 6 | 5 / 5 | 0 / 0 |
| F10..18 observed rows | 56 | 56 / 56 | 50 / 50 | 0 / 0 |

No extra geometric support or binary qualified gains on any
true-long observed row. At F18 two true longer cases are missing
and one fails geometry; all four AWGN qualify, one of four Poor.
All 50 qualified true-long rows still pass +15° held perturbation
with ridge. Zero qualified F10s on all eight true-short controls:
five observed hypothetical F10s fail both arms, three Poor short
lack selected lock (unknown, not verified negative), no observed F18.
On 5571202, both scalar and ridge fail signed F10, pass F18;
ordinary twin fails both. The targeted same two non-CPU receiver
outcomes match 577 exactly. No selected receiver behavior changed.
No pool, full primary-49 acceptance, independent transmitter,
ARM64, live, regression/interoperability, controlled CPU/RSS or
breakthrough publication.

## Reproduction and next test

From the public branch, Linux x86_64, GCC 14.2.0, Python 3.12.16:
temporary out directories must not already exist for initial build.
The harness chains existing native scratch-copy compilation and
generates the public deterministic signals; it does not edit the
checked-out production receiver. Trace files, raw runs and binaries
are kept outside Git. Reproduce:

    export PYTHONPATH="$PWD/tests/sindri/85"
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    out="$(mktemp -d)"
    python -B tests/sindri/85/pilotedge577.py --root "$PWD" --out "$out/577" --phase residual
    python -B tests/sindri/85/pilotedge577.py --root "$PWD" --out "$out/577" --phase fresh
    python -B tests/sindri/85/pilotedge577.py --root "$PWD" --out "$out/577" --phase summarize
    python -B tests/sindri/85/pilotshape579.py --root "$PWD" --out "$out/579" --phase run
    python -B tests/sindri/85/pilotshape579.py --root "$PWD" --out "$out/579" --phase summarize

Next Appendix C: don't retune .4 or further fit unconstrained pilot
shape to prove its own identity. Test a separately observed *mode
sign sequence* (F9..14) with a phase reference from sync/header and
preceding known probes, using a fixed signed-phase progression
estimated on disjoint earlier known samples, not current signed
codeword. Validate on alternate sign/phase, equal-energy wrong
mode, missing probes/short, decoy and fading discontinuity. Quantify
which pilot edges are independently available and quantify prediction
error sensitivity under measured support before any mixed-edge
coding rank. Explicit abstention when phase and mode are not
identifiable. Keep exact 575 controls and untouched guard; no decoded
word/equalizer decisions in model. If no independent mode/reference
evidence, investigate a separately observed next sync plus selected
B extent/metadata, preserve current first/next and all 49 frozen
probe recoveries. Do not claim a B2 waveform fit proves payload.
