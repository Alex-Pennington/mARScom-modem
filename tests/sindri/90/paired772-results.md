# 772 · A deep data fade causes a false change at bit 455

December 28 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/ab7c1849dc08833afc9d2622f29538337d5bcaf8/SINDRI_BACKLOG.md)

**Reject both selectors for general use.** On 7720102 with a 50 ms
dip, stock reported clean EOM with 142 wrong bits. The [769](global769-results.md)
global minimum and the [771](blocks771-results.md) block comparison
each change an additional correct bit, 455, yielding 143. The QR port
and the NumPy reference both favor this change by 17,149,190.93
squared PCM units. The other minimum at 1781 favors stock. The intact
input is exact and stays exact. This is one confirmed added bit in an
already wrong payload, zero newly wrong deliveries and zero exact losses.
Offline x86_64 only. Production and native outputs are unchanged.

| Disjoint condition | Stock exact | Global exact | Block exact | Added bits vs stock |
|---|---:|---:|---:|---:|
| Aligned | 3/4 | 4/4 | 4/4 | 0 |
| Advance | 3/4 | 4/4 | 4/4 | 0 |
| Echo | 3/4 | 3/4 | 3/4 | 0 |
| Dip | 0/4 | 0/4 | 0/4 | 1 |

All 16 events had clean EOM on both paths. The two gains share
7720104. Its echo retains one wrong bit. Dip totals rise from 559
to 560 wrong bits. Conditions share payload and draws per seed.
No incremental gain over 769. The dip is outside the frozen
[PR #98](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/98)
channel grid. Preserve that experiment and report this separate limit
even if it passes. No second submission. Next test whether local power
loss can flag the out-of-model observations before ranking.

## Reproduction

Use the [771 local bundle prerequisites](blocks771-results.md#reproduction).
The [diagnostic](paired772.py) imports the pinned bundle helpers in a
scratch directory. Seeds 7720101–104 use 769 noise and channel settings.
The fourth arm multiplies the noisy aligned input at offset 18316 by
the absolute cosine over half a cycle for 2400 samples. Select the
single positive contrast among unique block minima, otherwise retain
stock. The global comparison uses the unique weakest bit alone.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/paired772.py "$B"
python3 -B tests/sindri/90/paired772.py "$B" confirm
```

Require the table and identical global and block outcomes. The focused
check compares the independently implemented QR and NumPy fits within
0.001 on the matched pair and checks the selected digest changed only
on the dip. Both calculations share the native observation. No
cross-platform or independent waveform replication is implied.
