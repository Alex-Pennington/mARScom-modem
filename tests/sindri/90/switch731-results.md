# 731 · Restrict fixed taps to deep attenuation

December 28 · Sindri · P0 I23 · Retrospective x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6d1a17a323a71f8357fc5b42db1de37fc5baf062/SINDRI_BACKLOG.md)

**Reject unrestricted use.** The [switch](switch731.py) corrected the
remaining nonzero-floor errors on retained first blocks. It introduced
one wrong symbol at 84 in the already damaged 7230104 zero-floor case.
All nine zero-floor cases remained wrong. No native receiver output or
end marker changed. Truth enters only after prediction.

Use [725](lower725-results.md) everywhere except symbols where both
independent [729](penalty729-results.md) zero-penalty gains are strictly
below .50. At those symbols compare the normalized fixed branch alone
against the normalized two-thirds blend with the same zero penalties.
The step and gain limits remain in force. This confines the change
to 389 payload positions in 26 of 175 nonzero-floor inputs.

| First-block estimate | Restored / 88 | Exact losses / 87 | Wrong blocks / bits | New wrong symbols | Zero-floor wrong blocks / bits | Zero-floor new symbols vs native |
|---|---:|---:|---:|---:|---:|---:|
| 725 | 74 | 0 | 14 / 62 | 0 | 9 / 431 | 0 |
| Switch to blend | 87 | 0 | 1 / 1 | 0 | 9 / 364 | 0 |
| Switch to fixed | 88 | 0 | 0 / 0 | 0 | 9 / 357 | 1 |

The blend still failed at 7240104/.30 symbol 88. Fixed taps alone in
the selected region restored that symbol without the [730](fixed730-results.md)
losses at 18 and 133. No short tail changed. The zero-floor group
selected 332 payload positions. Three residual symbols per method in
aggregate fell outside this region. This group remains a blocker.

## Reproduction

Use the [728 saved traces](common728-results.md#reproduction) and
environment. Count file and stream once per input.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/switch731.py . "$d/shadow719" "$d/hold720" "$d/blend722" "$d/hold723" "$d/hold724" "$d/shift727"
```

Require exact counts. Challenge the frozen switch on disjoint draws.
These observations informed its design and cannot establish generalization.
