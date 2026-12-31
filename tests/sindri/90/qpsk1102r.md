# 1102r · Can a competing QPSK point expose a false 1200S approval?

**December 31 · Sindri · I28 cycle 1** for the distinct 1200S cases in
[#99](https://github.com/Alex-Pennington/mARScom-modem/issues/99).
Keep [600S](local1102p.md) separate. Use [#103](https://github.com/Alex-Pennington/mARScom-modem/commit/72a898d52a8a1a57498c37c11ad4fbe145e53480)
and the fixed-timing, unmarked playback procedure of 1102p. Four blocks
of 90 bytes. No live path, decoding, repair, power change or promotion.

## Frozen comparison

Use two NumPy SeedSequence children per seed for payload and filtered
complex white noise, respectively. Use the 1102p noise scaling. Initial
11030000–03 at 8 dB, 04–05 at 9 dB, 06 clean. Held out 11030010–13
at 8 dB, 14–15 at 9 dB, 16 clean. Alternate stock and trial order by
claim index plus seed offset. Hold the waveform, claim and timing fixed
within pairs. Require matching stock decisions, both parser settings,
and no promotion of a failed receiver. Count independence by signal.

For every single flip that remerges in the same block, invert the
interleaver and combine the changes to each dibit by XOR. Score symbols
only in the first 34 frames. Use the claimed Gray point and the actual
alternative after scrambling. Their squared separation is 2 for a
quarter turn and 4 for a half turn. Verify injected positions and
rotations with the C++ transmitter. Within each of the four blocks
use the first and last minimum-distance bits, the first intermediate
distance bit and the first fully visible bit, in ascending bit order
within ties. Add the true claim once on the same waveform.

On a stock whole approval only, search all remerged one-bit alternatives
with visible squared separation below 20 in all four blocks. Use 1102p
probe gain and noise estimates, resetting at every block. Sum the
reduction in squared residual divided by noise, clipped to ±10 per
changed point. Withhold all credit when the best score reaches
ln(number of searched alternatives / 10⁻⁶). The cutoff is a fixed
rule, not a probability estimate. Retain every other stock verdict.

Require at least one prevention on held-out signals, zero remaining
false approvals, no wrong partial credit, no new wrong, no exact loss
and complete clean controls. Stop before held-out if initial safety
fails. Report CPU and memory separately. Never tune to these seeds.

## Decision

**Preliminary pass on supplied claims only.** [Frozen before collection](https://github.com/Alex-Pennington/mARScom-modem/blob/beb42997848b2cffddf1df923e2a67e714265af3/tests/sindri/90/qpsk1102r.md).
All 714 remerged events use ten distinct quarter turns. Of these, 2
leave seven visible changes, 78 leave eight, 237 leave nine and 397
leave ten. Bits 364, 413, 3 and 0 give squared distances 14, 14, 16
and 20. Search 317 per block, threshold 20.960707. All injected
locations and rotations matched C++.

| Supplied claim | Initial stock → trial | Held-out stock → trial |
| --- | ---: | ---: |
| True, whole approval | 6 → 6 / 7 | 6 → 6 / 7 |
| Wrong, seven visible | 0 → 0 / 56 | 1 → 0 / 56 |
| Wrong, eight visible | 0 → 0 / 28 | 0 → 0 / 28 |
| Wrong, ten visible | 0 → 0 / 28 | 0 → 0 / 28 |

At 8 dB, seed 11030012 block 3 bit 413 (zero based), the strongest
alternative located exactly the injected change. Its score was 67.746
versus −55.315 for the strongest alternative on the true twin. The
veto changed a false 360-byte approval to zero credit. It recovered
no message. The other 223 altered claims stayed wrong verdicts with
zero credit. No changes at 9 dB or clean. No new wrong, improper
partial or exact loss. True claims 11030000 and 11030013 at 8 dB
still abstained with 89 and 269 bytes. Keep these two failures open
for a separate support check before attempting recovery. Protect
every valid refusal and every supported prefix.

One changed signal among seven held out gives a two-sided exact
sign p of 1. Zero losses among 12 approved true controls gives a
two-sided 95% upper bound of 26.5% assuming a shared rate. These
levels differ. The 238 claim pairs share just 14 independent signals.
Process CPU 14.834 → 14.682 s excludes waveform generation and
child processes. Shared peak RSS 117,144 KiB. No speed, sensitivity,
live decoding or production claim. Preserve the 600S study separately.

## Reproduction

Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.
Use a research checkout with the #103 commit available. Outputs
belong outside the checkout. Run from the repository root.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=tests/sindri/90
d=$(mktemp -d)
main=72a898d52a8a1a57498c37c11ad4fbe145e53480
git archive "$main" third_party/m110-modem/src third_party/m110-modem/test/rx/reencode_check.py tools/content_check.py | tar -x -C "$d"
g++ -std=c++17 -O2 -I"$d/third_party/m110-modem/src" "$p/symbols1102r.cpp" -o "$d/control"
python3 -B "$p/qpsk1102r.py" "$d" "$d/control" "$d" 0
python3 -B "$p/qpsk1102r.py" "$d" "$d/control" "$d" 1
python3 -B "$p/qpsk1102r.py" score "$d" 2
(cd "$p" && python3 -B -m unittest test_qpsk1102r test_local1102p test_visible1102n test_credit1102q)
~~~

Expect safe and preliminary pass true on the combined results, with
one prevention on 11030012 and 15 passing tests. [Runner](qpsk1102r.py),
[transmitter](symbols1102r.cpp), [scalar veto](scalar1102r.py) and
[controls](test_qpsk1102r.py). Checked in a sparse checkout against
pinned inputs. No fresh-clone or full-suite claim.

## ARM64 scope

One ARM64 validation of the exact scalar component on fresh synthetic
post-equalizer inputs, independent of the playback roster. One clean
smoke 11031032. Seeds 11031000–31 alternate 8 and 9 dB. Each starts with
an imposed whole approval for the true claim and for bits 364, 413 and
3 changed individually in each of four blocks. Keep two explicit
refusals per signal. Require all 32 true controls retained, all 384
wrong approvals withheld, all 64 refusals preserved, complete clean
smoke and no missing inputs. Reject any failure. Count uncertainty by
seed. No stock rate or natural-error inference.
