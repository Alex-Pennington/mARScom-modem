# WID 0 · The correct word ranked 31st in a 24-path list

December 29 · Sindri · P0 I01 / I03 / R03 · Preliminary attribution

The [603e](rank603e-results.md) positive ramp on 29120105 word 1
lost truth before waveform ranking. The transmitted path was 31st in
its closing state. A separate observer retained 32 paths per state,
preserved all 1,536 original paths in order and scored the transmitted
word first among 2,048. On 29120106 word 2 it already ranked first.
The observer never adds paths to the receiver's actual list.
Both outputs match stock, 17 wrong bits and zero respectively.

| Positive input | State rank | Best in state minus truth | Global best minus truth | 24th in state minus truth | Native best waveform score | Width 32 best, truth |
|---|---:|---:|---:|---:|---:|---:|
| 29120105 | 31 | 0.05484933 | 0.07089480 | 0.00420568 | 0.10585801 | 0.11449734 |
| 29120106 | 1 | 0 | 0 | −0.11136336 | 0.14129297 | 0.14129297 |

First-pass metric differences divide by the sum of absolute soft inputs.
Splitting each closed trellis after 20 bits gives 64 intermediate states
with 14 free bits per side. For each state count ordered pairs of scores
above truth by sorting one side and locating the cutoff for each score
on the other. This covers all 2^34 alternatives including truth in the
given starting state, with no width cutoff. Require one path within
1e−11 normalized of truth and validate the maximum and retained counts
against the native visitor. Small tied and nonconstant tests check
enumeration. Transmitted labels enter after receive. Waveform scores
here exclude any extra refined word and all subsequent local expansion.

## Reproduction

Use the [603c environment](train603c-results.md#reproduce). From root run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/state603f.py`.
Require integer results above and displayed scores within 1e−8. The
[observer](state603f.py) was measured using the existing 603b scratch
build for the unchanged transmitter and baseline. The new probe also
matched the original 24-path observations exactly in both cases.

## Frozen 603g preliminary screen

Sindri · P0 I01 / R03. Test only the scratch Walsh visitor width
24 → 32 at factor 2. Preserve the eight parents, expansion, weak stops,
eligibility, endpoint checks and every other default. Run the full
receiver on the positive 29120103, 29120105 and 29120106 anchors.
Require repair on 29120105 and no new damage. Independent seeds
29120107–29120110 each contribute unmoved, both Fourier signs and
noise only from the same 603b fixture. Compare exact payloads, EOM,
wrong changes, misses, process CPU and RSS. Count seed clusters separately.
Require at least one fresh exact gain with zero exact losses, newly
wrong deliveries, changed wrong payloads or noise accepts across all
pairs. Fail closed on mismatched controls. No fresh gain is inconclusive.
No broad panel. Submit for ARM64 only on passing this preliminary screen.
