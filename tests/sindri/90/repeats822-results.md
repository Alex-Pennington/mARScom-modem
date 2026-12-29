# 822 · No common positive cap removes the late seven-bit rival

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6bcecefcf0fea416e1881b781cb20ef626a09c6c/SINDRI_STATUS.md)

**Clipping amplifies the preference for the wrong path but does not
create it.** On late 8120104 the [821 path](rival821-results.md) beats
truth by 158 cost units after native clipping and 84 before clipping.
At two of its three saturated adverse positions (41 and 66), all four
observations have the wrong sign. At 55, three of four do. The fixed
rival is strictly cheaper at every positive symmetric cap.

| Exposure | Fixed path, native / uncapped | Cheapest uncapped closed rival |
|---|---:|---:|
| Early noise | 503 / 975 | 186 |
| Center noise | 735 / 735 | −9 |
| Late noise | −158 / −84 | −84 |
| Each matched clean | 1524 / 6096 | 5080 |

For a cap c the cost is the sum of the twelve signed contributions
clamped to [−c,c]. Its only positive breakpoints are the absolute
unclipped contributions. All twelve breakpoint costs are negative,
ranging from −184 to −84. The sum starts at zero, is linear between
breakpoints and constant beyond 232. This excludes a common cap even
if selected with truth. It does not exclude changing the observations
or unequal weighting. The four unclipped slot costs are −59, +29, −6
and −48. Slot two alone favors truth against this one rival.

## Reproduction

Use [813 setup](center813-results.md#reproduction) with 812 and 813
captures. The [temporary observer](repeats822.py) adds individual
repeat evidence on just the six matched 8120104 waveforms.

```sh
python3 -B "$p/repeats822.py" . "$job" > "$d/822"
python3 -B "$p/check822.py" "$d/822" "$d/813" "$d/812"
```

[Check](check822.py) requires identical prior records and PCM, exact
native reconstruction from all 4320 individual observations and two
trellis searches. Match the table and breakpoints exactly. Next bound
whether one four-slot weighting can protect all six observations
against every rejoining path. This is a selected one-payload diagnosis.
