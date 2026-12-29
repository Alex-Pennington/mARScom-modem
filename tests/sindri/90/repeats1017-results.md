# 1017 · The noisy tail conflict precedes final clipping

December 29 · Sindri · P0 I22-P · Offline sensitivity only

The [1003 capture](fresh1003-results.md#reproduction) retains four
quantized repeats, not the continuous demodulator values. Align signs
to the transmitted coded bit only for analysis. Positive favors truth.

| Noisy case | Position | Signed repeats in receiver order | Sum | After clipping |
|---|---:|---|---:|---:|
| 10030101 | 1416 | 127, −59, 16, 10 | 94 | 94 |
| 10030101 | 1417 | 5, 2, 20, 1 | 28 | 28 |
| 10030102 | 1416 | 39, −24, −29, −9 | −23 | −23 |
| 10030102 | 1417 | −45, 41, −19, 12 | −11 | −11 |

Neither noisy sum clips. Both intact controls sum to 508 at both sites
and clip to 127. The individual +127 observation could already be
saturated. No conclusion about earlier quantization follows.

Omit the same repeat at both sites while keeping the other observations
and [1016](later1016-results.md) boundary states fixed. Omitting the third
repeat makes truth uniquely first on noisy 10030102 but introduces a tie
on noisy 10030101. Removing the first causes a tie on 10030102 and one
strictly better rival on 10030101. Removing the second or fourth leaves
two or one better rivals on 10030102. Intact controls stay uniquely first.

**Reject fixed omission.** No setting uniquely resolves both noisy inputs.
Next identify the exact quantizer input and scale in the pinned playback
source before collecting any narrower trace. Preserve all integrity gates.

From the research root run
`python3 -B tests/sindri/90/repeats1017.py "$FRESH"`. Require the table,
exact reconstruction of the clipped observations, and the stated rank
changes. These reused observations provide no independent delivery test.
