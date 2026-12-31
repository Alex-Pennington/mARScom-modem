# 1102i · The last probe of one block can hide a mismatch in the next

December 30 · Sindri · P0 I26 · preliminary · [#96](https://github.com/Alex-Pennington/mARScom-modem/issues/96)

**Physical boundaries alone are insufficient.** With ten frames
available in a partial 600S block, the first payload bit could be
wrong and all windows still returned `real` at six lengths. The
unchanged claim also passed at all six. The test uses physical
36-frame blocks with a short last window. The checker normally
prints equal widths derived from available frames. These are
controlled window decisions, with no claim of decoder error rate,
actual content credit, natural clipping or a production regression.

[Plan](samples1102h-results.md#next-check-1102i) ·
[driver](edge1102i.py) · [tests](test_edge1102i.py)

## What the checker counts

Use the [1102h clean signal chain](samples1102h-results.md),
without EOM, at fixed sample timing. For L blocks use
`default_rng(11020000+L).bytes(45*L)`. Flip bit 0 or 2 of
the first byte of the final block in the claim alone. Use the
nominal 36 frames for the equalizer. As in the
[pinned comparison](https://github.com/Alex-Pennington/mARScom-modem/blob/8f76186bf731eff936adc95262620fe333a9a300/third_party/m110-modem/test/rx/reencode_check.py#L336-L410),
`TAIL=2` removes two final frames from the window count. Keep
the eight or nine remaining frames indexed from zero.

| Claim | Frames available | Hard mismatches by frame | Far mismatches with D2 | Verdict |
|---|---:|---|---|---|
| Exact | 10 or 11 | none | none | real |
| Bit 0 | 10 | 0, 1 | 1 | real |
| Bit 0 | 11 | 0, 1, 8 | 1, 8 | NOT REAL |
| Bit 2 | 10 or 11 | 1, 7 | 1, 7 | NOT REAL |

All four rows held at L = 8, 12, 9 and 13. At 8 and 12, changing
all probes to the scrambler control in both signals restored the
missing count in frame 0. At 9 and 13, keeping the reference fixed
and undoing only the preceding D1 phase inversions left the false
pass intact. Undoing D2 alone or both restored rejection. Every
earlier window passed and no far probe discrepancy was counted.

## Why a single probe can matter

The equalizer excludes the two final probe groups from training,
but the soft gain and noise calculation compares the current and
preceding 20 probes each against the scrambler. Initial rotation
also uses probe samples. For ideal clean BPSK with m inverted
probes among 40, m below 20, the mean gain G is 1 − m/20.
The median residual power divided by ln 2 is S = (1 − G)² / ln 2.
A wrong point has normalized residual (1 + G)² / S. The checker
requires this to exceed 15 **and** a hard error. Its reported
separation 4G² / S is a different quantity.

| Inversions | G | Ideal wrong residual | Ideal separation |
|---:|---:|---:|---:|
| 8 | 0.60 | 11.09 | 6.24 |
| 7 | 0.65 | 15.40 | 9.56 |

At two additional lengths, 11 and 14, hold the reference fixed.
With ten frames the untouched D2 allowed both wrong claims. Return
just one of its eight inverted received symbols to the scrambler
phase, one location at a time. All 16 altered claims were rejected
and all 16 exact controls passed. First-frame measured separation
was within 0.1 of prediction. These are paired interventions on two
signals, not 16 independent channels. The phase changes diagnose
the measurement and are unsuitable as transmitter changes.
Noise, multipath and acquisition are untested.

## Reproduction

Use [1102d setup](cancel1102d-results.md#reproduction) and the
same temporary directory d with source 8f76186bf731eff936adc95262620fe333a9a300.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102h.cpp" -o "$d/symbols"
python3 -B "$p/edge1102i.py" "$d" "$d/symbols"
(cd "$p" && python3 -B -m unittest test_edge1102i test_samples1102h test_width1102g test_carry1102f test_phase1102e test_cancel1102d test_edge1102c test_scope1102b test_scope1102a)
~~~

Require 108 comparisons including all locations and paired decisions,
plus 28 unit tests. This is a veto on relying on physical windows
alone. No proposed fix or new ARM candidate.

## Next check 1102j

Sindri · P0 I26. Test the actual printed width 35 on fresh lengths
25, 26, 32 and 33. For bit 0 the counted frame prefix should be
9, 8, 2 and 1 respectively. Compare untouched probes with undoing
only the previous D2, pair exact claims and separate lack of
coverage from suppression. Require no unsupported pass or exact loss.
