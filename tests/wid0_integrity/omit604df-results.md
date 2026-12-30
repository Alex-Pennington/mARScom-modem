# 604df · Each harmful overwrite survives all 26 single omissions

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject single-interval stability as a veto.** Neither harmful
overwrite depends on a single 20 ms fit interval. Both survive all
26 omissions and beat the incoming word at each of the three full
timing offsets. The two beneficial native repairs also survive.

[Plan](archive604de-results.md#next-check-604df) ·
[observer](omit604df.py) · [tests](test_omit604df.py).
At each call freeze the incoming refined word and recovery winner.
Check local waveform and record parity against 604ab plus the native
stock record against the sanitized archive. Reconstruct all three
normalized scores for both words within 1e−12. Remove the same
interval from explained and received energy at all three offsets.
Maximize for each word separately. Positive margins favor recovery.

| Seed / block | Native bit errors | Full margin | Min after omission | Max after omission |
|---|---:|---:|---:|---:|
| 4802051 / 1 | 13 → 0 | 0.023092213 | 0.017574170 | 0.027033979 |
| 4802654 / 4 | 0 → 25 | 0.013495989 | 0.010234647 | 0.016647180 |
| 4906577 / 4 | 20 → 0 | 0.112583795 | 0.095937269 | 0.119014688 |
| 4903793 / 1 | 0 → 18 | 0.024437575 | 0.020480560 | 0.029274887 |

Flat matches the displayed margins except on 4906577/4 where the
incoming word was already correct and unchanged. That arm supplies
no override test. The first run stopped on an incorrect assumption
that every arm switched. The corrected observer verifies zero
differences for unchanged words. Rechecked the affected case and
completed the remaining one. Four selected signals, seven changes,
correlated omissions. No estimation of population reliability.

## Reproduce

Use the verified export directory X and B with baseline as in
[604de](archive604de-results.md#reproduce). Match decisions exactly
and margins within 1e−8. Keep contribution arrays outside Git.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/omit604df.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_omit604df)
~~~

## Next check 604dg

Sindri, I01 / R03. Using only saved contributions, enumerate omissions
of two through six distinct intervals. Find the first subset size
that reverses each fixed comparison. Separately check contiguous
omissions. A common budget must veto both harmful overwrites before
either native repair can be vetoed. Report ties and censoring beyond
six, and check extremal margins by direct retained-sample sums.
Do not choose a subset by reference for any receiver decision.
