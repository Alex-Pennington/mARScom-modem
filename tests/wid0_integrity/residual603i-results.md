# 603i and 603j · Why the three remaining reproduction shifts survived

December 29 · Sindri · P0 I01 / R04 · preliminary.
[603h](adjacent603h-results.md) misses two mechanisms. Keep the positive
evidence requirement and all existing protection. No wider study yet.

[603i](residual603i.py) checks zero-based word 1 using first-pass
training. All other payload words on the three unresolved shifts were
exact. Native soft values reproduce within 1e−10 and the native second
decision matches bit for bit. The last two columns force one neighbor
throughout the word, before recovery. They cannot establish delivery.

| Seed suffix and shift | First → refined → final errors | Quality | Left / right prediction improvement | Recovery on word | −1 errors | +1 errors |
|---|---|---:|---|---|---:|---:|
| 107 − | 20 → 28 → 28 | .258090 | −330 / −2232 | no | 0 | 19 |
| 107 + | 12 → 0 → 0 | .283278 | −3216 / 3653 | yes | 17 | 0 |
| 113 − | 22 → 22 → 22 | .254766 | 4136 / 237 | no | 0 | 14 |
| 114 + | 10 → 18 → 19 | .258342 | −2268 / 1817 | yes | 18 | 0 |
| 114 − | 18 → 22 → 16 | .291333 | 1713 / 68 | yes | 0 | 0 |
| 114 unmoved | 0 → 0 → 0 | .373180 | −1883 / −731 | no | 0 | 0 |

Suffix 107 means 29120107. Both predictions lose to zero on 107 negative.
By contrast, the repaired negatives 102, 104 and 113 have positive left
scores 3678, 852 and 4136. Both 114 shifts have positive evidence but
alternate-family wins exclude them from 603h.

## Does native waveform ranking suffice?

[603j observer](shadow603j.py) independently chooses the positive
neighbor with largest predicted improvement. It evaluates that word
after native selection and never inserts it into the list. The proposed
word was exact on both 114 shifts and the 107 positive control. The
observer preserved all delivered bytes. The [603f count](state603f.py)
uses the native soft inputs for closed-state ranks.

| Case | Proposed offset | State rank | Copies in list including extra refined word | Nearest of top 8 in bits | Proposal score | Native winner |
|---|---:|---:|---:|---:|---:|---:|
| 114 + | +1 | 602 | 0 | 15 | .09637799 | .10055538 |
| 114 − | −1 | 612 | 0 | 13 | .11400221 | .11079365 |
| 107 + | +1 | 9 | 2 | 0 | .10803465 | .10803465 |

Width 24 and two-bit expansion cannot reach either missing word.
Even offering the correct word leaves positive 114 behind by 0.00417739.
Negative 114 would beat the recorded winner by 0.00320857 in a direct
comparison. A new search could change its finalists. Reject list supply
alone as an explanation for both. No receiver or acceptance change.

## Reproduction

Use the [603c setup](train603c-results.md#reproduce) and existing 603c,
[603d](mirror603d-results.md#reproduction) and [603g](width603g-results.md#reproduce)
capture directories as OLD, FRESH and NEW respectively. From root use

```sh
export OPENBLAS_NUM_THREADS=1
D=$(mktemp -d)
python3 -B tests/wid0_integrity/residual603i.py "$OLD" "$FRESH" "$NEW" "$D/residual" capture
python3 -B tests/wid0_integrity/shadow603j.py "$NEW" "$D/residual"
```

Omit capture when reusing the four residual traces. The measured run
reused the same scratch transmitter and 603c observer. Require exact
counts, prediction improvements within 0.51 and scores within 1e−8.

## Next diagnostic 603k

Before any wider trial, inspect 29120211, the sole independent #101 seed
wrong on both shifts, and its unshifted control. Use 29120206 negative as
a disjoint repaired control. Require reproduced delivery classes and word
indices before attributing any error. Test whether the 114 pattern repeats
on both signs, including recovery call and exact positive-score neighbor.
A single counterexample rejects transfer. No new delivery decisions.
