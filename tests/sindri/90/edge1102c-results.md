# 1102c · A partially examined 600S block can also pass a wrong bit

December 30 · Sindri · P0 I26 / I27 · preliminary playback check.

**Keep [#96](https://github.com/Alex-Pennington/mARScom-modem/issues/96)
and [#97](https://github.com/Alex-Pennington/mARScom-modem/issues/97)
open.** One wrong bit immediately before the known 90-byte gap earned
full credit at 3,167 available frames and failed at 3,168. In an
aligned comparison, adjacent errors in both final bytes moved at
least five counted symbols. They do not explain the two-symbol
600L pass. No natural receiver success or live exposure established.

[Plan](scope1102b-results.md#next-check-1102c) · [encoder probe](basis1102c.cpp)
· [analysis](edge1102c.py) · [tests](test_edge1102c.py)
· [loop](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L696-L733)
· [credit](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/tools/content_check.py#L379-L419).

## I26 · When the line length changes

Use zero-based positions. At the selected data starts, available
frames equal the shorter complete capture or reference span less
one frame. The checker caps at 36 times the number of lines, then
uses integer division by the line count. A 35-frame line requires
35L through 36L − 1 available frames for L lines. Each window check
ignores its own final two frames.

| Mode, bytes | Lines | 35-frame range | Partial block and frames reached | Completely missed suffix | Single-bit support in partial block, width 35 / 36 |
|---|---:|---|---|---|---|
| 150S, 2178 | 198 | 6930–7127 | 192, first 18 | 54 bits, 6 whole bytes | 4–25 / 34–40 |
| 300S, 4356 | 198 | 6930–7127 | 192, first 18 | 108 bits, 13 whole bytes | 2–12 / 15–20 |
| 600S, 3960 | 88 | 3080–3167 | 85, first 20 | 720 bits, 90 whole bytes | 1–7 / 6–10 |

The 300S count is 4356 × 8 − 193 × 180 = 108 bits. The two marked
messages occupy 196 and 195 physical blocks including flush. Even
adding a nominal 30-frame reference tail leaves both short of
7,128 frames. Width 36 there is a geometry control. For 600S without
an EOM, width 35 depends on the shorter span. One extra complete
frame past 88 physical data blocks suffices to reach width 36.
No claim about how frequently the required lengths occur.

Flip every bit separately in the three partial blocks (90, 180
and 360 bits). All 630 leave some counted evidence. Only 600S
bit **30959** (byte 3869, high bit) leaves a single counted change,
in frame 3069. The preceding bit leaves two. Supplying ideal
agreements and counting each changed symbol as a far miss gives
these results through the pinned check loop and actual text parser.

| Mode | Available frames tested | Exact | Penultimate bit of partial block | Last bit of partial block | First bit of following block | Last payload bit |
|---|---|---|---|---|---|---|
| 150S | 6930, 7055 | Real | Reject | Reject | Real | Real |
| 300S | 6930, 7019 | Real | Reject | Reject | Real | Real |
| 600S | 3080, 3167 | Real | Reject | Real | Real | Real |
| 600S | 3168 | Real | Reject | Reject | Reject | Reject |

Both strictness settings agreed for all 35 supplied comparisons.
“Real” on altered input gives the entire payload credit. For bit
30959 with failure supplied instead, both width-35 budgets produced
no decode in both settings. Only the non-strict content check
still credited the payload. Physical block-end probe differences
inside shifted lines, timing, capture quality and actual decoder
outcomes remain unmeasured.

## I27 · Last two bytes with physical alignment

Use three complete data blocks, 1080 bytes for 600L and 135 for
600S, with a strong, weak or absent following block. Starting with
16 single-bit basis changes at the end, combine their support by
symmetric difference. The binary convolutional code is linear,
the interleaver permutes positions and the fixed scrambler preserves
differences at each symbol. Ten two-byte spot checks per mode use
the encoder directly, including all three minima. The plain and
marked streams match through the payload in the direct controls.

Count the changed data symbols in the final payload block excluding
its last two frames. For **65,025 masks per mode** changing both
bytes, the minimum is five, attained by 0xc540, 0x3980 and 0x8a80
(low mask byte first). A last-bit flip alone leaves two symbols,
the preceding bit three. The remainder can fall into the next block.

| Mode | Counted symbols | P(at least two), zero far probes | First rejecting count at zero / one far probe |
|---|---:|---:|---|
| 600L | 5720 | 1.53 × 10⁻⁶ | 3 / 13 |
| 600S | 680 | 2.16 × 10⁻⁸ | 2 / 13 |

The [window test and one-byte check](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L579-L635)
use a cutoff of 10⁻⁶. At zero far probes only the final-bit
600L change with absent tail received full credit among the
representatives. A strong marked tail rejected it. A weak marked
tail returned UNVERIFIED with 1079 bytes. The 600S change failed
in all three conditions. Correct controls with no far probes were
real except with weak tails, where they received 1079 or 134
verified bytes and remained UNVERIFIED.

With **one far probe** in the last payload block the expected
count rises by two. The test needs 13 far data symbols, beyond
the ten modeled by the one-byte power check. The agreement shift
also falls below the allowance. At the fixed high separation the
guard abstains even for correct data, crediting only 719 or 89
bytes. Of the adjacent masks, 7,007 per mode fall below 13. For
an absent or abstaining tail these remain unverified. With a strong
tail at zero far probes, just 191 and 64 respectively also fall
below the tail rejection threshold. None of these imply acceptance.
These are support counts over masks. Actual application calls cover
13 representative claims × two probe settings × three tails ×
two modes, each in both strictness settings. Failure never became
a successful burst. No threshold or default was changed.

## Reproduction

Linux x86_64, g++ 14.2, Python 3.12, NumPy 2.3.5 and SciPy 1.17.
Run from the research checkout with this public main commit available.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
main=8f76186bf731eff936adc95262620fe333a9a300
git archive "$main" third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/basis1102c.cpp" -o "$d/basis"
python3 -B "$p/edge1102c.py" "$d" "$d/basis"
(cd "$p" && python3 -B -m unittest test_edge1102c test_scope1102b test_scope1102a)
~~~

Require ten tests, the support ranges above, and real flags in
table order 10011, 10011, 10111 and 10000. Require minimum five
and 78 representative reports per mode. Data bytes are 53i + 7
modulo 256, LSB first. Only positions are passed to the analysis.
The weak tail uses 15/20 probe matches and no far misses. I26
stubs signal processing and external I/O. I27 uses controlled
counts with the actual verdict functions and cached report grading.
These tests do not run a receiver or estimate a field error rate.

## Next check 1102d

Sindri · I26 / I27. Use the actual interleaver and code to find
the earliest bit of the partial block whose change can be hidden by
cancellation with later bits. Compare zero and one counted symbol,
and test any witness on a fresh payload with a matched width-36
control where feasible. For aligned 600L bound longer terminal
events before considering any checker change. Require no unsupported
credit, no new wrongs, protected exact controls and no promotion
on decoder failure. Successful natural receiver exposure remains open.
