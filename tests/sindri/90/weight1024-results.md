# 1024 · Both noisy payloads become exact on frozen equalizer histories

December 29 · Sindri · P0 I22-P · preliminary diagnostic.
[1023 plan](feedback1023-results.md#next-diagnostic-1024) ·
[Scorer](weight1024.py). Analyze exactly the same decisions and
adaptive states throughout. Change the feedback contribution only
in the projection used to compute the coded data evidence.

| Noise seed | Weight | Rolling / terminal errors | Fixed rival margin | Sites 1416 / 1417 |
|---|---:|---|---:|---|
| 10030101 | 1 | 25 / 25 | 2112 | 94 / 28 |
| 10030101 | 0.5 | 0 / 0 | 2500 | 99 / 33 |
| 10030101 | 0 | 0 / 0 | 2858 | 96 / 39 |
| 10030102 | 1 | 14 / 26 | −12 | −23 / −11 |
| 10030102 | 0.5 | 0 / 0 | 886 | 13 / 40 |
| 10030102 | 0 | 0 / 0 | 1808 | 47 / 91 |

Both intact payloads stayed exact in both metrics at every weight.
All baseline repeat integers and summed metrics matched. This is
selected evidence on two seeds, before checking EOM, acceptance,
whole-receiver arithmetic or transfer. No candidate yet.

After [1023 capture](feedback1023-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/weight1024.py "$FRESH" "$D/trace1023"`.
Require the table. Select half feedback for the receiver screen as
the smaller change with the same number of exact payloads.

## Frozen 1025 Playback screen

Use [903 setup](play903-results.md#reproduction) pinned at 8441166.
Only in scratch 150S Playback, keep all internal decisions and LMS
updates at full feedback. Supply feed-forward plus half feedback
to the codec for data only. Do not alter probes or acceptance.
Use the same I/Q per pair. Match mode, success, EOM, times, lengths
and bytes. Reproduce 10030101–102 intact and noisy, then check
the noisy exact baseline 8080114 at sigma 30000. Independent seeds
10250101–104 use sigma 28000, 30000, 32000, 30000 respectively.
For each check intact, power-matched pure dip, noisy dip and noise
alone. Require both selected repairs, all intact and pure exact,
at least one independent whole-message exact gain and no lost
exact, changed wrong, new wrong, changed endpoint or noise delivery.
Stop at first safety failure. No independent gain is inconclusive.
Only a passing full screen advances to ARM64 validation. Keep live
and Playback evidence separate.
