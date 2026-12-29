# 793 · Repeat-sum clipping alone does not explain the late wrong decisions

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/30d4f0458353116d87d2d4863c3befea20725893/SINDRI_BACKLOG.md)

**Reject both single explanations.** Swapping only clipped values
or only unsaturated magnitudes never reproduced all the native file
decisions on any of the four accepted wrong turns. Each swap introduced
new errors on at least one accepted message. No change to reception.

| Accepted input | Changed clipped / unsaturated / zero | Stock errors | Clipped only | Unsaturated only | Zero only | Full block |
|---|---:|---:|---:|---:|---:|---:|
| 7900202 step | 114 / 200 / 0 | 12 | 11 (+6) | 10 (+2) | 12 | 8 |
| 7900202 ramp | 117 / 187 / 1 | 4 | 6 (+4) | 2 | 4 | 1 |
| 7850202 step | 40 / 78 / 12 | 46 | 52 (+16) | 23 (+8) | 46 (+2) | 28 (+14) |
| 7860201 step | 51 / 84 / 7 | 50 | 40 (+4) | 48 (+6) | 51 (+2) | 21 |

Parentheses count newly wrong payload bits against stock streaming.
All these native-traceback trials retained EOM 1920. On 7900202 step,
the bit 1850 delayed margin at 1980 and 2160 inputs was −18 stock,
−36 clipped, +21 unsaturated and +14 full. The unsaturated swap
cleared the delayed step here. It still left 27 and 37 delayed errors
on the two lower-noise steps at 2160 inputs. Clipped-only left 26
and 37 there. Neither is a general repair.

The eight intact and dip controls stayed exact. There were no changes
before bit 1800. Four rejected turns remained excluded from delivery
claims. All full swaps matched the file through payload and marker
at all three horizons. No sign reversals. A changed pair belongs to
the zero group if a sum is zero, otherwise to clipped if either
absolute repeat sum **exceeds** 127 before limiting, otherwise to
unsaturated. A value equal to 127 need not have clipped. The individual
demapper outputs may already be limited. This analysis concerns only
the second limit. File inputs depend on future samples.

## Reproduction

Use [783 setup](length783-results.md#reproduce) and run

```sh
python3 -B tests/sindri/90/clip793.py . ../cluster783
```

[Driver](clip793.py) regenerates 16 inputs from [786](late786-results.md)
and [790](noise790-results.md). This analysis used retained observations
and checked both recombined vectors and both native decodes. Require
the table and all eight controls. Read seed, arm, stock success and
group sizes, then stream, clipped, unsaturated, zero, complete swap and
file. Each reports native, 1980 and 2160 tuples (errors, new errors,
prior changes, marker, differences from full swap through bit 1951)
and [791 margins](margin791-results.md). Next check whether a one-byte
shorter payload exposes the marker before frozen window 9 repair.
