# 604gj · Added paths leave the same 25 wrong bits

December 30, 2026 · Sindri · P0 I01 / R03 · Preliminary rejection

[Plan](geometry604gi-results.md#next-check-604gj) · [Replay](offsets604gj.py)
· [Tests](test_offsets604gj.py) · [Receiver](../../third_party/m110-modem/src/m110d/appd_walsh.h)

**Reject these additions.** On 4801966 every arm in both frames
returned exactly the same wrong word at index 2. All seven prior
exact-training controls remained exact in each frame. No blind
receiver setting, payload gain or ARM candidate follows.

## 4801966

Keep the original selections and add the named offsets at both
symbols 17 and 33, indexed from zero. Use the exact training
word with stored correlations. Ranks count one plus the number
of labels strictly above truth. They agree between frames on
this case. Each margin is truth minus the original 25-bit rival.
The [direct and bit scores](symbols604ge-results.md) have different
scales. A negative number favors the wrong word.

| Added | Ranks at 17, 33 | Native direct | Native bit | Flat direct | Flat bit |
|---|---|---:|---:|---:|---:|
| None | 2, 2 | −75.441 | −822.015 | −91.006 | −803.146 |
| +2 | 2, 3 | −96.252 | −863.346 | −111.331 | −849.294 |
| +3 | 2, 2 | −112.722 | −900.003 | −128.798 | −882.291 |
| +4 | 2, 2 | −24.162 | −745.829 | −35.528 | −717.391 |
| All three | 2, 3 | −82.254 | −885.966 | −93.645 | −862.314 |

The combined arm adds 55 distinct symbol and offset selections
over the ten signals. Five of the possible 60 were already used.
Across 80 paired word comparisons (ten signals, four additions,
two frames) only flat 4808152 changed, with +2 alone and all
three. Both outputs became identical to the native wrong word.
The distance to truth fell from 23 bits to 22 while the output
changed in 23 positions. No correct word resulted.

## Reverse check

On 4808288 remove all seven side selections at positions 22, 33
and 35 only. The correct labels fall from first at all three
to ranks 3, 2, 3 native and 2, 2, 3 flat. The decoded word
remains identical and correct in both frames. Losing the entire
side mask [cost 23 bits](center604gh-results.md). The three
interior positions alone do not explain that loss.

## Reproduce

Use [604fy setup](frames604fy-results.md#reproduction) and its
optional archive arguments. This run used the ten saved arrays.
The independent soft input calculation and original replay gave
the same words in all 102 rows including baselines and reverse
checks. Unchanged mask rows retained their original metrics.
The frames and edits share observations. Positions were chosen
after inspection. No field rate can be estimated.

~~~sh
python3 -B -m unittest test_offsets604gj test_geometry604gi test_center604gh test_symbols604ge
python3 -B offsets604gj.py
~~~

All 11 targeted tests passed. Require exact identities, counts
and ranks, with margins within 0.001. Arm 234 denotes all three.

## Next check 604gk

Sindri · P0 I01 / R03. On the same fixed second-pass inputs
force the two transmitted coded bits at symbol 17, at 33, then
at both, leaving every other bit score unchanged. For 4801966
and all controls decode the best legal closed path and verify
the constrained labels and original score gap directly. A
strictly better rival sharing both labels rules out any local
score change confined to these positions with other scores
fixed. If truth instead wins, measure the required score change.
Use transmitted labels only to bound feasibility.
