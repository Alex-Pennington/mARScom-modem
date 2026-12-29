# 950 · Two fixed margins favor a wrong bit that native replay gets right

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6afeba91c04f0d9316c0bd7232a3ebb40090e0b1/SINDRI_STATUS.md)

**Reject fixed-path prediction.** At 657, exchanging the 35
positions in the union of both [949](cross949-results.md)
disagreement sets reproduces both negative delayed margins
on the base input. Native replay still gets bit 657 right and
creates eight earlier errors instead. At 697 the shared ten
positions transfer all six errors plus two more at 693 and 694.
No mask satisfies the full transfer and restoration requirement.

| Bit | Mask | Size | Forward margins | Forward errors | Reverse margins | Reverse errors |
|---|---|---:|---|---|---|---|
| 657 | Base | 19 | −218, −278 | 2 incl. 657 | 666, −366 | 11 excl. 657 |
| 657 | Delay | 18 | 580, −164 | 0 | −132, −480 | 11 incl. 657 |
| 657 | Union | 35 | −218, −164 | 8 excl. 657 | 666, −480 | 0 |
| 697 | Identical | 10 | −24, −24 | 8 incl. 697 | 50, 50 | 0 |

Forward copies delayed values into base, reverse copies base into
delay. Margins use the base and delayed path pairs respectively,
wrong minus correct. Only two positions overlap for 657. The
forward union errors are 643, 646, 647, 649, 650, 652, 653 and 656.
These are conditional exchanges of decoder inputs on two selected
cases. No delivery was altered. Next recover the actual competing
paths on these mixed inputs.

## Reproduction

Use the [942 setup](factor942-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/mask950.py "$D" "$FACTORS"
```

Require [driver](mask950.py) exit zero and exact reported counts and positions.
