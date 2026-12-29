# 604l · An isolated swap of word 9 noise does not reproduce the wrong EOM delivery

December 29 · Sindri · P0 I03 / I01 · preliminary. Reject the
[local-only hypothesis](quiet604k-results.md#next-diagnostic-604l).
At +8 dB on 4804433 both reciprocal exchanges were exact. Separating
prefix and suffix then exposed two missing markers and one wrong
delivery. One channel, one message and eight related conditions.

Each column uses additive stream 1 (A) or 60410 (B). The middle is
the nominal input interval [54911, 60031) at 9600 Hz before filtering.
The full path, clock and receive processing remain active. Both
random streams advance at each sample.

| Mask | Before | Word 9 | After | Refined payload errors | Outcome |
|---:|---|---|---|---:|---|
| 0 | A | A | A | 0 | Exact |
| 7 | B | B | B | 17 | Wrong |
| 2 | A | B | A | 0 | Exact |
| 5 | B | A | B | 0 | Exact |
| 1 | B | A | A | 28 | No EOM |
| 4 | A | A | B | 0 | Exact |
| 3 | B | B | A | 17 | No EOM |
| 6 | A | B | B | 0 | Exact |

All initial passes recovered the 432 payload bits exactly. Both
receivers agreed on outcome class, with 12 blocks and zero recovery
calls throughout. Detected EOM was always at 432. Errors on missing
cases are over the known payload prefix only, never deliveries.
Mask 1 had errors in words 9 and 10. Masks 3 and 7 each had 17
errors in word 9. Equal counts do not establish identical bytes.

After [604k setup](quiet604k-results.md) use
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/window604l.py" "$PWD/wid0-exports"`.
[Driver](window604l.py) checks both normalized outputs against independent
order523 replay. Require the table and the stated window.

## Next test 604m

Instrument only masks 3 and 7. Compare pre-filter swap boundary,
actual waveform prefix, complete error positions and the 32 EOM bits
in both passes. Verify that the observed refined marker location
matches each verdict. Test whether the suffix alone restores the
marker while retaining precisely the same wrong payload. Keep EOM
evidence separate from payload evidence.
