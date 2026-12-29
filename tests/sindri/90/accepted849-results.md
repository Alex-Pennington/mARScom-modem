# 849 · Longer traceback preserves all 16 accepted wrong bits

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ee4381fa25091381d18acd7ed80c7af21b180845/SINDRI_STATUS.md)

**Reject the short-history explanation for this 150S failure.**
At bit 641, the first error of the early scaled 8370102 stream,
paths constrained to the wrong bit strictly beat the best paths
constrained to truth. All 16 erroneous positions survived depth 36
and full history with no new positions. The gain trial and the paired
8370101 stock and trial remained exact. The file path still accepted
the same 16 wrong bits on 8370102. No new delivery counts or change
to the [unrestricted gain rejection](half835-results.md).

| Seed and stream | Bit 641 gap at 35 / 36 / full | Fixed event cost minus truth | Errors at all depths |
|---|---|---:|---:|
| 8370101 stock | 525 / 525 / 525 | 1282 | 0 |
| 8370101 gain | 886 / 886 / 886 | 1862 | 0 |
| 8370102 stock | −115 / −115 / −272 | −429 | 16 |
| 8370102 gain | 687 / 687 / 687 | 1576 | 0 |

Costs use [845 units](margin845-results.md). A negative fixed event
cost means flipping exactly the same 16 inputs at positions 641–667
beats truth on the observed soft pairs. The 22 changed coded
positions all fall within the first decision horizon. The constrained
gap compares two optimized paths, so it can differ from the fixed
event comparison. This is a post hoc diagnosis on two existing
signals. It cannot establish which repeats caused the sign reversal.

## Reproduction

Use the [838 log and binaries](content838-results.md#reproduction)
and [843 compiler setup](twins843-results.md#reproduction).

```sh
python3 -B "$p/accepted849.py" "$d/build831" "$d/838"
```

The [check](accepted849.py) reconstitutes just two scaled inputs,
compares PCM hashes, record 7 quality within 0.00001 dB, acceptance,
file and stream errors, and independently checks the online payload.
Require the exact table. Follow the 22 terms through repeat combining
and saturation after the higher-risk [300S overrun](caller847-results.md)
controls. No candidate or new submission.
