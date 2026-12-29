# 987 · Four wrong pairs survive even with correct exterior states

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9b6b08241cd3b5f94b0568f37841547281b03f9f/SINDRI_STATUS.md)

**Oracle diagnostic.** Keep the 14 central bits free as in
[986](fit986-results.md). Restore only the six exterior bits
immediately before or after them, or both. The number of correct
pair choices is 5/11 with stock boundaries, 6/11 left only, 5/11
right only and 7/11 both. All central choices are unique. Correct
boundaries can also introduce a wrong choice.

| Input | First bit | Reference XOR | Stock / left / right / both | Reference cost above best with both |
|---|---:|---:|---|---:|
| Clock | 659 | 1 | 2 / 2 / 1 / 1 | 0 |
| Clock | 662 | 0 | 1 / 1 / 0 / 0 | 0 |
| Clock | 665 | 1 | 3 / 3 / 1 / 1 | 0 |
| Clock | 673 | 0 | 0 / 0 / 1 / 0 | 0 |
| Joint | 643 | 2 | 2 / 2 / 2 / 2 | 0 |
| Zero | 661 | 3 | 1 / 3 / 1 / 3 | 0 |
| Zero | 668 | 0 | 2 / 3 / 2 / 3 | 54 |
| Zero | 673 | 1 | 2 / 1 / 2 / 1 | 0 |
| Positive | 636 | 1 | 1 / 1 / 2 / 2 | 202 |
| Positive | 665 | 3 | 3 / 3 / 1 / 2 | 36 |
| Positive | 668 | 0 | 0 / 2 / 0 / 3 | 36 |

In each strict loss a six-bit rival beats the complete reference
under the soft metric, by the same amount as the best path with
the central pair fixed correctly. All four losses involve 9680101
and are not independent. No receiver has access to this oracle.

## Reproduction

Use the [984 setup](parity984-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/bounds987.py "$FIXED" "$PAIRS" "$CLOCK" "$FACTORS" "$HELD"
```

[Driver](bounds987.py) checks each constrained minimum with
enumeration and checks full path costs by re-encoding. Require
exact table and six flipped bits for every strict loss. Next
deduplicate the rivals before comparing waveform evidence.
