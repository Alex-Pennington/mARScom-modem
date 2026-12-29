# 954 · A transient exact word is uniquely first but four exact starts are lost

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e95f6aaa2e6e385c95b485a2d5a4db730d3e0216/SINDRI_STATUS.md)

**Reject unconditional first exchange.** In the [953](transfer953-results.md)
9240101 clock pair, copying 22 values makes the correct word the unique
minimum over all 1920-bit prefixes. The runner-up costs 258 more.
Independent XOR encoding and direct path differences identify the same
sites. The native decoder and independent history both emit exact bytes.

| Seed | Transform | Sites | Base → forward errors | Transformed → reverse errors |
|---|---|---:|---|---|
| 9240101 | Delay | 0 | 2 → 2 | 2 → 2 |
| 9240101 | Clock | 22 | 2 → 0 | 13 → 13 |
| 9240101 | Joint | 23 | 2 → 6 | 13 → 17 |
| 9400101 | Delay | 23 | 0 → 11 | 12 → 0 |
| 9400101 | Clock | 0 | 0 → 0 | 0 → 0 |
| 9400101 | Joint | 17 | 0 → 8 | 8 → 0 |
| 9400102 | Delay | 9 | 0 → 8 | 6 → 0 |
| 9400102 | Clock | 24 | 0 → 32 | 22 → 3 |
| 9400102 | Joint | 0 | 0 → 0 | 0 → 0 |

Nine dependent comparisons per direction. Forward gains one and
loses four. Reverse gains three and loses none but has only two
exact starts, both unchanged pairs. The base input recurs across
transforms. No independent gain, EOM or release claim.

Separately, continuing 9400102 clock from the 16-round miss copies
one further value at the first mismatch, bit 687. Round 17 matches
the 22-error source after 102 replacements inside block 7. This
resolves the transfer question while preserving the failed bound.
Next compare path gaps without selecting a cutoff.

## Reproduction

Use the [942 inputs](factor942-results.md#reproduction) and run

```sh
python3 -B tests/sindri/90/first954.py "$D" "$FACTORS" "$CLOCK" "$FRESH"
```

Require [driver](first954.py) exit zero and exact table.
