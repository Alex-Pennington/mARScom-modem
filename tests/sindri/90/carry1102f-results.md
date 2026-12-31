# 1102f · A 600S error can pass across two printed lines

December 30 · Sindri · preliminary · P0 I26 / I27.

**A supplied change starting seven bits before the partial block
received full credit.** At reach 11, the last two printed lines
each counted one mismatch. The physical windows rejected the same
claim with 15 counted differences at the same budget. Changing only
the first bit also failed. This extends the known coverage problem
in [#96](https://github.com/Alex-Pennington/mARScom-modem/issues/96).
It is a controlled playback diagnostic. No receiver rate or new
production regression is established.

[Plan](phase1102e-results.md#next-check-1102f) · [driver](carry1102f.py)
· [tests](test_carry1102f.py) · [encoder](edges1102d.cpp)

## Split lines and encoder memory

Assume 35 frames per printed line, 36 per physical block, zero
far-off probes and at most one counted discrepancy per line.
Reach r is the number of frames of the next physical block printed
after the last complete block. At zero the line ends at the boundary.
At 35 an entire printed line falls inside the partial block.
Two frames at the end of **each printed line** are ignored.

Start the difference encoder in state zero. Force the first change
in the last complete physical block, then allow all continuations
through the next block. For each of the 64 encoder states and each
set of lines that already have one difference, keep the earliest
start. Every continuation has the same cost from that state and
set. Transitions that spend a line's allowance twice fail. A final
state can be nonzero because the following block is unread.

| Mode | Feasible reaches of 36 tested | Earliest onset relative to next block |
|---|---|---|
| 150S | None | None |
| 300S | None | None |
| 600S | 8 through 19 | −7 bits at reach 11 |

For a change beginning even earlier, stop first at the printed line
ending at or just beyond the first changed block. This contains the
same local problem. For each of the 12 surviving reaches, require
one additional printed line. Even allowing zero cost outside these
two physical blocks, no continuation survives. This excludes starts
before the last complete block for these assumptions. It leaves
wholly omitted blocks and the [partial block](phase1102e-results.md)
as separate risks.

## Independent controls on fresh lengths

Use clipped 600S with L = 72 − r lines and 36L − 1 available
frames. Generate byte i as 101i + 229 modulo 256, LSB first.
Use the same relative changes on each side of the 7/8 and 19/20
boundaries. The isolated control changes only the first affected
bit. Each pair below gives counts on the penultimate and final line.

| Reach | Bytes | Full pattern | First bit alone | Physical count, full pattern | Full credit on altered claim |
|---:|---:|---|---|---:|---|
| 7 | 2925 | 1, 2 | 1, 6 | 11 | No |
| 8 | 2880 | 1, 1 | 1, 5 | 11 | Yes |
| 11 | 2745 | 1, 1 | 3, 6 | 15 | Yes |
| 19 | 2385 | 1, 1 | 4, 4 | 31 | Yes |
| 20 | 2340 | 2, 3 | 5, 4 | 31 | No |

The pinned C++ encoder supplied the changed positions. All five
exact controls passed. All ten altered claims failed with physical
windows. No failed decoder flag was promoted. Clipping, ideal counts
and supplied payloads limit application to natural decodes.

## Aligned comparison

Separately, for [#97](https://github.com/Alex-Pennington/mARScom-modem/issues/97)
and full no-EOM blocks, no 600S onset fits a one-discrepancy
budget. In 600L only the last bit fits the two-discrepancy budget.
If this is an earlier block, the change enters the next one in
state 32. Even optimizing all further bits, every path exceeds the
next block's allowance by the seventh input step. This leaves the
last bit of the final block open. The bound requires full windows
and zero far probes.

## Reproduction

Use the [1102d build](cancel1102d-results.md#reproduction) through
compiling the probe against 8f76186bf731eff936adc95262620fe333a9a300.
With those shell variables run

~~~sh
python3 -B "$p/carry1102f.py" "$d" "$d/probe"
(cd "$p" && python3 -B -m unittest test_carry1102f test_phase1102e test_cancel1102d test_edge1102c test_scope1102b test_scope1102a)
~~~

Require 19 tests, all phase and carry checks and the table above.

## Next check 1102g

Sindri · P0 I26 / I27. Check the nearest change in printed width
at 35L − 1 versus 35L available frames. Hold the claim and encoder
positions fixed. Determine whether the loss of one available frame
can restore rejection or admit an earlier error through repartition.
Use fresh 600S lengths, exact, physical and decoder-failure controls.
Require zero unsupported credit and no loss on exact controls.
Keep aligned 600L separate. Its natural exposure remains unknown.
