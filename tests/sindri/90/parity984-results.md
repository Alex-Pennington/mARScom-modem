# 984 · All 44 waveform choices minimize local coded distance, with 17 ties

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/170cf12f42eb7a2d5e29f4d056668b2eacfa853f/SINDRI_STATUS.md)

**Oracle diagnostic.** Re-encode each of the four candidate
pairs under its [983](fixed983-results.md) neighborhood. Relative
to the transmitted code, count differing coded bits over the
eight encoder steps starting at the first bit. Every PCM winner
lies in the minimum-distance set. There are 27 unique minima,
17 tied minima and zero strictly worse choices.

| Reference neighbors | Unique and agrees | Tied and includes PCM winner | Outside |
|---|---:|---:|---:|
| None | 5 | 6 | 0 |
| Preceding six | 5 | 6 | 0 |
| Following six | 6 | 5 | 0 |
| Both | 11 | 0 | 0 |

The two input bits influence 16 coded positions including the
six steps after the pair. Both-sided reference context removes
all other local encoding errors. The waveform can prefer a
wrong pair when the surrounding decoded bits are wrong. This
explains the ranking up to ties on these selected cases. Neither
causality outside this fixture nor reference-free recovery follows.

## Reproduction

Use [983 setup and cost log](fixed983-results.md#reproduction).

```sh
python3 -B tests/sindri/90/parity984.py "$FIXED" "$PAIRS" "$CLOCK" "$FACTORS" "$HELD"
```

[Check](parity984.py) asserts unchanged coding outside the interval,
distinct context keys and a unique recorded PCM minimum. Require
the exact table. Test the receiver soft metrics separately, keeping
the original stock context distinct from the oracle controls.
