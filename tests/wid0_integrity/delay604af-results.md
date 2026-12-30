# 604af · The delay gate bypasses 4804272 despite a nearby peak

December 30 · Sindri · P0 I01 / R04 · Preliminary [frozen diagnostic](coverage604ae-results.md#next-check-604af).
Both local arms matched the uninstrumented build on all four inputs.
Each had an identified EOM at 272 bits and eight blocks. The
[observer](delay604af.py) reads the fixed-section profile separately
before decoding and verifies exact agreement with any native call.
There were nine fixed symbols per section. Heights are relative to
the center. Locations are signed receiver samples relative to lock.

| Lag ms | dB | Sections | Inner peak | Outer peak | Estimate | Calls / recovery entries | Wrong bits both |
|---|---:|---:|---|---|---:|---|---:|
| 0.5 | −3 | 2 | −6 at 0.473807 | +22 at 0.425461 | 0 | 1 / 0 | 24 |
| 0.5 | +8 | 3 | −5 at 0.532017 | −18 at 0.261704 | 0 | 0 / 0 | 0 |
| 1 | −3 | 1 | +6 at 0.465741 | +17 at 0.601984 | +17 | 1 / 1 | 15 |
| 1 | +8 | 3 | none | −8 at 0.660132 | −8 | 0 / 0 | 0 |

At 0.5 ms and −3 dB the observed −6 peak exceeds 0.45 but is
inside the eight-sample exclusion. No outer local maximum clears
0.45. This explains the bypass. It does not show that using −6
would help. At 1 ms recovery runs on a single-section estimate,
yet the payload remains wrong. The absolute 17-sample estimate
differs from the simulated 9.6-sample spacing. Greater separation
changes the waveform and preamble lock. Do not attribute the drop
in errors to recovery. The two high controls never invoked the
estimator during decoding. Retain the gate. No new admission rule.

Use [604ad setup](shared604ad-results.md) with an external scratch
directory. Require exact positions, counts and flags and peak ratios
within 0.000001.

~~~sh
python3 -B tests/wid0_integrity/delay604af.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_delay604af)
~~~

## Next check 604ag

On the 1 ms −3 dB variant identify the wrong block, its first,
refined and emitted errors and actual recovery block. If coincident,
run the 604ae coverage check at the measured lag. Otherwise isolate
the eligibility failure. Verify parity on the +8 dB control.
Separately on the four shared #102 failures compare first-pass
proposals with coherent closed paths using the same evidence and
exact controls before considering any expanded search. No gate change.
