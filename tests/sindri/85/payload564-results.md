# 564–565 — held additional-block payload evidence; raw third decoder rejected

**Decision, 2026-12-26:** Retain existing A cross-pass raw/soft guard and
all integrity protections. No delivery change. B's *later* bounded-replay
block is entirely correct on the five named B-only residuals (including
EOM/padding), but an absolute physically held fit does not establish the
payload. The independent-frontend (same observations, same FEC) raw
inversion in 565 fails. Continue to investigate time-varying pilot/data
channel transfer and A's failure mechanism, not lower the raw guard.

## 564: freeze, scope and observations

On the 6 selected earlier-block residuals from 557, instrument exact native
6400S variant-0 A/B 6,912-bit blocks before pass selection. Preserve original
and bounded replay, score only the selected first native acquisition
(scoring uses the true join solely to distinguish the first acquisition).
Fit 13 complex T/2 taps and lag on the preceding 31-symbol known probe,
never on scored data. Qualification uses a split of that earlier probe:
shape choice, lag and complex scalar from its first 13, held last 13,
with the gap/edge guards from 561. Require previous full fit, split train
and held reductions >= .40; then at least 6 such frames and >= .40
reduction of raw SSE/energy in each temporal half of the 499 guarded T/2
samples per frame. Same supports for A, B and reference. Frames lacking a
previous known pilot are not scored. Scorer-only true codewords and mapped
TX symbols are emitted after all RX calls. Verify exact-word TX-map
equivalence to absolute 1e-7. The raw grid is conditional on native
acquisition/DD timing, not independent waveform or receiver observations.
Duplicate visits counted once only after exact bit and raw-array identity.

All 12 targeted non-CPU native rows exactly match the 561 comparator.
These are public deterministic synthetic cases, not 12 new independent
trials; the fresh controls below are the only new waveforms.

| Residual | Bounded replay A/B B2 incorrect bits of 6,912 | Qualified frames | A held reduction halves | B held reduction halves |
|---|---:|---:|---:|---:|
| 5561001 | 3,385 / 0 | 9 | .721 / .686 | .927 / .810 |
| 5561102 | 3,088 / 0 | 8 | .756 / .709 | .934 / .836 |
| 5561202 (withheld) | 2,324 / 2,659 | 8 | .893 / .861 | .703 / .667 |
| 5571002 | 3,516 / 0 | 9 | .456 / .448 | .932 / .905 |
| 5571201 | 2,882 / 0 | 9 | .521 / .424 | .933 / .897 |
| 5571202 | 3,408 / 0 | 8 | .556 / .536 | .921 / .865 |

B is bit-exact in *both* replayed blocks on all five B-only residuals;
B2 is physically favored in both halves (minimum B−A reduction .124
over these cases). **All six A B2 words are wrong yet pass the absolute
screen.** The withheld 5561202 lacks a later A/B marker and both B2
words are wrong despite positive physical support; even the larger
relative score is wrong. Thus physical support or relative rank cannot
replace payload-integrity evidence. Raw codeword correctness is not
a delivery repair and no replay guard was changed.

## Fresh physical controls: frozen single-first fallback

New 8 seeded twin pairs (16 waveforms), 4 AWGN and 4 Poor pairs:
mixed/same-rate joins, modulated decoy and noise-tail, short vs longer
identical codeword prefix (8/8 first reference codewords verified).
All original B1 target-mode acquisitions observed. Treat the single
561 decision as authoritative unless *unknown*, then use 562; never
override continue, sync, or conflict. Counts compare original B1 extent,
not repeated replay visits or full delivery.

| true first extent | 561 continue/sync/unknown | 562 continue/sync/unknown | sequential continue/sync/unknown |
|---|---:|---:|---:|
| Two blocks (8) | 7/0/1 | 4/0/4 | 8/0/0 |
| One block (8) | 0/6/2 | 0/6/2 | 0/6/2 |

One paired continuation-resolution gain (Poor decoy longer), zero losses,
zero new false continuation and zero sync conflicts. Short true null/noise
tail remains unknown in both channel controls; do not classify as misses or
false continuation. This is a narrow geometric screen only, not frozen
delivery acceptance. 16 waveforms are 8 correlated twins, not independent
16-case binomial evidence. No certainty over rare errors.

Fresh original B1: A 12 exact and 4 wrong; of those, absolute screen
supports 12 exact and 2 wrong, leaves 2 wrong unsupported. B 15 exact
and 1 wrong; screen supports 14 exact and the wrong (53 incorrect bits
on Poor same-rate longer twin), 1 exact abstains (only 5 qualified
frames). Six of eight fresh longer cases have selected B2 replay
records; all six B exact, four A exact and two wrong; absolute screen
supports every one. Two longer cases have no B2 replay record, not
a loss or zero. This independently falsifies treating the raw fit as
a payload guard, even for B.

## 565: alternative falsification without rerunning any waveform

Using precisely 564's held arrays and variant-0 mapping/FEC, construct
guarded 499×256 complex FIR design from each known earlier pilot.
Unit-check convolution against 564. Fixed ridge 0.05 times tap energy;
soft symbol estimates via normal equations, regularization gain correction
and approximate diagonal covariance. Prior-pilot full fit alone sets
noise scale (floor 0.02); no A/B bits, marker, truth or fitted data residual
used to estimate channel or LLR scale. Erase weak-gain columns, missing
frames and, for primary variant, unqualified frames. All-observed
ablation keeps prior-fit frames regardless of qualification. Reuse
public C++ map, scrambler, interleaver and tail-biting FEC; frontend is
different, observations and FEC are not independent. The method approximates
noise/covariance and within-frame time invariance; no claim of calibrated
LLR or live feasibility.

| Scope | native B exact | qualified inversion exact | all-observed inversion exact |
|---|---:|---:|---:|
| 6 prior selected B2 | 5/6 | 0/6 | 0/6 |
| 6 fresh observed B2 replays | 6/6 | 4/6 | 4/6 |
| 16 fresh original B1 | 15/16 | 0/16 | 8/16 |

On the five prior exact B2 residuals, qualified third decoder errors
1,947–3,489 bits; even all observed 1,947–3,430. On fresh B2, the four
AWGN words are exact in both arms and both Poor words fail (3,439 and
3,231 bits). On fresh B1 all-observed, AWGN 8/8 exact but Poor 0/8,
including B's 53-bit wrong. Qualified B1 omits >=3/9 frames (one had
only 5); insufficient evidence for rate-3/4 code, not an implementation
claim. No new disjoint waveforms for 565 after failure on existing
controls; these were known 564 controls and not a new holdout for 565.
Pass/fail: retain B exact words and recover wrong B without new errors
or guard relaxations; this fails decisively. Reject fixed prior-pilot
inversion. No production or delivery change.

## Reproduction and limitations

Use public branch checkpoint containing these scripts plus
[physical560.py](physical560.py), [pilot561.py](pilot561.py),
[subspace562.py](subspace562.py), [boundary557.py](boundary557.py),
and other #85 dependencies. Run from checkout root on Linux x86_64
(GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0). Scratch output
directory must not exist for the first phase. Keep raw traces out of Git.

    export PYTHONPATH="$PWD/tests/sindri/85"
    umask 077
    python -B tests/sindri/85/payload564.py --root "$PWD" --out /tmp/sindri564 --phase residual
    python -B tests/sindri/85/payload564.py --root "$PWD" --out /tmp/sindri564 --phase fresh
    python -B tests/sindri/85/payload564.py --root "$PWD" --out /tmp/sindri564 --phase summarize > /tmp/sindri564-summary.jsonl
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tests/sindri/85/rawdecode565.py --root "$PWD" --out /tmp/sindri565 --traces /tmp/sindri564 > /tmp/sindri565-summary.jsonl

Built and tested using byte-verified public HEAD source subset in the
authorized scratch workspace (not fresh full public clone). No private
inputs, raw samples or decoded contents committed. CPU includes
instrumentation/replays and is not controlled receiver cost; no RSS,
native ARM64, independent transmitter, live, full regression or frozen
49-primary replay undertaken. No breakthrough issue; no release.
Return next to WID 0 horizon/path calibration (anti-starvation), then
Appendix C: measure causal channel evolution across the guarded pilot/data
interval (true symbol oracle only in scorer), test whether a time-varying
pilot-only prediction makes the independent frontend accurate on disjoint
Poor vs AWGN and terminal/new-sync/decoy/noise controls. Consider explicitly
noncausal bracketing only as offline diagnosis, not as admissible evidence.
Require zero wrong on original/latest residuals, preserve all 49 primary
probe-assisted exact identities and prior raw/clean/following identities,
no new wrong/false/extra clean, independent transmitter and regression,
interoperability, native architecture and controlled cost checks before
any verified gain or breakthrough publication.
