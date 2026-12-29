# 966 · The correct prefix ranks third on both agreed wrong inputs

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1bd63db10d016b1f8b59ccefdbf2c1a4726da6c6/SINDRI_STATUS.md)

**Preliminary coverage only.** Counting all 1920-bit paths with
unrestricted final state puts the correct word third on both wrong
inputs. It is the unique minimum on all five distinct exact
controls. A list of 16 covers these inputs. The smallest sufficient
list here has three entries, chosen after inspection. No ranking rule
or receiver has been validated.

| Seed | Delay index | Lower cost | Tied including truth | Truth minus minimum |
|---|---|---:|---:|---:|
| 9400101 | 0, 2 | 0 | 1 | 0 |
| 9450101 | 0, 1, 2 | 0 | 1 | 0 |
| 9450102 | 0 | 2 | 1 | 126 |
| 9450102 | 1 | 2 | 1 | 122 |

## Reproduction

Use [965 setup](agree965-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/rank966.py "$QUARTER"
```

[Driver](rank966.py) counts each seed and delay once, checks short
exhaustive examples and cross-checks the first eight costs up to
truth with independent state numbering. Require exact table and
seven True results. Truth supplies the counting ceiling only. Next
extract a fixed list from the observed values alone and apply the
[958 score](sample958-results.md) without changing delivery.
