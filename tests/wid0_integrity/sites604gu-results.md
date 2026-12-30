# 604gu · Changing symbol 16 alone creates all three shared errors

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](disjoint604gt-results.md#next-check-604gu) · [Analysis](sites604gu.py)
· [Tests](test_sites604gu.py)

**Reject choosing a common subset of these three whole-site
edits.** The only gain on 4801458 requires both 16 and 19.
Every subset containing them loses the original exact
agreement there. Adding the site 16 fingers alone changes
each of the three exact pairs into a shared wrong word.
This is a diagnostic of word proposals, with no output change.

## All eight subsets on matched training indices

Hold the [604gt](disjoint604gt-results.md) observations and
training proposals fixed. Change each site's entire set of
extra fingers together. All 230 baseline and full-edit pairs
matched the previous replay byte for byte. The table counts
preserved exact pairs among the three direct losses and
retained gains among the 227 new correct agreements.

| Edited sites | Preserved of 3 | 4801458 of 1 | 4900523 of 226 |
|---|---:|---:|---:|
| None | 3 | 0 | 0 |
| 16 | 0 | 0 | 122 |
| 19 | 2 | 0 | 88 |
| 16, 19 | 0 | 1 | 223 |
| 22 | 2 | 0 | 1 |
| 16, 22 | 0 | 0 | 118 |
| 19, 22 | 1 | 0 | 87 |
| 16, 19, 22 | 0 | 1 | 226 |

At 4801458 index 877 the shared wrong word from 16 alone
differs from the final one. The smallest edit producing that
final 21-bit error uses 16 and 22. Site 19 alone splits the
frames. On 4900523, indices 848 and 1145 give the same
14-bit rival from 16 alone and from the full mask. Site 22
alone also breaks agreement at 1145. A split counts as loss
of exact agreement even when one view is still correct.

These rows were selected by the full edit's outcome. The
26 additional losses to disagreement are outside this
diagnostic. The table cannot estimate a gain from deploying
a subset or establish safety on unchanged words.

## Reproduction

Use [604gt setup](disjoint604gt-results.md#reproduction).
This run reused its stored arrays. Require identical counts,
wrong identities and distances. Seven targeted checks passed.

~~~sh
python3 -B -m unittest test_sites604gu test_disjoint604gt test_margin604go
python3 -B sites604gu.py
~~~

## Next check 604gv

Sindri · P0 I01 / R03. Keep sites 19 and 22 fixed at each of
their four on/off combinations. Vary the seven extra offsets
at 16 independently. First screen all 512 configurations on
the three direct losses and the single 4801458 gain. Require
four exact agreements. If any pass, check the remaining 26
losses before checking 4900523 gains. Reject on any loss of
an original correct agreement. No promotion without disjoint
all-index and decision-level controls.
