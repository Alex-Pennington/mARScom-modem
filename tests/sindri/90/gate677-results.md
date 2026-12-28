# 677 · The untrimmed score already passes four wrong 150S blocks

December 28 · P0 I22 · Sindri · Preliminary · [Frozen plan](https://github.com/Alex-Pennington/mARScom-modem/blob/c969a58afa0508b9f355cc1681e1d6e69562e875/tests/sindri/90/gate677-plan.md) · [Driver](gate677.py) · [Independent calculation](check677.py)

**Reject removal of trimming as a remedy for these wrong accepts.**
All four noisy signals passed on the all-frame branch alone, with wrong
block 7 bytes released before finish. All four matched clean controls
were exact. Replacing the block with noise alone made it fail in all
four. The two fresh seeds each lost one exact to an accepted wrong on
each path comparing noisy to clean. No gains. All outputs had 240 bytes
and sequence EOM. No phase step, saturation or receiver change.

| Seed | Noisy all / trimmed less penalty (dB) | Wrong bits file / stream | Replacement all (dB) | Rejected replacement wrong bits file / stream |
|---|---|---|---:|---|
| 6700101 | 0.690 / −2.414 | 20 / 20 | −0.509 | 45 / 46 |
| 6760101 | 0.511 / −2.583 | 4 / 4 | −0.568 | 44 / 46 |
| 6770101 fresh | 0.622 / −2.482 | 7 / 7 | −0.518 | 51 / 52 |
| 6770102 fresh | 0.656 / −2.434 | 5 / 5 | −0.516 | 46 / 45 |

The [676](level676-results.md) retained clean and noisy inputs on the
first two seeds matched PCM and all common block and final fields.
Four new replacement signals remove the transmitted component inside
samples [254400,283200) only. Keep the same outside samples and rescale
the original noise to match the other two arms within 0.1 RMS count.
This is a localized dropout, not a noise-only acquisition test.

At stream release, log linear SNRs from the DFE for frames 252–287.
Exclude the two unscored boundary frames. Convert the 34 remaining
values to coded-bit error estimates using repetition four. Independently
invert the average over all 34 and over the best 26, subtract 3.25 dB
from the latter, then take the maximum. This reproduced all 12 block
margins within 0.00001 dB against the 0.5 dB floor. All span scores passed.
Even the active quality score orders the wrong 6700101 (0.69039)
above an exact [6640301 at 32k](stress664-results.md) (0.68386).
The threshold alone cannot retain that exact while excluding this wrong.

Next measure local coded-bit disagreement and symbol reliability on
near-threshold **exact** controls before proposing any gate. Keep the
[670](boundary670-results.md) sparse errors separate. No field rates,
Pi equivalence or production qualification.

## Reproduce

Use the [675 setup](track675-results.md#reproduce) and retained 676 output.
Require exact integer results and table scores within 0.001 dB.

```sh
python3 -B "$p/gate677.py" . "$job" > "$d/677"
python3 -B "$p/check677.py" "$d/677" "$d/676"
```
