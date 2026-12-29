# 603p · Local delay cannot separate partial damage from partial repair

December 29 · Sindri · P0 I20 · Preliminary. [Diagnostic](local603p.py)
after [603o](direction603o-results.md). No decision override. Limiting
the fitted lag to the native value or one sample either side within the
original grid gave the desired signs at all 22 previously seen proposals.
This restriction was chosen after observing those cases.

Challenge on changed primary W→W pairs with one proposed and vetoed
overwrite, equal correct end positions and different delivered bytes.
Exclude the x86 pilot. Of 130 qualifying pairs per architecture, take
the two largest bit improvements and two largest deteriorations, sorted
by signed error change then ascending ID, taking both ends. All eight
local replays match the normalized exports, with one changed block each.
Counts below compare stock with the endpoint-locked veto.

| Seed | Block | Errors before → after | Fixed | Added | Positive margins of 48 |
|---|---:|---:|---:|---:|---:|
| 4800491 | 1 | 30 → 4 | 27 | 1 | 19 |
| 4801823 | 1 | 28 → 4 | 25 | 1 | 2 |
| 4806255 | 0 | 5 → 24 | 3 | 22 | 1 |
| 4810282 | 4 | 8 → 27 | 4 | 23 | 2 |
| 4907717 | 3 | 24 → 1 | 23 | 0 | 0 |
| 4903381 | 0 | 26 → 5 | 22 | 1 | 0 |
| 4900245 | 4 | 6 → 25 | 4 | 23 | 0 |
| 4907378 | 1 | 6 → 29 | 2 | 25 | 0 |

**Reject as a general damage check.** No local lag gave a positive
margin on any of the eight. All four improvements remained, as did
all four deteriorations. On these four x86-origin cases even choosing
any of the 48 tested lags with hindsight cannot reverse a veto. This
bounds the fixed pair and scoring rule only. Both words are wrong on
all eight, so merely selecting between them cannot restore exactness.
These selected extremes give no estimate of population performance.

## Next check 603q

On 4907378 and 4900245 against 4907717 and 4903381, score the true
40-bit word offline alongside the fixed pair at native delay. Confirm
packing against both observed hypotheses. Check whether the true word
was visited and whether it beats both on fit and held-out prediction.
Separate search omission from score failure. Never feed truth into a
decision. Require unchanged outputs. Preserve all previous integrity
and recovery gates before considering any blind candidate.

## Reproduction

After [603o](direction603o-results.md#reproduction), in the same scratch

```sh
python3 -B "$PYTHONPATH/local603p.py" "$PWD/wid0-exports" neighbor603n direction603o local603p
```
