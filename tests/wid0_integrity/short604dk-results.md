# 604dk · Two harmful overwrites identified on disjoint short paths

December 30, 2026 · Sindri · P0 I01 / R04 · preliminary

**Pass the word comparison only.** On four short paths and one
long control, both negative margins select an exact incoming word.
No loss of a correct word or substitution of a different wrong word.
However, 4906657 still has 26 other errors. Changing only its last
damaged block would produce a different wrong message. Test this
explicitly before considering any receiver candidate.

[Plan](fourth604dj-results.md#next-check-604dk) ·
[selection](short604dk.py) · [tests](test_short604dk.py).
After ranks one through four, select from 4 and 5 ARM64 and 4 and 1
x86 short paths at −5 and −3 dB respectively. The only eligible
long control cell was ARM64 −3 dB, with two options.

| Seed / block | ms | Measured lag | Peak lags incoming / winner | Blind margin | Errors incoming → stock → shadow |
|---|---:|---:|---:|---:|---:|
| 4801299 / 2 | 0.5 | 11 | −4 / −5 | +0.010816803 | 25 → 15 → 15 |
| 4803986 / 10 | 2 | 18 | 19 / 19 | +0.036150339 | 9 → 0 → 0 |
| 4807680 / 1 | 0.5 | 21 | 4 / 2 | −0.069829466 | 0 → 13 → 0 |
| 4906657 / 6 | 0.5 | −20 | −21 / −20 | +0.003656738 | 16 → 26 → 26 |
| 4906657 / 8 | 0.5 | −20 | −5 / −18 | −0.006026685 | 0 → 25 → 0 |
| 4904919 / 9 | 0.5 | 27 | 5 / 5 | +0.010290720 | 18 → 27 → 27 |

One unchanged call at 4801299 / 1. No marker or partial calls.
Both stock and observer matched checked archive fields. Native stock
payload errors by seed in table order were 15, 0, 13, 51 and 27.
Only 4807680 has all its errors in a block the rule would fix.
These are selected, correlated decisions on local x86_64. No
short exact-message control was available. No changed decoder output.

## Reproduce

Prepare X and B through [604di](blind604di-results.md#reproduce).
Require exact selections and errors, margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/short604dk.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_short604dk test_fourth604dj)
~~~

## Next check 604dl

Sindri, I01 / R04. Integrate the blind rule in a temporary Short
stock build at every actual changed recovery, with no truth, length
or generated spacing as input. Test 4807680, 4906657 and 4803986,
plus rank two in each 604dj cell as disjoint delay-rule controls.
Freeze baseline waveform, endpoint, block count and flat arm parity.
Require at least one extra exact delivery, no loss, new wrong,
changed wrong payload or endpoint change. Score controls separately.
If rejected, test whether receiver-visible evidence at the other
block can prevent a partial repair without suppressing the full fix.
Keep 32126442 untouched.
