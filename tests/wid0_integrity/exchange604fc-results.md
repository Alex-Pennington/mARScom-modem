# 604fc · Stored path powers transfer the wrong word in both directions

December 30 · Sindri · P0 I01 / R03 · preliminary

[Plan](trace604fa-results.md#next-check-604fc) · [Exchange](exchange604fc.py)
· [Power split](split604fc.py) · [Tests](test_split604fc.py)

**On 4803416, changing just the smoothed RAKE finger powers at
word 2 entry is sufficient to exchange the two wrong outcomes.**
Complex finger gains alone have no effect on the word. This is
a controlled diagnostic on the A and A+B inputs of [604ez](history604ez-results.md).
Both messages are still wrong at bit 360. No deliverable gain.

## Reciprocal controls

Use the 49 scalar entries recorded by [604fa](trace604fa.py).
Keep each receiver's samples, acquisition, previous decisions and
running statistics. Replace only selected state at entry to word 2.
Both directions give the following distances to the opposite word.

| State copied from the opposite input | First-pass bits different | Final bits different |
|---|---:|---:|
| Self reload only | 20 | 13 |
| Timing, carrier, or both | 20 | 13 |
| Fingers alone or with either or both loops | 0 | 0 |
| Only complex finger gains, extended suffix | 20 | 13 |
| Only finger powers, extended suffix | 0 | 0 |

The first three rows hold at both the original splice and with
the common suffix extended 128 samples earlier, to 18944. This
covers the centered 65-tap receive filter, seven-chip early finger
and interpolation for this word. The two inputs also match through
sample 8831. The extended splice preserved both stock and flat
outputs. Self reloads match the original trace. All measured lock
fields match, as do all preceding words within each input. No later
final word changed in any transfer. The flat arm is an untouched
control. All endpoints remain 360.

The two native trajectories differ in path selection on four of
40 symbols. Count a difference in either the combining set or the
first-pass energy set. The latter compares updated powers with the
earlier cutoff in [appd_walsh.h](../../third_party/m110-modem/src/m110d/appd_walsh.h).
The power exchange reproduces the opposite selections on all 40
symbols, and the gain exchange leaves all selections unchanged.
This alone cannot identify which use of the threshold matters.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
Compare discrete results exactly. State banks are temporary.

~~~sh
cd tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
python3 -B exchange604fc.py
python3 -B split604fc.py
python3 -B -m unittest test_exchange604fc test_split604fc
~~~

## Next check 604fe

Sindri, P0 I01 / R03. Keep state native and transfer only the
per-symbol inclusion decisions. Separate the combining and training
sets from the energy set on the extended splice. Require native
self controls and the opposite first and final words both ways
for sufficiency. Do not change the threshold or release policy.
Then test independent exposure on disjoint wrong and exact signals
before generalizing.
