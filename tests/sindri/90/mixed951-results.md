# 951 · A different best path resolves bit 657 while keeping eight earlier errors

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/2df0269d2638bee53bfd07998dd68fd0a013a471/SINDRI_STATUS.md)

**No tie.** Re-optimizing the [950](mask950-results.md) forward
union gives a correct-bit margin of +90 at 657. At release the new
correct path is 444 and 986 units cheaper than the two original
correct paths scored on the mixed input. The new wrong path also
improves, but by only 136 and 732. Correct here refers to one bit.
Both mixed inputs retain every one of their eight emitted payload
errors at step 1919. Waiting longer does not recover either word.

| Bit | Step | Wrong minus correct | Base excess correct / wrong | Delay excess correct / wrong |
|---|---:|---:|---:|---:|
| 657 | 691 | 90 | 444 / 136 | 986 / 732 |
| 657 | 1919 | 90 | 268 / 622 | 576 / 680 |
| 693 | 727 and 1919 | −30 | 24 / 0 | 0 / 0 |
| 694 | 728 and 1919 | −30 | 24 / 0 | 0 / 0 |
| 697 | 731 and 1919 | −54 | 0 / 30 | 0 / 30 |

New disagreement sites outside the original union, relative to 1260,
are 41, 44, 51, 58, 72, 75 for 657 and 126, 127, 128, 130, 139,
140, 141 for each of 693, 694 and 697. Minima agree with reversed-state
costs and release decisions agree with native replay. No new EOM
test or repair. Next trace changing winners using the two saved
inputs alone without choosing a bit from reference errors.

## Reproduction

Use the [942 setup](factor942-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/mixed951.py "$D" "$FACTORS"
```

Require [driver](mixed951.py) exit zero and exact reported counts and positions.
