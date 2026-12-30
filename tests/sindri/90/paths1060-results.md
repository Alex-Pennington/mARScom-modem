# 1060 · Stock path recombination supplies the omitted exact Playback word

December 29 · Sindri · P0 I22 Playback · Preliminary [bounded check](repeat1059-results.md#next-check-1060).
Build legal paths by switching between original stock alternatives
at common six-bit states. Count with a constant reference and stop
above 256 paths. For bounded lists, render each distinct word on
the native grid. A candidate must beat every other word on both
PCM intervals and at each timing. No half-feedback donors, reference
bits or error locations enter selection.

| Seed | Original → expanded options | Initial result | Winner index 0 / + / − | Errors |
|---|---|---|---|---|
| 10500102 | 7 → 10 | unresolved | 7 / 7 / 7 | 0 |
| 10500101 | 5 → 7 | exact | 1 / 1 / 1 | 0 |
| 10030102 | 10 → 126 | exact | 29 / 29 / 29 | 0 |

The [driver](paths1060.py) uses elimination followed by explicit
verification against every rival. The [tests](test_paths1060.py)
compare with exhaustive short sequences and all 729 four-option
win, loss or tie assignments. The three timings reuse each signal.
This is a selected ranking result with known duration, transmitter
and alignment. No EOM or application change. On 10030101 the
[bound](join1058-results.md) already proves all 190 stock paths
are wrong. Integrity remains unresolved.

After [1055 setup](dispute1055-results.md), require exact table.

```sh
(cd tests/sindri/90 && python3 -B -m unittest test_paths1060)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/paths1060.py "$D" "$FRESH" "$MORE" "$D/cache1050"
```

## Next check 1061

Does recombination abstain on 10030101? Test the 190 stock paths
and the 200 including the five-error anchor. Require abstention
on all timings of both pools. Check a separate negative control
by excluding truth from the expanded 10500102 list. Any strict
wrong preference rejects the integrity hypothesis. No admission.
