# 603af · Restricted agreement repairs both words on 4900245

December 29 · Sindri · P0 I20 · Preliminary [selected screen](trace603ae-results.md#next-check-603af).
Extend 603ad only for nonweak SHORT words below 0.32 where the
alternate loses. Train on the within-word union of fingers using first
and refined labels separately. Substitute only their common result.
No relaxation of the weak stop or endpoint rules.

| Seed or stratum | Stock → prediction → trial bit errors |
|---|---|
| 4900245 | 30 → 49 → 0 |
| 4806902 | 0 → 17 → 0 |
| 4801301 | 2 → 0 → 0 |
| 4805429 | 24 → 24 → 0 |
| 4800245, 4809803, 4900083, 4910289 | 0 → 0 → 0 each |
| 4803161, 4809155, 4901541, 4902513, 4902675, 4909479 | unchanged at 18, 23, 27, 11, 32, 21 respectively |

Three selected anchors all exact. Eleven disjoint same-cell controls
without recovery went from four to five exact. No exact lost,
new wrong, changed wrong or endpoint change on these 14. New branch
changed only symbol 5568 in 4900245 and 2432 in 4805429. Stock and
prediction are from the verified archive. Trial is local x86_64 with
each corresponding simulator draw order. This selected result does
not measure a population rate. The unrestricted rule remains rejected.

After [603q setup](truth603q-results.md#reproduction), run the
[driver](restrict603af.py) in scratch. Require all counts and markers.

```sh
python3 -B "$PYTHONPATH/restrict603af.py" "$PWD/wid0-exports" restrict603af
```

## Frozen fresh check 603ag

Use the unchanged 603af trial versus stock factor 2 on identical
audio. Eight fresh SHORT dual seeds 29123001–008. For zero-based
index i use −3 dB for even i and −5 for odd, sign negative for
i mod 4 below 2 and positive otherwise (75 Hz and 20 ppm times sign).
First four use 1 ms, 0 dB, 300–2350 Hz. Last four use 2 ms, 0 dB,
450–2550 Hz. Seeds 29123009–010 are strong +8 dB and 29123011–012
are filtered noise at −3 dB using the first cell with negative sign.
Alternate draw orders 1 and 2 and receiver order. Measure CPU and RSS.
Require strong exact, no noise EOM, at least one independent weak
wrong-to-exact, zero lost exact, new or changed wrong, or changed
endpoint. Stop at harm. With no independent gain record inconclusive,
do not extend the seed panel. If the trial never changes a decision,
measure activation on existing archives before any further candidate.
