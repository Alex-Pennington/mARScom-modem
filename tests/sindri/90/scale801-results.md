# 801 · Downweighting sign disagreement leaves all eight cheaper rivals

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/112af63e0d4e10b6e41b61c32e1e1ec511455f57/SINDRI_STATUS.md)

**Reject uniformly attenuating mixed signs before the native cap.**
Eight of ten selected noisy wrong 150S releases had strictly cheaper
closed rivals under stock metrics. Each of those eight still has one
for every scale from 0 to 1. Three even retain one for any nonnegative
scale. The other two already had positive local margins despite wrong
releases. Their cause remains open.

At each coded position where both signs occur among four repeats,
multiply the sum by the same nonnegative factor before clipping at ±127.
Leave all other positions fixed. Zero alone counts as neither sign.
Keep the stock minimum rival fixed and re-encode its information
difference. Its cost relative to truth is piecewise linear between
zero and every 127 divided by the absolute nonzero mixed sum at a
changed position, then constant. Include 1 to bound attenuation alone.
A strictly negative maximum makes the necessary interval empty even
before intersecting with the controls.

| Seed | Stock | Maximum on [0,1] | Maximum over all nonnegative scales |
|---|---:|---:|---:|
| 6700101 | −157 | −157 | −4863/35 |
| 6760101 | −2 | −2 | 173 |
| 6770101 | −200 | −127 | 127/4 |
| 6750101 | −17 | −17 | 1591/65 |
| 6750102 | −144 | −98 | −98 |
| 6760102 | −810 | −307 | −307 |
| 6840103 at 30k | −70 | −70 | 271 |
| 6840103 at 32k | −25 | −25 | 487/4 |

A nonnegative maximum says nothing about other competitors. Searching
again at scale zero changes the three exact control margins from
14, 67, 52 to 0, −64, −295. This is a diagnostic on retained inputs
with fixed true boundary states and no extra rounding. No receiver,
end marker or delivery change. Keep the sparse crossing separate.

Run `python3 -B "$p/scale801.py" "$d/685"` after
[685](repeats685-results.md#reproduction). Expect zero-based index in
685 order, the three exact costs above and the reoptimized minimum at
zero. See [800](rank800-results.md) for sign coverage.
