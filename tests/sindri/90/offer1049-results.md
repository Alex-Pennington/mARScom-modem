# 1049 · The absent word wins when supplied by a different projection

December 29 · Sindri · P0 I22 Playback · Preliminary.
[Conditional check](pool1048-results.md#next-check-1049) using the
[1037](mixture1037-results.md) half-feedback projection on the
original adaptive trajectory. No re-decoding or path-specific fits.

| Noise seed | Options before → after | Extra index | Winner before → after on all three timings | Errors before → after |
|---|---|---:|---|---|
| 10030101 | 12 → 13 | 12 | 7 → 12 | 7 → 0 |
| 10030102 | 10 → 10 | 5 | 5 → 5 | 0 → 0 |

Indices start at zero. On both intact controls the extra word
duplicates the exact first choice. Both remain unresolved because
of third/fourth ties. Neither intact case earns preservation credit.
Only one new word was offered across all four signals. Its availability
was known in advance. This establishes conditional preference, with
no independent gain, EOM or application result. Keep the [1025](half1025-results.md)
decision unchanged.

Use [1048](pool1048-results.md#reproduction) and the observer directory
from [1023](feedback1023-results.md). Run [1049](offer1049.py) from root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/offer1049.py "$D" "$FRESH" "$MORE" "$D/trace1023"
```

## Next check 1050

Two disjoint 150S seeds 10500101 and 10500102, 240 bytes, original
903 noise window at sigma 30000. Native and Fourier ±0.25 sample
timings. Freeze rolling plus top three per timing, then add only the
native half-feedback rolling option. Use full PCM and strict wins on
both halves. Require stock/trace parity, no third/fourth ties, exact
choices on all six observations and at least one new exact choice due
to the added word. Count missing, ambiguous, changed wrong and lost
exact separately. This tests list coverage, without altering receiver
admission. Intact tie handling and full independent regression remain
open.
