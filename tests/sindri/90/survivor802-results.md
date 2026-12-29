# 802 · Two wrong 150S releases retained decisions from abandoned paths

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/79d57374d6a60d615a17a2e540a59a5e8d5009ad/SINDRI_STATUS.md)

**Preliminary diagnosis.** Both selected 240-byte wrong streams reached
sequence EOM with stock acceptance. Neither wrong record required a
boundary-state error or an incorrect lookahead bit. Stock committed one
bit at a time after 35 observations. The best path then changed before
the record left the decoder. A single traceback from the same release
horizon was exact through bit 809 on all five probes, including the
three exact controls. No byte was replaced in the receiver.

| Seed | Wrong bit indices in record 7 | Stock cost above truth | Minimum rival to truth through 719 / 775 | First permanently correct horizon for the wrong indices |
|---|---|---:|---|---|
| 6770102 | 664, 666, 667, 673, 675 | 701 | 13 / 13 | 711 |
| 6760103 | 644, 645, 656, 657, 658, 660 | 1161 | 11 / 11 | 681 for first two, 695 for rest |
| 6830102 | none | 0 | 14 / 14 | — |
| 6840102 | none | 0 | 67 / 67 | — |
| 6840104 | none | 0 | 52 / 52 | — |

Horizons are inclusive zero-based input indices through 809 only. Costs
use [684](rival684-results.md) half units. The relative path starts in
630–719 and rejoins by the indicated horizon. Against the emitted
sequence the best single excursion scored −701 and −1094. The latter
need not equal the full cost difference because multiple excursions can
contribute. No errors in 624–629, 714–719 or 720–775. The final 34
observations were available but had no rolling output yet. The [observer](survivor802.py)
traces them without advancing the receiver or reading future samples.

The [independent replay](check802.py) checks every normalized metric
(259,200), stock output (3,880 bits) and full survivor (4,050 bits)
against C++ and verifies total path cost by a separate convolution.
All five traces matched [685](repeats685-results.md) by PCM and all
shared fields. These selected cases cannot establish a gain. Eight other
wrongs have cheaper closed paths and remain open.

## Reproduction

Use the [685 setup](repeats685-results.md#reproduction) with modem
8441166 and cluster 97a4513. From the research checkout on Linux x86_64
with GCC 14.2 and Python 3.12.16, use a private temporary directory d.

```sh
p=tests/sindri/90
python3 -B "$p/survivor802.py" . "$job" > "$d/802"
python3 -B "$p/check802.py" "$d/802" "$d/685"
```

Expect the integer results above. The extra output lists each erroneous
rolling decision, its decision horizon, stabilization and provisional
errors on its winning path. Never commit the logs.
