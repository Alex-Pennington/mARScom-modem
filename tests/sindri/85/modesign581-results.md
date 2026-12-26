# 581 — native mode-sign ambiguity and independent fixed-probe reference

**Decision · December 26, 2026 · preliminary integrity diagnosis.**
Do not treat mode-bearing probe fit, partial sign code, or an alternative
mode check as independent payload certification. A mode-blind earlier
fixed-probe reference works on two AWGN longer cases, but both Poor
longer cases remain ambiguous, and phase extrapolation adds no complete
identity. Keep all prior guard/acceptance protections and six residuals
open. No decoded payload, mode override or receiver modification.

## Exact native mode code

Compile existing public `tables.cpp`, enumerate every legal
rate/interleaver accepted by native `mode_valid`, and emit
`probe_sign(m,j)` for j=9..14. Independently derive bit sequences
from 3-bit rate and interleaver codes (001..110; 12800 only US); compare
every sign to native. Source at 43524f4, byte verified at HEAD. Exactly
31 legal codewords; rate and interleaver bits are not error-correcting.

| Hamming distance | Distinct unordered legal mode pairs |
|---|---:|
| 1 | 56 |
| 2 | 108 |
| 3 | 132 |
| 4 | 104 |
| 5 | 52 |
| 6 (complement) | 13 |
| All | 465 |

For 6400S one sign error can make the entire six-sign code equal to
3200S, 4800S, 6400US or 6400VS. All signs reversed yield valid 8000M.
Native header override requires at least two current mismatches and an
exact unique alternate; a one-bit alternative is not itself a native
override. Complement ambiguity is relevant to unknown phase reference,
not evidence of actual native misclassification. For each mode and
subset of supported positions, count all legal codes agreeing on those
positions, no imputation of missing signs:

| Observed signs | Unique mode / all legal modes × masks | 6400S uniquely identified / masks |
|---|---:|---:|
| 0 | 0/31 | 0/1 |
| 1 | 0/186 | 0/6 |
| 2 | 1/465 | 0/15 |
| 3 | 4/620 | 0/20 |
| 4 | 46/465 | 1/15 |
| 5 | 74/186 | 2/6 |
| 6 | 31/31 | 1/1 |

Exact combinatorial result, not statistical failure rate or a measured
wrong delivery. Missing positions are ambiguous even if all observed
signs are individually correct. Global phase/sign inversion cannot be
resolved by independently free complex tap fits (579 exact symmetry).

## Acquired native fixed-probe reference

New diagnostic, using 577 native scratch-copy components. Four fresh
paired synthetic groups (5810001/101 AWGN mixed/same rate,
5810201/301 Poor modulated decoy/pure noise, 36 dB), eight waveforms,
short/long twins. Each first burst is 6400S; other modes only enumerated
analytically, not independent native wrong-mode waveform controls.
Use fixed mode-independent F7 minus and F8 plus reference signs,
not F9..14's native selected rate/interleaver. Fit full 13-tap shape
at F8, validate F7→F8 earlier/held model with existing 577 .4 gate.
Predict six later probe grids from F8+287 symbols/frame. Timing
from central unsigned coherence ±4 samples, no current per-sign
gain adaptation. Two arms: fixed F8 phase and extrapolate phase
increment estimated on F7→F8 central training. Choose sign on
central training only via real signed correlation, require .4
explained energy on central and disjoint known-only held sides
n=6..13,47..54 (no raw data/probe edges admitted); opposite sign
does not fit held sides. Require native same grid, no slip, base
delta <=4 **after** fit, and earlier reference validation. Missing
frame/unsupported sample yields no observed sign. Mode identity
from matching every observed supported sign against full native code,
not selected native mode or truth. Native timing/lock remains conditional;
offline association uses known following join only to bound first start,
then same-start replay as in 577. No independent header inference here.

| Four fresh longer cases | Fixed reference | Two-anchor phase extrapolation |
|---|---:|---:|
| Qualified signs (of 24 possible) | 15 | 15 |
| Wrong qualified signs | 0 | 0 |
| Unique correct 6400S | 2/4 | 2/4 |
| Unique wrong mode | 0/4 | 0/4 |
| Both Poor cases ambiguous | 2/2 | 2/2 |

Both AWGN longer cases have all six supported signs and unique
6400S. On one Poor longer group fixed reference retains F9/F10
(12 compatible modes), phase extrapolation F9/F14 (9 compatible).
Second Poor longer only F9 qualifies under either (18 modes);
native F13/F14 timing metadata fails same-grid condition. All four
short controls have supported F9 only, no sign qualified beyond
the true terminal point, 18 compatible modes each, no unique mode.
Thus no measured additional unique-mode gain from extrapolation.
Across long cases fixed 13/15 qualified signs retain .4 after +15°
held phase perturbation; phase extrapolation 15/15. Each set of
signs is correlated within four seeds. Not evidence for sufficient
phase precision at mixed data/probe edges. No tested native
wrong-mode header, transmitter independence, fading discontinuity
or phase-flipped TX; code complement is the analytical control.
Do not infer general rare-event false-mode or delivery safety.

## Reproduce and next action

Linux x86_64 GCC 14.2.0 Python 3.12.16; public deterministic
generator and native source, only research script and aggregate
report in Git. Build full scratch-copy diagnostics, not production
receiver. From public research checkout:

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH="$PWD/tests/sindri/85"
    out="$(mktemp -d)"
    python -B tests/sindri/85/modesign581.py --root "$PWD" --out "$out/581" --phase run
    python -B tests/sindri/85/modesign581.py --root "$PWD" --out "$out/581" --phase summarize

First line exact mode-code/mask enumeration, next eight synthetic
waveform rows. `--phase code` gives code/mask enumeration only.
No full primary 49 replay, independent transmitter, frozen acceptance,
ARM64/live/interoperability or controlled costs; no breakthrough.

Next C85: mode-independent fixed F7/F8 reference is insufficient
under Poor fading. Test independent **initial sync/header** mode
evidence from native 103-symbol mode block: positive and negative
32-symbol fixed spans bracket three 13-symbol Barker-coded mode
dibits. Freeze timing/channel using only fixed known spans; evaluate
all legal mode hypotheses on held mode dibits under common raw
support, phase uncertainty and actual missing data. Include
wrong header / phase, short, longer, decoy and fading controls on
fresh disjoint waveforms. No native mode-selected template training
or A/B decoded words; require unique true mode with no wrong
qualified hypothesis before linking to later probe geometry.
If insufficient, test independent next-sync/extent as physical
evidence; withhold payload while preserving exact/following identities.
Do not tune local pilot ridge or retest 577–581. Keep all six
residuals open; the rank deficiency cannot be fixed by assertion.
