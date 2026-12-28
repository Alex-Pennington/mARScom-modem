# 690 · The wrong decisions can hide their own sign reversal

December 28 · Sindri · P0 I22 · Preliminary shadow test · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1532d97234b85c0b1f6d821c675bf3b873986616/SINDRI_STATUS.md)

**Reject joint selection from re-encoded decisions.** On the new noisy
6900103 ramp, the selected interval changed 66 decisions. It corrected
36 and introduced 30 wrong bits, leaving 62 of the 866 decided bits
wrong. No changes reached a receiver or a user. The native stream had
69 errors in the full payload, including bit 868 outside this snapshot.

## At release

The [checker](check690.py) uses two blocks of 720 soft inputs starting
at block 3. It re-encodes only the available decisions. The remaining
136 positions lack decided signs and contribute zero during selection.
If the minimum-sum interval spans at least 90 positions, reverse every
soft input inside it, including undecided positions, before combining
and replaying the first 900 trellis steps. Do not flush. The [fresh
observer](joint690.py) logs raw signs. On the old 689 trace only, undo
the analysis orientation first and verify the combined inputs and
single-block native shadow. This is a streaming mechanism test only.

| Noisy seed | Arm | Joint interval | Errors before / after through 865 | Stock file errors |
|---|---|---|---:|---:|
| 6900101 | Step | [530,765) | 38 / 0 | 31 |
| 6900101 | Ramp | [564,820) | 23 / 0 | 8 |
| 6900102 | Step | [621,805) | 16 / 0 | 0 |
| 6900102 | Ramp | [652,829) | 6 / 0 | 0 |
| 6900103 | Step | [678,901) | 46 / 0 | 32 |
| 6900103 | Ramp | [1098,1198) | 68 / 62 | 50 |

All 12 fresh inputs passed on both paths with 240 bytes and true EOM.
The stock stream lost all six accepted exacts against paired dips, file
lost four, no gains. Both 6900102 files are valid controls. All intact
and dip arms were exact. Three seeds, each at its own timing. No rate
estimate or hardware inference. No prior bits changed in the replay.

On [689](shift689-results.md) the +100 ms ramp went from 18 residual
errors to zero. Both +150 ms arms still passed bit 719 wrong and the
observer took no action. Across both studies all 12 intact/dip arms
remained untouched. Substituting true signs just for interval selection
gave [678,899), [700,899) on those clean misses and [707,903) on the
noisy ramp, all with zero decided errors after replay. These are offline
upper bounds. Test agreement of the two repeats independently of the
decoded payload to break the dependence on the wrong path.

## Reproduction

Use the [689 setup](shift689-results.md#reproduction), its existing log and
a new scratch output. The same turn shifts apply in seed order.

```sh
python3 -B "$p/joint690.py" . "$job" > "$d/690"
python3 -B "$p/check690.py" "$d/689" "$d/690"
```

Columns give seed, label, record 3 pass, bounds, cost, errors before,
after and changed bit counts (prior, current, following through 865),
then stock streaming and file acceptance, error count, sequence and bytes.
Expect exact integer agreement. The final tuple for the reference-only
check gives true-sign interval endpoints and residual errors.
