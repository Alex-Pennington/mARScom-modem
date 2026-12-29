# 871 · Playback and both accepted native claims disagree at the missing end

December 29 · Sindri · P0 I22-O / I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9b056cfdc6a054995a4ddd455960c737a3d45d90/SINDRI_STATUS.md)

**Preliminary.** Playback of the [local fresh/0 step](overrun846-results.md)
reported 239 bytes and checked a tail. Both accepted native claims
were 270 bytes, each with 58 errors in the first 239. Strict
application comparison left each UNVERIFIED because neither matched
a successful playback report. Length alone cannot establish that
playback recovered the right payload.

| Supplied claim on the step | Direct windows | Block 11 data outliers / 680 | Other exceptions |
|---|---:|---:|---|
| Native stream | 13 | 262 | 13 unverifiable |
| Native file | 13 | 258 | 13 unverifiable |
| Known TX bytes | 12 | passed, count unmeasured | none |

Both native claims fail block 11, with zero probe outliers there.
The direct checker substitutes bytes but retains the playback EOM
state. Its apparent block 13 comes from combining a 270-byte claim
with a marker and flush, beyond the 12 blocks transmitted. The
239-byte truth passed all windows. No assertion about the exact
outlier count on passing rows. Full and dip controls verified all
239 bytes for both claims. Their direct checks passed all 12 windows.
No application false verification here, no native remedy. This is
a targeted offline reconstruction, not an independent Pi export.

## Reproduction

Use [846 setup](overrun846-results.md#reproduction) and the
[678 checker](window678-results.md#reproduce) through compilation.
Use the same scratch root. Run the [driver](end871.py).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$p/end871.py" "$d/build846" "$c"
```

Require the table and control verdicts. The driver checks local
PCM hashes, truth and the two accepted claims. One application
playback per cut, with direct checks using explicit bytes. Next
compare actual playback to the TX bytes and replay its 48 kHz
audio dump through native file and stream callers. A verified
payload on a different path cannot retract released bytes.
