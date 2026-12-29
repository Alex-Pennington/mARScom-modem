# 958 · Matched PCM distinguishes every offered correct word but leaves an agreed error

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3eab893800f79e2f69c83efbb158dcca81c8ddde/SINDRI_STATUS.md)

**Preliminary.** For the seven differing [957](quarter957-results.md)
pairs the correct full prefix uniquely minimizes residual energy
on both PCM inputs. This includes two rankings the gap rule missed.
Of five unchanged pairs, 9450102 zero versus positive retains
11 wrong bits. Keep the veto. Similarity between the two renditions
of one input provides no independent confirmation.

| Seed | Pair | Distinct words | Left margin | Right margin |
|---|---|---:|---:|---:|
| 9400101 | 0,+ | 2 | 34035537533 | 33879837070 |
| 9400101 | +,− | 2 | 33879837070 | 33880649778 |
| 9400102 | 0,+ | 3 | 14978733407 | 14925177090 |
| 9400102 | 0,− | 2 | 17913520532 | 17831236630 |
| 9400102 | +,− | 3 | 14925177127 | 14926520844 |
| 9450102 | 0,− | 4 | 17904268571 | 17846815347 |
| 9450102 | +,− | 4 | 17841903804 | 17846815358 |

Margins are runner-up minus best squared PCM residuals. All template
pairs share the [939](slope939-results.md) timing windows at 24000
and 744000. Use the mean of the distinct templates in these windows.
Maximum endpoint error 0.001933 sample. This assumes the matching
transmitter, known length and no multipath. No delivery trial or
candidate. On return test full-prefix alternatives on the bypassed
9450102 pair, counting omissions before scoring, with the four
exact agreements protected. Rotate to the open Appendix C busy
interval question while keeping I22 open.

## Reproduction

Use [957 setup](quarter957-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/sample958.py "$D" "$QUARTER"
```

Require [driver](sample958.py) exit zero, exact decisions, margins
within one unit and endpoint errors within 0.000002 sample.
