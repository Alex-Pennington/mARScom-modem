# WID 0 · Perfect training labels still leave a wrong word

December 29 · Sindri · P0 I01 · Preliminary offline attribution

**Keep factor 2.** On 29120102 negative the refined word has 15 wrong bits.
Using transmitted labels for the neighboring symbols leaves **18 wrong bits**
in both renderers. The initial label errors alone do not explain the failure.
The [603b](ramp603b-results.md) recovery step never runs on this word.

## Fixed receiver observations

These are six targeted traces from two previously seen seeds. No new trials.
The [observer](train603c.py) captures word index 1 in WID 0 SHORT with
native timing, phase, correlations and selected RAKE fingers. All six
traced outputs matched the untouched build byte for byte, including EOM
at bit 240. Re-encoding reproduced the receiver's training labels.
Replaying the triangular fit reproduced all 80 refined soft values per
input within 9.1e-13 absolute and the independent closed trellis replay
matched every refined word. The transmitter labels were collected
separately after reception. The oracle changes only these training labels.

| Seed suffix and input | Payload errors first → refined | Wrong labels /40 | Affected windows /40 | Wrong links /568 | Wrong soft signs /80 | Fixed / introduced signs | Oracle wrong signs / payload bits |
|---|---:|---:|---:|---:|---:|---:|---:|
| 101 unmoved | 0 → 0 | 0 | 0 | 0 | 0 → 1 | 0 / 1 | 1 / 0 |
| 101 cubic − | 26 → 0 | 17 | 40 | 260 | 16 → 7 | 11 / 2 | 6 / 0 |
| 101 Fourier − | 0 → 0 | 0 | 0 | 0 | 15 → 6 | 11 / 2 | 6 / 0 |
| 102 unmoved | 0 → 0 | 0 | 0 | 0 | 7 → 4 | 5 / 2 | 4 / 0 |
| 102 cubic − | 22 → 15 | 20 | 40 | 298 | 20 → 18 | 13 / 11 | 21 / 18 |
| 102 Fourier − | 22 → 15 | 20 | 40 | 298 | 20 → 18 | 13 / 11 | 21 / 18 |

Each window uses at most eight neighbors on either side, excluding itself.
Links count directed uses without weighting. Every window is contaminated
even in the exact cubic control. Eleven newly incorrect coded signs on
102 are distinct from the six newly incorrect decoded payload bits in 603b.

## What changes the result

Hold the negative ramp's native training fixed. Cross the unmoved and
moved correlation banks with both selection masks. On 102 only one of
600 mask entries differs for cubic and none for Fourier. Both masks give
zero errors with the unmoved bank and 15 with the moved bank. With known
training the same comparison gives zero and 18. All 101 crosses are exact.
This implicates the changed observations, including tracked phase and
timing. It cannot separate the two.

Exploratory intervention after inspection, limited to the second pass.
Include one additional offset in every symbol's sum with no change to
training. Offsets count chips relative to center. On both 102 negative
inputs the native, −1, +1, −2, +2 arms have **15, 0, 26, 22, 0** wrong
payload bits respectively. All other inputs stay exact across these arms.
No sign or offset is supplied to the modem. Choosing an offset from the
answer would overstate the evidence. No delivery gain, deployable rule,
candidate or ARM request follows.

## Reproduce

From the research root on Linux x86_64 with Git, g++ 14.2.0, Python
3.12.16 and NumPy 2.3.5, use a new scratch directory outside the checkout.

```sh
work=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/train603c.py "$work/trace"
python3 -B tests/wid0_integrity/train603c.py "$work/trace" --cached
```

Require the integer counts above, exact word agreement, and absolute
soft replay error below 1e-10. The second command uses only local traces.

## Frozen follow-up 603d

Sindri · P0 I01. Two disjoint seeds 29120103 and 29120104. Use the same
603b fixture, unmoved and both Fourier ramp signs. Freeze native word 1
training and observations. Compare adding the signed one-chip offset
with its mirror and native. Record ±2 separately. The directional
explanation requires at least one fresh refined wrong made exact by the
matching offset alone, no exact loss there, and fewer total wrong bits
than the mirror on each sign with a wrong. Count unmoved losses on both
sides. No wrong opportunity means inconclusive. Reject a universal rule
on any exact loss. Record recovery calls separately. This uses known
simulator direction only for attribution and cannot select a receiver.
