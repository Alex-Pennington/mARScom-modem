# 840 · Shorter-side records stay exact despite the failed neighbor

December 29 · Sindri · P0 I22-L · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/58ccb7902f4c358d9165ed34730fd2da4a1046f0/SINDRI_STATUS.md)

With 12 frames replaced in record 6 or 8 and 24 in record 7, both
stream arms rejected all four messages. All first bad bytes fell in
record 7. The other affected record was byte exact on each input,
passing 4/4 stock and 3/4 gain. No wrong passing records. All eight
scaled and matched clean controls passed exactly on both arms.
File results were unchanged, with all four replacements rejected.
No accepted exact gain or loss. Two fresh payloads, one draw per seed.

| Replacement | File errors | Stock errors / first byte | Gain errors / first byte | Short score stock / gain dB |
|---|---:|---|---|---|
| 8400101 early | 34 | 27 / 79 | 43 / 79 | 0.6185 / 0.6495 |
| 8400101 late | 21 | 21 / 80 | 28 / 82 | 0.5514 / 0.5513 |
| 8400102 early | 20 | 20 / 80 | 22 / 79 | 0.8103 / 0.7026 |
| 8400102 late | 35 | 39 / 80 | 40 / 80 | 0.5037 / 0.4990 |

**Keep the record-level loss open.** On late 8400102 exact record 8
crossed below 0.5 dB only under gain. This is an extra rejected record
inside an already rejected message. It does not add a lost final
delivery. Both full and scaled input risks remain open.

## Reproduction

Use [839 setup](split839-results.md#reproduction) and [this driver](uneven840.py).

```sh
python3 -B "$p/uneven840.py" capture "$d/build831" > "$d/840"
python3 -B "$p/uneven840.py" "$d/840"
```

Require exact counts, controls and no short-side errors. Compare scores
within 0.0001 dB. Next bound which splits would be ambiguous from
missing repeat information alone, holding surviving observations exact.
