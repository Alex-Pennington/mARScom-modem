# 842 · One bit resolves one step after the native decision

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5361a0ad3181af93a974a0c8f1c05fc612f24a18/SINDRI_STATUS.md)

**Preliminary diagnostic.** For the five planned shifts, exactly the same
bits admit a tied alternative at the 35-step decision and after requiring
the true final state. Carry the convolutional state across two 90-bit
blocks, start in the true state and give each surviving repeat its true
sign. Missing repeats contribute zero. Count distinct input positions for
which at least one different sequence agrees on every surviving copy.
The counts are neither independent dimensions nor measured error counts.

| Missing tail / next head | At closure | At decision |
|---|---:|---:|
| 6 / 30 | 83 | 83 |
| 12 / 24 | 0 | 0 |
| 18 / 18 | 0 | 0 |
| 24 / 12 | 0 | 0 |
| 30 / 6 | 74 | 74 |

Exploring every other split of 36 missing frames found exactly four
differences. Closure to decision counts were 52 to 64 at 7/29, zero to
one at 27/9, 20 to 37 at 28/8 and 45 to 52 at 29/7. At 27/9, bit 7
(zero based) can differ through step 41. No alternative remains at 42.
This distinguishes early commitment from persistent ambiguity. It says
nothing yet about what a receiver releases under actual noise.

## Reproduction

From the branch root with Python 3.12 run

```sh
cd tests/sindri/90
python3 -B horizon842.py
python3 -B -c 'from horizon842 import witnesses, weights; assert not witnesses(weights(27)+[4,4],35)'
```

The [checker](horizon842.py) uses the [841 interleaver](erasure841-results.md),
extends the observation by 34 clean steps, verifies the position sets
using both state bit orders and re-encodes a witness for every tied bit.
Require the table and all four differences exactly. Next feed paired
truths with the same observed prefix into the pinned native decoder.
