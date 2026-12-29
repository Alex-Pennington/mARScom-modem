# 787 · Later turns leave enough interval evidence but fail acceptance

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5c659bb86881b8a4d1d17b6f486bd1964afacd36/SINDRI_BACKLOG.md)

**Preliminary. No delivery gain.** Moving the onset from +3900 to
+4000 ms on two new seeds did not expose a sub-90 optimum.
The interval moved later but retained 127–159 positions. All four
perturbed streams rejected with 270 bytes and no marker. File
also rejected. Keep these 12-record outputs outside #95.

| Seed | Turn | File / stream bit errors | Window 9 optimum | Width | First changed bit |
|---|---|---:|---|---:|---:|
| 7870201 | step | 24 / 31 | [978,1137) | 159 | 1859 |
| 7870201 | ramp | 18 / 34 | [1011,1138) | 127 | 1863 |
| 7870202 | step | 31 / 31 | [978,1125) | 147 | 1859 |
| 7870202 | ramp | 21 / 31 | [1002,1149) | 147 | 1863 |

Frozen replay restored the marker to 1920 and removed all 127
payload errors. No introduced errors, prior changes or wrong passing
payload records. Record 10 failed on all turns and extra record 11
passed. Four intact and dip controls passed exactly without edits.
These are paired arms, with two independent payloads. No estimate of
a population rate. No change to acceptance.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/width787.py . ../cluster783
```

[Driver](width787.py) uses [786 checks](late786-results.md#reproduction),
sigma 900 and a 192000-sample shift. After seed and arm it adds file
acceptance and file prefix errors before the 786 columns. The last ten
fields give cost, number of optima, lower and upper bounds, width,
changed and previously released decisions at 1946 bits, final payload
errors, new errors and marker for the unconstrained shortest optimum.
Require eight rows and exact counts above. No optimum was tied.

Next test a shift of +4320 ms. Extrapolating 120 positions per
100 ms places the step near 1362 of 1440, leaving 78 positions.
Separate failure to make the cut from harmless residuals, with
native output length and marker scored independently of prefix errors.
