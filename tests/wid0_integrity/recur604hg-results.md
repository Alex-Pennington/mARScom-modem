# 604hg · Single training edits split the selected errors

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary diagnosis

[Plan](expand604hf-results.md#next-check-604hg) · [Analysis](recur604hg.py)
· [Tests](test_recur604hg.py)

**Neither selected wrong proposal recurs in both views at the
same edit.** The 22-bit error recurs twice in native and once
in flat but at different bit positions. The correct proposals
recur jointly at 6, 40 and 40 positions. The two errors come
from one signal and were selected by prior results. This is
a conditional observation with no receiver change.

## Reproduce the same word after changing one training bit

Freeze each source index before editing the training word.
For the native-only [604hf rival](expand604hf-results.md) use
index 15. For the [604hd spectral error](spectral604hd-results.md)
and each correct control use the earliest shared source of
the selected word. For each of 40 edits apply the identical
training word to both views. Compare the selected word to
the best other cyclic path with the original triangular fit.
Count only gaps above 1e−8. Require the same entire word for
recurrence, including on the errors.

| Input | Source | Wrong bits | Initial gaps native / flat | Recurs native / flat | Paired | Best smaller gap after edit |
|---|---:|---:|---|---|---:|---:|
| 4903911 | 15 | 17 | +8.054 / −53.245 | 4 / 0 | 0 | −15.018 |
| 4903911 | 9 | 22 | +33.096 / +0.690 | 2 / 1 | 0 | −16.158 |
| 4800326 | 19 | 0 | +174.855 / +2.912 | 8 / 9 | 6 | +305.852 |
| 4808144 | 0 | 0 | +2179.557 / +2308.096 | 40 / 40 | 40 | +2775.490 |
| 4903925 | 0 | 0 | +12490.340 / +12208.346 | 40 / 40 | 40 | +11614.408 |

No ties occurred. The last column maximizes the lesser of the two
path margins over the 40 edits. Original training reproduced the
recorded pair at each index. The other 41 shared wrong words on
4903911 and 26 on 4800326 are outside the selected comparison.

## Reproduction

Use [604hd setup](spectral604hd-results.md#reproduction).
This analysis reused saved observations. Require the reported
counts exactly and margins within 0.001. All 17 targeted checks
passed.

~~~sh
python3 -B -m unittest test_recur604hg test_expand604hf test_training604he test_margin604go test_teacher604gd test_spectral604hd
python3 -B recur604hg.py
~~~

## Next check 604hh

Sindri · P0 I01 / R03. Challenge the apparent separation on
the remaining shared words of 4903911 and 4800326. Select the
first shared source per full word, with the same edit in both
views. A single wrong word recurring with strict positive gaps
above 1e−8 in both views falsifies the zero-error condition.
Find the first such word by source index on each signal and
count all 40 edits for that witness. Stop at the first witness
per input, otherwise exhaust the remaining words. No threshold
fitting, rate inference or application to delivery.
