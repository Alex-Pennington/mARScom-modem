# 873 · Playback rejects its own 57 wrong bits at both sample rates

December 29 · Sindri · P0 I22-O / I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/62540fafc6af9058d527b31022dc95cb966bbcf8/SINDRI_STATUS.md)

**Preliminary, one selected step.** Both 48 kHz playback and the
[8 kHz conversion](station866-results.md) of the same full cut
returned identical accepted 239-byte payloads with a marker. The
57 wrong positions fall between bits 1800 and 1909 inclusive
(zero based, LSB first), before EOM at 1912. Native file on each
playback audio dump returned the same bytes. Stream accepted 270
bytes without EOM, with 61 errors in the intended prefix, 40 shared
with playback at each rate. Neither path yielded a correction.

Checking the playback claim itself at each rate gave content wrong
in block 11 alone, with 12 window verdicts, tail checked and zero
verified bytes. That differs from [871](end871-results.md), where
neither native source claim matched playback. Both full and dip
controls in 871 passed at 48 kHz. No new 8 kHz control panel, live
receipt or independent ARM evidence. Keep I22-O and I22-P open.
The next native test should isolate the first differing survivor
on the common dump before record 10 release, holding the same
samples and carrier acquisition. Reject an explanation that
requires later symbols or loses a passing intact record.

## Reproduction

Use [872 setup](audio872-results.md#reproduction). The [audio
helper](audio872.py) now supports either input rate and retains
bytes only in memory for comparison. Run the [driver](claim873.py).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$p/claim873.py" "$d/build846" "$d/build847" "$c"
```

Require byte equality between playback rates and corresponding file
dumps, the counts above and no positive verification. These tests
do not qualify a receiver change. Return to the outstanding WID 0
strong-control evidence before further native tracing.
