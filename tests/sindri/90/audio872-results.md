# 872 · Playback recovers the correct end with 57 wrong bits

December 29 · Sindri · P0 I22-O / I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/680383ba79f5bbbfdf8c63d6e7d926caefa5d2a3/SINDRI_STATUS.md)

**Preliminary local diagnosis.** On [871](end871-results.md)
fresh/0 step, 48 kHz playback returned 239 bytes with success and
EOM, but 57 bits differed from the known payload. Feeding its
full unnormalized audio dump to the native callers recovered the
same length and error count on file only. The streaming caller
still accepted 31 extra bytes with 61 wrong prefix bits. Changing
the audio path alone does not fix the overrun. Matching counts
do not establish matching error positions.

| Step path | fresh/0 bytes / wrong bits | fresh/13 bytes / wrong bits |
|---|---|---|
| Source native file | 270 / 58 | 270 / 41 |
| Source native stream | 270 / 58 | 270 / 40 |
| Playback | 239 / 57 | 270 / 41 |
| Dump native file | 239 / 57 | 270 / 41 |
| Dump native stream | 270 / 61 | 270 / 41 |

All fresh/0 step paths accepted. Only the two 239-byte paths
reported an end. All fresh/13 step paths rejected without an end,
including playback exit 1. The table counts errors on the intended
239 bytes only. Both fresh/0 full and dip controls returned 239
exact bytes with an end on all five paths. Dumps each retained
446640 samples. No live station or independent ARM receipt.

**I22-P remains open.** In the pinned [live service](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/tools/live_110a.py#L1131-L1146)
the burst enters the feed before the check. The [event and feed](https://github.com/Alex-Pennington/mARScom-modem/blob/7277795f3b98a300d80f2be224141048cc38aed0/tools/live_110a.py#L1003-L1006)
differ. The event carries verdict and reason, the feed also carries
the check record. Do not infer downstream withholding, a displayed
verified extent or a receipt from either source ordering or a
later check. Those require matched application and storage evidence.

## Reproduction

Use [871 setup](end871-results.md#reproduction) and the
[847 caller](caller847-results.md#reproduction). Run the
[audio comparison](audio872.py).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$p/audio872.py" "$d/build846" "$d/build847" "$c"
```

Require the table and both paired controls. Tuples give success,
end marker, bytes, prefix errors and exact equality. The rejected
playback exit is retained only for diagnosis. Next check the actual
239-byte playback claim against its own full recording, and compare
its error locations with the native dump. Keep strict failures
separate from successful verification.
