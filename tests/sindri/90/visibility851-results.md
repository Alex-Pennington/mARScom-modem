# 851 · A passing wrong byte precedes record failure by 690 ms of input

December 29 · Sindri · P0 I22-O · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/57bbe5ee39aa0b1146fa58e2a88e3df24703df94/SINDRI_STATUS.md)

**Confirmed at the stock block API.** On 8500101 and disjoint
8510101, bit 1799 was wrong when the caller took passing record 9
at sample 379680 (7.910 s). Byte 224 was the only affected earlier
byte. Record 10 failed at sample 412800 (8.600 s). Both messages
were finally rejected. A decision after record 9 cannot prevent
that exposure. This is input duration, not execution latency or
evidence that an application consumed the bytes.

| Unmarked step | Sigma | First wrong bit | Errors in records 9 / 10 | Final stream errors |
|---|---:|---:|---|---:|
| 8500101 replay | 900 | 1799 | 1 / 89 | 90 |
| 8500102 replay | 9000 | 1800 | 0 / 66 | 66 |
| 8510101 fresh | 900 | 1799 | 1 / 75 | 76 |
| 8510102 fresh | 9000 | 1800 | 0 / 83 | 83 |

All four steps failed record 10. Both new intact controls accepted
exact prefixes. No invented stream end. The two sigma groups differ
in payload and noise draw, so the group split cannot establish cause.
Keep I22-O open. Cross noise levels within the same payload and draw,
then constrain bit 1799 through full history. The [850](unmarked850-results.md)
offline replay has to run before returning record 9 on the exposed case.
No proposed change to the native path.

## Reproduction

Use the [850 setup](unmarked850-results.md#reproduction) and run

```sh
python3 -B "$p/visibility851.py" "$d/build846" "$d/build847" "$d/850"
```

The [checker](visibility851.py) independently constructs PCM, verifies
sample hashes and compares each early record, pass flag, final payload
and verdict across the two callers of 7277795. Require the table and
input positions exactly. Count replays separately from disjoint cases.
