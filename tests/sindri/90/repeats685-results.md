# 685 · Removing the four-repeat limit leaves eight cheaper wrong paths

December 28 · Sindri · P0 I22 · Preliminary offline diagnostic · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/10bf35275acc4b8f22936ea07a3e236eb47c0d48/SINDRI_STATUS.md)

**Reject changing only the sum limit.** On the same ten selected wrong
150S releases, eight still had a cheaper path than truth inside block 7.
At three seeds a fixed wrong path wins for every positive symmetric cap.
All three near-threshold exact controls retained positive margins. These
are local path comparisons on stock observations. No candidate ran.

## Results

The [observer](repeats685.py) independently deinterleaves the input and
records four soft values per coded bit, ordered by repeat. It checks the
native sum after limiting against every decoder input. All 2,700 agreed
and all 15 traces matched [683](reliability683-results.md) and
[684](rival684-results.md), including PCM identity, outputs and release
decisions. Two levels of 6840103 share a seed. No inference on prevalence.

Costs below are relative to truth, in half metric units as in [684](truth684.py).
The alternate path must diverge and rejoin during bits 630–719. A negative
minimum rules out a uniquely optimal true path even with correct boundary states.
A positive result does not guarantee correct decoding with unknown boundaries.

| Seed | Coded sums exceeding 127 in magnitude / 180 | Native | Unlimited |
|---|---:|---:|---:|
| 6700101 | 39 | −157 | −157 |
| 6760101 | 30 | −2 | −2 |
| 6770101 | 49 | −200 | −249 |
| 6770102 | 37 | 13 | 24 |
| 6750101 | 40 | −17 | −17 |
| 6750102 | 36 | −144 | −144 |
| 6760102 | 44 | −810 | −836 |
| 6760103 | 41 | 11 | 11 |
| 6840103 at 30k | 31 | −70 | −70 |
| 6840103 at 32k | 37 | −25 | −25 |
| 6830102 exact | 33 | 14 | 14 |
| 6840102 exact | 32 | 67 | 86 |
| 6840104 exact | 34 | 52 | 52 |
| 7000025 parent | 180 | 1270 | 5080 |
| 7000025 step | 180 | 1270 | 5080 |

For each native winning excursion the [checker](check685.py) keeps the
alternate input bits fixed. Each changed coded position contributes
its truth-oriented sum clipped at ±c. Total cost is linear between
successive nonzero absolute sums, constant after the largest and zero
at c = 0. On 6700101, 6750102 and 6760102 the largest values over all
positive breakpoints were −8, −2 and −10. Thus every c > 0 fails on
those witnesses, even if the best competitor changes. This assumes
unchanged per-repeat observations and no extra quantization.

The sparse step has two early errors at 717 and 719. The closure constraint
prevents flipping them here. Relative to the **emitted** sequence, allowing
the original 56 decided next bits, the step scored −2079 native and −3222
when changing only this block. The intact parent scored 1270 and 2032.
This mixed-scale check isolates the block contribution. It cannot predict
a receiver that also rescales the following block.

## Reproduction

Use the [683 setup](reliability683-results.md#reproduction) with the same
pinned modem and survey job. Store traces outside Git.

```sh
python3 -B "$p/repeats685.py" . "$job" > "$d/685"
python3 -B "$p/check685.py" "$d/685" "$d/683" "$d/684"
```

Omit the two older logs for standalone scoring. Each row prints seed, arm,
label, error count, limited count, two truth costs and two emitted costs
with lookahead. Expect exact integers. Forward and reverse searches must
agree on cost and endpoints. Only the observer changes. No Pi, timing,
other mode or new delivery claim.
