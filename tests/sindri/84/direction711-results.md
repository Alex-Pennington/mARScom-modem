# 711 · Locating a disturbed 150L bit does not establish its value

December 28 · Sindri · P0 I24 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6713bef35b53f3dcc72912d499d30166d4928c18/SINDRI_BACKLOG.md)

**Reject both delivery rules.** Combining center and neighbor residuals
located all 18 retained wrong bits and four fresh wrong bits. On the fresh
pairs the signed test missed all four and would suppress three of 16
exact messages. The fresh errors passed the first 90 bytes at 15.040
input seconds and finished at the true EOM with 300 bytes. Four losses
and no gains relative to intact. No fallback, extension or production
change. These are targeted synthetic examples, not a field rate.

## Method

[Score](direction711.py) the first 11,520 derotated equalizer samples by
squared distance to the nearer of +1 and −1. For each of the 680 complete
one-bit events from [709](fit709-results.md), use all 40 interleaved copies.
Rank by absolute difference of mean right and left residuals, or by
mean minimum of center and larger adjacent residual. Omit a missing
left sample at index zero. Read direction from the sign of right minus
left. For each winner separately flag only if its three-state cost
difference from 709 is negative. No treatment, intact reference or
sent bits enter prediction.

All 12 opposite-shift pairs in 706 reversed direction as expected at
the known target, including mutes. That check uses the location after
scoring. Blind direction was right in 26/48 shifted treatments using
asymmetry alone and 44/48 with the joint ranking. Centered 708 does
not contribute to that denominator.

| Set | Disturbed | Located by asymmetry / joint | Wrong | Wrong flagged by asymmetry / joint | Exact | Exact lost by asymmetry / joint |
|---|---:|---:|---:|---:|---:|---:|
|706|24|8 / 23|8|2 / 4|20|2 / 1|
|707|24|2 / 17|6|0 / 0|30|5 / 3|
|708|12|0 / 12|4|0 / 4|12|0 / 0|
|711 fresh|16|6 / 16|4|0 / 0|16|4 / 3|

[Fresh validation](hold711.py) moves to bits 251 and 411 with new seeds
7110101 and 7110102. Permute the ten positions before splitting six
and four across the twins. Use 706 bandpass and half gain, 32 samples
at ±3, gain −1.25 or mute, plus one intact per source. Both paths here
are stream builds with and without instrumentation. The joint ranking
also gave the correct direction on all 16 treatments. At bit 251 with
shift −3 the wrong arm scored +0.48821 and its exact twin −0.33546.
This reverses the required order even with the right index. Next
distinguish six reversed groups from four or mutes using signed side
samples without knowing the mask. Require zero wrong releases or
completions and no exact losses. Keep I15 and I16 separate.

## Reproduction

Use the [706 tools](offset706-results.md#reproduction) and saved 706–708
directories. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and GCC 14.2.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/direction711.py" "$d/offset" "$d/noise" "$d/extent" > "$d/dir711"
python3 -B "$p/hold711.py" "$d/r652/stock" "$d/state" "$d/hold711" > "$d/held711"
python3 -B "$p/check711.py" "$d/hold711"
```

Expect retained totals [[2,7,2],[8,4,8]] for wrong flags, false flags
and recoverable flips. [Check](check711.py) event parity, exact errors
and both rankings independently. Expect [[6,11,2,0,4],[16,16,4,0,3]]
for located, correct direction, located wrong, wrong flags and exact
losses. Compare counts exactly and printed costs within 0.00001.
