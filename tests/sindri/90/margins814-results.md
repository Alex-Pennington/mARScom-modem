# 814 · Adjacent blocks lose confidence without wrong signs

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/01e1661468d2c3405ac8c83c066ad971dddb4362/SINDRI_STATUS.md)

**The confidence test passed in 4/4 pairs per direction.** Centered
noise left both neighbors at the maximum magnitude sum 22860 and
minimum closed rival cost 1270. Early noise depressed both measures
in block 6. Late noise depressed both in block 8. No neighboring sign
changed. This shows a loss of soft evidence after repeat combining.
It does not identify how much each repeat contributed.

| Seed | Block 6 early drop in sum / cost | Block 8 late drop in sum / cost |
|---|---:|---:|
| 8120101 | 30 / 30 | 24 / 15 |
| 8120102 | 89 / 51 | 50 / 50 |
| 8120103 | 5 / 5 | 96 / 96 |
| 8120104 | 89 / 89 | 109 / 97 |

**A single coherent traceback at the observed horizons cannot explain
the file count on centered 8120104.** Native file and stream accepted
11 and 10 wrong payload bits. On the stream metrics, the best paths
after 720–810 steps had 22, 24 and then 5 errors through bit 719
(1, 1 and 89 horizons). The final prefix survivor had five errors
through bit 809. The file result needs a direct trace. These comparisons
use different extents and do not prove path equivalence. The 91
horizons share a single realization.

The early 8120101 exact rejection had minimum closed rival cost 366
in block 7, versus −28 for the accepted wrong centered twin. The
metric uses synthetic truth and cannot serve as a receiver gate.

Use the [813 captures](center813-results.md#reproduction) and run

```sh
python3 -B "$p/margins814.py" "$d/813" "$d/812"
```

[Analysis](margins814.py) repeats the identity checks, compares two
rival calculations and verifies all rolling metrics. Expect the exact
table above. Test the [300S SNR explanation](scale785-results.md)
on 150S directly by remapping stream block 7 under the file weight.
Keep future information out of live decisions.
