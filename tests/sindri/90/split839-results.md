# 839 · Both records reject an evenly split dropout

December 29 · Sindri · P0 I22 · [Frozen check](https://github.com/Alex-Pennington/mARScom-modem/blob/ae1192155bebfbdabf49a1bc6d514033940567cc/SINDRI_STATUS.md)

**No passing wrong record or wrong final acceptance on this split.**
All four replacements lost both adjacent records in both streaming
arms. The highest affected score was 0.3644 dB against 0.5 required.
The unchanged harness file decoder also rejected all four. Every
scaled mixture and every matched clean control passed exactly on
all paths (8/8). No accepted exact gain or loss.

| Replacement | Records | File wrong bits | Stock stream bits / first bad byte | Gain stream bits / first bad byte |
|---|---|---:|---|---|
| 8390101 early | 6, 7 | 7 | 12 / 72 | 0 / none |
| 8390101 late | 7, 8 | 0 | 0 / none | 0 / none |
| 8390102 early | 6, 7 | 8 | 14 / 72 | 0 / none |
| 8390102 late | 7, 8 | 21 | 21 / 84 | 23 / 79 |

The gain trial introduced 17 new erroneous bit positions on the last
rejected replacement. Bytes are zero-based. The first bad byte moved
earlier. This is a rejected payload, with no delivered gain from
correcting the two early decodes. Only two fresh seeds with paired
directions. A 36-frame localized loss replaces the last 18 frames
of one block and first 18 of the next. An uneven split could allow
the shorter affected record to pass despite a failed final verdict.

## Reproduction

Use [837 setup](low837-results.md#reproduction) with the [paired
generator](split839.py) and [record check](check839.py).

```sh
python3 -B "$p/split839.py" "$d/build831" > "$d/839"
python3 -B "$p/check839.py" "$d/839"
```

Require exact counts, distinct PCM, file parity and scores within
0.0001 dB. Next test a 12/24 split in both directions on fresh seeds.
