# 823 · Early and late 150S bursts require incompatible repeat weights

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/75e180bad625fe82acd8b12f007bd0ffe7808786/SINDRI_STATUS.md)

**Reject one common uncapped linear combiner for these six signals.**
On 8120104, each timing separately admits a truth-selected fit with a
positive minimum closed rival cost. The early and late cases together
rule out any common nonzero nonnegative four-vector. This concerns
rejoining paths inside coded block 7 on one synthetic payload. It
does not cover nonlinear or time-varying weighting, different equalizer
outputs, other payloads or final acceptance.

## Two-path proof

For each rival, its cost relative to truth equals the dot product of
the chosen weights with the four slot sums on differing coded bits.
The late [seven-bit rival](rival821-results.md) has vector
(−59, 29, −6, −48). A closed early rival found with search direction
(0, 43310, 35868, 20822) has vector (838, −747, 10, 1106).
Multiplying the late vector by 24 and adding the early one gives
(−578, −51, −134, −46). Its dot product is strictly negative for
every allowed weight vector, so at least one rival beats truth.

| Truth-selected weights | Early minimum | Center minimum | Late minimum |
|---|---:|---:|---:|
| 1, 1, 1, 1 | 186 | −9 | −84 |
| 16135, 31677, 34464, 17724 | 1426321 | 513504 | −1090868 |
| 0, 41236, 41834, 16930 | −11833050 | −7236698 | 6684 |

Only signs are comparable across different weight scales. All three
matched clean controls retained positive costs. The weights use known
truth for diagnosis. They have no proposed deployment or Pi submission.

## Verification

Use [822 inputs](repeats822-results.md#reproduction) and run

```sh
python3 -B "$p/slots823.py" "$d/822" "$d/813" "$d/812"
```

[Verification](slots823.py) checks the original observer inputs and
reuses [686](weights686.py) to find each rival in both directions and
re-encode its constituent differences. Require the table and integer
sum exactly. Next compare per-frame receiver probe residuals against
the four observations on the 12 late rival positions before proposing
any dynamic weighting. Preserve the early and centered contrasts.
