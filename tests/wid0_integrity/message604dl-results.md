# 604dl · A whole-message repair and a different wrong payload

December 30, 2026 · Sindri · P0 I01 / R04 · preliminary

**Reject the unconditional blind veto.** The temporary Short receiver
fixed 4807680, but replaced one wrong delivery with another on
4906657. Both had an exact incoming word at the affected block.
The error at block 6 survived when block 8 was restored. Fewer bit
errors do not satisfy the [frozen test](short604dk-results.md#next-check-604dl).

| Set | Seed | Stock → test payload errors | Outcome |
|---|---:|---:|---|
| Selected | 4803986 | 0 → 0 | Same exact |
| Selected | 4807680 | 13 → 0 | Repair at block 1 |
| Selected | 4906657 | 51 → 26 | Changed wrong at block 8 |
| Rank 2 | 4803424 | 0 → 0 | Same exact |
| Rank 2 | 4805214 | 24 → 24 | Same wrong |
| Rank 2 | 4804290 | 0 → 0 | Same exact |
| Rank 2 | 4803830 | 19 → 19 | Same wrong |
| Rank 2 | 4906350 | 0 → 0 | Same exact |
| Rank 2 | 4906208 | 20 → 20 | Same wrong |
| Rank 2 | 4909003 | 0 → 0 | Same exact |
| Rank 2 | 4906082 | 9 → 9 | Same wrong |

Selected exact 1/3 → 2/3. Disjoint delay controls 4/8 → 4/8,
zero switches. No exact losses, new wrong accepts or endpoint
changes. The eight controls were used for [another test](hold604at-results.md).
No population, performance or independent hardware claim.

[Temporary build](message604dl.py) compares both words across the
same 48 signed delays before returning a changed recovery, including
marker calls. No knowledge of the payload boundary, channel generator
or reference. All 11 pairs matched local waveform hashes and local
flat records. Stock matched archive payloads and the checked flags,
positions and block counts. No change to production. An initial
logging escape error stopped parsing at case one, corrected before
the complete run. [Classification tests](test_message604dl.py).

## Reproduce

Use X and B from [604de](archive604de-results.md#reproduce). Only
the baseline executable and verified archive are needed. Require
identical classifications, endpoints and payload error counts.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/message604dl.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_message604dl)
~~~

## Next check 604dm

Sindri, I01 / R04. On 604dj and 604dk saved grids, require each
negative blind margin also to stay below −1e−10 at the previous
changed call's native peak delay magnitude, maximizing over signs.
Use only earlier calls in the same message. Keep the original rule
on the first change. Compare against ignoring the previous call.
Require suppression of the partial 4906657 repair, retention of
4807680 and no other switches. Check whether any independent veto
opportunities exist and whether an error outside recovery could
still escape. Diagnostic only, no promotion from reused controls.
