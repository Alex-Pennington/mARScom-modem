# 795 · An intact 300S end marker can suppress repair before release

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/463e37a66b73c11b2d2a5f039402f1bf1543fdd5/SINDRI_BACKLOG.md)

**Preliminary. The frozen replay misses both accepted 239-byte
steps.** Four turns at that length had a marker at 1912 after 11
blocks. The replay returns before window 9 and leaves 174 wrong
payload bits including 87 in two passing final records. All four
selected intervals were at least 90 positions wide. Evaluating
them separately at that same horizon restored each payload, kept
the marker and changed no previously released bit. This isolated
trial assumed the window. It is not a new receiver or a live gain.

| Seed | Bytes | Step errors file / stream / replay | Ramp errors file / stream / replay |
|---|---:|---|---|
| 7950201 | 239 | 19 / 31 / 31 | 40 / 44 / 44 |
| 7950201 | 240 | 29 / 48 / 0 | 28 / 36 / 0 |
| 7950202 | 239 | 25 / 56 / 56 | 14 / 43 / 43 |
| 7950202 | 240 | 25 / 53 / 0 | 32 / 66 / 0 |

All steps passed and all ramps failed on both paths. All eight
intact/dip controls passed exactly. For 240 bytes the marker cannot
be complete after 11 blocks, so replay tried window 9 before release.
On 7950202 the 240-byte step had wrong passes in both records 9
and 10. The 240-byte ramp on that seed emitted 270 bytes without
stream EOM. Keep it excluded. All lengths and positions here are
separate from #95. The two lengths share the first 239 bytes and
noise within seed, but the waveforms differ. Evidence for the
ordering effect comes from comparing trials on the same 239-byte
inputs. There are two independent payloads.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/early795.py . ../cluster783
```

[Driver](early795.py) uses [794 checks and columns](order794-results.md#reproduction)
with a 182400-sample shift and sigma 900. Require 16 rows and
the table above. Next test a marker-preserving trial at the last
release on independent inputs. Require no changes to earlier
records, no displaced markers and no new errors or exact losses.
