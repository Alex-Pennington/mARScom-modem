# 604ce · Can one bad 20 ms fit explain the wrong payload?

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**No single omission restores block 8.** On the [604cd signal](alignment604cd-results.md)
the correct word still trails the emitted rival after all 26 omissions.
The fitted separation agrees with the generator. Keep this failure open.

## Checks and decision

Seed 30126424, Short, −3 dB, −75 Hz, −20 ppm, dual, 1 ms, +6 dB,
300–2350 Hz, draw order 1. Both arms produce the same 16 bad payload
bits with the correct 464-bit endpoint. This is one signal. Blocks 3
and 4 are exact controls within that signal. These are neither new
holdouts nor independent receiver confirmations.

[Observer](interval604ce.py) checks waveform and decoder output against
the uninstrumented build. It reconstructs every normalized fit at
offsets −1, 0, +1 within 1e−12 absolute error, including repeat visits.
It checks the original list order, subsequent visits and emitted winner.
The [generator](../../third_party/m110-modem/src/channel/appe_channel.h)
reported paths at 0 and 10 samples before clock resampling. The
[receiver](../../third_party/m110-modem/src/m110d/appd_rx.h) reported
−10 samples relative to its tracked path on all six calls. The sign is
consistent with referencing the later path. This checks integer spacing
only. Absolute timing, phase evolution and fractional errors remain open.

Remove the same 96 samples at each alignment from both explained and
received energy per interval, maximize across alignments again and rank
over all distinct visited words. Search stays frozen.

| Block | Words | Original rank | Best rank after omission | Exact after omission |
|---|---:|---:|---:|---:|
| 3 | 8,090 | 1 | 1 | 26/26 |
| 4 | 7,253 | 1 | 1 | 26/26 |
| 8 | 8,095 | 45 | 8 | 0/26 |

Omitting interval 24 (zero based) gives the best rank but the new
winner has 27 errors. The smallest deficit to the original rival is
0.00099393. Against the reselected winner it is 0.00234100.

## How much reweighting would it take?

[Weight diagnostic](weights604ce.py) uses one nonnegative weight per
interval shared across alignments and words, normalized to maximum 1.
For truth to win at an alignment, it must beat every rival there. The
denominator then cancels. Form D from rival minus truth explained energy
per interval. Maximize the minimum weight subject to D w ≤ 0. For a
numerical cross-check, any nonnegative mixture d of rows must also
satisfy d w ≤ 0. Thus the floor cannot exceed the magnitude of its
negative sum divided by its positive sum. The code verifies the bound
against the solver within 1e−7.

The necessary ceilings at −1, 0 and +1 are 0.38674627, 0.72717586 and
0.47467679. Any floor above 0.72718 fails on this set. With **known
truth**, a floor of 0.72707586 admits a weighting that also wins across
all offsets by 0.000001811 and preserves both controls. This is a
sensitivity check using labels, never a delivery rule. Weighting instead
by mean received power across offsets or its inverse leaves truth 55th
or 44th with both controls first. Reject those two choices here.

## Reproduce

Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.
Use a temporary directory outside the checkout for all binary traces.

~~~sh
D=$(mktemp -d)
P=tests/wid0_integrity
export OPENBLAS_NUM_THREADS=1
python3 -B "$P/kit604ab.py" "$D/baseline"
python3 -B "$P/interval604ce.py" "$D"
python3 -B "$P/weights604ce.py" "$D"
(cd "$P" && python3 -B -m unittest test_interval604ce)
~~~

Require exact ranks and counts, ceilings within 1e−6 and strictly
positive margins for the label-assisted witness. Solver ties may
change that witness.

## Next check 604cf

Sindri, I01 / R03. Test whether fitting independent complex gains
every 20 ms rewards spurious variation. Pool adjacent pairs into 40 ms
fits on the same frozen visits, keeping all samples and offsets. Compare
with pairing intervals 13 apart as a duration-matched control for
proximity. Verify the 20 ms reconstruction first. Require adjacent
pooling to put truth first on block 8 and retain blocks 3 and 4, with
a better block 8 margin than the distant control. If it fails, compare
the gain change penalty on the correct word versus the leading rival
before proposing a different model.
