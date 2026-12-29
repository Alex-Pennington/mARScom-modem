# 812 · Shifted 150S noise leaves the early direction unresolved

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/06a906287771358b7d7c367e1ceb95c815846ffd/SINDRI_STATUS.md)

**The two-direction test failed.** A fixed tap change at frame 252
corrected one late noisy replay. There were no early stock bit errors to
correct. No trial delivery, quality-gate or interoperability claim.

| Stock group | Accepted exact | Accepted wrong | Exact but rejected | Replay errors at frame 252 |
|---|---:|---:|---:|---:|
| Early noise | 3/4 | 0/4 | 1/4 | 0 |
| Late noise | 3/4 | 1/4 | 0/4 | 0 |
| Matched clean | 8/8 | 0/8 | 0/8 | 0 |

Stock file and stream both rejected exact 8120101 early and accepted
seven wrong bits on 8120104 late with sequence EOM. At release, record 7
had quality 0.499524 dB and 19 FEC mismatches on the rejected exact
versus 0.851906 dB and 18 on the wrong pass. Neither raising that floor
nor tightening a mismatch ceiling alone can correctly order these two.
Keep the existing gates. The false rejection and wrong acceptance remain
open under I22.

The [fixed intervention](shift812.py) removed late errors at positions
650, 652, 654, 658–660 and 663 with no newly wrong bits or exact losses.
All first markers remained at 1920. Recomputing probe weights versus
holding them fixed did not change any payload or marker. Two diagnostic
timings, excluded from the primary decision, gave seven residual errors
at frame 246 and none at 258. Timing matters. These are correlated
contrasts on four independent payloads, with one discordant primary
comparison in late noise (two-sided sign p = 1).

## Reproduction

Use the [810 environment](taps810-results.md#reproduction). Seeds
8120101–8120104 each use the same noise draws in two different windows
at 48 kHz, [249600,278400) and [259200,288000), with level-matched
clean controls. Each shift is six frames of 40 symbols at 2400 baud.
Stock and the shadows use identical PCM. Shadow decoding follows
all 24 coded blocks but retains stock framing and does not adjudicate
gates. Match counts exactly and quality to 0.001 dB.

```sh
python3 -B "$p/shift812.py" . "$job" > "$d/812"
python3 -B "$p/check812.py" "$d/812"
```

The [checker](check812.py) requires matching truths, distinct inputs,
native path metrics, stock release parity and unchanged soft prefixes
before the affected coded block. Expect frame 252 diagnostic to fail.
Test centered noise on the same payloads before attributing absence
of early errors to spreading the impairment over multiple blocks.
