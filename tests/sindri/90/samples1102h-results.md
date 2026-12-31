# 1102h · Both reversals persist with real block-end probes

December 30 · Sindri · preliminary · P0 I26 · 600S playback.

**At all three lengths a wider printed line admitted one wrong
claim and rejected another.** The paired changes from
[1102g](width1102g-results.md) survived replacing stipulated counts
with measurements on clean encoded symbols. At either width one
wrong claim per length passed every printed window. Repartitioning
the same measurements at physical block boundaries rejected all
18 altered comparisons and kept all six exact comparisons.

[Encoder](symbols1102h.cpp) · [driver](samples1102h.py) ·
[tests](test_samples1102h.py) · [open finding](https://github.com/Alex-Pennington/mARScom-modem/issues/96)

## Controlled signal comparison

Use the prior 19, 20 and 21 line geometries and bit changes. Generate
a different payload with byte i equal to 101i + 87 modulo 256,
LSB first. Use the pinned 600S encoder without EOM. Preserve its
D1/D2 block-end sequences. In a separate control undo only their
phase changes so all probes follow the scrambler. Apply the
checker's unit-energy root-raised-cosine filter twice, transmit
then matched receive, at 20 samples per symbol. Remove the pulse
delay. No additive noise or channel impairment is applied.

Give the [pinned equalizer and frame comparison](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L336-L410)
the same received samples across claims. The re-encoded reference
depends on the claim. Fix timing at zero. Compare the first 35L − 1
or 35L frames of each complete signal. Fit using the nominal
36-frame physical width, as in the [decision loop](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L712-L734).
Then run the window test twice on the same arrays, once with
integer printed width and once in 36-frame segments with the
remaining frames in a final short segment.

## Last two printed windows

Each entry gives the two far-data counts. All preceding counts
and all counted far-probe counts were zero. All three lengths
gave these same results.

| Claim | D1/D2 at 34 | D1/D2 at 35 | Scrambler at 34 | Scrambler at 35 |
|---|---|---|---|---|
| Exact | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| Split event | 0, 2 | 1, 1 | 0, 2 | 1, 1 |
| First bit alone | 0, 2 | 1, 3 | 0, 2 | 1, 4 |
| Next bit alone | 0, 0 | 0, 2 | 0, 0 | 0, 3 |

The probes changed the counts on both isolated errors at width
35. Neither change crossed a decision threshold here. The physical
control also lost one counted difference on each isolated error
with D1/D2, still leaving at least two. This leaves open whether
another pattern can cross the threshold because of the probes.

The outcome is **passage of every window**, conditional on the
specified inputs. It is not a receiver acceptance, an end-to-end
content result or an estimate of incidence. This stage omits
start search, tracking, receiver output, the parser and clipping
transients. The lengths were selected earlier and changing payload
bytes does not make the geometric cases independent. The physical
control is diagnostic only.

## Reproduction

Use the [1102d environment](cancel1102d-results.md#reproduction)
with the pinned source archive at 8f76186bf731eff936adc95262620fe333a9a300
in the same temporary directory. Compile the symbol probe separately.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102h.cpp" -o "$d/symbols"
python3 -B "$p/samples1102h.py" "$d" "$d/symbols"
(cd "$p" && python3 -B -m unittest test_samples1102h test_width1102g test_carry1102f test_phase1102e test_cancel1102d test_edge1102c test_scope1102b test_scope1102a)
~~~

Expect 25 tests. For each probe setting require six exact passes,
six altered passes and twelve altered rejections with printed
widths. Physical windows must give six exact passes and eighteen
altered rejections per setting. Require the individual counts,
not just their totals.

## Next check 1102i

Sindri · P0 I26. At a partially observed physical block, test
whether changing only D1/D2 to the scrambler control can move a
one-bit error across the two-discrepancy threshold. Trace individual
frames, pair both probe settings and include a neighboring unaffected
case and exact controls on disjoint lengths. Require no unsupported
pass or exact loss. Keep aligned 600L and natural exposure separate.
