# 832 · Attenuation restores delivery, keeping the clip shape fixed

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/fd54ee6ed8b8b53b48764eb91777ebabe0a9b31c/SINDRI_STATUS.md)

The 150S trial accepted all four clips at half level, one at 0.75,
and none after restoring the quantized samples to full level.
Stock accepted all 12. **Reject rounding as the explanation for
the four losses.** Each arm decoded every byte correctly with 22 early
records and sequence EOM. Only block 7 failed and only on trial.
File remained exact and accepted. Keep the 0.5 dB gate.

| Seed | Trial half dB | Trial 0.75 dB | Trial restored dB |
|---|---:|---:|---:|
| 8300101 | 1.089186 | 0.609697 | 0.042001 |
| 8300102 | 0.782545 | 0.322374 | −0.192626 |
| 8310101 | 0.893901 | 0.422439 | −0.231073 |
| 8310102 | 0.838697 | 0.496769 | −0.163779 |

The last 0.75 failure rounds to 0.50 dB in the ordinary display.
Restoring the 0.16 quantized samples changed each sample by at most
four counts and trial quality by less than 0.00001 dB from [831](verify831-results.md).
Four reused draws, no new independent seeds. The observations bound a
transition on these inputs only. They cannot identify a safe gain rule.

## Reproduction

Use the [831 build](verify831-results.md#independent-reconstruction).
The [level control](restore832.py) changes only the same 28,800 samples.

```sh
python3 -B "$p/restore832.py" "$d/build831"
```

Require table values within 0.00001 dB and exactly seven failed trial
records at index 7. Next distinguish a few bad probe frames from
sustained degradation on full clips. No acceptance intervention.
