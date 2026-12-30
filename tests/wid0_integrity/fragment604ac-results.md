# 604ac · The flat phase trial corrupts an incomplete output during refinement

December 30 · Sindri · P0 I03 / I01 · [Frozen fragment check](arm604ab-results.md#next-check-604ac).
**Locally reproduced on Linux x86_64.** This confirms the reported
fragment regression in the rejected experimental arm. The original
and instrumented [604ab builds](flat604ab-results.md) gave identical
waveform bytes and normalized output records for each of four
selected inputs. No independent Pi receipt regrade.

| Seed · SNR | End status both | Returned bits | Stock errors | Flat errors |
|---|---|---:|---:|---:|
| 29126423 · −3 | incomplete | 40 | 0 | 21 |
| 29126423 · +8 | exact | 384 | 0 | 0 |
| 29126421 · −3 | incomplete | 0 | unavailable | unavailable |
| 29126424 · −3 | incomplete | 120 | 0 | 0 |

On 29126423 at −3 dB, first-word mean correlation 0.273456.
Both first passes had 14 errors. Stock refinement corrected all
14. Flat refinement left 21 errors. Subsequent recovery did not
alter those counts. Both stopped when first and refined decisions
disagreed on the next weak word (0.193975). Neither delivered a
completed message. This is output damage despite identical status.
The high control uses the same seed. On 29126421 both stopped before
first-word refinement (0.233917). On 29126424 both corrected 24
errors in word 2 and stopped on word 3 (0.225145). Keep compensation
and the weak stop. Do not count fragments as deliveries.

Run the [diagnostic](fragment604ac.py) from repository root with
the [604ab prerequisites](flat604ab-results.md#public-reproduction).
Use a new directory outside Git. Require exact counts, correlations
within 0.000001 and paired equality against the frozen comparison.

~~~sh
D=$(mktemp -d)
python3 -B tests/wid0_integrity/fragment604ac.py "$D"
~~~

## Next check 604ad

Trace only the four low-SNR shared wrong deliveries on 29126412,
29126415, 29126416 and 29126417 plus 4804272 (control2). Require
unchanged waveform, normalized outputs, endpoints, and error totals
24, 50, 16, 21, 24. Identify every wrong word and the earliest
wrong stage. Check whether any exact word was lost after the first
pass or refinement. Keep raw traces outside Git.
