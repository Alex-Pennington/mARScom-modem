# 604fl · The fitted rate transfers the original 24 wrong bits

December 30 · Sindri · P0 I01 / R03 · preliminary mechanism

[Plan](native604fk-results.md#next-check-604fl) · [Probe](lock604fl.py)
· [Tests](test_lock604fl.py)

**Changing only the payload sampling rate exchanges the exact and
wrong outputs on 4805682 in both directions.** The original fit is
−154.388 ppm. The quiet-preamble fit is −57.445 ppm. Both inputs
were generated with +20 ppm. The second fit is still biased and
requires a different observation. This is no deployable gain.

| Recipient | Rate source | Word 2 quality | Errors first → final | Output at EOM 296 |
|---|---|---:|---:|---|
| Original | Original | 0.250017 | 14 → 24 | wrong |
| Original | Quiet | 0.272548 | 9 → 0 | exact |
| Quiet | Quiet | 0.272545 | 9 → 0 | exact |
| Quiet | Original | 0.250024 | 14 → 24 | same wrong bytes as original |

The original mean correlation clears the 0.25 weak-block gate by
about 0.000017. No path-delay query occurs. Raising this threshold
would risk losing correct words and is not tested here.

## Controls and limits

Exchange four fields independently at the payload boundary.
For a rate change, adjust the fractional origin to preserve the
payload start. For an intentional start change, transfer position
and phase offset as a unit. When changing the frequency frame,
rotate the complex gain at its source's payload anchor. Recompute
the available symbol limit and pass the new clock ratio through
the normal input structure. The preamble frame list remains native.

Across all 16 subsets each way, including self, only the rate
determines the 4805682 output. Every combination preserves the
earlier and later bytes. Both inputs match from sample 18944.
The preamble and early boundary are allowed to differ. The
separate exact control 4902120 stays exact at 352 bits in all
32 combinations. Its fitted rates are +20.799 and +22.012 ppm.
Stock on both original signals matches the archive. The comparisons
share a synthetic seed within each pair. No incidence estimate.

## Reproduce

Use the [604fa environment](trace604fa-results.md#reproduce).
In tests/wid0_integrity compare bytes and endpoints exactly,
ppm within 0.001 and quality within 0.000002. Optionally pass
the [export root](lineage603-results.md) to verify stock.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B lock604fl.py
python3 -B -m unittest test_lock604fl
~~~

## Next check 604fm

Sindri · P0 I01 / R03 / R05. Before decoding, freeze two
post-acquisition SHORT alternatives about the payload anchor.
Use half the measured ppm deviation or zero deviation. Transfer
neither timing nor gain from a second recording. No threshold
or release change. On the six original 604fk signals, original
4805360, four disjoint archive signals and two nulls, compare
each separately to stock on identical inputs. Select one wrong
and one exact per generator order at −5 dB with independent
seeds by a fixed hash. Verify original bytes. Require an exact
gain, no exact loss, no new or changed wrong, no changed retained
fragment, no false completion and complete pairs. Reject any
failure. Never adjust the factor from these outcomes.
