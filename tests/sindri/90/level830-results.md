# 830 · Two lost exact deliveries on full-level clipped noise

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/220610fbcaab93abaf8243051f88cc9608b7dfa7/SINDRI_STATUS.md)

**Preliminary rejection of unrestricted 807 stream gain.** Both fresh
full-level clips lost accepted exact deliveries. The trial decoded all
240 bytes correctly but rejected block 7 and did not signal completion
before finish. Keep all gates. No new wrong bytes, passing wrong trial
records, marker changes or fallback. Only two independent payloads.

| Arm | Stock stream exact | Trial stream exact | File exact unchanged | Trial block 7 dB by seed |
|---|---:|---:|---:|---:|
| Intact | 2/2 | 2/2 | 2/2 | 40.00, 40.00 |
| Pure | 2/2 | 2/2 | 2/2 | 36.75, 36.75 |
| Clip | 2/2 | 0/2 | 2/2 | 0.04, −0.19 |
| Scaled | 1/2 | 2/2 | 1/2 | 1.08, 0.91 |
| Noise | 1/2 | 2/2 | 1/2 | 1.16, 1.01 |

The 0.50 dB floor stayed fixed. Stock clip quality printed 1.00 and
0.73 dB. Trial recovered 10 and 3 wrong bits on two low-level cases
of 8300102. Both arms accepted 8/10 exactly, concealing two gains and
two losses. The unchanged file path still accepted both wrong messages.
The [existing #100 study](arm808-results.md) includes normalized noise,
pure and intact controls. It cannot settle the full-level clip loss.
Keep its frozen comparison separate. No resubmission or production edit.

## Reproduction

Use [683 setup](reliability683-results.md#reproduction) and the unchanged
[807 patch](stream807.py). The [generator](level830.py) uses [676](level676.py)
with seeds 8300101 and 8300102. Clip limits the centered Gaussian
mixture to ±32767. Scaled multiplies that clip by 0.16 before rounding.
Noise and pure match the scaled RMS using the unclipped mixture and
clean block respectively.

```sh
python3 -B "$p/level830.py" . "$job" > "$d/830"
python3 -B "$p/check830.py" "$d/830"
```

The [screen](check830.py) must print the table counts, loss=2 and
release=2, then exit nonzero with “level screen failed”. All inputs
paired by PCM and file output. Next independently reconstruct the
clips and scaled controls using the #100 build and new payloads.
