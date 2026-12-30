# 604et · Two weak stops and one exact first pass damaged during refinement

December 30, 2026 · Sindri · P0 I01 / I03 and P1 R05 · preliminary

**Preserve the weak guard.** Both six-block stops protect the
output from a wrong seventh word. The separate uniform +8 dB
failure on 4802604 has a different cause. All 384 payload bits
and all 32 marker bits are correct on the first pass. Refinement
introduces 30 payload and 17 marker errors. Stock misses EOM.
The flat comparison delivers exactly on this input but has a
[known counterexample](fragment604ac-results.md).

[Plan](separate604es-results.md#next-check-604et) ·
[observer](trace604et.py) · [tests](test_trace604et.py)

| Signal / condition | Word | Quality | First → refined → final payload errors | Stock disposition |
|---|---:|---:|---|---|
| 4802604 original | 6 | 0.278349 | 22 → 19 → 19 | Wrong at EOM 384 |
| 4802604 rest improved | 6 | 0.167236 | 24 → 24 → 24 | Unreleased |
| 4908437 original | 6 | 0.251199 | 18 → 21 → 21 | Wrong at EOM 344 |
| 4908437 rest improved | 6 | 0.248080 | 21 → 8 → 8 | Unreleased |

The last comparison straddles the 0.25 quality threshold. In both
stops the first six words are correct, no earlier word is pending,
and the first and refined decisions disagree. Equal error counts
on 4802604 hide different words. On the original 4802604, preserve
the successful word 0 refinement from 23 errors to zero.

## Uniform +8 dB on 4802604

| Word | Payload bits | First → refined payload errors | Marker bits | First → refined marker errors |
|---|---:|---|---:|---|
| 8 | 40 | 0 → 16 | 0 | — |
| 9 | 24 | 0 → 14 | 16 | 0 → 9 |
| 10 | 0 | — | 16 | 0 → 8 |

Final errors match refinement. Count only actual payload and marker
positions, excluding fill. Both arms process eleven words, with
no early exit. Stock buffered data is not a completed delivery.
The five observed waveforms, prefilter arrays and normalized
records on both arms match the uninstrumented partition build.
One local failure of the existing decoder on synthetic input is
insufficient to validate a change. No production regression claim.

## Reproduce

Use X and B from [604es](separate604es-results.md#reproduce).
Require exact counts and dispositions, quality within 1e−6.
Two targeted tests passed. Keep scratch outputs outside Git.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/trace604et.py" "$X" "$B"
(cd "$P" && python3 -B -m unittest test_trace604et)
~~~

## Next check 604eu

Sindri, P0 I03 / I01. Test a blind phase diagnostic on the
unchanged first-pass labels. For each decoded word compare stock
and flat by the sum of coherent scores at the first-pass digits
on the original mask. Prefer higher, retain stock on ties. Compare
the two already observed final words offline. Require exact choice
on all damaged +8 dB 4802604 words, no losses or altered wrongs on
its −5 dB pair and original 4908437, and preservation of the
29126423 −3 dB exact fragment and +8 dB control. Check waveform,
labels, masks and receiver output first. No marker inference from
incomplete output, receiver changes or repeat ARM submission.
