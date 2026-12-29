# 864 · Re-encoding isolates the wrong record on unmarked 300S

December 29 · Sindri · P0 I22-O / I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/30a4bcabe50c2762b32c5e27f7b251dd3d921f39/SINDRI_STATUS.md)

**Preliminary.** On [8570102](pins857-results.md), native success
included 67 wrong stream bits. The direct checker flagged exactly
block 11 (zero-based record 10). Replacing only the supplied bytes
with padded truth on identical audio cleared the verdict.

| Supplied claim | Probe agreement | Data agreement | Data outliers / 680 | Block 11 |
|---|---:|---:|---:|---|
| Full stream | 0.978 | 1.000 | 0 | real |
| Step stream | 0.978 | 0.756 | 141 | NOT REAL |
| Step truth | 0.978 | 1.000 | 0 | real |
| Dip stream | 0.978 | 1.000 | 0 | real |

All four checks covered 12 blocks. Zero probe outliers in block 11,
all 11 other blocks real in each run. The threshold is 15 noise
powers. Clean and dip claims already match truth. This is evidence
for separation on one selected recording. It does not establish
application coverage, live protection, sensitivity or a decoder gain.

## Reproduction

Use [857 capture](pins857-results.md#reproduction) and the pinned
[678 checker build](window678-results.md#reproduce) in the same
scratch directory. Keep the original d and p variables. Only the
file RX, WAV TX and reencode_check.py are needed from the checker
build. No service or sockets. Run from the modem root.

```sh
python3 -B "$p/judge864.py" "$d/build846" "$d/build847" "$c" "$d/857"
```

The [driver](judge864.py) checks regenerated PCM against the capture
and each supplied claim against the checker header. Require the table
at printed precision, no other exceptions and the wrong block flagged
only for step stream. Next compare what the application actually
checks and returns on these same stream bytes and recordings.
