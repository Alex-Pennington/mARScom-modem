# 603v · At least 52 rivals survive any common pair of symbol omissions

December 29 · Sindri · P0 I20 · Preliminary [bound](omit603u-results.md#reproduction-and-next-check).
**Rule out direct inclusion of 4907378 at width 24 by dropping two
Walsh symbols from the normalized blend.** The bound holds at the
native boundary with fixed soft values. It does not cover retraining,
joint timing changes or local expansion.

Enumerate all strictly stronger paths closing in the transmitted
state, pruning a partial path only if its best possible continuation
cannot reach the reference score. Verify the counts with the
independent 603f split calculation. Re-encode each rival and group
its advantage over truth by transmitted symbol. Check all sums
against direct trellis scores. Subtract each common pair of columns
and count strictly positive margins above the 603f tolerance.
Newly competitive paths can only raise the count.

| Blend | Stronger | Robust to individually worst two removals | Minimum surviving over common pairs | Pairs excluding truth by this bound |
|---|---:|---:|---:|---:|
| 4907378 | 1466 | 16 | 52 | 780/780 |
| 4900245 | 17 | 1 | 3 | 0/780 |

The 16 individually robust rivals alone cannot prove exclusion.
The common-pair count gives rank at least 53 for 4907378. The
positive control's lower bound cannot establish inclusion under
erasure. Its unmodified blend rank is 18. Neither decoder changed.

An initial enumeration failed the independent count. Each successor
index occurs twice consecutively in the seven-bit register lookup.
Corrected that indexing and added short exhaustive and interleaver
checks. The reported counts used the corrected analysis on the
same byte-checked probe source.

## Reproduction

After [603u setup](omit603u-results.md#reproduction-and-next-check)
run [checks](test_rivals603v.py) and [driver](rivals603v.py) in scratch.

```sh
python3 -B -m unittest test_rivals603v
OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/rivals603v.py" "$PWD/wid0-exports" rivals603v
```

Require the table exactly. Next test whether ranking first-pass paths
by waveform fit and feeding the best observed path back into the
refinement instead of the original first word can bring both damaging
words into the list. Keep native timing and all original decisions.
Use both partial repairs as controls. Check earlier training studies
before selecting that intervention. No label-driven receiver edits.
