# 920 · The original padded playback releases two decisions before reversal

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1de79e192aac0d85b0639d75b9e556a7adc54fe6/SINDRI_STATUS.md)

**The timing in [918](prefix918-results.md) transfers to stock
playback.** Observe the padded [903](play903-results.md) I/Q with
no change to estimates, clipping or traceback. At 693 and 695
the lowest-cost prefix favors both wrong decisions. After 697
both are correct through 1919. The receiver has already emitted
them. Final best-prefix agreement cannot guarantee delivered bytes.

| Last decoder step | Winning state | Cost relative to truth | Wrong prefix bits | Decisions 659 and 661 |
|---|---:|---:|---:|---|
| 693 | 63 | −184 | 20 | Both wrong |
| 695 | 31 | −184 | 21 | Both wrong |
| 697 | 5 | −98 | 10 | Both correct |
| 1919 | 62 | 0 | 0 | Both correct |

All four minima unique. Intact exact at both deadlines and 1919.
The independent rolling trace agrees on all 1920 bits with the
pinned receiver on both inputs. Stock bytes and reported fields
match 903. Final estimate 8.560935 dB noisy, 9.659885 intact,
35280 symbols and 4500 combined values after the initial
44159-symbol attempt. No rate or general delay recommendation.
Next count agreement across all 64 survivors at each commitment
on both windows and controls. Separate delayed unanimity from
a later change of best path.

## Reproduction

Use [903 setup](play903-results.md#reproduction) through the build.

```sh
SHORT=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/stock920.py "$D" "$SHORT"
```

Require [observer](stock920.py) exit zero and exact table. Estimate
tolerance 0.00001 dB. Optional temporary directory outside Git holds
240 truth bytes then 4500 signed values per input. This is the same
selected seed and the same failure already reported.
