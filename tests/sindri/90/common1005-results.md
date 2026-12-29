# 1005 · No common three-segment linear weighting makes every payload uniquely best

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/56a5f8d925d210708e040dcf1ab7bd2ad950d579/SINDRI_STATUS.md)

**Preliminary decision. Stop tuning shared three-segment weights.**
All 3916 possible pairs of integer boundaries within block 7 fail
the necessary uniqueness test across ten 150S Playback traces.
The [first constraints](block1001-results.md) leave 400 placements
and the [new conflicts](transfer1004-results.md) reduce these to
ten. Every remaining placement has a strict integer exclusion.

The second boundary starts at 673. For each first boundary the
table gives the number of competing paths and the largest of the
12 combined excess cost entries. Multipliers differ by placement.

| First start | Paths | Largest entry |
|---|---:|---:|
| 639 | 9 | −12 |
| 640 | 11 | −6 |
| 641 | 10 | −4 |
| 642 | 10 | −40 |
| 643 | 10 | −22 |
| 644 | 10 | −148 |
| 645 | 10 | −8 |
| 646 | 12 | −108 |
| 647 | 9 | −16 |
| 648 | 8 | −40 |

Each competing path belongs to one recording and rejoins the
correct encoder state. The exterior term is zero. A nonnegative
integer sum of its and other paths' wrong-minus-correct vectors
is strictly negative in every coordinate. Therefore for every
nonzero common nonnegative vector some wrong path on at least
one recording beats truth. A subset of the ten inputs suffices
for each proof. This argument allows different total weights per
segment and leaves nonlinear, input-adaptive and waveform scoring
open. It concerns terminal costs only. No observed production
regression or independently validated gain.

The 70 [individual solver gaps](pairs1002-results.md) remain open
as single-recording questions. They cannot change the shared result.
Defer them unless a separate input-adaptive hypothesis needs one.

## Reproduction

Use [990](repeat990-results.md#reproduction) and
[1003](fresh1003-results.md#reproduction) with the 993 environment.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/common1005.py "$HELD" "$REPEATS" "$FRESH"
```

[Driver](common1005.py) prints multipliers and rival indices.
Check each re-encoding, strict bounds at all ten placements and
the preceding interval constraints. No need to repeat the 1002 sweep.
