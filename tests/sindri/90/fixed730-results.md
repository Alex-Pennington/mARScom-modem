# 730 · Fixed taps correct one deep dip but damage four exact controls

December 28 · Sindri · P0 I23 · Preliminary · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/8c7937d409a210b34785b3e538c542ec9f6527e1/SINDRI_BACKLOG.md)

**Reject both changes.** Compare the [729](penalty729-results.md) zero-penalty
blend with its fixed-tap branch alone. Keep the raw label when both branches
agree and either both gains or at least one gain reach .90. All four rules
use the same two independent gain traces. These are retrospective first-block
estimates on saved observations. No receiver output, EOM or default changed.

| Estimate | Gains required | Restored / 88 | Native exact losses / 87 | Wrong blocks / bits | New wrong symbols vs native | Gains / losses vs original blend |
|---|---|---:|---:|---:|---:|---:|
| Two-thirds fixed | Both | 85 | 0 | 3 / 3 | 1 | 0 / 0 |
| Two-thirds fixed | Either | 78 | 0 | 10 / 10 | 0 | 1 / 8 |
| Fixed only | Both | 82 | 4 | 10 / 10 | 9 | 1 / 8 |
| Fixed only | Either | 76 | 4 | 16 / 16 | 7 | 2 / 15 |

The fixed branch restored 7240104/.30 at 88. It also damaged 7210104
at 18 on all seven nonzero conditions. Full, quarter-level, short and
.90 were native exact. The three deeper dips had other native errors.
This is a single seed repeated under several conditions. Fixed only
with both gains required also damaged 7200104/.60 at 133.

Relaxing the agreement test protected 7200104/.70 at 133 but could
not protect .90 on that seed where the raw labels differed. On the
blend it displaced eight restorations across 719–724 by retaining
wrong raw labels. All estimates kept 7270104/late correct at 109.
No short tail label changed. All nine zero-floor stress cases stayed
wrong. Switching to fixed alone reduced 360 residual bits to 353
while introducing two wrong symbols versus native there.

Next test whether restricting the weakly regularized path to deep
attenuation protects the intact neighbors. Reject any displaced errors.

## Reproduction

Use the [728 inputs](common728-results.md#reproduction) with
[fixed730.py](fixed730.py) on Linux x86_64, Python 3.12.16 and NumPy 2.3.5.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/fixed730.py . "$d/shadow719" "$d/hold720" "$d/blend722" "$d/hold723" "$d/hold724" "$d/shift727"
```

Require exact counts. The script lists residual positions and newly
damaged symbols on each nonzero-floor input, then prints totals by rule.
