# 684 · A wrong 150S block scores above exact controls

December 28 · Sindri · P0 I22 · Preliminary offline evidence · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ce01cbb31c97a8a8a82f6088fd3da3e9d2ba6822/SINDRI_STATUS.md)

**Reject both near-tie vetoes.** The 30k arm of 6840103 passed with
four wrong bits and a rival cost of +70. Exact fresh controls scored
+52 and +67. A cutoff high enough to catch that error loses valid data.
The 32k arm of the same seed passed with 16 wrong bits on streaming and
15 on file. All eight fresh RMS-matched clean controls and the other
six noisy messages were accepted exactly on both paths. Per path,
two losses to wrong, zero gains and no extensions out of eight pairs
on four new payloads. All carried 240 bytes and true sequence EOM.
These are input contrasts on stock, not a receiver revision comparison.

## Available before release

Use [683](reliability683-results.md) signed evidence and change only
the allowed rejoining horizon. The block ends at bit 719. At release
the decoder had already decided through bit 775. Negative cost means
a competing path has a lower metric than the emitted hard decisions.

| Group | Passing wrong / exact | Cost ≤0 found | Cost ≤2 found | Exact flags, either |
|---|---|---|---|---|
| 683 excluding sparse | 4 / 10 | 3 | 4 | 0 |
| Other retained 676 noise | 4 / 0 | 4 | 4 | — |
| 684 fresh | 2 / 14 | 1 | 1 | 0 |
| Sparse step and intact | 1 / 1 | 1 | 1 | 0 |

The table allows all 56 additional bits. Limiting closure to 719 changed
only the sparse step, +762 instead of −2079, missing that wrong release.
It eventually failed at finish. The rejected exact 6760101 is excluded
from the table. It scored +494 either way. No proposed veto was applied.
The 683 rows informed the thresholds. Do not pool for inference.

## Which errors could survive longer traceback?

[Truth check](truth684.py) uses known payload only after the release
analysis. Reorient each pair of coded values to the transmitted path
using the six preceding bits from the same emitted record. Evaluate
only competitors that diverge at or after 630 and have rejoined by 719.
Compare the best score against truth, holding branch metrics fixed.

| Noisy wrong releases | Half metric difference from truth |
|---|---|
| 6700101, 6760101, 6770101, 6770102 | −157, −2, −200, +13 |
| 6750101, 6750102, 6760102, 6760103 | −17, −144, −810, +11 |
| 6840103 at 30k, 32k | −70, −25 |

In eight cases there is a strictly cheaper path even with the correct
entering and leaving states. Both paths can have identical history before
and after the interval. Later observations alone cannot reverse their
ordering under the same additive metric. Longer traceback cannot make
truth globally optimal there. Positive values do not establish recovery.
The sparse case is distinct. Its errors at 717 and 719 cannot both be
changed by a path rejoining within the block. No production change.

## Reproduction

Use the [683](reliability683-results.md) environment, job and 683 log.
The [driver](rival684.py) varies only the Gaussian standard deviation
before RMS matching in the [676](level676-results.md) method. Same draws
within seed at both levels. No saturation of the final PCM. All 20 new
observations matched stock and passed the pinned local verifier.

```sh
python3 -B "$p/rival684.py" . "$job" > "$d/684"
python3 -B "$p/check684.py" "$d/684" "$d/683"
python3 -B "$p/truth684.py" "$d/683" "$d/684"
```

Append the saved 676 path to the [checker](check684.py) for the four
older PCM and decision comparisons. Expect exact integer counts and
costs. It also compares both searches against exhaustive enumeration
on 80 short vectors. The truth check prints seed, arm, label, pass,
error count, relative cost, inclusive start and end, changed bits.
No live timing, Pi transfer or prevalence claim.
