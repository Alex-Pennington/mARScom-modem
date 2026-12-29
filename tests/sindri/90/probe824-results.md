# 824 · Prior probe error fails on the late 150S rival

December 29 · Sindri · P0 I22 · [Frozen scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1e8b82aa66d79b54925e700f696491a3a856bfad/SINDRI_STATUS.md)

**Reject this ranking signal.** At the twelve [late rival](rival821-results.md)
positions on 8120104, prior normalized probe error failed to rank wrong
repeat signs above correct signs at all three timings. Higher means worse.
Each comparison awards half for a tie. The last column compares only
repeats of the same coded bit. These correlated counts describe one
selected payload and cannot estimate population error rates.

| Timing | Wrong / correct / zero | Pooled AUC | Within-bit AUC |
|---|---:|---:|---:|
| Early | 18 / 30 / 0 | 691/1080 | 34/68 |
| Center | 15 / 32 / 1 | 494/960 | 35/58 |
| Late | 26 / 22 / 0 | 563/1144 | 26/60 |
| Each matched pure | 0 / 48 / 0 | undefined | undefined |

The [observer](probe824.py) traces the streaming decoder on offline
inputs. Two base-64 digits identify each air index through the native
deinterleaver. The [checker](check824.py) independently maps index j to
row 9j mod 40 and column (floor(j/40) − row) mod 18. All 4,320 labels
and repeat values matched. For data frame f = 252 + floor(air index/20),
use the last scored DFE probe ending at or before symbol 40f. Divide
summed error by measured reference energy (within 0.01 of 20). The last
two frames per block lack training probes, so 2/48 observations per arm
use an older probe. Exclude zero soft values. All prior records including
PCM matched after removing added fields. Pure arms retained all 720
correct signs and exact file and stream outputs. No decoder edits, timing
claims or validation of a candidate.

## Reproduction

Use [822 setup](repeats822-results.md#reproduction) including the verified
822 records. Match the table exactly.

```sh
python3 -B "$p/probe824.py" . "$job" > "$d/824"
python3 -B "$p/check824.py" "$d/824" "$d/822"
```

Next compare the trailing probe available at block commit and the
negative absolute repeat value. Require both pooled and within-bit
AUC above 1/2 at each noisy timing before testing transfer.
