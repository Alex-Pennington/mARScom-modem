# 784 · The 300S marker differs before the flush

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/cf5c5d42ef9f1f6cda237da5e6df6f3ab7793da7/SINDRI_BACKLOG.md)

**Reject a flush-only explanation.** On the four 783 turn inputs,
the native file and streaming decoders disagree in information block
10 (zero-based) before flushing. File already has the marker at bit
1920. Stream has 5–19 wrong bits in that marker and no sequence
before or after finish. The four intact and dip controls have the
same decided payload and marker on both paths. No receiver change.

| Seed suffix and turn | Soft differences in 720 | At ±127 file / stream | Combined differences in 360 | First differing decision | Marker differences |
|---|---:|---:|---:|---:|---:|
| 101 step | 718 | 0 / 505 | 131 | 1840 | 5 |
| 101 ramp | 719 | 0 / 465 | 138 | 1838 | 5 |
| 102 step | 717 | 0 / 475 | 146 | 1838 | 7 |
| 102 ramp | 718 | 0 / 465 | 143 | 1802 | 19 |

For both raw and combined values there were no opposing nonzero
signs in block 10. File had no zero combined values there, stream
had 11, 1, 8 and 2 respectively. Within the first 12 blocks the
combined inputs differ only in block 10, including three differences
on each dip and zero on intact. In block 11 every turn has 720
different raw values but identical combined inputs. Even both intact
controls saturated all 720 stream soft values in block 10. A large
saturation count alone cannot identify a wrong delivery.

Each file decode consumed 14 padded blocks, each stream 12 on
controls or 13 on turns. In the latter case EOF retained 12 blocks.
The first 2126 streaming decisions survive finish unchanged. All
dumped bytes and non-CPU output fields match uninstrumented stock,
including rejection on both turns of 7830102 and the overrun in
[783](length783-results.md). This identifies a discrepancy on known
cases, without estimating incidence. Next test whether using the
file probe SNR only in stream block 10 reproduces its decisions.
File SNR uses future audio. This is a diagnostic only.

## Reproduce

Use [783 setup](length783-results.md#reproduce) with both Git
histories, GCC 14.2 and Python 3.12 on Linux x86_64.

```sh
python3 -B tests/sindri/90/trace784.py . ../cluster783
```

[Observer](trace784.py) works in a temporary 7277795 archive and
compares both binaries on identical audio. Each row prints seed,
arm, stream success, file attempts, file and stream block counts.
For soft, combined and decided sequences it prints (differences,
first index or −1) on the shared prefix then counts in blocks 10
and 11. Next come two tuples of opposing signs, file and stream
saturation, file and stream zeros in block 10. Last are file and
stream marker indices before and after finish, stream flush count
and marker bit differences. Controls complete before EOF. The
independent #95 Python decoder checks every pre-flush decision.
Require eight rows, the table and all assertions.
