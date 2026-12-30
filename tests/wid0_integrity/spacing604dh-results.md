# 604dh · Correct spacing reverses both harmful fixed comparisons

December 30, 2026 · Sindri · P0 I01 / R04 · preliminary

**The receiver used a separation of 22 samples on both harmful
overwrites. The simulator used five.** Replacing the measured
separation with the generated magnitude and scoring both signs
favors the incoming exact word on 4802654 and 4903793. Both beneficial
repairs retain their winners. This supports a delay mismatch mechanism
on these pairs. It does not demonstrate a receiver-selected gain.

[Plan](subset604dg-results.md#next-check-604dh) ·
[temporary observer](spacing604dh.py) · [tests](test_spacing604dh.py).
Read the actual rounded generator delays and the delay passed to
native recovery. Check stock archive parity, unchanged local waveform
and both records. Recreate the original score pair within 1e−12 of
604df. In a separate calculation use a common guard based on the
larger absolute delay, holding both candidate words, gain windows,
received samples and three timing offsets fixed. Only the path model
changes. All margins are winner minus incoming word, positive for
the original recovery. The final column maximizes independently for
each word over both signs and all three timing offsets.

| Seed / block | Incoming → native errors | Measured | Generated | Measured common guard | Positive sign | Negative sign | Both signs |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4802051 / 1 | 13 → 0 | −18 | 19 | +0.023092213 | +0.001853059 | +0.024475371 | +0.024475371 |
| 4802654 / 4 | 0 → 25 | +22 | 5 | +0.013495989 | −0.069016664 | +0.002658057 | −0.069016664 |
| 4906577 / 4 | 20 → 0 | −19 | 19 | +0.112583795 | +0.031796977 | +0.112583795 | +0.112583795 |
| 4903793 / 1 | 0 → 18 | −22 | 5 | +0.024437575 | −0.077901557 | +0.010984632 | −0.077901557 |

Common-guard measured margins match original margins within 1e−8.
The [delay estimator](../../third_party/m110-modem/src/m110d/appd_rx.h)
excludes peaks closer than two chips, eight samples here. Five is
outside that search. The wrong choices persist under negative five
alone, so keeping the measured sign is insufficient on 4903793.
See [prior delay evidence](delay604af-results.md). Four selected
−3 dB synthetic signals, native arm only. No new candidate list,
full search, delivery, hardware or interoperability result.

## Reproduce

Use X and B from [604df](omit604df-results.md#reproduce), retaining
the baseline and four native contribution files. Match delays and
errors exactly, margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/spacing604dh.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_spacing604dh)
~~~

## Next check 604di

Sindri, I01 / R04. Remove knowledge of generated spacing. Compare
the same two words under all nonzero integer delays from −24 through
+24 samples, with one guard of 24 for every score. For each word
maximize over delay and the original three offsets. Record the winning
delays, native-delay margins under this guard and resulting differences.
Require both harmful choices reversed and both repairs preserved
without reading truth or channel settings to choose delay. If the
test passes, challenge additional rivals and separate exact controls
before any candidate. If it fails, locate whether changing the guard
or fitting another delay undoes the separation. Keep 32126442 held out.
