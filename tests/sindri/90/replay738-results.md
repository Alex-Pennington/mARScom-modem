# 738 · Perfect fade timing still leaves a clean wrong payload

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3847054528d41197726e46bde9431132a65bb1c1/SINDRI_BACKLOG.md)

**Reject this correction.** On the seven deliberately selected
[737 timing misses](noise737-results.md), estimated-center repair
left four clean wrong EOM payloads. Known-center repair left one.
Both receiver paths agreed on mode, EOM, clean status and every byte
within each comparison. Count each pair once.

| Selected group | Inputs | Stock wrong bits | Estimated exact / wrong bits | Known exact / wrong bits | New bit errors vs stock, estimated / known |
|---|---:|---:|---:|---:|---:|
| 737 timing misses | 7 | 971 | 3 / 7 | 6 / 1 | 3 / 0 |
| 7370101 early controls | 3 | 404 | 3 / 0 | 3 / 0 | 0 / 0 |
| Prior 736 late misses | 2 | 264 | 2 / 0 | 2 / 0 | 0 / 0 |

All stock payloads were wrong. Six of seven stock timing misses had
clean status. Seed 7370104 late at four counts RMS remained nonclean
on both repairs even though the bytes were restored. Exact here means
the expected mode, EOM, length and all payload bytes. Report clean
status separately. There were no missing events. No paired exact
loss is measurable on inputs selected entirely from stock wrongs.

| Seed, position, additional noise RMS | Offset in samples | Estimated wrong bits | Known wrong bits | Estimated new bit errors vs stock |
|---|---:|---:|---:|---:|
| 7370101 center, 0 | −1 | 1 | 0 | 1 |
| 7370101 center, 4 | −2 | 2 | 0 | 1 |
| 7370101 late, 1 | +1 | 0 | 0 | 0 |
| 7370101 late, 4 | +5 | 3 | 1 | 1 |
| 7370102 late, 4 | +1 | 0 | 0 | 0 |
| 7370103 center, 4 | −3 | 1 | 0 | 0 |
| 7370104 late, 4 | −1 | 0 | 0 | 0 |

At 7370101 late with four counts RMS the known-center error differed
from all three estimated-center errors. Changing timing alone failed
to restore every bit. Large inverse gains near the minimum can amplify
additive noise. Test wider interpolation with unchanged timing to
isolate that hypothesis. These correlated inputs do not estimate a
general error rate. The known-center arm cannot be used for delivery.

## Reproduction

Use the [737 scratch setup](noise737-results.md#reproduction) and saved
timing log. The [driver](replay738.py) regenerates the deterministic
waveforms and checks all 86 timing records before using the selected
comparisons. Apply [735](center735-results.md) neighbor interpolation
on the quantized waveform at each proposed location. Skip duplicate
decoding when both centers match. No unattenuated samples enter repair.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90
python3 -B "$p/replay738.py" . "$job" "$d/noise737" > "$d/replay738"
python3 -B "$p/check738.py" "$d/noise737" "$d/replay738"
```

Require the exact counts above. The [checker](check738.py) reports
bit errors in stock, estimated and known arms, exact counts and
new errors for both repairs, errors unique to each repair, then clean
wrongs for all three arms. Keep all inputs and traces outside Git.
