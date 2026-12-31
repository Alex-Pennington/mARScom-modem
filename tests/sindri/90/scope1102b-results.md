# 1102b · A shifted comparison omits entire blocks

December 30 · Sindri · P0 I26, I27 and I07 · preliminary checker diagnostic.

**Keep the two integrity findings open.** With 35-frame lines, at
least 6, 13 and 90 whole bytes respectively start in blocks that
no comparison reaches. With correctly aligned 600L and no EOM,
the last bit can instead pass despite two observed mismatches.
These are supplied claims and idealized counts. No new receiver
output, field incidence estimate, production regression or remedy
is established.

[Plan](scope1102a-results.md#next-check-1102b) · [encoder](support1102b.cpp)
· [measurement](scope1102b.py) · [report path](parse1102b.py)
· [tests](test_scope1102b.py) · [merged checker](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/tools/content_check.py#L379-L418).

## I26 · Missing support on independent lengths

The [comparison loop](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L656-L734)
computes the number of lines using truncated bytes per block,
then divides the available frames among the lines. The [tail](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L491-L502)
uses bits. In the first two rows the line count already reaches
or exceeds its total, so it reports coverage. The third row has
no EOM and no tail check. See [#96](https://github.com/Alex-Pennington/mARScom-modem/issues/96).

| Mode | Bytes | EOM | Available frames | Lines × width | First wholly omitted data block | First whole byte there | Minimum omitted suffix |
|---|---:|---|---:|---|---:|---:|---:|
| 150S | 2178 | yes | 7055 | 198 × 35 | 193 | 2172 | 6 B |
| 300S | 4356 | yes | 7019 | 198 × 35 | 193 | 4343 | 13 B |
| 600S | 3960 | no | 3166 | 88 × 35 | 86 | 3870 | 90 B |

All indices start at zero. The first entirely omitted block is
ceil(lines × width / 36). Its first whole byte is ceil(block index
× block bits / 8). The convolutional encoder is causal and interleaving
stays within blocks. Changes to these bytes cannot affect an earlier
block. The preceding partially examined block may hide more errors.
The bound does not rely on the two frames each window also skips.

For each length, flip each bit of the last byte separately and
the low bit of the first wholly omitted byte. All **27/27** supplied
errors earned full credit with zero changed symbols in the lines.
A flip at byte 2160, 4320 or 3825 instead left 21, 6 or 5 counted
mismatches and failed. The 24 midpoint changes also failed. The
three correct controls passed.

Repartitioning the **same available frames** into physical blocks of
36, including a shortened last window, rejected all 54 altered claims
and rejected none of the three correct ones. This compares window
decisions only. It neither supplies missing frames nor implements a
replacement checker. The clipped 600S success flag is a controlled
input. With failure supplied on the last-bit case, non-strict checking
still calls the content real, strict checking withholds it and both
burst results are **no decode**.

## I27 · Missing carry evidence with aligned blocks

At the end of the second data block change one byte by each of
255 nonzero XOR masks. Repeat on the preceding byte and inside
block two. This gives 765 altered claims plus an exact control per
mode and tail condition. The encoder confirms identical data-block
symbols with and without appending the EOM for each given claim.

| Tail condition | 600L, 720 bytes | 600S, 90 bytes |
|---|---|---|
| Strong, marked | All 765 rejected, exact real | All 765 rejected, exact real |
| Weak, marked | 764 rejected, last-bit change and exact UNVERIFIED at 719 | 765 rejected, exact UNVERIFIED at 89 |
| Absent, no EOM | 764 rejected, last-bit change and exact real at 720 | 765 rejected, exact real at 90 |

The only altered claim marked real was XOR 128 on byte 719
when no tail was checked. Two of ten changed symbols remain in
block two. The other eight lie beyond it. No partially verified
prefix included a changed byte. This supports the [#94 correction](https://github.com/Alex-Pennington/mARScom-modem/pull/95)
on the tested boundary and independently isolates the [#97](https://github.com/Alex-Pennington/mARScom-modem/issues/97)
whole-message mechanism. The preceding byte and interior point
do not cover arbitrary earlier changes or multi-byte errors.

## Scope and reproduction

Use the pinned main source below, Linux x86_64, g++ 14.2, Python
3.12.16, NumPy 2.3.5 and SciPy 1.17.0. From the research checkout
with the public main commit available, run the following.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
main=8f76186bf731eff936adc95262620fe333a9a300
git archive "$main" third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/support1102b.cpp" -o "$d/probe"
python3 -B "$p/scope1102b.py" "$d" "$d/probe"
(cd "$p" && python3 -B -m unittest test_scope1102b test_scope1102a)
~~~

Require 4,653 comparisons and 28 altered claims marked real,
all exact counts above and six passing tests. Counts are dependent
diagnostics. Do not use their ratio as a probability. The controlled
frame budget is the encoded EOM length less one frame, or the last
600S data block end less two. It is stipulated, not a measured cut.

The C++ probe uses deterministic bytes (73i + 29 modulo 256,
LSB first). Each changed data symbol is a far miss in a strong
window. The weak tail sets 15/20 probe matches and at most 15/20
data matches with no far misses. All cases exercise the window
decision and cached application grading. For all drift cases and
the exact and final-bit boundary cases the test also invokes the
pinned check loop, parses its actual text and compares both
strictness settings. It stubs signal processing and process I/O.
No receiver, waveform, RF or station was involved.

## Next check 1102c

Sindri · I26 / I27. Check the shortest omitted suffix against
available frame budgets on either side of the 35/36 transition.
Separate gaps inside a partial block from missing complete blocks.
For 600L, bound the minimum symbol support from adjacent-byte
changes at the terminal edge before proposing any decision rule.
Keep full, absent and abstaining tails distinct. Require exact controls,
zero unsupported credit and no promotion after decoder failure.
Receiver incidence and live exposure remain open.
