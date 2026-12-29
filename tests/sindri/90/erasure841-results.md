# 841 · A 30-frame erasure permits a tied local path, 24 does not

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/b7ebfec5623d31eff53f664e0c6e8c274d6133ec/SINDRI_STATUS.md)

**Separate ambiguous inputs from misleading observations.** With
perfect surviving repeat signs and zero weight on the missing frames,
a distinct path can tie truth after losing the first 29 or last 28
frames of a 36-frame 150S block. Losing 24 leaves distance five in
both directions. The 12-frame side retains distance 15. These are
exact deterministic bounds for one block with equal start and end
states. They exclude paths crossing a block boundary and decisions
made before all observations arrive.

| Frames removed | Coded positions with no copies | Head distance | Tail distance |
|---|---:|---:|---:|
| 0 | 0 | 40 | 40 |
| 6 | 0 | 23 | 24 |
| 12 | 16 | 15 | 15 |
| 18 | 42 | 8 | 9 |
| 24 | 72 | 5 | 5 |
| 30 | 114 | 0 | 0 |
| 36 | 180 | 0 | 0 |

For each changed coded bit count surviving copies, then sum along
a nonempty path that leaves and rejoins truth. Minimum zero means
two paths give exactly the same remaining observations. On a tail
loss of 30, changing block-relative bits 1, 3, 5 and 8 supplies such
a witness. The [838](content838-results.md) replacements left real
noise in the affected frames. These distances do not identify the
cause of those decisions or justify weakening a gate.

## Reproduction

Use the [824 readout](probe824-results.md#reproduction). Run

```sh
python3 -B "$p/erasure841.py" "$d/824"
```

The [checker](erasure841.py) validates native interleaver labels on
all six records, tests every head and tail width 0–36, and checks
forward and backward costs and re-encoded witness support. Require
the exact table and first ties. Next carry the state across both
blocks and compare the actual 35-step commitment horizon to closure.
