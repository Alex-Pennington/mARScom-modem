# 1009 · One fresh truth ranks third while the other starts at rank 131054

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/13ed1541d815a216201ee7789bccfd4d014ca9b2/SINDRI_STATUS.md)

**Preliminary. Reject a native top-32 list for joint coverage.**
A correct 240-byte payload exists in the first three native terminal
paths on 10030102 noise. On 10030101 noise even 131053 native
alternatives all score strictly better than truth. Removing the
clamp does not bring truth within 32. Both intact controls have
a unique exact minimum.

| Input | Native truth ranks | Native excess | Uncapped ranks | Uncapped excess |
|---|---|---:|---|---:|
| 10030101 intact | 1 | 0 | 1 | 0 |
| 10030101 noise | 131054–134285 | 734 | 53722–54968 | 712 |
| 10030102 intact | 1 | 0 | 1 | 0 |
| 10030102 noise | 3 | 18 | 3 | 18 |

One-based ranges include every tie. No large list was built.
The [1008 set](rank1008-results.md) was derived from answers
and differs from native top paths. Counting a correct path in a
list does not establish that the receiver will identify it. No
rolling or EOM policy change.

## Reproduction

Use [1003 cache](fresh1003-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/native1009.py "$FRESH"
```

[Driver](native1009.py) counts all unrestricted terminal paths
at or below the reference cost via exact suffix bounds. It checks
small exhaustive examples and independently verifies the leading
eight costs up to the reference threshold. Require the table.
Next check the existing three-word waveform rule on these inputs
with no answer-supplied alternatives.
