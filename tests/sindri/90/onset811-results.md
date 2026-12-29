# 811 · A late tap change reduces the count but introduces a new bit error

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/49610f22e12633ea090346fba050d29f753f56ef/SINDRI_STATUS.md)

**Keep the six-frame timing hypothesis. Reject an unrestricted late
change.** On noisy 8100102 a single doubling of the feedforward taps
six frames before or after frame 252 cleared all 18 wrong bits. At
+35 it left 12, including a newly wrong bit at zero-based position
637. Stock already accepted this corrupt message. This is a replay
hazard, with no new wrong delivery observed or production code changed.

| Offset from frame 252 | Payload errors on noisy 8100102 | Newly wrong bits |
|---|---:|---:|
| −36 | 18 | 0 |
| −6, −1, 0, +1, +6, +18 (each) | 0 | 0 |
| +35 | 12 | 1 |

All seven other inputs stayed exact at every offset. All first end
markers stayed at 1920, with no errors outside record 7. These are
repeated observations of [810](taps810-results.md), one informative
failure. No new independent payload or continuous tolerance interval.

## A comparison that initially failed

Recomputing the probe SNR after changing the equalizer did not reproduce
810's soft values at zero offset. The earlier replay used stock demapper
weights. The [observer](onset811.py) now demaps the same symbols both
ways. With stock weights it reproduced 810 exactly. Updating the estimate
changed 78, 94, 87 and 89 of 180 coded metrics in block 7 on the four
noisy inputs. On 8100102 the estimate rose from 7.268 to 7.666 dB.
Both methods gave identical payload error locations and first markers
on all 64 paired replays. The original adaptive observations also matched
the instrumented run exactly.

The observer carries the changed state forward and captures all 24 coded
blocks. The [checker](check811.py) compares rolling outputs through
the first EOM with truth, including earlier releases and later bytes.
It retains the native acquisition, phase selection and block extent.
It does not rerun acceptance gates, fallback or live delivery in the
shadow arms. No deployable trigger has been established.

## Reproduction

In the [810 environment](taps810-results.md#reproduction), retain the
810 capture outside Git and run

```sh
python3 -B "$p/onset811.py" . "$job" > "$d/811"
python3 -B "$p/check811.py" "$d/811" "$d/810"
```

Match all counts exactly and SNR within 0.001 dB. The next test moves
the impairment itself by six frames in either direction on disjoint
seeds. Keep the tap change fixed at the block boundary to separate
channel alignment from intervention timing.
