# 788 · Subthreshold intervals at the end of window 9

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/35e0bafc4f0b0a62edc62f78fd51c8119b2c1c4a/SINDRI_BACKLOG.md)

**Preliminary. Retain the frozen minimum.** At +4320 ms all eight
fresh inputs passed exactly at 240 bytes with EOM 1920 on both
stock paths. The late turns did put the optimum below 90 positions.
The frozen replay made no edits. Forcing the shortest optimum in
a diagnostic copy changed zero decisions at 1946 bits and produced
zero payload errors and the same marker at 2126 bits. There was
no gain, loss, new error, prior edit or wrong passing record.

| Seed | Arm | Shortest optimum | Width | Cost |
|---|---|---|---:|---:|
| 7880201 | step | [1360,1440) | 80 | −3703 |
| 7880202 | step | [1360,1440) | 80 | −3729 |
| 7880201 | ramp | [1399,1440) | 41 | −1823 |
| 7880202 | ramp | [1400,1440) | 40 | −1794 |
| 7880201 | dip | [1368,1369) | 1 | −28 |
| 7880202 | dip | [1369,1370) | 1 | −17 |

Each nonempty optimum tied one other interval. Both intact optima
were empty. The step costs overlap the range on the two damaged
[+4000 ms steps](width787-results.md). Cost magnitude alone cannot
establish payload damage. Two seeds cannot establish a safe width
across positions or noise levels. This is outside the Pi panel.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/edge788.py . ../cluster783
```

[Driver](edge788.py) uses sigma 900, shift 207360 samples and the
[787 fields](width787-results.md#reproduction) with file length, file EOM
and stream EOM inserted after the arm. Require the table above,
eight exact rows and unchanged decisions at the action horizon.
Next inspect where repeat pairs land relative to the selected
intervals and whether both copies are affected in damaged turns.
