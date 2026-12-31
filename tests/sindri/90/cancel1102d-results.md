# 1102d · Several changed bits can leave less evidence than one

December 30 · Sindri · P0 I26 / I27 · preliminary playback diagnostic.

**Eight supplied multi-bit changes received full credit inside
partially examined blocks.** Four left no counted discrepancy
and four left one. Isolating the first changed bit rejected all
eight. Repartitioning the same available frames into physical blocks
also rejected all eight. This extends the mechanism in
[#96](https://github.com/Alex-Pennington/mARScom-modem/issues/96).
It does not establish a new production regression or receiver incidence.

[Plan](edge1102c-results.md#next-check-1102d) · [encoder](edges1102d.cpp)
· [analysis](cancel1102d.py) · [tests](test_cancel1102d.py)
· [decision loop](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L696-L733).

## First changed bit within the partial block

Keep earlier blocks correct. The encoder interleaves the repeated
binary outputs of each convolutional step. Read its exact permutation
one binary digit at a time. Count the copies of each generator output
reaching the final line before its two skipped frames. The whole
examined part of this physical block lies in that line.

For every first changed bit start the difference state at zero and
force one change. Minimize counted discrepancies over all following
bits using the 64 encoder states in reverse order. Terminal state is
free because any carry goes into the following unexamined block.
This is an exact minimum within the specified block at fixed timing.
The encoder and checker still see the actual carry in physical controls.
The 20 data symbols per frame have ideal agreements except at moved
symbols, each counted as a far miss. Probes have no misses. Two such
data misses reject the 35-frame line.

| Mode, bytes | Physical frames reached | First bit with zero / at most one mismatch | Number of eligible first bits, zero / at most one |
|---|---:|---:|---:|
| 150S, 2178 | 18 | None / none | 0 / 0 |
| 150S, 2189 | 17 | None / none | 0 / 0 |
| 300S, 4356 | 18 | 34728 / 34638 | 1 / 22 |
| 300S, 4378 | 17 | 34820 / 34818 | 6 / 36 |
| 600S, 3960 | 20 | 30804 / 30611 | 14 / 167 |
| 600S, 4005 | 19 | 31146 / 30966 | 24 / 195 |

Positions are zero-based absolute payload bits. Counts refer to
possible starting positions, with no frequency interpretation.
The 150S result covers only these partial blocks. Its completely
unexamined suffix still has the [earlier gap](edge1102c-results.md).

## Paired checks

Use fresh bytes on all cases. The second length in each short mode
adds one line and uses a different byte pattern. The encoder confirms
all predicted changed positions in the target block before the actual
checker loop and text parser receive controlled agreements. Both
strictness settings agree when success is supplied.

| Mode, bytes | First changed bit | Bits changed | Counted in shifted lines | First bit alone | Counted in physical windows |
|---|---:|---:|---:|---:|---:|
| 300S, 4356 | 34728 | 6 | 0 | 6 | 20 |
| 300S, 4356 | 34638 | 39 | 1 | 5 | 107 |
| 300S, 4378 | 34820 | 15 | 0 | 9 | 46 |
| 300S, 4378 | 34818 | 37 | 1 | 5 | 107 |
| 600S, 3960 | 30804 | 51 | 0 | 4 | 40 |
| 600S, 3960 | 30611 | 5 | 1 | 3 | 12 |
| 600S, 4005 | 31146 | 28 | 0 | 4 | 38 |
| 600S, 4005 | 30966 | 25 | 1 | 4 | 27 |

For example the five changes starting at 30611 span six bits.
Three counted discrepancies for the first bit alone fall to one
for the whole event. The physical windows count twelve. For 600S
the extra frame restoring width 36 also rejects every altered
claim. The 150S and 300S controls compare physical windows at the
same budget, without assuming extra reference frames.

For the marked cases the budget is the encoded EOM length in frames
less one. For clipped 600S use 36 times the line count less one.
Real-world length, timing, fading and noise remain unmeasured.
All altered claims marked real were also checked with supplied
decoder failure. Both settings returned no decode.

## Aligned terminal controls

For [#97](https://github.com/Alex-Pennington/mARScom-modem/issues/97)
use five complete unmarked blocks in each of 600S and 600L. Count
only the final data block with its two omitted frames. Across every
possible nonempty pattern confined to that block, the **only**
way to move at most two counted symbols is to flip its last bit.
No earlier onset can be hidden by changing later bits. The final
bit passes in 600L with 1800 bytes and fails in 600S with 225 bytes.
The previous bit alone moves three and fails in both. This is the
[threshold difference](edge1102c-results.md), with no measured
probe errors and no checked carry. Events beginning in earlier
blocks remain outside this result.

## Reproduction

Use the [1102c environment and public source archive](edge1102c-results.md#reproduction)
at main 8f76186bf731eff936adc95262620fe333a9a300. In the research
checkout run

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
main=8f76186bf731eff936adc95262620fe333a9a300
git archive "$main" third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/edges1102d.cpp" -o "$d/probe"
python3 -B "$p/cancel1102d.py" "$d" "$d/probe"
(cd "$p" && python3 -B -m unittest test_cancel1102d test_edge1102c test_scope1102b test_scope1102a)
~~~

Expect 13 tests and 46 primary comparisons. All eight exact controls
pass. Nine altered claims pass including the aligned 600L case, and
29 fail. Require the exact onset counts. Payload byte i is 101i plus
37 on the original lengths or 119 on the additional lengths, modulo
256, LSB first. No receiver, waveform generation or production change.

## Next check 1102e

Sindri · P0 I26 / I27. Vary how far the final 35-frame line reaches
into the physical block. Locate the first exposure that rules out
zero and one counted discrepancy for each short mode. Confirm a
transition on fresh lengths with exact and physical controls. Keep
fully omitted blocks and the separate aligned last-bit risk open.
Require no unsupported credit, no loss on exact controls and no
promotion after failure.
