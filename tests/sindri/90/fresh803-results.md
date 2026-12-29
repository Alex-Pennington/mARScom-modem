# 803 · Reject release-time substitution on fresh 150S cases

December 29 · Sindri · P0 I22 · [Frozen test](https://github.com/Alex-Pennington/mARScom-modem/blob/409561e0f03b127530e0ee7e8df441771c4c52f2/SINDRI_STATUS.md)

**Preliminary failure.** On eight fresh signals, accepted exact remained
5/8. No gains or exact losses. Three passing records remained wrong.
On 8030103 the shadow removed ten errors while introducing nine at
previously correct positions. Reject despite the aggregate reduction
from 42 to 40 errors. No native change or ARM submission.

| Paired seed | Stock noisy errors | Shadow noisy errors | New bit errors | Clean twin errors, both |
|---|---:|---:|---:|---:|
| 8030101 | 14 | 13 | 0 | 0 |
| 8030102 | 0 | 0 | 0 | 0 |
| 8030103 | 22 | 21 | 9 | 0 |
| 8030104 | 6 | 6 | 0 | 0 |

The noise intervention lost three accepted exacts across four pairs
relative to matched clean on stock file and stream separately. Both
paths accepted all eight with 240 bytes and sequence EOM. Native file
error counts matched native stream counts. No inference of bit identity.
Four independent seeds, synthetic localized interference only.

[Fresh inputs](fresh803.py) use the [676](level676-results.md)
unsaturated mixture with Gaussian sigma 32,000 counts before scaling
in samples [254400,283200) at 48 kHz and its matched RMS clean twin.
[Shadow](check803.py) takes the best single path at 810 inputs for
bits 624–719 only when the stock record passes and prior bytes and
last six bits agree. The stock stream remains authoritative outside
this span. No marker movement, prior edits or altered flags. Checking
the 776-bit decided prefix covers every 32-bit marker overlapping an
edit. No final receiver rerun. On the [802](survivor802-results.md)
selected cases the same rule took 3/5 to 5/5. Keep them separate.

After [802](survivor802-results.md#reproduction) use the same environment.

```sh
python3 -B "$p/fresh803.py" . "$job" > "$d/803"
python3 -B "$p/check803.py" "$d/802" "$d/803"
```

Expect the exact table and nonzero exit with `release screen failed`.
Columns after seed and treatment are record pass, stream acceptance,
stock errors, shadow errors, new errors, marker movement and file errors.
