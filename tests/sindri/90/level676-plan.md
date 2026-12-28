# 676 · Is quantization alone sufficient for the I22 no-step wrongs?

December 28 · P0 · Sindri · Follow [675](track675-results.md) without
a phase step. Reuse the three existing clipped and scaled observations.
Add independent seeds 6760101–3. Compare both paths and early release.

1. Restore rounded 0.16 clipped samples by dividing by 0.16 and clamping.
   This retains the rounding loss. If a scaled wrong becomes exact and
   the original clip is exact, rounding alone cannot explain that pair.
2. Match the attenuated clipped RMS with clean signal and with the same
   unsaturated noisy mixture separately. If only the scaled clip fails,
   power alone is insufficient. Check whole and stream wrong bits, marker,
   local gate and early output, including rejections.
3. On new seeds include intact, clip and scaled clip as well. Verify input
   identity outside the changed block. Report all adverse cases, even if
   the three discovery results do not repeat.

No receiver change. A candidate must prevent wrong releases and final
wrong accepts with zero exact losses or extensions. No threshold fitting.
