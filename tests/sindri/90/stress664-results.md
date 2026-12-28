# 664 · Valid 150S blocks can have more FEC disagreements than a wrong release

December 28 · Sindri · I22 · [Frozen comparison](https://github.com/Alex-Pennington/mARScom-modem/blob/4a1292ef97ad32bc4a4d0f4ea82e226e136060e4/tests/sindri/90/release663-results.md#reproduction-and-next-test)

**Preliminary local decision. Reject a 150S count veto.** Three accepted
exact controls exceeded the three disagreements on the wrong 7000025
block 7. All had 180 nonzero coded observations and 776 bits decided at
the same release. Raising the disagreement threshold enough to preserve
them would miss the known wrong. They also had lower local quality than
that wrong block (+39.5 dB margin). A rule that considers only lower
local quality and more disagreements as worse cannot separate this set.

1. [Distributed noise](stress664.py) on four disjoint seeds, intact
   and dip at standard deviations 900 and 9000 PCM units, gave 16/16
   accepted exact on each path. Only one of 264 early passes had a
   disagreement, a single bit. Neither count threshold fired.
2. [Follow-up](local664.py) on two further disjoint seeds added noise
   only in the nominal eighth 150S block, samples [254400,283200).
   Within each seed the same draws were rescaled before saturation.
   Both paths accepted all ten inputs exactly. Three of 220 correct
   early passes would have been flagged, each on a different recording.
   These are stress controls with substantial clipping, not prevalence
   or channel estimates. No correction was applied.

| Seed | Disagreements at sigma 0 / 14k / 20k / 26k / 32k | Local margin at 26k / 32k (dB) | Saturated draws at 26k / 32k of 28800 |
|---|---|---|---|
| 6640301 | 0 / 0 / 0 / 4 / 11 | 0.820 / 0.184 | 6547 / 9215 |
| 6640302 | 0 / 0 / 0 / 1 / 8 | 1.012 / 0.331 | 6507 / 9184 |

300S at 59 remains unqualified. No adverse match in eight easy
controls cannot establish safety. Next for I22 measure where the
mismatches lie relative to the release boundary, including already
decided bits in the next block. Separate boundary errors from distributed
damage before proposing a gate. Preserve all accepted exacts.

## Reproduce

Use the [659 setup](extent659-results.md#reproduce) through job and d.
The same [observer](release663.py) checks stock parity and byte coverage.
Only temporary fixture generation and arm selection differ from #90.
These synthetic observations are separate from Pi validation.

```sh
python3 -B tests/sindri/90/stress664.py . "$job" > "$d/noise"
python3 -B tests/sindri/90/local664.py . "$job" > "$d/localnoise"
python3 -B tests/sindri/90/check664.py "$d/noise" "$d/localnoise"
```

[Checker](check664.py) requires exact integer outcomes. No production changes.
