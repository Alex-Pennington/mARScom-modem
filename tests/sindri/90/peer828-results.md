# 828 · Agreement among other data in the frame fails at center

December 29 · Sindri · P0 I22 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/9d4ff3566de3caa69a7a2a3f6e5047eff3acb94f/SINDRI_STATUS.md)

**Reject transfer, 7/9 passed.** On each input, 144 of 720 repeats
shared a frame with another copy of the same bit. Exclude both copies
in those cases. For the 18 or 19 remaining observations average the
sign of the repeat times the sign of its three siblings' sum. Zero
is neutral. Negate for risk and use the same AUC definition as
[824](probe824-results.md) across all 180 positions. Zeroing each
target group left its own four scores unchanged in all 3,240 checks.
All nine pure controls were exact in file and stream.

| Seed | Early pooled / within | Center pooled / within | Late pooled / within |
|---|---:|---:|---:|
| 8120104 | .63375 / .63676 | .55867 / .56237 | .68765 / .67203 |
| 8260101 | .60684 / .60222 | .51876 / .45346 | .66493 / .62907 |
| 8260102 | .62729 / .58390 | .49757 / .50351 | .61563 / .63510 |

Both shifted exposures leave six frames outside the nominal stress
window. Their better ranking need not reflect discrimination within
noise. Reused diagnostic inputs, no decoder or acceptance change.

## Reproduction

Use the verified [824](probe824-results.md#reproduction) and
[826](hold826-results.md#reproduction) logs. Run the [checker](peer828.py)
and require the table within 0.00001.

```sh
python3 -B "$p/peer828.py" "$d/824" "$d/826"
```

Next examine actual accepted delivery for the existing [807 gain](stream807-results.md)
on these timing controls and the early 8120101 rejection with pure twin.
This complements the centered [ARM design](arm808-results.md).
