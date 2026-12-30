# 604hi · The ranking reverses when the training source changes

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnosis

[Plan](challenge604hh-results.md#next-check-604hi) · [Analysis](source604hi.py)
· [Tests](test_source604hi.py)

**On 4800326 the correct word now survives more paired edits
than the five-bit error at all three ranks.** The initial
[comparison](challenge604hh-results.md) gave 6 versus 22.
The other sources give 17 versus 11, 13 versus 11 and 16
versus 5. The full word compared within each row never changes.
This shows source dependence. It does not validate a filter.

## Paired edits at three source ranks

For each selected output word, collect the N original training
indices that gave that word in both views. Use zero-based ranks
floor(k N / 4) for k = 1, 2, 3. None was the first shared source.
At each index edit each bit of the training word separately and
require the selected output word to beat the best competing
path by more than 1e−8 in both views on the same edit.

| Input | Output errors | N | Source indices | Native wins | Flat wins | Paired wins |
|---|---:|---:|---|---|---|---|
| 4800326 | 0 | 438 | 386, 748, 1101 | 20, 13, 18 | 19, 22, 30 | 17, 13, 16 |
| 4800326 | 5 | 146 | 249, 662, 1113 | 11, 13, 6 | 20, 21, 10 | 11, 11, 5 |
| 4903911 | 13 | 265 | 373, 791, 1173 | 18, 10, 10 | 14, 11, 14 | 10, 7, 6 |
| 4808144 | 0 | 1536 | 384, 768, 1152 | 40, 40, 40 | 40, 40, 40 | 40, 40, 40 |
| 4903925 | 0 | 1536 | 384, 768, 1152 | 40, 40, 40 | 40, 40, 40 | 40, 40, 40 |

No ties. Minimum correct minus maximum wrong paired counts
were 6, 2 and 10 within ranks and 2 across ranks. These are
five selected words on four signals. One signal supplies
every nonsingleton correct comparison. Other wrong words
remain untested and the missing word on 4903911 is still absent.

## Reproduction

Use [604hd setup](spectral604hd-results.md#reproduction).
The analysis used stored observations. Require exact counts.
All 21 targeted checks passed.

~~~sh
python3 -B -m unittest test_source604hi test_challenge604hh test_recur604hg test_expand604hf test_training604he test_margin604go test_teacher604gd test_spectral604hd
python3 -B source604hi.py
~~~

## Next check 604hj

Sindri · P0 I01 / R03. Keep the three ranks and count definition
fixed. Challenge separation on the ten earlier 604fy observations
separately. Within each signal take the most frequent shared
wrong word and the correct shared word where present with at least
four votes each, breaking vote ties lexically. Report absent and
ineligible cases. Require every eligible correct count strictly
above every eligible wrong count within each rank and overall.
Also check the observed 604hi boundary of at least 12 paired
wins. No tuning, pooling or change to delivery.
