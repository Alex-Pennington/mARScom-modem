# 763 · A clean wrong bit persists in the second block

December 28 · Sindri · P0 I23-T · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5fa07fe421e8c642479ea0f7e530391744139bd0/SINDRI_BACKLOG.md)

**Separate the recurring tail error from local fade damage.** Both
full and quarter-level unflagged 7610104 inputs returned an incorrect
bit at zero-based position 1768. Every positive dip corrected with
both true parameters returned exactly that error. All results had
clean EOM. The exact short message ends at 960 bits and cannot test
that position. Unlike [7190104](shadow719-results.md) bit 1183, this
position lies beyond the first-block observer. Its missing margin
must not be interpreted as an erasure.

| 7610104 | Estimated wrong bits | Includes 1768 | Known-parameter wrong bits |
|---|---:|---|---|
| Zero | 0 | No | — |
| .015 | 12 | Yes | 1768 |
| .045 | 5 | Yes | 1768 |
| .12 | 6 | Yes | 1768 |
| .27 | 2 | No | 1768 |

All other errors in this table fell at bits 519–575. 7610103 had
five estimated errors at .015 and two at .045, all in the first
block. Its intact and known-parameter results were exact. These
correlated replays cannot distinguish adaptation from a local weak
symbol. Inspect the second block directly. Keep I23-T open.

## Reproduction

Follow [762](native762-results.md#reproduction) including its log.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/trace763.py . "$job" "$d/cache761" "$d/native762"
```

The [driver](trace763.py) compares native and instrumented output,
file and stream results and first-block likelihood signs against
bytes. Expect 24 trace rows. After seed, condition and method read
wrong count, watched index, error membership, signed margin,
count of first-block magnitudes strictly below it and error indices.
Require the positions above. Keep logs outside Git.
