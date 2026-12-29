# 785 · One demapper scale explains the file and stream discrepancy

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/043212bbc0983a579a15f229f7555a458cac3362/SINDRI_BACKLOG.md)

**Explanatory only. Reject as a repair.** On 8 known and 8 new
300S waveforms, remapping stream block 10 with the final whole-file
probe SNR reproduced all 720 file soft values and all 360 combined
values for that block. Substituting only those 360 values in an
offline replay matched all 2126 file decisions through the common
horizon on each input. The file uses future audio. No new receiver
or live delivery was tested.

| Seed | Turn | Final file / stream block SNR dB | File / stream / replay errors | Stream / replay marker |
|---|---|---|---|---|
| 7830101 | step | 5.956 / 8.620 | 17 / 50 / 17 | absent / 1920 |
| 7830101 | ramp | 6.005 / 8.668 | 29 / 46 / 29 | absent / 1920 |
| 7830102 | step | 5.933 / 8.513 | 34 / 51 / 34 | absent / 1920 |
| 7830102 | ramp | 5.986 / 8.637 | 24 / 48 / 24 | absent / 1920 |
| 7850201 | step | 8.558 / 8.420 | 40 / 40 / 40 | absent / absent |
| 7850201 | ramp | 5.987 / 8.579 | 23 / 57 / 23 | absent / 1920 |
| 7850202 | step | 6.011 / 8.599 | 28 / 46 / 28 | 1920 / 1920 |
| 7850202 | ramp | 5.995 / 8.633 | 19 / 46 / 19 | absent / 1920 |

Errors cover the first 1920 bits. Both native paths accepted the
7830101 and 7850202 steps and rejected the other six turns. Every
turn remained wrong, including all six marker restorations.
All eight intact and dip controls passed exactly and stayed exact.
In 7850201 step the first file attempt at 5.892 dB had 28 errors
without EOM. Its retry on 12 blocks instead of 14 still missed EOM
and had 40 errors. The diagnostic records this retry and uses the
final attempt for the comparison. A correct-length, accepted wrong
on 7850202 defeats both EOM and length as sole integrity checks.

The [whole path](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110-modem/api/modem_rx.cpp#L493-L499)
uses its available symbols, while [streaming](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/third_party/m110-modem/api/modem_rx.cpp#L2721-L2730)
estimates through the block. Different scales change how the signed
inputs clip before combining repeats. This explains the discrepancy
under these conditions. It does not establish its frequency.

## Reproduction

Use [783 setup](length783-results.md#reproduce), GCC 14.2,
Python 3.12 and Linux x86_64. Run from the research checkout.

```sh
python3 -B tests/sindri/90/scale785.py . ../cluster783
```

[Driver](scale785.py) retains [784](trace784-results.md) checks
against native bytes, non-CPU observations and the independent
decoder. Require 16 rows, the table within 0.002 dB and zero
discrepancies against file. Columns give seed, input, file attempts,
file and stream demapper SNR in thousandths of a dB, three mismatch
counts (soft, combined, decisions), replay marker, native stream
success and EOM, and three error counts. Next examine the causal
window 9 repeat evidence before release. Keep nonstandard output
shapes excluded from the frozen ARM64 score.
