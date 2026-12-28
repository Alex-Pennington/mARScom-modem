# 691 · Using repeat agreement to locate a sign reversal

December 28 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5e4d0f4469f61faa6cecde9262448fdfd26a3984/SINDRI_STATUS.md)

**Preliminary retrospective result.** On all twelve 300S phase changes
from [689](shift689-results.md) and [690](joint690-results.md), this
shadow removed all 378 wrong decisions through bit 865. All twelve
intact and dip controls stayed unchanged. No changes to earlier records,
no introduced errors. This includes the three misses of the prior
selector. Bit 868 of 6900103 is outside the observation. These inputs
informed the design. They cannot establish a delivery gain.

## Principle

The two repeats represent the same coded bit. If an interval includes
exactly one copy, reversing it exchanges agreement and disagreement.
Use the weaker absolute observation as weight, positive for matching
signs and negative for opposing signs. This equals half the change in
the sum of absolute combined observations on reversing the interval,
before limiting. Neither payload nor decoded decisions select the region.

Search all contiguous intervals up to 720 positions in the two blocks,
including empty. Minimize the sum of those crossing weights, earliest
start then earliest end for ties. Apply the 90-position minimum only
after selection. The [checker](agreement691.py) tests incremental scores
against direct enumeration on 80 short vectors. Replay as in 690.

| Offset | Clean step / ramp | Noise step / ramp |
|---|---|---|
| +25 ms | [520,672) / [561,706) | [520,735) / [559,811) |
| +100 ms | [618,823) / [657,858) | [618,804) / [652,829) |
| +150 ms | [678,877) / [700,891) | [678,885) / [707,891) |

Truth entered restoration of the older 689 logs, checked against native
inputs. The 690 logs contain raw observations. Twelve exact controls gave
ten empty intervals and two shorter than three positions. A reversal
of both copies is invisible in isolation. Long or complementary intervals,
independent noise and multiple changes remain risks. Search cost,
commit timing and propagation beyond this snapshot remain unmeasured.

## Reproduction

After [690](joint690-results.md#reproduction), run
`python3 -B "$p/agreement691.py" "$d/689" "$d/690"`.
Expect the intervals and counts above. Columns are seed, arm, score,
bounds, action, prior error count, residuals by region, new wrong bits
and total changed bits. No new decodes of waveforms or changes to stock.
