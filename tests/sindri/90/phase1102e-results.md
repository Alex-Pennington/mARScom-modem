# 1102e · Partial block limits for the playback checker

December 30 · Sindri · preliminary · P0 I26 / I27.

**The first reach that forces two counted differences is 15 frames
for 150S, 21 for 300S and 30 for 600S.** Each limit concerns a
nonempty payload change that starts in the final partly examined
physical block. It cannot protect a wholly omitted block.
These are properties of the [pinned checker](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L444-L474)
under supplied counts with zero far-off probes. Natural exposure and
live delivery remain unmeasured.

[Plan](cancel1102d-results.md#next-check-1102e) · [driver](phase1102e.py)
· [tests](test_phase1102e.py) · [encoder](edges1102d.cpp) ·
[partial coverage](https://github.com/Alex-Pennington/mARScom-modem/issues/96)
· [aligned edge](https://github.com/Alex-Pennington/mARScom-modem/issues/97)

## Paired transitions

For each mode evaluate all reaches from 1 to 35 with the
[64-state recursion](cancel1102d-results.md). Reach counts frames
before dropping the last two. At 1 and 2 nothing in this block is
counted. The block has 36 frames. For L printed lines the reach is
the remainder of 35L divided by 36. Zero means no partial block.
Every additional exposed frame has nonnegative cost for every fixed
pattern, so the minimum cannot decrease.

Each row below uses the earliest minimizing event just below a
transition. Apply the same relative changes one frame farther into
the block. The two lengths in each pair differ by one printed line.
Physical controls repartition each case's available frames without
adding any. Their counts include any counted carry.

| Mode | Reach | Bytes | Bits changed | Counted differences | Physical, both lengths |
|---|---|---|---:|---|---:|
| 150S | 10 → 11 | 1474 → 1463 | 20 | 0 → 6 | 120 |
| 150S | 14 → 15 | 1430 → 1419 | 2 | 1 → 2 | 45 |
| 300S | 18 → 19 | 2772 → 2750 | 6 | 0 → 1 | 20 |
| 300S | 20 → 21 | 2728 → 2706 | 17 | 1 → 2 | 37 |
| 600S | 22 → 23 | 3870 → 3825 | 50 | 0 → 3 | 63 |
| 600S | 29 → 30 | 3555 → 3510 | 1 | 1 → 2 | 9 |

All twelve exact controls passed. Seven of twelve supplied altered
claims received full credit, including both sides of the 300S
zero-to-one transition. The physical controls rejected all twelve.
No failed decoder flag was promoted. The table measures selected
patterns. A 0 → 6 jump on one pattern is compatible with a minimum
of one for a different pattern at the new reach.

## Scope of the bound

The [codec](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/src/modem/m110a_codec.h#L258-L316)
repeats coded pairs before interleaving. Rechecking the source
confirms the free terminal state for these fixtures. For 150S and
300S the EOM block count fits the printed line count, so there is
no separate tail observation. For 600S there is no EOM. Its available
budget is one frame short of 36L, a clipped capture even before
accounting for the encoder flush. Any available count from 35L
through 36L − 1 gives width 35 in this model. The matched physical
comparison uses only the tested budget.

One versus two far data symbols in 660 gives Poisson tail
probabilities 0.000202 and 0.0000000204. One far probe moves
the window rejection point to 13. The [power check](edge1102c-results.md)
is separate. Treat earlier starts, other probe conditions and natural
incidence as open.

**Aligned controls, separate from the table.** With six complete
no-EOM blocks, the exact 270-byte 600S and 2160-byte 600L controls
passed. The penultimate bit gave three counted changes and failed
in both. The last bit gave two and passed only in 600L. This
reproduces the known threshold distinction on fresh lengths.

## Reproduction

Use the [1102d build](cancel1102d-results.md#reproduction) through
compiling the probe against 8f76186bf731eff936adc95262620fe333a9a300.
With the same shell variables run

~~~sh
python3 -B "$p/phase1102e.py" "$d" "$d/probe"
(cd "$p" && python3 -B -m unittest test_phase1102e test_cancel1102d test_edge1102c test_scope1102b test_scope1102a)
~~~

Require 16 tests, all six matched transitions and six separate
aligned checks. Payload byte i is 101i + 173 modulo 256, LSB first.
The real encoder determines the changed positions. Playback counts
are controlled inputs. No receiver runs or production changes.

## Next check 1102f

Sindri · P0 I26 / I27. For a first change in the preceding full
physical block, enforce the limits separately in each 35-frame
line and carry the six encoder bits into the partial block.
Test a feasible event or certify exclusion for each phase.
Confirm boundaries with the encoder, exact and equal-budget
controls. Keep aligned earlier starts separate. Require no
unsupported credit, no loss of exact controls and no promotion
after failure.
