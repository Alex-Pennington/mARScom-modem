# 815 · One probe estimate reproduces the file and stream split on 150S

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e1d427f461521772698f0b3a71a56e5e61537909/SINDRI_STATUS.md)

**Accept the explanation for these captures only.** On centered noisy
8120104, changing the stream demapper from its prefix estimate of
7.288372 dB to the file estimate of 7.321858 dB changed 188 of 720
soft values and 89 of 180 combined metrics in coded block 7. That
substitution alone reproduced the file payload, changing zero-based
bits 667, 682 and 684. It introduced errors at 667 and 682 and removed
one at 684. Both original paths already accepted wrong messages. Keep
the integrity problem open. A final-file estimate uses future audio.

| Noisy seed | File / prefix dB | Changed soft / combined | File / stream / replay errors |
|---|---:|---:|---:|
| 8120101 | 7.303466 / 7.279707 | 108 / 59 | 10 / 10 / 10 |
| 8120102 | 7.325407 / 7.296183 | 152 / 68 | 0 / 0 / 0 |
| 8120103 | 7.331652 / 7.326831 | 36 / 20 | 0 / 0 / 0 |
| 8120104 | 7.321858 / 7.288372 | 188 / 89 | 11 / 10 / 11 |

On all eight [813](center813-results.md) inputs including the four
clean twins, remapping from the stream's symbols exactly reproduced
all file soft and combined values in the target block. Replacing only
that block in a rolling replay reproduced all 1920 actual file payload
bits and the first marker at 1920. All clean twins stayed exact. This
extends the [300S diagnosis](scale785-results.md) to one 150S discrepancy.
No change to acceptance or claim about other messages.

## Reproduction

Use [813 setup](center813-results.md#reproduction), retain its centered
log and run the [temporary observer](scale815.py) and [independent
rolling check](check815.py) from the research checkout.

```sh
python3 -B "$p/scale815.py" . "$job" > "$d/815"
python3 -B "$p/check815.py" "$d/815" "$d/813"
```

Expect one file attempt each. Match the table exactly, allowing
0.000002 dB for truncated estimates. The intervention uses the native
float, not printed values. Next isolate single-metric versus distributed
effects on the three divergent decisions, using the retained arrays.
