# 1019 · Playback rival already leads before integer conversion

December 29 · Sindri · P0 I22-P · preliminary. Reject truncation as
the cause of the [1016](later1016-results.md) ordering on 10030102.
For this fixed competitor a negative signed margin favors the rival.

[All-site bounds](span1019.py) cover 18 coded positions × four repeats.
No target sample saturated. The integer margin was −12 and the conservative
preconversion interval [−94,+52] crossed zero. Bin midpoints cannot settle it.

[Scratch observer](float1019.py) therefore captured actual scaled real
LLRs before clamping. It derived the interleaver permutation with binary
index labels. Both noisy replays matched stock decisions and payloads,
and truncating after clamping reproduced every one of 18,720 repeat
values on each. No change to weights, trellis or acceptance.

| Fixed XOR competitor | Before clamp | After clamp | Integer repeats before sum clip | After sum clip |
|---|---:|---:|---:|---:|
| Noisy 10030102 | −15.8643 | −15.8643 | −12 | −12 |
| Noisy 10030101 | +2320.0272 | +2299.5019 | +2282 | +2112 |

Truncation moves the target toward truth by 3.8643 but leaves it behind.
The control is a different noisy input, not an exact delivery claim.
This conditions on the same rejoining path with fixed exterior bits.
Next inspect the phase-corrected symbol projections and SNR weights
before scaling. Test whether a common positive scale cancels in the
ranking on each input. If so, localize sign reversals upstream without
erasing 1416–1417 or trading away the control.

From repository root after [1003 setup](fresh1003-results.md#reproduction)
reuse the same source and four cached inputs.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/span1019.py "$FRESH"
python3 -B tests/sindri/90/float1019.py "$D" "$FRESH"
```

Use 0.001 tolerance for displayed floating margins on the pinned build.
Require exact byte agreement before interpretation.
