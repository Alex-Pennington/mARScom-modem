# 682 · Probe edge power confuses amplitude changes with sign changes

December 28 · Sindri · P0 I15 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6d89e69641decd1c5c670a8d0659f8c8bb3ddedf/SINDRI_STATUS.md) · Preliminary x86_64 streaming diagnostic

**Reject this discriminator.** All eight noisy split streams delivered
300 correct bytes but fell on the side that would suppress them or
reverse their sign. Isolated reversal damaged 685–686 of 686 bits on
each. A separate stress test put four wrong passes on the other side.
No sign change or veto was applied to the receiver.

## Held-out comparison

Use [679](state679-results.md) DFE output before the codec sign choice.
For frames 40–285, divide mean squared complex probe error in positions
0–3 and 16–19 by that in positions 4–15. Use the known reference, no
payload or verdict inputs. In 78 retained traces from 679–681, 40 had
native offset 4. The 36 ordinary offset-4 traces ranged from 0.798 to
0.983 and four split controls from 3.389 to 37.399. This is a training
inventory with dependent full/cut twins. The [driver](edge682.py)
computed the geometric midpoint 1.824730 before generating either fresh
seed. Above it predicts a split, where the native sign should be kept.
The cutoff was exploratory on retained inputs and fixed on validation.

| New streams | Ratio range | Native exact | False explicit endings | Predicted split |
|---|---|---|---|---|
| Sustained, with and without noise | 0.933–0.993 | 0/6 | 6 | 0 |
| Split, no noise | 3.044–35.930 | 4/4 | 0 | 4 |
| Split, +3 or +6 dB | 1.230–1.566 | 8/8 | 0 | 0 |

Seeds 6820101 and 6820102 use the [680](split680-results.md) sign
patterns and [681](quality681-results.md) level and common noise method.
Each payload contributes nine conditions. All matched through frame 15
in acquisition, taps, probe inputs and equalized symbols. The six
100-byte wrong deliveries each passed 90 then 10 bytes before finish.
No extensions. Lowering the cutoff on these outcomes would reuse the test.

## Exploratory challenge to the ordering

On two further seeds 6820201 and 6820202, keep the sign unchanged after
frame 36 and apply [amplitude minima](notch682.py) at the joins every
400 samples. The gain rises from 0.3 to 1 with a squared-sine profile
over 40 or 80 samples on either side. Compare a no-dip control and
the same envelopes without the initial step. All six intact arms were
exact. All six sustained arms passed a false 100-byte ending before
finish. The two undipped wrongs scored 0.931–0.952. The four dipped
wrongs scored 20.908–31.814, above the eight noisy exact splits and
between the two clean split types. No single monotone threshold
separates them. No additional phase change is needed to concentrate
error at the probe edges.

These synchronized artificial impairments and inverse-marker payloads
test mechanism only. They cannot estimate field frequency, performance
on Pi or application timing. All 30 observed streams matched stock. No
claims about I16 missing markers, other modes or recording verdicts.

## Reproduction

Use the same scratch root, versions and tool builds as 679–681. The
three prior output directories must contain only their own captures.
The analysis reused them without decoding those inputs again.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/edge682.py" "$d/r652/stock" "$d/state" "$d/split" "$d/noisy" "$d/edge" > "$d/e"
python3 -B "$p/notch682.py" "$d/r652/stock" "$d/state" "$d/notch" > "$d/n"
python3 -B "$p/check682.py" "$d/edge" "$d/e" "$d/notch" "$d/n"
```

[Independent scalar check](check682.py) recomputes ratios from the
traces and checks accepted bytes, marker, block release and coverage.
Expect 18 streams with eight misclassified exacts and 12 with four
wrong passes above cutoff. Compare printed ratios within 0.00001.
Both logs start with seed, arm, ratio. Edge then gives split prediction,
notch gives offset and negative center-tap flag. Remaining fields give
native and opposite prefix errors, success, sequence, length, exact,
first-block pass, extra bytes and opposing frame count.
