# 604hs · The branch check skips both damaged words

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](joint604hr-results.md#next-check-604hs) · [Build](kit604hs.py)
· [Joint scoring](joint604hs.inc) · [Paired screen](screen604hs.py)
· [Gate trace](gates604hs.py) · [Tests](test_screen604hs.py)

**Reject this implementation.** Exact messages remain 2/6.
The receiver corrects 22 bits of word 4 on 4908586 but the
message still has 23 wrong bits in word 2. On 4805684 it misses
the [possible 19-bit repair](joint604hr-results.md). No new
wrong, changed endpoint or exact loss occurred. No submission.

## Paired outcomes with normal end-marker processing

Compile stock and the trial in one temporary build. On the same
audio run stock first. Consider nonweak Short words with no
pending data, first-pass disagreement with the refined word
and no special recovery branch. Enumerate all 1,536 training
paths, retaining identical rescored words at the same path in
both views. Change the refined word only on [joint agreement](veto604hq-results.md).
Continue through the original release and marker checks.

| Seed | Endpoint in bits | Stock errors | Trial errors | Evaluated indices |
|---|---:|---:|---:|---|
| 4805684 | 352 | 19 | 19 | 4, 5 |
| 4908586 | 240 | 45 | 23 | 4, 5 |
| 4804745 | 272 | 6 | 6 | None |
| 4801625 | 264 | 0 | 0 | None |
| 4903594 | 456 | 17 | 17 | 8 |
| 4905346 | 192 | 0 | 0 | None |

Only 4908586/4 changed. Both arms matched endpoint and decoded
block count. Stock payloads matched 604hr. Total thread CPU rose
from 7.907 to 19.315 seconds, elapsed from 7.923 to 19.379 seconds.
The observed process high-water mark was 93,484 KiB for both
arms. It includes prior allocations and cannot isolate trial
memory. These local costs are descriptive only.

## Why the target words were skipped

A separate stock trace at index 2 shows the alternate final
symbol winning, no pending data and initial/refined disagreement
on both signals. Mean correlations 0.314549 and 0.266328 are
above the weak cutoff 0.25 but below 0.32. The special branch
measures delay. Both delays are zero. Neither calls recovery
or changes the ordinary refinement. The trace columns after
index and quality are alternate win, weak, pending, disagreement,
recovery change, delay measured and delay.

Use [604hr setup](joint604hr-results.md#reproduction). Run from
tests/wid0_integrity. Require the table and zero delays. All
11 targeted tests passed. Timing and peak memory vary.

~~~sh
python3 -B -m unittest test_screen604hs test_joint604hr test_veto604hq test_transfer604hp
python3 -B screen604hs.py
python3 -B gates604hs.py
~~~

## Next check 604ht

Sindri · P0 I01 / R03. Keep the 604hs exclusions for actual
recovery, weak and pending blocks. Allow scoring in the special
branch only when its delay has been measured as zero. Leave the
normal branch unchanged. Test the six paired inputs and verify
the native proposal counts and phase leads against 604hr.
Require a complete exact gain with no new wrong, exact loss,
worsened payload, changed endpoint or fragment. Before ARM
qualification test disjoint signal, clean and noise controls.
Report costs separately and keep the original receiver intact.
