# 709 · One-bit refitting loses exact messages under timing shifts

December 28 · Sindri · P0 I24 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c1e7e3ddb42af6e98c241592d723e244bcb71f36/SINDRI_BACKLOG.md)

**Reject automatic substitution and the corresponding veto.** Reuse
the [120 distinct streams](extent708-results.md) without decoding again.
The three-state comparison found both zero-disagreement errors and both
seven-position errors in 708. Across the full control set, substitution
would yield 91 exact prefixes instead of 85, with 20 gains, 14 exact
losses and 15 still wrong. The veto would miss ten wrong releases and
withhold 14 valid ones. No change to the receiver or end decisions.
This retrospective comparison on targeted, dependent synthetic cases
does not estimate field performance or demonstrate a gain.

## Test

[Scorer](fit709.py) takes the first 11,520 equalizer samples and the
686 unflushed native bits verified in 708. Compare each of 680 possible
one-bit changes with a full six-bit return to the same encoder state.
Independently re-encode every impulse to check the ten affected positions.
No transmitted payload, disturbance strength, target coordinate or end
flag enters the choice. Reference bytes score the result afterward.

For each position sign the four derotated copies by the native re-encoding.
Minimize mean squared complex distance over three nested models.

1. Intact only, center +1.
2. Also allow a sign reversal at −0.68, approximating the centered
   20-sample response in [705](twins705-results.md).
3. Also allow a mute at +0.16, the midpoint by linear superposition.

Negate the samples on each rival's ten positions. Sum rival cost minus
native cost there. Flag the lowest strictly negative difference and
score flipping that bit. The best center may differ by position.
The checker confirms the same differences within 1e−10 using just
the real mean of each group. Within-group scatter and quadrature energy
cancel. This model cannot use either to distinguish a distortion.

## Results

Entries give wrong streams flagged / exact streams lost / wrong streams
fully corrected by a hypothetical flip. Two-bit errors can be flagged
but cannot be fully corrected by a one-bit edit.

| Study | Exact | Wrong | Intact | Add sign | Add mute |
|---|---:|---:|---:|---:|---:|
|703|6|8|1/0/0|5/0/4|5/0/4|
|704|9|5|1/0/0|5/2/4|5/0/4|
|705|8|4|0/0/0|4/2/2|4/0/4|
|706|20|8|0/0/0|7/14/1|5/3/4|
|707|30|6|0/0/0|6/16/0|2/11/0|
|708|12|4|0/0/0|4/6/4|4/0/4|
|Total|85|35|2/0/0|31/40/15|25/14/20|

On 7070101 at 18 dB, the three-state fit preferred bit 635 on the wrong
source (−0.157597, actual error 2) and bit 2 on its valid twin (−0.437419).
A stricter threshold cannot rescue that pair. Seed 7070102 gave the lowest
cost at bit 185 for all three reversed A levels, missing error 102.
Check whether the four copies of these competing positions border the
changed samples after interleaving. Compare shifted mutes, 706 and 708
before designing a score using neighbors.

## Reproduction

Use Python 3.12.16 and NumPy 2.3.5. Run on the same output roots as
[708](extent708-results.md#reproduction), in order. No new receiver runs.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B "$p/fit709.py" "$d/ordinary" "$d/band" "$d/twins" "$d/offset" "$d/noise" "$d/extent" > "$d/fit709.log"
grep '^summary' "$d/fit709.log"
```

Compare counts exactly and printed differences to 0.000001.
